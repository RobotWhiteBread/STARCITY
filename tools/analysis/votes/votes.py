"""Every table in votes.html, from small public files. Needs Python 3 and nothing else.

    python votes.py            prints the tables
    python votes.py out.json   also writes them as JSON, which is what the page is filled from

Reads, from data_public/:
    precinct_votes_2012_2026.csv    votes by precinct, one row per precinct
    precinct_attributes.csv         median home value and year built (county assessor), registration (Election Commissioner), residents (2020 Census)
    turnout_by_age_2023_2024.csv    registered voters and voters by age, added up over Lincoln precincts
    city_votes_2011_2019_by_quarter.csv   nine older city rows, already averaged: they were worked out on December 7, 2026 from the county's own files,
                                          which are not in the repository, so this script passes them through and does not check them
"""
import csv, json, os, re, sys

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'data_public')
load = lambda f: {r['precinct_key']: r for r in csv.DictReader(open(f'{D}/{f}', encoding='utf-8'))}
V, A = load('precinct_votes_2012_2026.csv'), load('precinct_attributes.csv')
num = lambda x: float(x) if x not in ('', None) else None
lincoln = lambda k: bool(re.match(r'^\d\d[A-Z]\d\d$', k))
mean = lambda v: sum(v) / len(v)
pc = lambda x, n=1: round(100 * x + 1e-9, n)
OUT = {}

# Official county totals: the state's certified canvass for 2012 to 2024 (Nebraska Secretary of State, canvass books), the county's official final report for 2026.
OFFICIAL = {'2012': (62015, 62434), '2014': (42323, 41216), '2016': (61898, 61588), '2018': (64946, 51560), '2020': (82293, 70092), '2022': (57424, 52769), '2024': (81012, 74215), '2026': (73773, 49709)}
GENERAL = {'2012': ('president', 'obama', 'romney'), '2014': ('governor', 'hassebrook', 'ricketts'), '2016': ('president', 'clinton', 'trump'), '2018': ('governor', 'krist', 'ricketts'),
           '2020': ('president', 'biden', 'trump'), '2022': ('governor', 'blood', 'pillen'), '2024': ('president', 'harris', 'trump'), '2026': ('governor', 'walz', 'pillen')}


def share(k, yes, no, least):
    """Yes divided by yes plus no in one precinct, or None below the smallest count used."""
    r = V.get(k)
    y, n = (num(r[yes]), num(r[no])) if r else (None, None)
    return y / (y + n) if y is not None and n is not None and y + n >= least else None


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
    p = [(x, y) for x, y in zip(a, b) if x is not None and y is not None]
    x, y = ranks([q[0] for q in p]), ranks([q[1] for q in p])
    mx, my = mean(x), mean(y)
    return sum((i - mx) * (j - my) for i, j in zip(x, y)) / (sum((i - mx) ** 2 for i in x) * sum((j - my) ** 2 for j in y)) ** .5


def quarters(s):
    """Precincts in four equal groups by median home value, lowest first."""
    ks = sorted(s, key=lambda k: (num(A[k]['median_home_value_2026']), k))
    return [[k for i, k in enumerate(ks) if 4 * i // len(ks) == q] for q in range(4)]


# ---- 1. general elections, on the one set of precincts that has a result in all eight
G = {y: {k: share(k, f'{y}_{r}_{d}', f'{y}_{r}_{e}', 50) for k in A} for y, (r, d, e) in GENERAL.items()}
same = [k for k in A if all(G[y][k] is not None for y in G)]
Q = quarters(same)
val = lambda k: num(A[k]['median_home_value_2026'])
print(f'General elections: {len(same)} precincts with a result in all eight, {sum(map(lincoln, same))} of them in Lincoln')
OUT['panel'] = dict(n=len(same), lincoln=sum(map(lincoln, same)), ranges=[[val(q[0]), val(q[-1])] for q in Q], size=[len(q) for q in Q])
print('  value ranges', OUT['panel']['ranges'], OUT['panel']['size'])
OUT['general'] = {}
for y in G:
    m = [pc(mean([G[y][k] for k in q])) for q in Q]
    d, r = OFFICIAL[y]
    OUT['general'][y] = dict(race=GENERAL[y][0], county=pc(d / (d + r)), quarters=m, gap=round(m[0] - m[3], 1), carried=[sum(G[y][k] > .5 for k in q) for q in Q])
    print(' ', y, GENERAL[y][0].ljust(9), 'county', OUT['general'][y]['county'], 'quarters', OUT['general'][y]['quarters'], 'gap', OUT['general'][y]['gap'], 'carried', OUT['general'][y]['carried'])

ERAS = (('Before 1940', 0, 1940), ('1940 to 1959', 1940, 1960), ('1960 to 1979', 1960, 1980), ('1980 to 1999', 1980, 2000), ('2000 and later', 2000, 9999))
OUT['built'] = []
print('By the age of the housing')
for name, a, b in ERAS:
    g = [k for k in same if num(A[k]['median_year_built']) and a <= num(A[k]['median_year_built']) < b]
    v = sorted(val(k) for k in g)
    mid = (v[len(v) // 2] + v[(len(v) - 1) // 2]) / 2
    OUT['built'].append(dict(name=name, n=len(g), value=mid, shares={y: pc(mean([G[y][k] for k in g])) for y in G}))
    print(' ', name.ljust(15), len(g), mid, OUT['built'][-1]['shares'])

MEASURES = (('Median home value', lambda a: num(a['median_home_value_2026'])), ('Median year built', lambda a: num(a['median_year_built'])), ('Share registered Democratic, 2026', lambda a: num(a['share_registered_democratic'])),
            ('Share registered Republican, 2026', lambda a: num(a['share_registered_republican'])), ('Share registered nonpartisan, 2026', lambda a: num(a['share_registered_nonpartisan'])),
            ('Registered voters per 100 residents', lambda a: 100 * num(a['registered_voters_2026']) / num(a['residents_2020']) if num(a['residents_2020']) else None))
OUT['links'] = {}
print('Rank correlation with the Democratic two-party share')
for name, f in MEASURES:
    OUT['links'][name] = {y: round(spearman([f(A[k]) for k in same], [G[y][k] for k in same]), 2) for y in G}
    print(' ', name.ljust(38), OUT['links'][name])
print('  home value against the change', {f'{a} to {b}': round(spearman([val(k) for k in same], [G[b][k] - G[a][k] for k in same]), 2) for a, b in (('2012', '2020'), ('2020', '2024'), ('2018', '2026'))})

# ---- 2. city votes and ballot questions, Lincoln precincts with at least 40 votes in the contest
VOTES = (('2022', 'Initiative 432, photo ID to vote, For', '2022_m432_for', '2022_m432_against', (59273, 53621)), ('2022', 'Initiative 433, raise the minimum wage, For', '2022_m433_for', '2022_m433_against', (73121, 39752)),
         ('2023', 'Mayor: Gaylor Baird over Geist', '2023_mayor_gaylorbaird', '2023_mayor_geist', (44496, 36727)),
         ('2024', 'Stormwater bond, For', '2024_stormwater_for', '2024_stormwater_against', (67159, 52388)), ('2024', 'Initiative 434, For', '2024_m434_for', '2024_m434_against', (69703, 86069)),
         ('2024', 'Referendum 435, Repeal', '2024_m435_repeal', '2024_m435_retain', (94859, 55132)), ('2024', 'Initiative 436, For', '2024_m436_for', '2024_m436_against', (116435, 33172)),
         ('2024', 'Initiative 437, For', '2024_m437_for', '2024_m437_against', (112990, 38297)), ('2024', 'Initiative 438, For', '2024_m438_for', '2024_m438_against', (107628, 42343)), ('2024', 'Initiative 439, For', '2024_m439_for', '2024_m439_against', (90969, 65116)),
         ('2025', 'Street sales tax renewal, For', '2025apr_streettax_for', '2025apr_streettax_against', (29757, 13998)), ('2025', 'Housing ordinance on source of income, For', '2025may_housing_for', '2025may_housing_against', (30913, 15311)),
         ('2026', 'Question 1, volleyball complex, For', '2026_q1_for', '2026_q1_against', (58402, 48808)), ('2026', 'Question 2, For', '2026_q2_for', '2026_q2_against', (54962, 48741)), ('2026', 'Question 3, For', '2026_q3_for', '2026_q3_against', (60803, 40549)),
         ('2026', 'Question 4, For', '2026_q4_for', '2026_q4_against', (71214, 35458)), ('2026', 'Question 5, For', '2026_q5_for', '2026_q5_against', (65177, 38870)), ('2026', 'Question 6, For', '2026_q6_for', '2026_q6_against', (50724, 54272)),
         ('2026', 'Amendment 1, For', '2026_amendment1_for', '2026_amendment1_against', (29377, 95757)), ('2026', 'Initiative 440, For', '2026_m440_for', '2026_m440_against', (53426, 75269)),
         ('2026', 'Initiative 441, For', '2026_m441_for', '2026_m441_against', (54295, 74417)), ('2026', 'Initiative 442, For', '2026_m442_for', '2026_m442_against', (74830, 53684)),
         ('2024', 'President, Harris share of two', '2024_president_harris', '2024_president_trump', (81012, 74215)), ('2024', 'Senate, six years, Osborn over Fischer', '2024_senate6_osborn', '2024_senate6_fischer', (91356, 65295)),
         ('2024', 'Senate, two years, Love against Ricketts', '2024_senate2_love', '2024_senate2_ricketts', (78598, 77189)), ('2024', 'House 1, Blood against Flood', '2024_house1_blood', '2024_house1_flood', (75123, 79764)),
         ('2026', 'Governor, Walz share of two', '2026_governor_walz', '2026_governor_pillen', (73773, 49709)), ('2026', 'Senate, Osborn over Ricketts', '2026_senate_osborn', '2026_senate_ricketts', (76330, 49367)), ('2026', 'House 1, Backemeyer over Flood', '2026_house1_backemeyer', '2026_house1_flood', (73632, 53937)))
OUT['votes'] = []
print('City votes and ballot questions')
for y, name, a, b, (yes, no) in VOTES:
    s = {k: share(k, a, b, 40) for k in A if lincoln(k)}
    s = {k: v for k, v in s.items() if v is not None}
    q = [pc(mean([s[k] for k in g])) for g in quarters(s)]
    e = dict(year=y, name=name, yes=yes, no=no, result=pc(yes / (yes + no)), n=len(s), quarters=q, home=round(spearman([val(k) for k in s], list(s.values())), 2), dem=round(spearman([num(A[k]['share_registered_democratic']) for k in s], list(s.values())), 2),
             over=sum(v > .5 for v in s.values()), low=pc(min(s.values()), 0), high=pc(max(s.values()), 0))
    OUT['votes'].append(e)
    print(f"  {y} {name:46s} {e['result']:5.1f}%  {q}  home {e['home']:+.2f}  registered Democratic {e['dem']:+.2f}  over half in {e['over']} of {e['n']}")

# How far one 2024 race ran from another on the same ballot, every precinct in the county with at least 50 votes for the two tickets
h = {k: share(k, '2024_president_harris', '2024_president_trump', 50) for k in V}
o = {k: share(k, '2024_senate6_osborn', '2024_senate6_fischer', 50) for k in V}
both = [k for k in V if h[k] is not None and o[k] is not None]
OUT['split'] = dict(n=len(both), ahead=sum(o[k] > h[k] for k in both), by=pc(mean([o[k] - h[k] for k in both])), rep_president=sum(h[k] < .5 for k in both), rep_president_osborn=sum(h[k] < .5 < o[k] for k in both))
print('Osborn 2024 against the Democratic ticket for president', OUT['split'])

# How closely the 2023 mayor's race followed party races, precinct by precinct, beside how closely party races follow each other
PAIRS = (('Mayor 2023 and president 2024', '2023_mayor_gaylorbaird', '2023_mayor_geist', '2024_president_harris', '2024_president_trump'), ('Mayor 2023 and governor 2022', '2023_mayor_gaylorbaird', '2023_mayor_geist', '2022_governor_blood', '2022_governor_pillen'),
         ('Senate (two-year seat) and president, same 2024 ballot', '2024_senate2_love', '2024_senate2_ricketts', '2024_president_harris', '2024_president_trump'),
         ('House and president, same 2024 ballot', '2024_house1_blood', '2024_house1_flood', '2024_president_harris', '2024_president_trump'), ('Governor 2022 and president 2024', '2022_governor_blood', '2022_governor_pillen', '2024_president_harris', '2024_president_trump'),
         ('Stormwater bond and president, same 2024 ballot', '2024_stormwater_for', '2024_stormwater_against', '2024_president_harris', '2024_president_trump'), ('Volleyball complex and governor, same 2026 ballot', '2026_q1_for', '2026_q1_against', '2026_governor_walz', '2026_governor_pillen'))
OUT['beside'] = []
print('How close two races ran, Lincoln precincts, difference in the first side\'s share')
for name, a, b, c, d in PAIRS:
    x = [(share(k, a, b, 40), share(k, c, d, 40)) for k in A if lincoln(k)]
    x = [(u, v) for u, v in x if u is not None and v is not None]
    g = [100 * abs(u - v) for u, v in x]
    OUT['beside'].append(dict(name=name, n=len(g), within=sum(v <= 5 for v in g), gap=round(mean(g) + 1e-9, 1), signed=round(100 * mean([u - v for u, v in x]), 1), rank=round(spearman([u for u, v in x], [v for u, v in x]), 2)))
    print(' ', OUT['beside'][-1])

# Questions since 2022 that went the same way in every precinct of this table, the campus precinct included. The table leaves out one precinct with
# fewer than 25 ballots, and the few rural precincts that cast ballots in city elections have no votes on city questions.
OUT['everywhere'] = []
for y, name, a, b, (yes, no) in VOTES:
    if any(w in name for w in ('Mayor', 'President', 'Senate', 'House 1', 'Governor')):
        continue
    s = {k: share(k, a, b, 10) for k in V}
    s = {k: v for k, v in s.items() if v is not None}
    led = [k for k, v in s.items() if (v > .5 if yes > no else v < .5)]
    rep = [k for k in s if h[k] is not None and h[k] < .5]
    OUT['everywhere'].append(dict(year=y, name=name, passed=yes > no, n=len(s), led=len(led), rep=len(rep), rep_led=len(set(rep) & set(led))))
print('Questions since 2022:', len(OUT['everywhere']), '; the same way in every precinct:')
for q in OUT['everywhere']:
    if q['led'] == q['n']:
        print('  ', q)

# The rows read on December 7, 2026 from the county's older files, which are not in the repository
OUT['older'] = [dict(year=r['year'], name=r['vote'], result=float(r['result']), quarters=[float(r[c]) for c in ('lowest', 'second', 'third', 'highest')], home=float(r['link_home_value']), dem=float(r['link_registered_democratic'])) for r in csv.DictReader(open(f'{D}/city_votes_2011_2019_by_quarter.csv', encoding='utf-8'))]

# ---- 3. who votes
TURN = (('Nov 2022', '2022'), ('May 2023', '2023'), ('Nov 2024', '2024'), ('Apr 2025', '2025apr'), ('May 2025', '2025may'), ('Nov 2026', '2026'))
OUT['turnout'] = []
print('Turnout, ballots cast divided by registered voters, Lincoln precincts')
for name, c in TURN:
    t = {k: num(V[k][c + '_ballots']) / num(V[k][c + '_registered']) for k in V if lincoln(k) and num(V[k][c + '_registered'])}
    s = {k: v for k, v in t.items() if k in A}
    q = [pc(mean([s[k] for k in g])) for g in quarters(s)]
    city = [sum(num(V[k][c + x]) for k in t) for x in ('_ballots', '_registered')]
    campus = V['03D00']
    e = dict(name=name, n=len(s), city=pc(city[0] / city[1]), ballots=int(city[0]), registered=int(city[1]), quarters=q, ratio=round(q[3] / q[0], 2), gap=round(q[3] - q[0], 1), campus=[int(campus[c + '_ballots']), int(campus[c + '_registered']), pc(t['03D00'])], campus_lowest=min(t, key=t.get) == '03D00')
    OUT['turnout'].append(e)
    print(f"  {name}  Lincoln {e['city']}%  {e['quarters']}  highest over lowest {e['ratio']}  gap {e['gap']}  precinct 3 D {e['campus']} lowest of all: {e['campus_lowest']}")
# Each city general election came six months after a November one: ballots in the spring for every 100 in the November before
OUT['back'] = []
print('Ballots cast in the city election for every 100 cast six months earlier, Lincoln precincts')
for name, a, b in (('November 2022 to May 2023', '2022_ballots', '2023_ballots'), ('November 2024 to May 2025', '2024_ballots', '2025may_ballots')):
    t = {k: num(V[k][b]) / num(V[k][a]) for k in V if lincoln(k)}
    e = dict(name=name, n=len(t), before=int(sum(num(V[k][a]) for k in t)), after=int(sum(num(V[k][b]) for k in t)), quarters=[pc(mean([t[k] for k in g])) for g in quarters([k for k in t if k in A])], fewer=sum(v < 1 for v in t.values()), low=pc(min(t.values()), 0), high=pc(max(t.values()), 0))
    e['per100'] = pc(e['after'] / e['before'])
    OUT['back'].append(e)
    print(' ', e)
if os.path.exists(f'{D}/turnout_by_age_2023_2024.csv'):
    R = list(csv.DictReader(open(f'{D}/turnout_by_age_2023_2024.csv', encoding='utf-8')))
    OUT['age'] = {}
    print('By age, Lincoln precincts')
    for el in dict.fromkeys(r['election'] for r in R):
        q = [r for r in R if r['election'] == el]
        reg, vot = sum(int(r['registered']) for r in q), sum(int(r['voted']) for r in q)
        OUT['age'][el] = dict(total=pc(vot / reg), registered=reg, voted=vot, rows=[dict(age=r['age'], turnout=pc(int(r['voted']) / int(r['registered'])), of_registered=pc(int(r['registered']) / reg), of_voters=pc(int(r['voted']) / vot)) for r in q if r['age'] != 'under 18'])
        young = [r for r in q if r['age'] in ('under 18', '18 to 24', '25 to 44')]
        old = [r for r in q if r['age'] == 'over 65']
        OUT['age'][el]['counts'] = dict(under45=[sum(int(r[c]) for r in young) for c in ('voted', 'registered')], over65=[sum(int(r[c]) for r in old) for c in ('voted', 'registered')])
        print(' ', el, 'voted and registered, under 45 and over 65', OUT['age'][el]['counts'])
        print(' ', el, 'all', OUT['age'][el]['total'], [(r['age'], r['turnout'], 'share of registered', r['of_registered'], 'share of voters', r['of_voters']) for r in OUT['age'][el]['rows']])

# ---- 4. the 2025 council race: each candidate's share of all council votes cast in a precinct
OUT['council'] = []
NAMES = ('washington', 'beckius', 'shobe', 'parker', 'shoecraft', 'zeb', 'writein')
print('City Council at large, May 2025')
for n in NAMES[:6]:
    s = {}
    for k in V:
        v = [num(V[k]['2025may_council_' + x]) for x in NAMES]
        if lincoln(k) and k in A and None not in v and sum(v) >= 40:
            s[k] = v[NAMES.index(n)] / sum(v)
    q = [pc(mean([s[k] for k in g])) for g in quarters(s)]
    OUT['council'].append(dict(name=n, votes=int(sum(num(V[k]['2025may_council_' + n]) or 0 for k in V)), quarters=q, home=round(spearman([val(k) for k in s], list(s.values())), 2)))
    print(' ', OUT['council'][-1])

if len(sys.argv) > 1:
    json.dump(OUT, open(sys.argv[1], 'w'), indent=1)
