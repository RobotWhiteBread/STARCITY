"""Reads the Lancaster County Election Commissioner's "Results by Precinct" reports (Electionware custom table reports, PDF)
into one tidy table: election, contest, vote_for, choice, precinct, votes. Every contest is checked against the report's own Totals row.

    python parse_precinct_report.py report.pdf out.csv [first_page last_page]
"""
import collections, csv, re, sys
import pdfplumber


def boxes(page):
    """The ruled header boxes, each once."""
    seen = []
    for r in page.rects:
        b = (round(r['x0'], 1), round(r['top'], 1), round(r['x1'], 1), round(r['bottom'], 1))
        if b not in seen:
            seen.append(b)
    return seen


def upright(page, x0, y0, x1, y1):
    """Ordinary text inside a box, top line first."""
    c = [c for c in page.chars if c['upright'] and x0 - .5 <= (c['x0'] + c['x1']) / 2 <= x1 + .5 and y0 - .5 <= (c['top'] + c['bottom']) / 2 <= y1 + .5]
    lines = collections.defaultdict(list)
    for q in c:
        lines[round((q['top'] + q['bottom']) / 2 / 3)].append(q)
    out = []
    for k in sorted(lines):
        s, last = '', None
        for q in sorted(lines[k], key=lambda q: q['x0']):
            if last is not None and q['x0'] - last > q['size'] * .18 and not s.endswith(' ') and q['text'] != ' ':
                s += ' '
            s += q['text']
            last = q['x1']
        out.append(s.strip())
    return ' '.join(t for t in out if t)


def turned(page, x0, y0, x1, y1):
    """Text turned a quarter clockwise: it reads downward, and the first line is the one on the right."""
    c = [c for c in page.chars if not c['upright'] and x0 <= (c['x0'] + c['x1']) / 2 <= x1 and y0 - 6 <= (c['top'] + c['bottom']) / 2 <= y1 + 2]
    lines = collections.defaultdict(list)
    for q in c:
        lines[round(q['x0'])].append(q)
    out = []
    for k in sorted(lines, reverse=True):
        out.append(''.join(q['text'] for q in sorted(lines[k], key=lambda q: q['top'])).strip())
    return re.sub(r'\s+', ' ', ' '.join(t for t in out if t))


def stacked(bx, col):
    """The title and 'VOTE FOR' boxes sitting directly on top of a column's header box, highest first."""
    cx, edge, out = (col[0] + col[2]) / 2, col[1], []
    while True:
        up = [q for q in bx if q[0] - .6 <= cx <= q[2] + .6 and abs(q[3] - edge) < 1.2 and q[3] - q[1] < 60 and q[0] > 150]
        if not up:
            return out[::-1]
        q = max(up, key=lambda q: q[2] - q[0])
        out.append(q)
        edge = q[1]


def read(path, first=1, last=None):
    pdf = pdfplumber.open(path)
    last = last or len(pdf.pages)
    contests, notes = collections.OrderedDict(), []
    for n in range(first, last + 1):
        page = pdf.pages[n - 1]
        head = upright(page, 0, 15, 400, 58)
        if 'Results by Precinct' not in head:
            notes.append(f'page {n}: not a results page')
            continue
        m = re.search(r'Results by Precinct (.*?) ((?:January|February|March|April|May|June|July|August|September|October|November|December) \d+, \d{4})', head)
        election = (m.group(2), m.group(1))
        bx = boxes(page)
        cols = sorted([b for b in bx if b[3] - b[1] > 40 and 30 < b[2] - b[0] < 60], key=lambda b: (b[1], b[0]))
        tops = sorted({b[1] for b in cols})
        for ti, t in enumerate(tops):
            block = [b for b in cols if b[1] == t]
            bottom = block[0][3]
            # rows run down to the next header on the page, which starts at the title boxes stacked on its columns
            nxt = 566
            if ti + 1 < len(tops):
                nxt = min(stacked(bx, q)[0][1] if stacked(bx, q) else q[1] for q in cols if q[1] == tops[ti + 1])
            titles = {}
            for b in block:
                texts = [upright(page, *q) for q in stacked(bx, b)]
                vote_for = next((int(x.split()[-1]) for x in texts if re.match(r'VOTE FOR', x)), None)
                title = ' '.join(x for x in texts if x and not re.match(r'VOTE FOR', x))
                titles[b] = (title, vote_for)
            # data rows
            rows = collections.defaultdict(list)
            for c in page.chars:
                if c['upright'] and bottom - 1 < (c['top'] + c['bottom']) / 2 < nxt - .5:
                    rows[round((c['bottom'] + 1) / 13)].append(c)
            centers = sorted({round((c['top'] + c['bottom']) / 2, 0) for k in rows for c in rows[k]})
            # group by true line position instead of a fixed grid
            groups, cur = [], []
            for y in centers:
                if cur and y - cur[-1] > 5:
                    groups.append(cur); cur = []
                cur.append(y)
            if cur:
                groups.append(cur)
            for g in groups:
                y0, y1 = min(g) - 3, max(g) + 3
                left = block[0][0]
                label = upright(page, 0, y0, left, y1)
                if not label:
                    continue
                for b in block:
                    v = upright(page, b[0], y0, b[2], y1).replace(' ', '')
                    key = (election,) + titles[b]
                    c = contests.setdefault(key, dict(order=[], cell={}, pages=set()))
                    c['pages'].add(n)
                    name = turned(page, b[0], b[1], b[2], b[3])
                    if name not in c['order']:
                        c['order'].append(name)
                    if v == '':
                        continue
                    if (label, name) in c['cell']:
                        notes.append(f'page {n}: {titles[b][0]} / {name} / {label} appears twice')
                    c['cell'][(label, name)] = v
    return contests, notes


if __name__ == '__main__':
    a = sys.argv
    C, notes = read(a[1], int(a[3]) if len(a) > 3 else 1, int(a[4]) if len(a) > 4 else None)
    bad = 0
    with open(a[2], 'w', newline='', encoding='utf-8') as o:
        w = csv.writer(o)
        w.writerow(['election', 'date', 'contest', 'vote_for', 'choice', 'precinct', 'votes'])
        for (el, title, vf), c in C.items():
            precincts = []
            for (p, _n) in c['cell']:
                if p not in precincts:
                    precincts.append(p)
            for name in c['order']:
                vals = {p: c['cell'].get((p, name)) for p in precincts}
                tot = vals.pop('Totals', None)
                num = {p: int(v.replace(',', '')) for p, v in vals.items() if v is not None and not v.endswith('%')}
                if num and tot is not None and sum(num.values()) != int(tot.replace(',', '')):
                    bad += 1
                    print('DOES NOT ADD UP:', title, '/', name, sum(num.values()), 'against', tot)
                if num and tot is None:
                    bad += 1
                    print('NO TOTAL ROW:', title, '/', name)
                for p, v in vals.items():
                    if v is not None:
                        w.writerow([el[1], el[0], title, vf if vf else '', name, p, v.replace(',', '')])
                if tot is not None:
                    w.writerow([el[1], el[0], title, vf if vf else '', name, 'Totals', tot.replace(',', '')])
    print(len(C), 'tables,', 'problems:', bad)
    for x in notes:
        print(' note:', x)
