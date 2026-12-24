"""Every table in blanks.html: the contests voters left blank, from small public files. Needs Python 3 and nothing else.

    python blanks.py             prints the tables
    python blanks.py out.json    also writes them as JSON, which is what the page is filled from

Reads, from data_public/:
    precinct_results_2023_city_general.csv   every contest, choice and precinct, with the report's own count of undervotes and overvotes
    precinct_results_2024_general.csv        the same for November 2024
    precinct_votes_2012_2026.csv             ballots cast and counted votes by precinct for 2022, 2025 and 2026
    precinct_attributes.csv                  median home value and year built, registration by party, residents

An undervote is a ballot on which no choice was marked in a contest. The 2023 and 2024 reports count them. For 2022, 2025 and 2026
the posted reports were read for ballots cast and votes only, so a blank there is ballots cast less counted votes, which also takes
in the few ballots marked for too many choices.
"""
import csv, json, os, re, statistics, sys

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'data_public')
rows = lambda f: list(csv.DictReader(open(f'{D}/{f}', encoding='utf-8')))
num = lambda x: float(x) if x not in ('', None) else None
mean = lambda v: sum(v) / len(v)
pc = lambda x, n=1: round(100 * x + 1e-9, n)
lincoln = lambda k: bool(re.match(r'^\d\d[A-Z]\d\d$', k))
TOTALS = ('Total Votes Cast', 'Contest Total', 'Contest Totals')
NOT_A_CHOICE = ('Undervotes', 'Overvotes') + TOTALS
PARTY = re.compile(r'^(Rep|Dem|Lib|Lmn|Pet) ')          # how the 2024 report marks a party, or a place on the ballot by petition
OUT = {}


def key(name):
    m = re.match(r'^\s*(\d{1,2})\s*([A-Z])(?:\s*-\s*(\d{1,2}))?\s*$', name)
    return f'{int(m[1]):02d}{m[2]}{int(m[3] or 0):02d}' if m else re.sub(r'[^a-z0-9]', '', name.lower())


def report(f):
    """contest -> {'vote_for': n or None, 'names': [...], 'party': bool, 'by': {precinct key or 'Totals': {choice: count}}}, in the report's order."""
    out = {}
    for r in rows(f):
        c = out.setdefault(r['contest'], dict(by={}))
        k = 'Totals' if r['precinct'] == 'Totals' else key(r['precinct'])
        v = r['votes'].replace(',', '')
        c['by'].setdefault(k, {})[r['choice']] = float(v) if re.match(r'^-?\d+(\.\d+)?$', v) else v
    cast = {k: v['Ballots Cast - Total'] for k, v in out['STATISTICS']['by'].items()}
    for name, c in out.items():
        if name == 'STATISTICS':
            continue
        c['names'] = [x for x in c['by'].get('Totals', {}) if x not in NOT_A_CHOICE and x != 'Write-in Totals']
        c['party'] = bool(c['names']) and all(PARTY.match(x) for x in c['names'])
        # How many choices a voter could mark is not in the public table. In a precinct that lies wholly inside the contest's
        # district it is the votes that could have been cast for each ballot cast, a whole number. Where only part of a precinct
        # is inside it is less, so a contest with no precinct wholly inside is left unknown (None) and is not used.
        could = [sum(v for x, v in c['by'][k].items() if x not in TOTALS and isinstance(v, float)) / cast[k] for k in c['by'] if k != 'Totals' and cast.get(k)]
        whole = [round(r) for r in could if r >= 1 and abs(r - round(r)) < 1e-9]
        c['vote_for'] = max(whole) if whole else None
    return out


def tally(cell):
    """Counted votes, blanks and the votes that could have been cast, for one precinct (or the totals row) of one contest."""
    votes = sum(v for k, v in cell.items() if k not in NOT_A_CHOICE)
    return votes, cell['Undervotes'], votes + cell['Undervotes'] + cell.get('Overvotes', 0)


def ranks(v):
    order, r, i = sorted(range(len(v)), key=lambda i: v[i]), [0] * len(v), 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for q in range(i, j + 1):
            r[order[q]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(a, b):
    x, y = ranks(a), ranks(b)
    mx, my = mean(x), mean(y)
    return sum((i - mx) * (j - my) for i, j in zip(x, y)) / (sum((i - mx) ** 2 for i in x) * sum((j - my) ** 2 for j in y)) ** .5


R23, R24 = report('precinct_results_2023_city_general.csv'), report('precinct_results_2024_general.csv')
V = {r['precinct_key']: r for r in rows('precinct_votes_2012_2026.csv')}
A = {r['precinct_key']: r for r in rows('precinct_attributes.csv')}
CITY = sorted(k for k in V if lincoln(k))


def quarters(ks, by='median_home_value_2026'):
    """Precincts in four equal groups by one of their attributes, lowest first."""
    ks = sorted(ks, key=lambda k: (num(A[k][by]), k))
    return [[k for i, k in enumerate(ks) if 4 * i // len(ks) == q] for q in range(4)]


# ---- 1. November 2024: the contests that were on every Lincoln ballot, in the order of the county's report
ballots24 = {k: R24['STATISTICS']['by'][k]['Ballots Cast - Total'] for k in CITY}
every = [c for c in R24 if c != 'STATISTICS' and all(k in R24[c]['by'] and tally(R24[c]['by'][k])[2] == ballots24[k] for k in CITY)]
assert len(CITY) == 175 and len(every) == 22 and all(R24[c]['vote_for'] == 1 for c in every), (len(CITY), len(every))
assert [c for c in R24][-6:] == every[-6:]          # the six statewide questions close the report
judges = [c for c in every if c.startswith('Retain Judge')]
questions = [c for c in every if 'Measure' in c]
assert len(judges) == 9 and len(questions) == 6
OUT['nov2024'] = []
print('November 2024, Lincoln precincts: contests on every ballot')
for c in every:
    v, b, p = (sum(tally(R24[c]['by'][k])[i] for k in CITY) for i in range(3))
    over = sum(R24[c]['by'][k].get('Overvotes', 0) for k in CITY)
    OUT['nov2024'].append(dict(contest=c, names=len(R24[c]['names']), party=R24[c]['party'], ballots=int(p), blank=int(b), pct=pc(b / p), over=int(over)))
    print(f"  {c:30s} {int(p):8,} ballots  {int(b):7,} blank  {pc(b / p):5.1f}%  names on the ballot: {len(R24[c]['names'])}  party shown: {R24[c]['party']}  overvotes {int(over)}")
tb, tp = sum(x['blank'] for x in OUT['nov2024']), sum(x['ballots'] for x in OUT['nov2024'])
N24 = {x['contest']: x for x in OUT['nov2024']}
avg = lambda cs: pc(mean([N24[c]['blank'] / N24[c]['ballots'] for c in cs]))
bond = N24['Stormwater Management Bond']
asked = questions + ['Stormwater Management Bond']
OUT['nov2024_all'] = dict(contests=len(every), ballots=int(sum(ballots24.values())), possible=tp, blank=tb, voted=pc(1 - tb / tp), per_ballot=round(len(every) * (1 - tb / tp) + 1e-9, 1),
                          judges=dict(n=len(judges), avg=avg(judges), low=min(N24[c]['pct'] for c in judges), high=max(N24[c]['pct'] for c in judges)),
                          questions=dict(n=len(questions), avg=avg(questions), low=min(N24[c]['pct'] for c in questions), high=max(N24[c]['pct'] for c in questions)),
                          wholly_blank=int(sum(R24['STATISTICS']['by'][k]['Ballots Cast - Blank'] for k in CITY)), over=sum(x['over'] for x in OUT['nov2024']),
                          question_over=[pc(min(N24[c]['over'] / N24[c]['ballots'] for c in asked), 2), pc(max(N24[c]['over'] / N24[c]['ballots'] for c in asked), 2)],
                          # the other way of counting, tried where both can be had: ballots cast less counted votes on the bond
                          bond_less=int(bond['ballots'] - sum(v for k in CITY for x, v in R24['Stormwater Management Bond']['by'][k].items() if x not in NOT_A_CHOICE)),
                          bond_under=bond['blank'], bond_over=bond['over'])
assert OUT['nov2024_all']['bond_less'] == bond['blank'] + bond['over']
print('  all', OUT['nov2024_all'])

# ---- 2. November 2024, district contests in Lancaster County: a party beside the names or not, two names or one
FAMILY = (('County Board', 'Commissioner Dist'), ('Legislature', 'Legislature Dist'), ('State Board of Education', 'State BOE'), ('University Board of Regents', 'Board of Regents'),
          ('Southeast Community College board, by district', 'Southeast CC Dist'), ('Lower Platte South NRD board', 'LPS NRD'))
OUT['districts'] = []
print('November 2024, district contests, whole county')
for label, prefix in FAMILY:
    for n in (2, 1):
        cs = [c for c in R24 if prefix in c and R24[c]['vote_for'] == 1 and len(R24[c]['names']) == n]
        assert len(cs) == sum(1 for c in R24 if prefix in c and len(R24[c]['names']) == n)
        if not cs:
            continue
        p = [pc(tally(R24[c]['by']['Totals'])[1] / tally(R24[c]['by']['Totals'])[2]) for c in cs]
        party = {R24[c]['party'] for c in cs}
        assert len(party) == 1
        OUT['districts'].append(dict(family=label, names=n, party=party.pop(), contests=len(cs), low=min(p), high=max(p)))
        print(f"  {label:48s} names {n}: {len(cs)} contests, {min(p)}% to {max(p)}% blank, party shown: {OUT['districts'][-1]['party']}")
assert sum(d['contests'] for d in OUT['districts']) == sum(1 for c in R24 if any(p in c for _, p in FAMILY))

# ---- 3. the city elections of May 2023 and 2025
OUT['may2023'] = []
print('May 2023')
for c in R23:
    if c == 'STATISTICS':
        continue
    assert R23[c]['vote_for']
    v, b, p = tally(R23[c]['by']['Totals'])
    top = sorted((R23[c]['by']['Totals'][x] for x in R23[c]['names']), reverse=True)
    e = dict(contest=c, vote_for=R23[c]['vote_for'], names=len(R23[c]['names']), party=R23[c]['party'], ballots=int(p / R23[c]['vote_for']), votes=int(v), blank=int(b), pct=pc(b / p),
             used=round(v / (p / R23[c]['vote_for']) + 1e-9, 2), over=int(R23[c]['by']['Totals'].get('Overvotes', 0)), margin=int(top[0] - top[1]) if R23[c]['vote_for'] == 1 else None)
    OUT['may2023'].append(e)
    print(' ', e)
col = lambda k, c: num(V[k].get(c))
tot = lambda cs, ks: sum(col(k, c) or 0 for k in ks for c in cs)


def counted(year, name, ballots, cs, ks=CITY):
    """Ballots cast less counted votes, for a contest that every ballot in these precincts carried."""
    ks = [k for k in ks if col(k, ballots) and any(col(k, c) is not None for c in cs)]
    b, v = tot([ballots], ks), tot(cs, ks)
    side = sorted((tot([c], ks) for c in cs), reverse=True)
    e = dict(year=year, contest=name, precincts=len(ks), ballots=int(b), blank=int(b - v), pct=pc((b - v) / b), margin=int(side[0] - side[1]),
             short=sum(1 for k in ks if sum(col(k, c) or 0 for c in cs) > col(k, ballots)))
    print(' ', e)
    return e


print('Ballots cast less counted votes, Lincoln precincts')
COUNCIL = [c for c in next(iter(V.values())) if c.startswith('2025may_council_')]
used25 = tot(COUNCIL, CITY) / tot(['2025may_ballots'], CITY)
place = sorted((tot([c], CITY) for c in COUNCIL if not c.endswith('writein')), reverse=True)
OUT['council2025'] = dict(ballots=int(tot(['2025may_ballots'], CITY)), votes=int(tot(COUNCIL, CITY)), names=len(place), used=round(used25 + 1e-9, 2),
                          unused=int(3 * tot(['2025may_ballots'], CITY) - tot(COUNCIL, CITY)), pct=pc(1 - used25 / 3), third_over_fourth=int(place[2] - place[3]))
print('  council 2025', OUT['council2025'])
Q = [counted('2022', 'Initiative 432, photo ID to vote', '2022_ballots', ['2022_m432_for', '2022_m432_against']),
     counted('2022', 'Initiative 433, raise the minimum wage', '2022_ballots', ['2022_m433_for', '2022_m433_against']),
     counted('2025', 'Street sales tax renewal (April)', '2025apr_ballots', ['2025apr_streettax_for', '2025apr_streettax_against']),
     counted('2025', 'Housing ordinance on source of income (May)', '2025may_ballots', ['2025may_housing_for', '2025may_housing_against'])]
Q26 = [counted('2026', f'Question {i}, {w}', '2026_ballots', [f'2026_q{i}_for', f'2026_q{i}_against']) for i, w in enumerate((
       'volleyball complex', 'city elections in even years from 2028 (petition)', 'city elections in even years from 2030 (council)', 'council limit of two terms (petition)',
       'council limit of three terms (council)', 'city votes for people within three miles outside the limits (petition)'), 1)]
S26 = [counted('2026', n, '2026_ballots', [f'2026_{c}_for', f'2026_{c}_against']) for c, n in (('amendment1', 'Amendment 1, three terms for state senators'),
       ('m440', 'Initiative 440, allow online sports betting'), ('m441', 'Initiative 441, rules for online sports betting'), ('m442', 'Initiative 442, school sports teams set by sex at birth'))]
OUT['counted'] = dict(questions=Q, city2026=Q26, state2026=S26)
assert all(e['precincts'] == 175 for e in Q + Q26 + S26)
# In one precinct the 2026 counts on three statewide questions come to more than its ballots cast, in the county's report as read.
short = {k: max((col(k, f'2026_{c}_for') or 0) + (col(k, f'2026_{c}_against') or 0) - col(k, '2026_ballots') for c in ('amendment1', 'm440', 'm441', 'm442')) for k in CITY}
OUT['short'] = sorted(k for k, v in short.items() if v > 0)
OUT['short_name'] = [V[k]['precinct'] for k in OUT['short']]
OUT['short_by'] = int(max(short.values()))
assert len(OUT['short']) == 1 and all(e['short'] == 0 for e in Q + Q26) and sum(e['short'] for e in S26) == 3
print('  counted votes above ballots cast in', OUT['short'], OUT['short_name'], 'by up to', OUT['short_by'])

# ---- 4. blanks beside the margin: the city and county contests in these tables that have two sides
OUT['margins'] = []
for e in OUT['may2023']:
    if e['vote_for'] == 1:
        OUT['margins'].append(dict(year='2023', contest=e['contest'], ballots=e['ballots'], blank=e['blank'], margin=e['margin']))
for c in ['Stormwater Management Bond'] + [c for c in R24 if c.startswith('Commissioner Dist')]:
    t = R24[c]['by']['Totals'] if c != 'Stormwater Management Bond' else {x: sum(R24[c]['by'][k].get(x, 0) for k in CITY) for x in R24[c]['by']['Totals']}
    top = sorted((t[x] for x in R24[c]['names']), reverse=True)
    OUT['margins'].append(dict(year='2024', contest=c, ballots=int(tally(t)[2]), blank=int(t['Undervotes']), margin=int(top[0] - top[1])))
for e in Q[2:] + Q26:
    OUT['margins'].append(dict(year=e['year'], contest=e['contest'], ballots=e['ballots'], blank=e['blank'], margin=e['margin']))
print('Blanks beside the margin')
for m in OUT['margins']:
    m['more'] = m['blank'] > m['margin']
    print(' ', m)

# ---- 5. across town: Lincoln precincts in four groups by median home value
share24 = lambda c, k: 100 * tally(R24[c]['by'][k])[1] / tally(R24[c]['by'][k])[2]
P = {k: dict(president=share24('US President', k), house=share24('Congress Dist. 1', k), psc=share24('Public Service Comm. Dist. 1', k), judges=mean([share24(c, k) for c in judges]),
             college=share24('Southeast CC At Large', k), questions=mean([share24(c, k) for c in questions]), bond=share24('Stormwater Management Bond', k),
             voted=100 * (1 - sum(tally(R24[c]['by'][k])[1] for c in every) / sum(tally(R24[c]['by'][k])[2] for c in every)),
             turnout=100 * col(k, '2024_ballots') / col(k, '2024_registered'),
             city26=mean([100 * (col(k, '2026_ballots') - col(k, f'2026_q{i}_for') - col(k, f'2026_q{i}_against')) / col(k, '2026_ballots') for i in range(1, 7)]))
     for k in CITY if k in A and num(A[k]['median_home_value_2026']) and ballots24[k] >= 40}
for k in P:
    air = R23['Airport Authority Director']['by'].get(k)
    P[k]['airport'] = 100 * tally(air)[1] / tally(air)[2] if air else None
QS = quarters(list(P))
MEASURES = ('turnout', 'voted', 'president', 'house', 'psc', 'judges', 'college', 'bond', 'questions', 'city26', 'airport')
used = sorted(P[k]['voted'] for k in P)
mid = statistics.quantiles(used, n=4, method='inclusive')
OUT['across'] = dict(n=len(P), quarters={m: [round(mean([P[k][m] for k in q if P[k][m] is not None]) + 1e-9, 1) for q in QS] for m in MEASURES},
                     low=round(used[0], 1), high=round(used[-1], 1), middle=[round(mid[0], 1), round(mid[2], 1)],
                     ranges=[[num(A[q[0]]['median_home_value_2026']), num(A[q[-1]]['median_home_value_2026'])] for q in QS],
                     psc_by_democratic=[round(mean([P[k]['psc'] for k in q]) + 1e-9, 1) for q in quarters(list(P), 'share_registered_democratic')])
ks = list(P)
link = lambda m, f: round(spearman([P[k][m] for k in ks], [f(k) for k in ks]), 2)
home, dem = lambda k: num(A[k]['median_home_value_2026']), lambda k: num(A[k]['share_registered_democratic'])
OUT['links'] = dict(voted_home=link('voted', home), turnout_home=link('turnout', home), voted_democratic=link('voted', dem), voted_turnout=link('voted', lambda k: P[k]['turnout']),
                    psc_democratic=link('psc', dem), psc_home=link('psc', home), judges_home=link('judges', home), house_home=link('house', home), bond_home=link('bond', home))
print('Across town,', len(P), 'Lincoln precincts')
for m in MEASURES:
    print(f'  {m:10s}', OUT['across']['quarters'][m])
print('  share of the 22 contests voted: lowest and highest precinct', OUT['across']['low'], OUT['across']['high'], 'middle half', OUT['across']['middle'])
print('  one-name Public Service Commission race, by quarter of Democratic registration', OUT['across']['psc_by_democratic'])
print('  rank correlations', OUT['links'])

if len(sys.argv) > 1:
    json.dump(OUT, open(sys.argv[1], 'w'), indent=1)
    print('wrote', sys.argv[1])
