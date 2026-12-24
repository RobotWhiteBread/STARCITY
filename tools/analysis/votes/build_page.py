"""Fills votes.html from the numbers votes.py works out, so the page and the script cannot drift apart.

    python votes.py tables.json && python build_page.py tables.json

The head of the page and its styles are kept as they are in votes.html; everything inside <main> is written here.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, '..', '..', '..', 'votes.html')
T = json.load(open(sys.argv[1]))
G, B, L, W, AGE = T['general'], T['built'], T['links'], {t['name']: t for t in T['turnout']}, T['age']
UPDATED = sys.argv[2] if len(sys.argv) > 2 else 'December 23, 2026'
PRES, GOV = ('2012', '2016', '2020', '2024'), ('2014', '2018', '2022', '2026')
n0 = lambda x: f'{x:,.0f}'
usd = lambda x: '$' + n0(x)
p1 = lambda x: f'{x:.1f}%'
sg = lambda x: '0.00' if abs(x) < .005 else f'{x:.2f}'
V = {(v['year'], v['name'].split(',')[0].split(':')[0]): v for v in T['votes']}
mayor = V[('2023', 'Mayor')]


def table(head, rows, cls=''):
    h = ''.join(f'<th>{c}</th>' for c in head)
    b = ''.join('<tr' + (' class="grp"' if len(r) == 1 else '') + '>' + (f'<th colspan="{len(head)}">{r[0]}</th>' if len(r) == 1 else ''.join(f'<td>{c}</td>' for c in r)) + '</tr>' for r in rows)
    return f'<div class="tw{cls}"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


# ---- charts are plain page elements, so they stay readable on a phone; every number in them is also in a table
def gap_chart():
    lo, hi = 30, 80
    at = lambda x: f'{(x - lo) / (hi - lo) * 100:.2f}%'
    grid = ''.join(f'<i class="g{" half" if t == 50 else ""}" style="left:{at(t)}"></i>' for t in range(40, 80, 10))
    rows = ''
    for name, ys in (('President', PRES), ('Governor', GOV)):
        rows += f'<div class="cg">{name}</div>'
        for y in ys:
            a, z = G[y]['quarters'][0], G[y]['quarters'][3]
            rows += f'<div class="cr"><span>{y}</span><div class="ct">{grid}<i class="ln" style="left:{at(z)};width:{(a - z) / (hi - lo) * 100:.2f}%"></i><i class="dt o" style="left:{at(z)}"></i><i class="dt" style="left:{at(a)}"></i></div><b>{G[y]["gap"]:.0f} points</b></div>'
    axis = '<div class="cr ax"><span></span><div class="ct">' + ''.join(f'<em style="left:{at(t)}">{t}%</em>' for t in range(30, 81, 10)) + '</div><b></b></div>'
    label = 'Democratic share of the two-party vote in the lowest and highest quarters of precincts by home value, and the gap between them. ' + ' '.join(f'{y}: {G[y]["quarters"][0]}% and {G[y]["quarters"][3]}%.' for y in PRES + GOV)
    return f'<figure class="cbox"><p class="ch">The gap between low-value and high-value precincts</p><p class="ck"><i class="dt k"></i> lowest-value quarter <i class="dt o k"></i> highest-value quarter</p><div role="img" aria-label="{label}">{rows}{axis}</div><figcaption>Democratic share of the two-party vote, averaged across the precincts in each quarter. The same {T["panel"]["n"]} precincts every year. The heavier line marks 50%.</figcaption></figure>'


def age_chart():
    a, b = AGE['May 2, 2023 city general']['rows'], AGE['November 5, 2024 general']['rows']
    rows = ''.join(f'<div class="cr two"><span>{x["age"].capitalize()}</span><div><div class="bar"><i style="width:{x["turnout"] * .86:.1f}%"></i><em>{x["turnout"]:.0f}%</em></div><div class="bar l"><i style="width:{y["turnout"] * .86:.1f}%"></i><em>{y["turnout"]:.0f}%</em></div></div></div>' for x, y in zip(a, b))
    label = 'Share of registered voters who voted, by age. ' + ' '.join(f'{x["age"]}: {x["turnout"]}% in May 2023, {y["turnout"]}% in November 2024.' for x, y in zip(a, b))
    return f'<figure class="cbox"><p class="ch">Turnout by age, a spring mayor&#8217;s election and a presidential November</p><p class="ck"><i class="sw"></i> May 2023 <i class="sw l"></i> November 2024</p><div role="img" aria-label="{label}">{rows}</div><figcaption>Voters as a share of registered voters in Lincoln precincts, from the Election Commissioner&#8217;s own turnout reports.</figcaption></figure>'


NAMES = {  # short, neutral names; the wording on the ballot is longer
    ('2011', 'Mayor'): ('Mayor: Beutler over Buffington', 'city'), ('2015', 'Mayor'): ('Mayor: Beutler over Stebbing', 'city'), ('2015', 'City sales tax question'): ('City sales tax question, For', 'city'),
    ('2016', 'Referendum 426'): ('Referendum 426, Retain (keep the repeal of the death penalty)', 'state'), ('2018', 'Initiative 427'): ('Initiative 427, Medicaid expansion, For', 'state'),
    ('2018', 'Mayoral term limits'): ('Mayoral term limits, For', 'city'), ('2019', 'Street sales tax'): ('Street sales tax, For', 'city'), ('2019', 'Mayor'): ('Mayor: Gaylor Baird over Lamm', 'city'), ('2019', 'Stormwater bond'): ('Stormwater bond, For', 'city'),
    ('2022', 'Initiative 432'): ('Initiative 432, photo ID to vote, For', 'state'), ('2022', 'Initiative 433'): ('Initiative 433, raise the minimum wage, For', 'state'),
    ('2023', 'Mayor'): ('Mayor: Gaylor Baird over Geist', 'city'), ('2024', 'Stormwater bond'): ('Stormwater bond, For', 'city'),
    ('2024', 'Initiative 434'): ('Initiative 434, limit abortion after the first trimester, For', 'state'), ('2024', 'Referendum 435'): ('Referendum 435, Repeal (end the private school scholarship law)', 'state'),
    ('2024', 'Initiative 436'): ('Initiative 436, paid sick leave, For', 'state'), ('2024', 'Initiative 437'): ('Initiative 437, make medical cannabis legal, For', 'state'), ('2024', 'Initiative 438'): ('Initiative 438, regulate medical cannabis, For', 'state'),
    ('2024', 'Initiative 439'): ('Initiative 439, right to abortion until viability, For', 'state'),
    ('2025', 'Street sales tax renewal'): ('Street sales tax renewal, For', 'city'), ('2025', 'Housing ordinance on source of income'): ('Housing ordinance on source of income, For', 'city'),
    ('2026', 'Question 1'): ('Question 1, volleyball complex, For', 'city'), ('2026', 'Question 2'): ('Question 2, city elections in even years from 2028 (petition), For', 'city'),
    ('2026', 'Question 3'): ('Question 3, city elections in even years from 2030 (council), For', 'city'), ('2026', 'Question 4'): ('Question 4, council limit of two terms (petition), For', 'city'),
    ('2026', 'Question 5'): ('Question 5, council limit of three terms (council), For', 'city'), ('2026', 'Question 6'): ('Question 6, city votes for people within three miles outside the limits (petition), For', 'city'),
    ('2026', 'Amendment 1'): ('Amendment 1, three terms for state senators, For', 'state'), ('2026', 'Initiative 440'): ('Initiative 440, allow online sports betting, For', 'state'),
    ('2026', 'Initiative 441'): ('Initiative 441, rules for online sports betting, For', 'state'), ('2026', 'Initiative 442'): ('Initiative 442, school sports teams set by sex at birth, For', 'state')}
SHORT = {('2011', 'Mayor'): 'Mayor, winner&#8217;s share', ('2015', 'Mayor'): 'Mayor, winner&#8217;s share', ('2019', 'Mayor'): 'Mayor, winner&#8217;s share', ('2023', 'Mayor'): 'Mayor, winner&#8217;s share', ('2015', 'City sales tax question'): 'City sales tax',
         ('2016', 'Referendum 426'): 'Keep death penalty repeal', ('2018', 'Initiative 427'): 'Medicaid expansion', ('2018', 'Mayoral term limits'): 'Mayor term limits', ('2019', 'Street sales tax'): 'Street sales tax', ('2019', 'Stormwater bond'): 'Stormwater bond',
         ('2022', 'Initiative 432'): 'Photo ID to vote', ('2022', 'Initiative 433'): 'Minimum wage', ('2024', 'Stormwater bond'): 'Stormwater bond', ('2024', 'Initiative 434'): 'Limit abortion', ('2024', 'Referendum 435'): 'End school scholarship law',
         ('2024', 'Initiative 436'): 'Paid sick leave', ('2024', 'Initiative 437'): 'Medical cannabis, legal', ('2024', 'Initiative 438'): 'Medical cannabis, rules', ('2024', 'Initiative 439'): 'Right to abortion',
         ('2025', 'Street sales tax renewal'): 'Street sales tax', ('2025', 'Housing ordinance on source of income'): 'Housing ordinance', ('2026', 'Question 1'): 'Volleyball complex', ('2026', 'Question 2'): 'Even years, petition', ('2026', 'Question 3'): 'Even years, council',
         ('2026', 'Question 4'): 'Two council terms', ('2026', 'Question 5'): 'Three council terms', ('2026', 'Question 6'): 'Votes outside the limits', ('2026', 'Amendment 1'): 'Three terms, senators', ('2026', 'Initiative 440'): 'Online betting, allow',
         ('2026', 'Initiative 441'): 'Online betting, rules', ('2026', 'Initiative 442'): 'School sports by sex'}
CITY = {}
for v in T['older'] + T['votes']:
    k = (v['year'], v['name'].split(',')[0].split(':')[0])
    if k in NAMES:
        CITY[k] = v
assert len(CITY) == len(NAMES) == 31, [k for k in NAMES if k not in CITY]
gapof = lambda v: round(v['quarters'][0] - v['quarters'][3], 1)


def city_chart():
    top = 18
    rows = ''
    for k, v in sorted(CITY.items(), key=lambda q: -gapof(q[1])):
        g = gapof(v)
        w = abs(g) / top * 50
        rows += f'<div class="cr dv"><span><u>{k[0]}</u> {SHORT[k]}</span><div class="ct"><i class="z"></i><i class="b{" n" if g < 0 else ""}" style="{"right" if g < 0 else "left"}:50%;width:{max(w, .6):.1f}%"></i></div><b>{"+" if g > 0 else "&#8722;" if g < 0 else ""}{abs(g):.1f}</b></div>'
    label = 'Support in the lowest-value quarter of precincts minus support in the highest, in points. ' + ' '.join(f'{k[0]} {SHORT[k]}: {gapof(v)}.' for k, v in sorted(CITY.items(), key=lambda q: -gapof(q[1])))
    return f'<figure class="cbox"><p class="ch">Which votes split Lincoln by home value</p><p class="ck2"><span>&#8592; more support in the highest-value quarter</span><span>more support in the lowest-value quarter &#8594;</span></p><div role="img" aria-label="{label}">{rows}</div><figcaption>Average support in the lowest-value quarter of Lincoln precincts minus the highest, in percentage points. Zero means both ends of the market voted alike.</figcaption></figure>'


def city_table(kind):
    return table(['Year', 'Vote', 'Result', 'Lowest-value quarter', 'Second', 'Third', 'Highest-value quarter', 'Link to home value', 'Link to Democratic registration'],
                 [[k[0], NAMES[k][0], p1(v['result'])] + [p1(q) for q in v['quarters']] + [sg(v['home']), sg(v['dem'])] for k, v in sorted(CITY.items(), key=lambda q: q[0][0]) if NAMES[k][1] == kind])


R = T['panel']['ranges']
quarter = [f'{a} ({usd(x[0])} to {usd(x[1])})' for a, x in zip(('Lowest quarter', 'Second', 'Third', 'Highest quarter'), R)]
by_value = table(['Election'] + quarter + ['Gap, in points', 'Whole county'],
                 [row for name, ys in (('President', PRES), ('Governor', GOV)) for row in [[name]] + [[y] + [p1(q) for q in G[y]['quarters']] + [f'{G[y]["gap"]:.1f}', p1(G[y]['county'])] for y in ys]])
by_built = table(PRES + GOV, [[b['name'], b['n'], usd(round(b['value'], -2))] + [p1(b['shares'][y]) for y in PRES + GOV] for b in B], ' nw').replace('<thead><tr>', '<thead><tr><th rowspan="2">Typical home built</th><th rowspan="2">Precincts</th><th rowspan="2">Median home value</th><th colspan="4">President</th><th colspan="4">Governor</th></tr><tr>')
links = table(['Measure'] + sorted(G), [[m] + [sg(L[m][y]) for y in sorted(G)] for m in L])
RACES = (('President, 2024', 'Harris (Democrat) and Trump (Republican)', V[('2024', 'President')]), ('Senate, six-year seat, 2024', 'Osborn (no party) and Fischer (Republican)', V[('2024', 'Senate')] if False else next(v for v in T['votes'] if v['year'] == '2024' and 'six years' in v['name'])),
         ('Senate, two-year seat, 2024', 'Love (Democrat) and Ricketts (Republican)', next(v for v in T['votes'] if v['year'] == '2024' and 'two years' in v['name'])), ('House, District 1, 2024', 'Blood (Democrat) and Flood (Republican)', next(v for v in T['votes'] if v['year'] == '2024' and 'House' in v['name'])),
         ('Governor, 2026', 'Walz (Democrat) and Pillen (Republican)', next(v for v in T['votes'] if v['year'] == '2026' and 'Governor' in v['name'])), ('Senate, 2026', 'Osborn (no party) and Ricketts (Republican)', next(v for v in T['votes'] if v['year'] == '2026' and 'Senate' in v['name'])),
         ('House, District 1, 2026', 'Backemeyer (Democrat) and Flood (Republican)', next(v for v in T['votes'] if v['year'] == '2026' and 'House' in v['name'])))
split = table(['Race', 'First and second named', 'First named, whole county', 'Lowest-value quarter', 'Second', 'Third', 'Highest-value quarter'], [[a, b, p1(v['result'])] + [p1(q) for q in v['quarters']] for a, b, v in RACES])
S = T['split']
order = ('May 2023', 'Apr 2025', 'May 2025', 'Nov 2022', 'Nov 2024', 'Nov 2026')
long = {'May 2023': 'May 2023, mayor and council', 'Apr 2025': 'April 2025, primary', 'May 2025': 'May 2025, council', 'Nov 2022': 'November 2022', 'Nov 2024': 'November 2024', 'Nov 2026': 'November 2026'}
turn = table(['Precincts by median home value'] + [long[o] for o in order], [[q] + [p1(W[o]['quarters'][i]) for o in order] for i, q in enumerate(('Lowest quarter', 'Second quarter', 'Third quarter', 'Highest quarter'))] + [['All Lincoln precincts together'] + [p1(W[o]['city']) for o in order], ['Highest quarter divided by lowest'] + [f'{W[o]["ratio"]:.2f}' for o in order]])
a23, a24 = AGE['May 2, 2023 city general'], AGE['November 5, 2024 general']
n23, n24 = a23['counts'], a24['counts']
assert n23['over65'][0] > n23['under45'][0] and n24['under45'][0] > 1.6 * n24['over65'][0] and min(n23['under45'][1] / n23['over65'][1], n24['under45'][1] / n24['over65'][1]) > 2
ages = table(['Age', 'Turnout, May 2023', 'Turnout, November 2024', 'Share of registered voters, 2023', 'Share of those who voted, May 2023', 'Share of registered voters, 2024', 'Share of those who voted, November 2024'],
             [[x['age'].capitalize(), p1(x['turnout']), p1(y['turnout']), p1(x['of_registered']), p1(x['of_voters']), p1(y['of_registered']), p1(y['of_voters'])] for x, y in zip(a23['rows'], a24['rows'])] + [['All ages', p1(a23['total']), p1(a24['total']), '', '', '', '']], ' nw')
MONEY = {'washington': ('Sandra J. Washington', 'Elected', '$22,364', '$0'), 'beckius': ('Tom Beckius', 'Elected', '$22,365', '$0'), 'shobe': ('Bennie Shobe', 'Elected', '$59,709', '$0'), 'parker': ('Stan Parker', 'Fourth', '$20,880', '$0'),
         'shoecraft': ('Jerry Shoecraft', 'Fifth', '$30,579', '$47,446'), 'zeb': ('Maher Aurang Zeb', 'Sixth', 'none on file', 'none on file')}
council = table(['Candidate', 'Votes', 'Result', 'Share, lowest-value quarter', 'Share, highest-value quarter', 'Link to home value', 'Outside money for', 'Outside money against'],
                [[MONEY[c['name']][0], n0(c['votes']), MONEY[c['name']][1], p1(c['quarters'][0]), p1(c['quarters'][3]), sg(c['home']), MONEY[c['name']][2], MONEY[c['name']][3]] for c in T['council']])
SOS = 'https://sos.nebraska.gov/sites/default/files/doc/elections/'
CANVASS = (('2012', 'https://www.presidency.ucsb.edu/sites/default/files/election-maps/2012/ne.pdf'), ('2014', SOS + '2014/2014-General-Canvass-Recount-Final.pdf'), ('2016', 'https://www.presidency.ucsb.edu/sites/default/files/election-maps/2016/ne.pdf'),
           ('2018', SOS + '2018/2018-general-election-official-results.pdf'), ('2020', SOS + '2020/2020-General-Canvass-Book.pdf'), ('2022', SOS + '2022/2022%20General%20Canvass%20Book.pdf'), ('2024', SOS + '2024/2024%20General%20Canvass%20Book.pdf'))
sources = table(['Election', 'Precinct results from', 'Checked against'], [
    ['2012 to 2020, November', '<a href="https://github.com/openelections/openelections-data-ne" rel="noopener">OpenElections, Nebraska</a>', 'County totals for the top race match the state&#8217;s certified canvass in all five years'],
    ['November 2022', 'Lancaster County Election Commissioner, <a href="https://www.lancaster.ne.gov/1350/November-8-2022-General-Election-Results" rel="noopener">Precinct by Precinct Results</a>, dated November 28, 2022 and labeled unofficial', 'Totals for governor and both initiatives match the certified canvass exactly'],
    ['May 2023', 'Lancaster County Election Commissioner, Results by Precinct, stamped official. Released December 23, 2026 after a records request; not posted on the county&#8217;s site', 'Every column adds up to the report&#8217;s own totals'],
    ['November 2024', 'The same, stamped official final. Released December 23, 2026; not posted', 'Every column adds up; the federal races and all six statewide measures match the certified canvass exactly'],
    ['April and May 2025', 'Lancaster County Election Commissioner, <a href="https://www.lancaster.ne.gov/1512/May-6-2025-Lincoln-City-General-Election" rel="noopener">Official Final Precinct Results</a>', 'Sums match the county&#8217;s official totals'],
    ['November 2026', 'Lancaster County Election Commissioner, <a href="https://www.lancaster.ne.gov/1564/November-3-2026-General-Election-Results" rel="noopener">Official Final Precinct Results</a>, dated December 7, 2026', 'Sums match the county&#8217;s official final report'],
    ['2011 to 2019, city votes and statewide questions', 'Lancaster County Election Commissioner, older results pages, read on December 7, 2026', 'Results are the official totals, and the two statewide questions match the certified canvass. The precinct averages cannot be remade from the repository'],
    ['Turnout by age', 'Lancaster County Election Commissioner, Percentage Voted Statistics Reports for May 2023 and November 2024, 175 Lincoln precincts added up', 'Precincts add up to the reports&#8217; own totals'],
    ['Certified canvass', 'Nebraska Secretary of State, general election canvass books: ' + ', '.join(f'<a href="{u}" rel="noopener">{y}</a>' for y, u in CANVASS), ''],
    ['What the November 2026 questions do', '<a href="https://www.wowt.com/2026/10/27/nebraska-general-election-guide-ballot-breakdown-final-reminders-nov-3/" rel="noopener">WOWT voter guide</a>, October 27, 2026, and <a href="https://www.newsfromthestates.com/article/lincolnites-favor-changing-timing-city-elections-limiting-terms-city-council-members" rel="noopener">Nebraska Examiner</a>, November 5, 2026', ''],
    ['Two studies cited for comparison', 'J. de Benedictis-Kessner, D. Naftel, J. Sides and C. Warshaw, <a href="https://www.hks.harvard.edu/publications/nationalization-local-elections" rel="noopener">Nationalization in Local Elections</a>, Harvard Kennedy School working paper RWP26-006, July 2026, read in abstract. Z. Hajnal, V. Kogan and G. A. Markarian, <a href="https://doi.org/10.1017/S0003055421000915" rel="noopener">Who Votes: City Election Timing and Voter Composition</a>, American Political Science Review 116(1), 2022, read in the authors&#8217; own summary', ''],
    ['The 2023 candidates&#8217; parties', '<a href="https://ballotpedia.org/Mayoral_election_in_Lincoln,_Nebraska_(2023)" rel="noopener">Ballotpedia, Mayoral election in Lincoln, Nebraska (2023)</a>', ''],
    ['Parcels, values and precinct lines', 'Lancaster County Assessor and Election Commissioner, through City of Lincoln and Lancaster County GIS', '']])
REPO = 'https://github.com/RobotWhiteBread/STARCITY'
BES = {b['name']: b for b in T['beside']}
beside = table(['Two votes', 'Lincoln precincts', 'Within five points', 'Average gap, in points', 'Rank correlation'], [[b['name'], b['n'], f"<strong>{b['within']}</strong>", f"{b['gap']:.1f}", sg(b['rank'])] for b in T['beside']])
mp, mgv, sp, hp, gp, bond, ball = (BES[k] for k in ('Mayor 2023 and president 2024', 'Mayor 2023 and governor 2022', 'Senate (two-year seat) and president, same 2024 ballot', 'House and president, same 2024 ballot', 'Governor 2022 and president 2024', 'Stormwater bond and president, same 2024 ballot', 'Volleyball complex and governor, same 2026 ballot'))
party = [b['rank'] for b in (sp, hp, gp)]
assert min(party) <= mp['rank'] <= max(party) and min(party) <= mgv['rank'] <= max(party) and bond['rank'] < .7 and abs(ball['rank']) < .2 and mp['within'] > hp['within'] and hp['rank'] == max(party) and hp['signed'] < -3 and abs(mp['signed']) < 1
assert mp['n'] == sp['n'] == gp['n'] == 174 and mp['within'] > sp['within'] > gp['within'] > bond['within'] > ball['within'] and mp['gap'] < sp['gap'] < gp['gap'] < bond['gap']
EVERY = [q for q in T['everywhere'] if q['led'] == q['n']]
assert len(T['everywhere']) == 21 and len(EVERY) == 8 and [q['n'] for q in EVERY if q['year'] == '2024'] == [197] * 4 and all(q['rep'] == q['rep_led'] == 70 for q in EVERY if q['year'] == '2024')
back = T['back']
assert all(b['fewer'] == b['n'] == 175 for b in back)
g = {y: G[y]['quarters'] for y in G}
campus = {o: W[o]['campus'] for o in order}
assert all(W[o]['campus_lowest'] for o in order)
taxes = [CITY[k] for k in (('2015', 'City sales tax question'), ('2019', 'Street sales tax'), ('2019', 'Stormwater bond'), ('2024', 'Stormwater bond'), ('2025', 'Street sales tax renewal'))]
assert max(abs(gapof(v)) for v in taxes) <= 3.1
help4 = [CITY[k] for k in (('2018', 'Initiative 427'), ('2022', 'Initiative 433'), ('2024', 'Initiative 436'), ('2025', 'Housing ordinance on source of income'))]
assert all(min(v['quarters']) > 50 for v in help4) and 13 < min(map(gapof, help4)) and max(map(gapof, help4)) < 17
c = lambda *k: CITY[k]
q2, q3, i432, i434, i442 = c('2026', 'Question 2'), c('2026', 'Question 3'), c('2022', 'Initiative 432'), c('2024', 'Initiative 434'), c('2026', 'Initiative 442')
assert q3['over'] == q3['n'] == 174 and min(g['2026']) > 50 and all(min(g[y]) < 50 for y in g if y != '2026') and all(g[y][0] > g[y][1] > g[y][2] > g[y][3] for y in g)

MAIN = f'''<h1>Votes and the Ground They Come From</h1>
<p><em>Published December 7, 2026 by STARCITY, starcitylincoln.org. Updated {UPDATED}. It covers eight general elections from 2012 to 2026 and thirty-one city races and ballot questions from 2011 to 2026.</em></p>
<h2>Summary</h2>
<p>This paper asks one question: do precinct results in Lancaster County move with anything else in the public record? It sets the vote in each precinct beside the assessor's parcels and the Election Commissioner's registration counts. It describes places. It cannot say how any person voted, and nothing here shows that one thing causes another.</p>
<ol>
<li><strong>The vote follows home value.</strong> In November 2026, precincts in the lowest quarter by median home value gave the Democratic ticket {p1(g['2026'][0])} of the two-party vote for governor. Precincts in the highest quarter gave it {p1(g['2026'][3])}. The quarters came in the same order in all eight elections.</li>
<li><strong>The gap has narrowed in presidential years and held for governor.</strong> For president, the distance between the lowest and highest quarters fell from {G['2012']['gap']:.0f} points in 2012 to {G['2024']['gap']:.0f} in 2024. For governor it was {G['2018']['gap']:.0f} points in 2018 and {G['2026']['gap']:.0f} in 2026. Part of the change for president is how early votes were counted; see the cautions.</li>
<li><strong>Party registration explains most of it.</strong> A precinct's share of registered Democrats tracks its result almost exactly (rank correlation {sg(L['Share registered Democratic, 2026']['2026'])} in 2026). Home value and housing age are mostly a map of where each party's voters live.</li>
<li><strong>Local taxes and bonds do not split by home value, and mayor's races now do.</strong> Five sales tax and bond questions since 2015 drew about the same support in low-value and high-value precincts. The link between home value and the vote for mayor was zero in 2011 and {sg(mayor['home'])} in 2023.</li>
<li><strong>The 2023 mayor's race ran like a party race.</strong> The ballot for mayor shows no party. Even so, Lincoln's precincts lined up almost as they did for president in 2024 (rank correlation {sg(mp['rank'])}), and in {mp['within']} of {mp['n']} the winner's share was within five points of the Democratic ticket's.</li>
<li><strong>Some questions went one way everywhere.</strong> Of the {len(T['everywhere'])} city and statewide questions since 2022 in this paper's tables, eight went the same way in every precinct counted here.</li>
<li><strong>Who votes depends on when.</strong> In the mayor's election of May 2023, {a23['rows'][0]['turnout']:.0f}% of registered voters aged 18 to 24 voted and {a23['rows'][3]['turnout']:.0f}% of those over 65, and more people over 65 voted than everyone under 45 combined. In November 2024 it was {a24['rows'][0]['turnout']:.0f}% and {a24['rows'][3]['turnout']:.0f}%, and voters under 45 were well ahead. Lincoln has since voted to hold city elections in even-numbered years, starting in 2030.</li>
<li><strong>Outside money cannot be tied to precincts.</strong> The state's filings say how much was spent for or against a candidate and on what, and not where the mail went. See Votes and outside money, below.</li>
</ol>
<h2>By home value</h2>
<p>Precincts sorted into four equal groups by the median assessed value of their homes in 2026. Figures are the Democratic share of the two-party vote, averaged across the precincts in each group.</p>
{gap_chart()}
{by_value}
<p>For president, the gap narrowed from the top first and then from the bottom. From 2012 to 2020 the highest quarter moved {g['2020'][3] - g['2012'][3]:.1f} points toward the Democratic ticket. From 2020 to 2024 every quarter moved toward the Republican ticket, the lowest by {g['2020'][0] - g['2024'][0]:.1f} points and the highest by {g['2020'][3] - g['2024'][3]:.1f}.</p>
<p>In 2026 the Democratic ticket for governor averaged more than half the two-party vote in every quarter, the only time in these eight elections.</p>
<h2>By the age of the housing</h2>
{by_built}
<p>Lincoln grew outward, so the age of the housing is close to a measure of distance from downtown. The <a href="index.html">map</a> shows the same thing as you move the year slider in Watch Lincoln grow.</p>
<h2>How strong the links are</h2>
<p>Rank correlation between each measure and the Democratic two-party share, across the same {T['panel']['n']} precincts. 1 or -1 would be a perfect link; 0 is none.</p>
{links}
<p>Since 2016 the link to home value has been weaker in presidential years than in the governor's years on either side, and it was weakest in 2024 ({sg(L['Median home value']['2024'])}). The link to the age of the housing has barely moved in fourteen years. Precincts with fewer registered voters per 100 residents leaned more Democratic in every election here.</p>
<h2>Split tickets</h2>
<p>Precinct results also show how races on the same ballot differed. Figures are the first-named candidate's share of the votes for the two, averaged across 174 Lincoln precincts in four groups by home value.</p>
{split}
<p>Dan Osborn ran for the Senate without a party in 2024 and again in 2026. In 2024 his share ran ahead of the Democratic ticket for president in {S['ahead']} of {S['n']} precincts in the county, by {S['by']:.0f} points on average. He carried {S['rep_president_osborn']} of the {S['rep_president']} precincts that voted for the Republican ticket for president.</p>
<h2>City votes and ballot questions, 2011 to 2026</h2>
<p>These are the votes closest to city government, and the statewide questions on the same ballots. The chart shows how far apart the two ends of the housing market were on each. The tables give the result, then the average share in Lincoln precincts sorted into four groups by median home value, then two rank correlations: with home value, and with the share of voters registered as Democrats today.</p>
{city_chart()}
<h3>City races and city questions</h3>
{city_table('city')}
<h3>Statewide questions, as Lancaster County voted</h3>
{city_table('state')}
<p>Six things stand out.</p>
<ul>
<li><strong>Local taxes and bonds do not split by home value.</strong> On the 2015 sales tax, the 2019 street tax, the 2019 and 2024 stormwater bonds and the 2025 street tax renewal, the lowest-value and highest-value quarters landed within about three points of each other.</li>
<li><strong>Questions about pay, health coverage and renting do.</strong> Medicaid expansion in 2018, the 2022 minimum wage increase, paid sick leave in 2024 and the 2025 housing ordinance all passed in every group, and each ran about 14 to 17 points higher in the lowest-value quarter than in the highest.</li>
<li><strong>Three questions split the other way.</strong> Photo ID to vote in 2022, the abortion limits of Initiative 434 in 2024 and Initiative 442 on school sports in 2026 ran 10 to 14 points higher in the highest-value quarter. Photo ID and Initiative 442 averaged under half in the lowest-value quarter, at {p1(i432['quarters'][0])} and {p1(i442['quarters'][0])}, and over half in the highest, at {p1(i432['quarters'][3])} and {p1(i442['quarters'][3])}. Initiative 434 averaged under half in all four.</li>
<li><strong>Mayor's races have come to follow home value.</strong> The link was zero in 2011, {sg(c('2015', 'Mayor')['home'])} in 2015, {sg(c('2019', 'Mayor')['home'])} in 2019 and {sg(mayor['home'])} in 2023.</li>
<li><strong>One change to city elections drew even support and the other did not.</strong> Two versions of moving city elections to even-numbered years were on the 2026 ballot. Question 3, the council's version, got {q3['quarters'][0]:.0f}% in every quarter and more than half in all {q3['n']} precincts. Question 2, the petition's version, ran from {p1(q2['quarters'][0])} in the lowest-value quarter to {p1(q2['quarters'][3])} in the highest.</li>
<li><strong>Eight questions went the same way everywhere.</strong> Of the {len(T['everywhere'])} questions since 2022 in these tables, eight had the same result in every precinct counted here. In 2024 they were paid sick leave, both medical cannabis questions and the repeal of the private school scholarship law. Each carried all {EVERY[0]['n']} precincts in the table, including the {EVERY[0]['rep']} that voted for the Republican ticket for president. In 2025 it was the street tax renewal. In 2026 they were the council's versions of even-year city elections and council term limits, and the defeat of Amendment 1 on terms for state senators.</li>
</ul>
<p>Three statewide questions went one way in Lancaster County and the other way statewide: Referendum 426 in 2016, and Initiatives 434 and 439 in 2024. The county voted to keep the repeal of the death penalty, against Initiative 434 and for Initiative 439.</p>
<p>For 2011 to 2019 the result column is the official total, and the precinct columns leave out early votes, which the county reported only as one citywide line. That is why the 2019 street tax passed with 50.7% while every group of precincts shows under 50%: early voters carried it. Those years are also matched to today's precincts by name, and between 7 and 35 city precincts each year did not match. The reports from 2022 on count every ballot in its precinct.</p>
<h3>The mayor's race beside party races</h3>
<p>This table takes two votes at a time and asks how close they ran in each Lincoln precinct. Each share is one side's part of the votes for the two sides: Leirion Gaylor Baird's part of the vote for the two candidates for mayor, the Democratic candidate's part of the two-party vote, or the part voting For on a question. The table counts the precincts where the two shares were within five points of each other, gives the average gap, and gives the rank correlation, which is 1 when the precincts fall in exactly the same order.</p>
{beside}
<p>Across precincts, the 2023 mayor's race followed the 2024 presidential race about as closely as party races follow each other: its rank correlation was {sg(mp['rank'])}, and the three pairs of party races here run from {sg(min(party))} to {sg(max(party))}. The count within five points also depends on how each race came out overall. The mayor's race and the presidential race came out nearly level, {abs(mp['signed']):.1f} points apart on average. The Democratic candidate for the House ran {abs(hp['signed']):.1f} points behind the presidential ticket on average, which is why that pair has fewer precincts within five points though its rank correlation is the highest here. City money questions did not follow party that way. The 2024 stormwater bond was within five points of the presidential race in {bond['within']} precincts, and the 2026 volleyball complex was within five points of the race for governor in {ball['within']}.</p>
<p>The link between the vote for mayor and Democratic registration was {sg(c('2011', 'Mayor')['dem'])} in 2011, {sg(c('2015', 'Mayor')['dem'])} in 2015, {sg(c('2019', 'Mayor')['dem'])} in 2019 and {sg(mayor['dem'])} in 2023. The candidates were different, and the first three figures come from older files that cannot be remade here.</p>
<p>The ballot showed no party, but the candidates' parties were public. <a href="https://ballotpedia.org/Mayoral_election_in_Lincoln,_Nebraska_(2023)" rel="noopener">Ballotpedia</a> lists Leirion Gaylor Baird as affiliated with the Democratic Party and Suzanne Geist with the Republican Party. A <a href="https://www.hks.harvard.edu/publications/nationalization-local-elections" rel="noopener">national survey study</a> from July 2026 reports, in its abstract, that party is tied less closely to people's choices in nonpartisan local races than in partisan ones. That study asks people and this table compares places, so the two are not the same measure.</p>
<h2>Who votes, and when</h2>
<p>Turnout is ballots cast divided by registered voters, averaged across 174 Lincoln precincts.</p>
{turn}
<p>Turnout rises with home value in every election here. The step is steeper in the spring, when city elections are held: the highest-value quarter of precincts turned out at about one and a half times the rate of the lowest in all three. In November elections it was about 1.3 to 1.4 times.</p>
<p>When the election is held changes turnout more than anything else in this paper. In Lincoln precincts, {p1(W['May 2023']['city'])} of registered voters cast a ballot in the mayor's election of May 2023 and {p1(W['May 2025']['city'])} in May 2025, when three council seats were on the ballot. In the November elections of 2022, 2024 and 2026 it was {p1(W['Nov 2022']['city'])}, {p1(W['Nov 2024']['city'])} and {p1(W['Nov 2026']['city'])}.</p>
<p>Each of these city general elections came six months after a November one, so the two can be set side by side on nearly the same list of voters. For every 100 ballots cast in Lincoln precincts in November 2022, {back[0]['per100']:.0f} were cast in the mayor's election the next May. For every 100 cast in November 2024, {back[1]['per100']:.0f} were cast in the council election the next May. All {back[0]['n']} city precincts had fewer ballots in the spring, both times. Averaged across precincts it was {back[0]['quarters'][0]:.0f} and {back[1]['quarters'][0]:.0f} in the lowest-value quarter, and {back[0]['quarters'][3]:.0f} and {back[1]['quarters'][3]:.0f} in the highest. These are counts of ballots and not of people, since some voters moved or registered in between. The <a href="index.html">map</a> shows every precinct under Who votes in city elections.</p>
<h3>By age</h3>
{age_chart()}
{ages}
<p>People over 65 were about {a23['rows'][3]['of_registered']:.0f}% of registered voters in both years. They were {a23['rows'][3]['of_voters']:.0f}% of the people who voted in May 2023 and {a24['rows'][3]['of_voters']:.0f}% in November 2024. People aged 18 to 24 were about {a23['rows'][0]['of_registered']:.0f}% of registered voters in both years, {a23['rows'][0]['of_voters']:.0f}% of those who voted in May 2023 and {a24['rows'][0]['of_voters']:.0f}% in November 2024.</p>
<p>The county's two reports do not count the same number of registered voters for November 2024: {n0(a24['registered'])} in the age report and {n0(W['Nov 2024']['registered'])} in the precinct results. That is why turnout for all ages reads {p1(a24['total'])} in this table and {p1(W['Nov 2024']['city'])} above. For May 2023 the two reports are {abs(a23['registered'] - W['May 2023']['registered'])} registered voters apart.</p>
<p>In May 2023 more people over 65 voted than everyone under 45 combined, {n0(n23['over65'][0])} to {n0(n23['under45'][0])}. In November 2024 it was the other way around, {n0(n24['over65'][0])} to {n0(n24['under45'][0])}. Both years had more than twice as many registered voters under 45 as over 65.</p>
<p>The same tilt has been measured elsewhere. In California cities from 2008 to 2016, people over 65 made up more than twice as large a share of voters as of adult residents when a city voted on its own date, and holding city elections with national ones cut that over-representation by about half, <a href="https://electionlab.mit.edu/articles/rescheduling-local-elections-make-democracy-more-representative" rel="noopener">its authors write</a>.</p>
<h3>City elections are moving</h3>
<p>On November 3, 2026, both versions of the change passed. Where two versions pass, the one with more yes votes takes effect, and that was Question 3, with 60,803 to 54,962 for Question 2. City elections move to even-numbered years, alongside state and federal races, starting in 2030. The next one is still in the spring: the <a href="https://www.lancaster.ne.gov/314/Election-Commissioner" rel="noopener">Election Commissioner</a> lists the city primary for April 6, 2027 and the general for May 4, 2027. The mayor and the four district council seats are elected then and again in 2030. The three at-large seats are elected in 2029 and again in 2032.</p>
<p>The tables above show the two kinds of electorate side by side. They do not say how any race would have come out on another date.</p>
<h2>The campus precinct</h2>
<p>One Lincoln precinct is left out of every table above because it has almost no houses: precinct 3 D, which votes at the Nebraska Union. About 7,400 people lived there at the 2020 census. Turnout there was {p1(campus['Nov 2022'][2])} in November 2022, {p1(campus['May 2023'][2])} in May 2023 ({campus['May 2023'][0]} of {campus['May 2023'][1]} registered voters), {p1(campus['Nov 2024'][2])} in November 2024, {p1(campus['May 2025'][2])} in May 2025 ({campus['May 2025'][0]} of {campus['May 2025'][1]}) and {p1(campus['Nov 2026'][2])} in November 2026. It was the lowest of any Lincoln precinct every time.</p>
<h2>City races beside the outside money</h2>
<p>In 2025, six candidates ran citywide for three council seats. The share columns are each candidate's share of all council votes cast in a precinct. The money columns are independent spending by outside groups for and against the candidate, from the <a href="campaign.html">campaign money paper</a>. The two sets of numbers are shown together. Nothing here shows that the spending moved votes.</p>
{council}
<p>The three winners ran strongest in lower-value precincts and the next two in higher-value precincts, the same pattern as party registration. The candidate with the most outside money, for and against, finished fifth. The filings do not say where any of that money was aimed, so it cannot be compared precinct by precinct.</p>
<p>In the 2023 mayor's race, outside groups reported $678,628 opposing Leirion Gaylor Baird and $75,001 supporting her, and $96,372 supporting Suzanne Geist and $9,188 opposing her. Gaylor Baird won, {n0(mayor['yes'])} to {n0(mayor['no'])}. Her share averaged {p1(mayor['quarters'][0])} in the lowest-value quarter of precincts and {p1(mayor['quarters'][3])} in the highest, and she carried {mayor['over']} of {mayor['n']} precincts. The <a href="campaign.html">campaign money paper</a> sets each campaign's spending beside the votes it got.</p>
<h2>Cautions that change how to read this</h2>
<ul>
<li><strong>Early votes.</strong> In the 2012 and 2016 files, early votes are reported for the county as a whole, 31,500 and 34,675 votes, and are not in any precinct. In the other six years there is no separate early line. So precinct shares in 2012 and 2016 leave out early voters, who leaned Democratic, and part of the shift toward 2020 is that difference in bookkeeping. The races for governor do not have this problem.</li>
<li><strong>Places, not people.</strong> A precinct with expensive homes voting one way does not mean owners of expensive homes vote that way.</li>
<li><strong>Today's values and registration, past votes.</strong> Home values are 2026 and registration is current. Both are set beside votes from as long as fifteen years ago.</li>
<li><strong>Precincts change.</strong> Results are matched to today's precincts by name. Lines were redrawn after the 2020 census, so some older results sit on slightly different ground. The general election tables use only the {T['panel']['n']} precincts with a result in all eight elections. That leaves out {196 - T['panel']['n']} others: precincts drawn since 2012, most of them in newer parts of the city, and four rural ones beyond the edge of the map.</li>
<li><strong>Few homes, no row.</strong> Precincts with fewer than 30 homes or 100 registered voters are left out. In Lincoln that is one precinct, 3 D on the university campus.</li>
<li><strong>Different races.</strong> A governor's race and a presidential race are different contests with different candidates.</li>
<li><strong>City elections are nonpartisan.</strong> The ballot for mayor and council shows no party. Where this paper sets those races beside party registration, it is comparing places.</li>
</ul>
<h2>What is missing, and why</h2>
<ul>
<li><strong>Posted results for 2023 and 2024.</strong> The Election Commissioner's pages for <a href="https://www.lancaster.ne.gov/1376/May-2-2023-Lincoln-City-General-Election" rel="noopener">May 2023</a> and <a href="https://www.lancaster.ne.gov/1476/November-5-2024-General-Election-Results" rel="noopener">November 2024</a> have totals and turnout, not results by precinct. The office sent the reports on request, so they are here.</li>
<li><strong>The older precinct files.</strong> The county's results site for 2019 and earlier turns away automated readers, so those reports were read in a web browser and only the averages were kept. The nine rows from 2011 to 2019 in the tables of city votes and statewide questions cannot be remade from the repository.</li>
<li><strong>Some statewide questions.</strong> The tables have every statewide question from 2024 and 2026 and a selection from earlier years. Amendment 1 of November 2022, which let cities and counties with an airport spend their own revenue to bring in airline service, is one that is not here.</li>
<li><strong>Turnout by age for other years.</strong> The county posts that report for some elections and not others.</li>
<li><strong>Where campaign mail and advertising went.</strong> The state does not collect it.</li>
<li><strong>Renters.</strong> This map has no public count of renters by precinct, so homes stand in for households.</li>
</ul>
<h2>Votes and outside money</h2>
<p>The <a href="campaign.html">campaign money paper</a> found $1,068,502 in independent spending on the 2023 and 2025 city races. It is tempting to ask whether the precincts that got the mail voted differently. The public record cannot answer that. The filings give a date, an amount, a candidate, support or oppose, and a short description such as mailing or advertising. They do not say which households, precincts or districts were targeted. That is a gap worth asking the state to close, and it belongs on the <a href="gaps.html">data gaps page</a>. The section on city races above is as far as the public record goes: spending for and against each candidate beside the result and the precinct pattern, shown together and nothing more.</p>
<h2>Method</h2>
<p>General elections: the top race each year, president or governor. Two-party share is Democratic votes divided by Democratic plus Republican votes. Correlations are Spearman rank correlations, unweighted, across precincts with at least 50 two-party votes. City votes: Lincoln precincts with at least 40 votes in the contest. Quarters are equal numbers of precincts, not of voters, and every average counts each precinct once. Homes are improved residential parcels with floor area on record, each assigned to the precinct containing a point inside it.</p>
<p>The 2023 and 2024 reports are PDF tables with the candidates' names turned on their side. A script reads them and checks every column against the report's own totals. The 2022, 2025 and 2026 reports were read in a web browser with a second script and checked the same way. The 2022 and 2025 figures were worked out twice, the second time from scratch, and agree to within 0.3 points. One script makes every table from 2022 on and every general election table, from files in the repository. The general elections use the same {T['panel']['n']} precincts in all eight years.</p>
<p>In the public tables, any contest with fewer than 10 ballots in a precinct is left out, and one precinct with fewer than 25 ballots is not listed at all.</p>
<p>The files and scripts: <a href="{REPO}/tree/main/tools/analysis/votes" rel="noopener">tools/analysis/votes</a> has the scripts, and <a href="{REPO}/tree/main/data_public" rel="noopener">data_public</a> has the tables: <code>precinct_results_2023_city_general.csv</code>, <code>precinct_results_2024_general.csv</code>, <code>precinct_votes_2012_2026.csv</code>, <code>turnout_by_age_2023_2024.csv</code> and <code>precinct_attributes.csv</code>. Corrections to this and the other papers are listed on the <a href="verification.html">verification page</a>.</p>
<h2>Sources</h2>
{sources}
<p>More papers are at <a href="reports.html">The STARCITY Papers</a>. The map is at <a href="index.html">starcitylincoln.org</a>.</p>
'''
CSS = '''.tw.nw td:first-child{white-space:nowrap}
.tw.nw th,.tw.nw td{padding-left:9px;padding-right:9px}
.tw tr.grp th{background:#fafbfc;color:#5c6270;font-size:.92em;padding-top:10px}
.cbox{margin:1.6em 0;break-inside:avoid;page-break-inside:avoid}
.cbox .ch{font-weight:600;color:#1a1d23;margin:0 0 .15em}
.cbox .ck,.cbox .ck2{color:#5c6270;font-size:.86rem;margin:0 0 .7em}
.cbox .ck2{display:flex;justify-content:space-between;gap:1em}
.cbox .ck2 span:last-child{text-align:right}
.cg{color:#5c6270;font-size:.84rem;margin:.55em 0 .1em}
.cr{display:grid;grid-template-columns:3.2em 1fr 4.8em;gap:.7em;align-items:center;font-size:.9rem;min-height:1.75em}
.cr>b{font-weight:600;color:#1a1d23;text-align:right;font-size:.86rem;white-space:nowrap}
.ct{position:relative;height:1.75em}
.ct i{position:absolute}
.ct .g{top:0;bottom:0;width:1px;background:#e3e7ec}
.ct .half{width:2px;margin-left:-.5px;background:#aab1bc}
.ct .ln{top:50%;height:2px;margin-top:-1px;background:#6b7280}
.dt{box-sizing:border-box;width:13px;height:13px;border-radius:50%;background:#2d3340;border:2.5px solid #2d3340}
.dt.o{background:#fff}
.ct .dt{top:50%;margin:-6.5px 0 0 -6.5px}
.dt.k{display:inline-block;vertical-align:-1px;margin:0 .15em 0 .7em}
.ck .dt.k:first-child,.ck .sw:first-child{margin-left:0}
.ax{min-height:1.2em}
.ax .ct{height:1.2em}
.ax em{position:absolute;transform:translateX(-50%);font-style:normal;color:#5c6270;font-size:.78rem}
.two{grid-template-columns:4.6em 1fr;padding:.3em 0}
.bar{display:flex;align-items:center;gap:.45em;height:1.25em}
.bar i{display:block;height:.95em;background:#2d3340;border:1px solid #2d3340;box-sizing:border-box}
.bar.l i{background:#d5dae1;border-color:#6b7280}
.bar em{font-style:normal;font-size:.84rem;color:#1a1d23}
.sw{display:inline-block;width:14px;height:11px;background:#2d3340;border:1px solid #2d3340;box-sizing:border-box;margin:0 .15em 0 .7em}
.sw.l{background:#d5dae1;border-color:#6b7280}
.dv{grid-template-columns:16em 1fr 3.4em;min-height:1.6em}
.dv u{text-decoration:none;color:#5c6270;font-size:.84rem;margin-right:.25em;font-variant-numeric:tabular-nums}
.cr>b{font-variant-numeric:tabular-nums}
.dv .ct{height:1.6em}
.dv .z{left:50%;top:0;bottom:0;width:1px;background:#6b7280}
.dv .b{top:.32em;bottom:.32em;background:#2d3340}
.dv .b.n{background:#d5dae1;outline:1px solid #6b7280;outline-offset:-1px}
@media screen and (max-width:620px){
 .dv{grid-template-columns:1fr 3.6em;gap:0 .6em;padding:.22em 0;font-size:.86rem}
 .dv>span{grid-area:1/1}
 .dv>b{grid-area:1/2}
 .dv .ct{grid-area:2/1/3/3;height:.95em}
 .dv .b{top:.12em;bottom:.12em}
 .cbox .ck2{font-size:.78rem}
}
'''
s = open(PAGE, encoding='utf-8').read()
s = re.sub(r'(?s)<main>.*</main>', lambda m: '<main>\n' + MAIN + '</main>', s)
s = re.sub(r'(?s)\.tw(\.nw td| tr\.grp).*?(?=</style>)', '', s).replace('</style>', CSS + '</style>', 1)
desc = 'Do precinct results in Lancaster County move with home value, housing age and registration? Eight general elections and thirty-one city votes, 2011 to 2026, set beside public records.'
s = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*', lambda m: m[1] + desc, s)
open(PAGE, 'w', encoding='utf-8').write(s)
text = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', re.sub(r'(?s)<style>.*?</style>', '', s)))
print('votes.html', len(s), 'bytes,', len(text.split()), 'words; long dashes:', s.count('\u2014') + s.count('\u2013') + s.count('&#8212;') + s.count('&#8211;'))
