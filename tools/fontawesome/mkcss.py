import io, json, re, os

SRC = '.dsh-tmp/fa/package/css/all.min.css'
css = io.open(SRC, encoding='utf-8').read()
icons = json.load(io.open('.dsh-tmp/fa/icons.json'))
used = set(icons.keys())

# --- split top-level blocks (handles nested @media/@font-face) ---
blocks = []
depth = 0
start = 0
i = 0
n = len(css)
while i < n:
    c = css[i]
    if c == '{':
        depth += 1
    elif c == '}':
        depth -= 1
        if depth == 0:
            blocks.append(css[start:i + 1])
            start = i + 1
    i += 1
print('top-level blocks:', len(blocks))

ICON_CLASS = re.compile(r'\.((?:fa|fas|far|fab|fa-solid|fa-regular|fa-brands)[a-z0-9-]*)')


def keep(block):
    """Only drop icon *definition* blocks (the ones that set --fa) for icons we don't use.
    Everything else — .fa base, ::before content:var(--fa), sizing, animation, font-face — is kept."""
    if '--fa:"' not in block:
        return True
    head = block.split('{', 1)[0]
    names = set(ICON_CLASS.findall(head))
    if not names:
        return True
    return bool(names & used)


kept = [b for b in blocks if keep(b)]
print('kept blocks:', len(kept))
out = ''.join(kept)

out = out.replace('../webfonts/fa-solid-900.woff2', '/webfonts/fa-solid-900.subset.woff2')
out = out.replace('../webfonts/fa-brands-400.woff2', '/webfonts/fa-brands-400.subset.woff2')
out = out.replace('../webfonts/fa-regular-400.woff2', '/webfonts/fa-regular-400.subset.woff2')
out = re.sub(r'@font-face\{[^}]*fa-v4compatibility[^}]*\}', '', out)

banner = ('/*! Font Awesome Free 7.3.1 (subset) by @fontawesome - https://fontawesome.com\n'
          ' * License - https://fontawesome.com/license/free (Icons: CC BY 4.0, Fonts: SIL OFL 1.1, Code: MIT License)\n'
          ' * 仅保留本站实际用到的 %d 个图标，字体文件已裁剪并自托管。\n */\n' % len(used))

os.makedirs('source/css', exist_ok=True)
io.open('source/css/fontawesome-subset.css', 'w', encoding='utf-8', newline='\n').write(banner + out)
print('before: %d bytes' % len(css))
print('after : %d bytes' % (len(banner) + len(out)))
