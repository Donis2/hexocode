import io, json, re, yaml, os

BASE = '.dsh-tmp/fa/package'
css = io.open(BASE + '/css/all.min.css', encoding='utf-8').read()
meta = yaml.safe_load(io.open(BASE + '/metadata/icons.yml', encoding='utf-8'))

pat = re.compile(r'((?:\.fa-[a-z0-9-]+)(?:,\.fa-[a-z0-9-]+)*)\{--fa:"\\([0-9a-f]{4,6})"')
alias = {}
for m in pat.finditer(css):
    for n in m.group(1).split(','):
        alias[n.strip('.')] = m.group(2)
print('aliases parsed:', len(alias))

used = """fa-chevron-down fa-star fa-spinner fa-archive fa-tags fa-folder-open fa-book fa-home
fa-hourglass-half fa-list fa-chart-bar fa-images fa-book-open fa-comment-dots fa-bilibili fa-music
fa-address-book fa-user-circle fa-github fa-search fa-bars fa-adjust fa-cog fa-message fa-arrow-up
fa-times fa-envelope fa-tv fa-calendar-alt fa-bullhorn fa-history fa-chart-line fa-arrows-alt-h
fa-star-half-alt fa-comments fa-laptop fa-inbox fa-film fa-angle-down fa-chevron-left
fa-heart fa-eye fa-thumbs-up fa-share fa-copy fa-link fa-clock fa-check fa-external-link-alt
fa-folder fa-tag fa-chevron-right fa-chevron-up fa-arrow-right fa-play fa-pause fa-volume-up
fa-volume-xmark fa-expand fa-compress fa-globe fa-map-marker-alt fa-phone fa-video fa-trophy
fa-graduation-cap fa-lightbulb fa-pen fa-trash fa-download fa-upload fa-sign-out-alt fa-columns
fa-camera fa-image fa-map fa-coffee fa-mug-hot fa-bed fa-utensils fa-shopping-cart fa-credit-card
fa-gift fa-robot fa-walking fa-running fa-paper-plane fa-rss fa-star-of-life fa-user fa-users
fa-lock fa-key fa-bell fa-flag fa-crown fa-gem fa-award fa-certificate fa-quote-left fa-align-left
fa-code fa-database fa-server fa-terminal fa-paint-brush fa-palette fa-moon fa-sun fa-sync
fa-redo fa-undo fa-plus fa-minus fa-check-circle fa-exclamation-triangle fa-info-circle
fa-question-circle fa-angle-right fa-angle-up fa-chevron-circle-down fa-circle fa-square
fa-weixin fa-qq fa-twitter fa-facebook fa-instagram fa-youtube fa-telegram fa-zhihu
fa-x-twitter fa-tiktok fa-weibo fa-bilibili fa-alipay""".split()
used = sorted(set(used))

res = {}
for n in used:
    if n in alias:
        res[n] = {'cp': alias[n], 'styles': meta.get(n[3:], {}).get('styles', [])}
missing = [n for n in used if n not in res]
print('resolved', len(res), 'missing', missing)

by_style = {}
for n, v in res.items():
    for s in v['styles']:
        by_style.setdefault(s, set()).add(int(v['cp'], 16))
for s, v in sorted(by_style.items()):
    print(' style', s, len(v))

json.dump(res, io.open('.dsh-tmp/fa/icons.json', 'w'), indent=1)
json.dump({s: sorted(v) for s, v in by_style.items()},
          io.open('.dsh-tmp/fa/cps.json', 'w'), indent=1)
print('wrote icons.json / cps.json')
