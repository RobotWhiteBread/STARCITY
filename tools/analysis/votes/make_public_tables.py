"""Builds the public precinct tables in data_public/ from the reports, once each report has been read into a plain table.

    python make_public_tables.py WORK

WORK holds:
    2023.csv, 2024.csv        written by parse_precinct_report.py from the two reports the Election Commissioner's office released on request
    posted_2022.csv, posted_2025.csv, posted_2026_offices.csv, posted_2026_questions.csv
                              written by read_posted_reports.js from the reports posted on the county's site, each with a SUM row
    older.csv                 the top race of 2012 to 2020 by precinct (OpenElections), as the map carries it

It writes:
    precinct_results_2023_city_general.csv   every contest, choice and precinct
    precinct_results_2024_general.csv        every contest, choice and precinct
    precinct_votes_2012_2026.csv             one row per precinct: the contests the votes paper uses

Any contest with fewer than 10 ballots in a precinct is left blank or left out.
"""
import csv, os, re, sys

W, OUT = sys.argv[1], os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'data_public')
SMALL = 10


def key(s):
    """'1 A-1', '01A01' and '1A-01' are the same precinct; so are 'Saltillo #1' and 'Saltillo1'."""
    m = re.match(r'^0*(\d{1,2})\s*([A-Za-z])\s*(?:-?\s*0*(\d{1,2}))?$', s.strip())
    return '%02d%s%02d' % (int(m[1]), m[2].upper(), int(m[3] or 0)) if m else re.sub(r'[^a-z0-9]', '', s.lower())


def report(year):
    """{contest: {choice: {precinct: votes}}} and the report's own totals, {contest: {choice: votes}}."""
    C, T = {}, {}
    for r in csv.DictReader(open(f'{W}/{year}.csv', encoding='utf-8')):
        if r['votes'].endswith('%'):
            continue
        t = T if r['precinct'] == 'Totals' else C
        c = t.setdefault(r['contest'], {}).setdefault(r['choice'], {})
        c['' if t is T else r['precinct']] = int(r['votes'])
    return C, T


def full(year, name):
    C, T = report(year)
    kept = left = 0
    with open(f'{OUT}/{name}', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['contest', 'choice', 'precinct', 'votes'])
        for con, choices in C.items():
            people = {}
            for ch, v in choices.items():
                if ch in ('Total Votes Cast', 'Contest Total', 'Registered Voters - Total', 'Ballots Cast - Blank'):
                    continue
                for p, n in v.items():
                    people[p] = people.get(p, 0) + n
            for ch, v in choices.items():
                for p, n in v.items():
                    if people[p] < SMALL:
                        left += 1
                        continue
                    w.writerow([con, ch, p, n]); kept += 1
                w.writerow([con, ch, 'Totals', T[con][ch]['']])
    print(name, kept, 'rows,', left, 'left out for small numbers')
    return C


def posted(name):
    r = list(csv.reader(open(f'{W}/{name}.csv')))
    h, rows, tot = r[0], r[1:-1], r[-1]
    for i in range(1, len(h)):
        assert sum(int(x[i] or 0) for x in rows) == int(tot[i]), (name, h[i])
    return {x[0]: {h[i]: (int(x[i]) if x[i] else None) for i in range(1, len(h))} for x in rows}


C23 = full(2023, 'precinct_results_2023_city_general.csv')
C24 = full(2024, 'precinct_results_2024_general.csv')
P22, P25, O26, Q26 = posted('posted_2022'), posted('posted_2025'), posted('posted_2026_offices'), posted('posted_2026_questions')
OLD = {r['key']: r for r in csv.DictReader(open(f'{W}/older.csv'))}
T25 = {key(r['precinct']): r for r in csv.DictReader(open(f'{OUT}/turnout_2025_general.csv'))}

cols, table = [], {}


def group(names, get):
    """One contest: its columns, blanked together where a precinct has fewer than SMALL ballots in it."""
    cols.extend(names)
    keys = set()
    for k in ALL:
        v = get(k)
        if v is None or any(x is None for x in v):
            continue
        if sum(v) < SMALL:
            continue
        table.setdefault(k, {}).update(zip(names, v)); keys.add(k)
    return keys


def pick(C, con, choices, rest=False):
    by = {ch: {key(p): n for p, n in v.items()} for ch, v in C[con].items()}
    cand = [c for c in by if c not in ('Overvotes', 'Undervotes', 'Total Votes Cast', 'Contest Total')]

    def get(k):
        if k not in by[choices[0]]:
            return None
        v = [by[c].get(k, 0) for c in choices]
        return v + [sum(by[c].get(k, 0) for c in cand) - sum(v)] if rest else v
    return get


ALL = sorted({key(p) for p in C24['US President']['Dem Harris/Walz']} | set(O26) | set(P22) | set(OLD) | {key(p) for p in C23['For Mayor']['Suzanne Geist']})
ALL = [k for k in ALL if k not in ('neworformerresident', 'northbluff')]  # never more than 24 ballots between them
for y, race, d, r in (('2012', 'president', 'obama', 'romney'), ('2014', 'governor', 'hassebrook', 'ricketts'), ('2016', 'president', 'clinton', 'trump'), ('2018', 'governor', 'krist', 'ricketts'), ('2020', 'president', 'biden', 'trump')):
    group([f'{y}_{race}_{d}', f'{y}_{race}_{r}', f'{y}_{race}_other'], lambda k, y=y: [int(OLD[k][f'{y}_{c}']) for c in 'dro'] if k in OLD else None)
turn = lambda n, get: group([f'{n}_registered', f'{n}_ballots'], get)
row = lambda P, *c: (lambda k: [P[k][x] for x in c] if k in P else None)
turn('2022', row(P22, 'registered', 'ballots'))
group(['2022_governor_blood', '2022_governor_pillen', '2022_governor_other'], lambda k: [P22[k]['gov_d'], P22[k]['gov_r'], P22[k]['gov_l'] + P22[k]['gov_w']] if k in P22 else None)
group(['2022_m432_for', '2022_m432_against'], row(P22, 'i432_for', 'i432_against'))
group(['2022_m433_for', '2022_m433_against'], row(P22, 'i433_for', 'i433_against'))
turn('2023', pick(C23, 'STATISTICS', ['Registered Voters - Total', 'Ballots Cast - Total']))
group(['2023_mayor_gaylorbaird', '2023_mayor_geist', '2023_mayor_other'], pick(C23, 'For Mayor', ['Leirion Gaylor Baird', 'Suzanne Geist'], True))
turn('2024', pick(C24, 'STATISTICS', ['Registered Voters - Total', 'Ballots Cast - Total']))
group(['2024_president_harris', '2024_president_trump', '2024_president_other'], pick(C24, 'US President', ['Dem Harris/Walz', 'Rep Trump/Vance'], True))
group(['2024_senate6_osborn', '2024_senate6_fischer', '2024_senate6_other'], pick(C24, 'US Senator 6 YR', ['Pet Dan Osborn', 'Rep Deb Fischer'], True))
group(['2024_senate2_love', '2024_senate2_ricketts', '2024_senate2_other'], pick(C24, 'US Senator 2 YR', ['Dem Preston Love Jr.', 'Rep Pete Ricketts'], True))
group(['2024_house1_blood', '2024_house1_flood', '2024_house1_other'], pick(C24, 'Congress Dist. 1', ['Dem Carol Blood', 'Rep Mike Flood'], True))
group(['2024_stormwater_for', '2024_stormwater_against'], pick(C24, 'Stormwater Management Bond', ['FOR said General Obligation Bonds and Tax', 'AGAINST said General Obligation Bonds and Tax']))
for m in range(434, 440):
    ref = m == 435
    group([f'2024_m{m}_{a}' for a in (('repeal', 'retain') if ref else ('for', 'against'))], pick(C24, ('Referendum' if ref else 'Initiative') + f' Measure {m}', ['Repeal', 'Retain'] if ref else ['For', 'Against']))
turn('2025apr', row(P25, 'apr_registered', 'apr_ballots'))
group(['2025apr_streettax_for', '2025apr_streettax_against'], row(P25, 'tax_for', 'tax_against'))
turn('2025may', lambda k: [int(T25[k]['registered_voters']), int(T25[k]['ballots_cast'])] if k in T25 else None)
group(['2025may_housing_for', '2025may_housing_against'], row(P25, 'ord_for', 'ord_against'))
group(['2025may_council_washington', '2025may_council_beckius', '2025may_council_shobe', '2025may_council_parker', '2025may_council_shoecraft', '2025may_council_zeb', '2025may_council_writein'],
      lambda k: (lambda v: v[:6] + [v[6] - sum(v[:6])])([P25[k][c] for c in ('washington', 'beckius', 'shobe', 'parker', 'shoecraft', 'zeb', 'council_votes')]) if k in P25 and P25[k]['council_votes'] is not None else None)
turn('2026', row(O26, 'registered', 'ballots'))
for race, a, b, c in (('governor_walz', 'gov_d', 'gov_r', 'gov_o'), ('senate_osborn', 'sen_osborn', 'sen_ricketts', 'sen_o'), ('house1_backemeyer', 'house_d', 'house_r', 'house_o')):
    race, first = race.split('_')
    group([f'2026_{race}_{first}', f'2026_{race}_' + dict(governor='pillen', senate='ricketts', house1='flood')[race], f'2026_{race}_other'], row(O26, a, b, c))
for i in range(1, 7):
    group([f'2026_q{i}_for', f'2026_q{i}_against'], row(Q26, f'q{i}_for', f'q{i}_against'))
for n, c in (('amendment1', 'a1'), ('m440', 'i440'), ('m441', 'i441'), ('m442', 'i442')):
    group([f'2026_{n}_for', f'2026_{n}_against'], row(Q26, c + '_for', c + '_against'))

names = {}
for src in (C23['For Mayor']['Suzanne Geist'], C24['US President']['Dem Harris/Walz']):
    names.update({key(p): p for p in src})
names.update({'yankeehillnorth': 'Yankee Hill North', 'yankeehillsouth': 'Yankee Hill South'})
with open(f'{OUT}/precinct_votes_2012_2026.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['precinct_key', 'precinct'] + cols)
    n = 0
    for k in ALL:
        if k not in table or len(table[k]) < 3:
            continue
        w.writerow([k, names.get(k, k)] + [table[k].get(c, '') for c in cols]); n += 1
print('precinct_votes_2012_2026.csv', n, 'precincts,', len(cols), 'columns; left out:', [k for k in ALL if k not in table or len(table[k]) < 3])
