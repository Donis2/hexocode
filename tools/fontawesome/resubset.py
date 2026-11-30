import io, re, os, sys
from fontTools import subset
from fontTools.ttLib import TTFont

CSS = 'source/css/fontawesome-subset.css'
css = io.open(CSS, encoding='utf-8').read()

# every codepoint the CSS actually references
cps = set()
for m in re.finditer(r'--fa:"\\([0-9a-f]{4,6})"', css):
    cps.add(int(m.group(1), 16))
# and any literal escapes (sizing helpers etc.)
for m in re.finditer(r'content:"\\([0-9a-f]{4,6})"', css):
    cps.add(int(m.group(1), 16))
cps |= set(range(0x20, 0x7f))
print('codepoints referenced by CSS:', len(cps))

FACES = [
    ('fa-solid-900', 'solid'),
    ('fa-brands-400', 'brands'),
    ('fa-regular-400', 'regular'),
]
OUT = 'themes/butterfly/source/webfonts'
os.makedirs(OUT, exist_ok=True)

total_before = total_after = 0
for base, kind in FACES:
    src = '.dsh-tmp/fa/package/webfonts/%s.woff2' % base
    dst = '%s/%s.subset.woff2' % (OUT, base)
    have = set(TTFont(src).getBestCmap().keys())
    want = sorted(cps & have)
    dropped = len(cps) - len(want)
    opts = subset.Options()
    opts.flavor = 'woff2'
    opts.desubroutinize = True
    opts.layout_features = ['*']
    opts.name_IDs = ['*']
    opts.notdef_outline = True
    font = subset.load_font(src, opts)
    subsetter = subset.Subsetter(options=opts)
    subsetter.populate(unicodes=want)
    subsetter.subset(font)
    subset.save_font(font, dst, opts)
    b, a = os.path.getsize(src), os.path.getsize(dst)
    total_before += b
    total_after += a
    print('%-16s glyphs=%3d (css cps not in this face: %d)  %7d -> %6d B' % (base, len(want), dropped, b, a))

print('TOTAL %d -> %d B  (saved %.1f KB)' % (total_before, total_after, (total_before - total_after) / 1024))

# verify: every css codepoint exists in at least one subset face
subsets = [set(TTFont('%s/%s.subset.woff2' % (OUT, b)).getBestCmap().keys()) for b, _ in FACES]
allcp = set().union(*subsets)
missing = sorted(c for c in cps if c not in allcp and c > 0x20)
print('codepoints STILL missing from all subsets:', len(missing))
for c in missing[:20]:
    print('   U+%04X' % c)
