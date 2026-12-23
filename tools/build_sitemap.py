"""Writes sitemap.xml and robots.txt, and checks that every public page names its own address.

Search engines find pages through the sitemap, and the canonical address keeps them from listing one page twice.
Run it from the top folder after adding or changing a page:  python tools/build_sitemap.py
"""
import datetime, glob, os, re, subprocess

SITE = 'https://starcitylincoln.org/'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def git(*a):
    return subprocess.run(['git', '-C', ROOT, *a], capture_output=True, text=True).stdout.strip()


pages = ['index.html'] + sorted(p for p in (os.path.basename(f) for f in glob.glob(os.path.join(ROOT, '*.html'))) if p != 'index.html') + ['anycity/index.html']
rows = []
for p in pages:
    url = SITE + ('' if p == 'index.html' else p[:-10] if p.endswith('/index.html') else p)
    f = os.path.join(ROOT, p)
    s = open(f, encoding='utf-8', newline='').read()
    link = f'<link rel="canonical" href="{url}">'
    have = re.search(r'<link rel="canonical" href="[^"]*">', s)
    if not have or have.group(0) != link:
        if p == 'index.html':
            raise SystemExit('index.html is built from src/page.html: put the canonical link there and build again')
        # goes right after the description, which every page has
        s = s.replace(have.group(0), link) if have else re.sub(r'(<meta name="description" content="[^"]*">)', lambda m: m.group(1) + '\n' + link, s, count=1)
        assert link in s, p
        open(f, 'w', encoding='utf-8', newline='').write(s)
        print('address added to', p)
    changed = git('status', '--porcelain', '--', p) or not git('log', '-1', '--format=%cs', '--', p)
    rows.append((url, datetime.date.today().isoformat() if changed else git('log', '-1', '--format=%cs', '--', p)))

with open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8', newline='\n') as o:
    o.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for u, d in rows:
        o.write(f'  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n')
    o.write('</urlset>\n')
with open(os.path.join(ROOT, 'robots.txt'), 'w', encoding='utf-8', newline='\n') as o:
    o.write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n')
print(len(rows), 'pages in sitemap.xml')
