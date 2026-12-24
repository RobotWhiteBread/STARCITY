"""Fills blanks.html from the numbers blanks.py works out, so the page and the script cannot drift apart.

    python blanks.py tables.json && python build_blanks_page.py tables.json

The head of the page and its styles are taken from votes.html; everything inside <main> is written here.
"""
import html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..', '..')
T = json.load(open(sys.argv[1]))
UPDATED = sys.argv[2] if len(sys.argv) > 2 else 'December 23, 2026'
REPO = 'https://github.com/RobotWhiteBread/STARCITY'
SHELL = open(os.path.join(ROOT, 'votes.html'), encoding='utf-8').read()
n0 = lambda x: f'{x:,.0f}'
p1 = lambda x: f'{x:.1f}%'
p0 = lambda x: f'{x:.0f}%'
p2 = lambda x: f'{x:.2f}%'
sg = lambda x: '0.00' if abs(x) < .005 else f'{x:.2f}'
esc = html.escape
WORDS = ('none', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten')


def table(head, rows, cls=''):
    h = ''.join(f'<th>{c}</th>' for c in head)
    b = ''.join('<tr' + (' class="grp"' if len(r) == 1 else '') + '>' + (f'<th colspan="{len(head)}">{r[0]}</th>' if len(r) == 1 else ''.join(f'<td>{c}</td>' for c in r)) + '</tr>' for r in rows)
    return f'<div class="tw{cls}"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


N = {x['contest']: x for x in T['nov2024']}
ALL, AC, LK, CO = T['nov2024_all'], T['across'], T['links'], T['counted']
M23 = {x['contest']: x for x in T['may2023']}
NAME24 = {'US President': 'President', 'US Senator 6 YR': 'US Senate, six-year seat', 'US Senator 2 YR': 'US Senate, two-year seat', 'Congress Dist. 1': 'US House, District 1',
          'Public Service Comm. Dist. 1': 'Public Service Commission, District 1', 'Southeast CC At Large': 'Southeast Community College board, at large',
          'Stormwater Management Bond': 'City stormwater bond', 'Initiative Measure 434': 'Initiative 434, limit abortion after the first trimester',
          'Referendum Measure 435': 'Referendum 435, private school scholarship law', 'Initiative Measure 436': 'Initiative 436, paid sick leave',
          'Initiative Measure 437': 'Initiative 437, make medical cannabis legal', 'Initiative Measure 438': 'Initiative 438, regulate medical cannabis',
          'Initiative Measure 439': 'Initiative 439, right to abortion until viability'}
NAME23 = {'For Mayor': 'Mayor', 'Airport Authority Director': 'Airport Authority, two seats'}
NAME23.update({f'City Council Member Dist {i}': f'City Council, District {i}' for i in range(1, 5)})
NAME23.update({f'Board of Education Dist {i}': f'Lincoln Board of Education, District {i}' for i in (2, 4, 6)})
pres, house, psc, college, bond = (N[c] for c in ('US President', 'Congress Dist. 1', 'Public Service Comm. Dist. 1', 'Southeast CC At Large', 'Stormwater Management Bond'))
mayor, air = M23['For Mayor'], M23['Airport Authority Director']
council23 = [M23[f'City Council Member Dist {i}'] for i in range(1, 5)]
school23 = [M23[f'Board of Education Dist {i}'] for i in (2, 4, 6)]
c25 = T['council2025']
tax25, house25 = CO['questions'][2], CO['questions'][3]
city26, state26 = CO['city2026'], CO['state2026']
avg = lambda es: sum(e['blank'] / e['ballots'] for e in es) * 100 / len(es)
MG = T['margins']
more = [m for m in MG if m['more']]
q6, q2 = next(m for m in MG if m['contest'].startswith('Question 6')), next(m for m in MG if m['contest'].startswith('Question 2'))
bondm, board2 = next(m for m in MG if m['contest'] == 'Stormwater Management Bond'), next(m for m in MG if m['contest'] == 'Commissioner Dist. 2')
Q = AC['quarters']
D = {(d['family'], d['names']): d for d in T['districts']}
BOARDS = ('University Board of Regents', 'Southeast Community College board, by district', 'Lower Platte South NRD board')
two_boards = [D[(f, 2)] for f in BOARDS]
one_name = [d for d in T['districts'] if d['names'] == 1]
one_low, one_high = min([d['low'] for d in one_name] + [psc['pct'], college['pct']]), max([d['high'] for d in one_name] + [psc['pct'], college['pct']])
abortion = [N['Initiative Measure 434'], N['Initiative Measure 439']]
other4 = [N[c] for c in ('Referendum Measure 435', 'Initiative Measure 436', 'Initiative Measure 437', 'Initiative Measure 438')]
skipped = ALL['contests'] - ALL['per_ballot']

# every sentence below that states a pattern is checked here first
assert psc['names'] == 1 and college['names'] == 1 and psc['party'] and not college['party'] and pres['pct'] < 2 and mayor['pct'] < 1
assert ALL['contests'] == 22 and 3.5 < skipped < 4.5 and 26 <= ALL['judges']['low'] and ALL['judges']['high'] < 30 and 39.5 < college['pct'] < 40.5
assert max(x['pct'] for x in abortion) < min(x['pct'] for x in other4) and ALL['questions']['high'] < ALL['judges']['low']
r24, r26 = bond['pct'] / ALL['questions']['avg'], avg(city26) / avg(state26)
assert 2 <= r26 <= 3 and 2 <= r24 <= 3 and min(e['pct'] for e in city26) > max(e['pct'] for e in state26) and tax25['pct'] < 7 and house25['pct'] < 7
assert [m['contest'] for m in more] == ['Stormwater Management Bond', 'Commissioner Dist. 2', q2['contest'], q6['contest']] and len(MG) == 19
assert max(Q['voted']) - min(Q['voted']) < 1 and Q['turnout'][3] - Q['turnout'][0] > 15 and all(Q['turnout'][i] < Q['turnout'][i + 1] for i in range(3))
assert abs(LK['voted_home']) < .2 and abs(LK['voted_democratic']) < .2 and abs(LK['voted_turnout']) < .2 and LK['turnout_home'] > .7 and LK['psc_democratic'] > .7
assert D[('County Board', 2)]['party'] and not any(d['party'] for d in T['districts'] if d['family'] != 'County Board')
assert D[('County Board', 2)]['high'] < 10 < D[('Legislature', 2)]['low'] and D[('Legislature', 2)]['high'] < 16 < D[('State Board of Education', 2)]['low'] < 25
assert min(d['low'] for d in two_boards) > 28 and max(d['high'] for d in two_boards) < 40.5 and one_low > 33 and one_high < 40.5
assert all(Q['psc'][i] > Q['psc'][i + 1] for i in range(3)) and all(Q['house'][i] > Q['house'][i + 1] for i in range(3)) and all(Q['judges'][i] <= Q['judges'][i + 1] for i in range(3))
assert LK['judges_home'] > .2 and LK['house_home'] < -.2 and LK['psc_home'] < -.2
assert all(AC['psc_by_democratic'][i] < AC['psc_by_democratic'][i + 1] for i in range(3))
assert c25['unused'] > c25['third_over_fourth'] and c25['names'] == 6 and len(T['short']) == 1 and T['short_by'] == 17 and 6 * T['short_by'] / city26[0]['ballots'] < .001
assert city26[2]['pct'] > city26[1]['pct'] and city26[4]['pct'] > city26[3]['pct'] and '(council)' in city26[2]['contest'] and '(council)' in city26[4]['contest'] and '(petition)' in city26[1]['contest']
assert ALL['bond_less'] == ALL['bond_under'] + ALL['bond_over'] and ALL['question_over'][1] < .2


def bar(label, pct, scale=2.0):
    return f'<div class="bl"><span>{label}</span><div class="bar"><i style="width:{pct * scale:.1f}%"></i><em>{p1(pct)}</em></div></div>'


CHART = (('President', pres['pct']), ('US Senate, six-year seat', N['US Senator 6 YR']['pct']), ('US Senate, two-year seat', N['US Senator 2 YR']['pct']), ('US House', house['pct']),
         ('Public Service Commission (one name)', psc['pct']), ('Nine judges, keep or not (average)', ALL['judges']['avg']),
         ('Community college board at large (one name)', college['pct']), ('City stormwater bond', bond['pct']), ('Six statewide questions (average)', ALL['questions']['avg']))
label = 'Share of Lincoln ballots that left each contest blank, November 2024. ' + ' '.join(f'{a}: {p1(b)}.' for a, b in CHART)
ballot_chart = (f'<figure class="cbox"><p class="ch">How much of the ballot was left blank, November 2024</p><p class="ck">Share of the {n0(ALL["ballots"])} ballots cast in Lincoln&#8217;s 175 precincts, in the order of the county&#8217;s report</p>'
                f'<div role="img" aria-label="{esc(label)}">{"".join(bar(a, b) for a, b in CHART)}</div><figcaption>A blank is a ballot on which nothing was marked in that contest. The rest of that ballot still counts.</figcaption></figure>')
jb = [N[c]['blank'] for c in N if c.startswith('Retain')]
t24 = table(['Contest', 'Names on the ballot', 'Ballots left blank', 'Share of ballots'],
            [[NAME24[c['contest']], c['names'], n0(c['blank']), p1(c['pct'])] for c in T['nov2024'] if c['contest'] in NAME24 and 'Measure' not in c['contest'] and 'Stormwater' not in c['contest'] and 'Southeast' not in c['contest']]
            + [['Nine judges, each a vote to keep or not', 'yes or no', f'{n0(min(jb))} to {n0(max(jb))}', f"{p1(ALL['judges']['low'])} to {p1(ALL['judges']['high'])}"],
               [NAME24['Southeast CC At Large'], college['names'], n0(college['blank']), p1(college['pct'])], [NAME24['Stormwater Management Bond'], 'for or against', n0(bond['blank']), p1(bond['pct'])]]
            + [[NAME24[c['contest']], 'for or against', n0(c['blank']), p1(c['pct'])] for c in T['nov2024'] if 'Measure' in c['contest']])
dist = table(['Race, November 2024', 'Party shown', 'Names', 'Races', 'Left blank'],
             [[d['family'], 'Yes' if d['party'] else 'No', WORDS[d['names']], d['contests'], p1(d['low']) if d['low'] == d['high'] else f"{p1(d['low'])} to {p1(d['high'])}"] for d in T['districts']])
t23 = table(['Contest, May 2023', 'Ballots', 'Left blank', 'Share'],
            [[NAME23[e['contest']], n0(e['ballots']), n0(e['blank']) if e['vote_for'] == 1 else f"{n0(e['blank'])} of {n0(e['ballots'] * e['vote_for'])} votes", p1(e['pct'])] for e in T['may2023']])
qrows = [['2022']] + [[e['contest'], 'State', n0(e['blank']), p1(e['pct'])] for e in CO['questions'][:2]]
qrows += [['2024']] + [[NAME24['Stormwater Management Bond'], 'City', n0(bond['blank']), p1(bond['pct'])]] + [[NAME24[c['contest']], 'State', n0(c['blank']), p1(c['pct'])] for c in T['nov2024'] if 'Measure' in c['contest']]
qrows += [['2025']] + [[e['contest'], 'City', n0(e['blank']), p1(e['pct'])] for e in CO['questions'][2:]]
qrows += [['2026']] + [[e['contest'], 'City', n0(e['blank']), p1(e['pct'])] for e in city26] + [[e['contest'], 'State', n0(e['blank']), p1(e['pct'])] for e in state26]
assert sum(1 for r in qrows if len(r) > 1) == 21
questions = table(['Question', 'City or state', 'Ballots left blank, Lincoln precincts', 'Share of ballots'], qrows)
MNAME = dict(NAME23, **{'Stormwater Management Bond': 'City stormwater bond', 'Commissioner Dist. 2': 'County Board, District 2', 'Commissioner Dist. 4': 'County Board, District 4'})
mrows, year = [], None
for m in MG:
    if m['year'] != year:
        year = m['year']
        mrows.append([year])
    mrows.append([MNAME.get(m['contest'], m['contest']), n0(m['blank']), n0(m['margin']), '<strong>Yes</strong>' if m['more'] else 'No'])
margins = table(['Contest', 'Ballots left blank', 'Margin', 'More blanks than the margin'], mrows)
usd = lambda x: '$' + n0(x)
qhead = ['Quarter of precincts by home value', 'Lowest', 'Second', 'Third', 'Highest']
across = table(qhead, [['<strong>Turnout, November 2024</strong>'] + [p1(x) for x in Q['turnout']], ['<strong>Share of the 22 contests voted</strong>'] + [p1(x) for x in Q['voted']], ['Left blank, November 2024'],
                       ['President'] + [p1(x) for x in Q['president']], ['US House'] + [p1(x) for x in Q['house']], ['Public Service Commission, one name'] + [p1(x) for x in Q['psc']],
                       ['Nine judges, average'] + [p1(x) for x in Q['judges']], ['Community college board at large, one name'] + [p1(x) for x in Q['college']], ['City stormwater bond'] + [p1(x) for x in Q['bond']],
                       ['Six statewide questions, average'] + [p1(x) for x in Q['questions']], ['Other elections'], ['Six city questions of 2026, average'] + [p1(x) for x in Q['city26']],
                       ['Airport Authority 2023, votes not used'] + [p1(x) for x in Q['airport']]], ' nw')
# links are taken as the votes paper has them, so no address is typed twice
URL = {k: f'https://www.lancaster.ne.gov/{v}' for k, v in (('2022', '1350/November-8-2022-General-Election-Results'), ('2025', '1512/May-6-2025-Lincoln-City-General-Election'),
                                                         ('2026', '1564/November-3-2026-General-Election-Results'), ('office', '314/Election-Commissioner'))}
assert all(u in SHELL for u in URL.values())
guide = re.search(r'<tr><td>What the November 2026 questions do</td><td>(.*?)</td>', SHELL).group(1)
sources = table(['What', 'Source', 'Checked against'], [
    ['May 2023', 'Lancaster County Election Commissioner, Results by Precinct, stamped official. Released December 23, 2026 after a records request; not posted on the county&#8217;s site', 'Every column adds up to the report&#8217;s own totals, and a second reading of the file with a different program gives the same numbers'],
    ['November 2024', 'The same, stamped official final. Released December 23, 2026; not posted', 'The same two checks. The federal races and all six statewide measures match the certified canvass exactly'],
    ['November 2022', f'Lancaster County Election Commissioner, <a href="{URL["2022"]}" rel="noopener">Precinct by Precinct Results</a>, dated November 28, 2022 and labeled unofficial', 'Totals for both initiatives match the certified canvass exactly'],
    ['April and May 2025', f'Lancaster County Election Commissioner, <a href="{URL["2025"]}" rel="noopener">Official Final Precinct Results</a>', 'Sums match the county&#8217;s official totals'],
    ['November 2026', f'Lancaster County Election Commissioner, <a href="{URL["2026"]}" rel="noopener">Official Final Precinct Results</a>, dated December 7, 2026', 'Sums match the county&#8217;s official final report'],
    ['What the November 2026 questions do', guide, ''],
    ['Parcels, values and precinct lines', 'Lancaster County Assessor and Election Commissioner, through City of Lincoln and Lancaster County GIS', ''],
    ['Sample ballots and election dates', f'<a href="{URL["office"]}" rel="noopener">Lancaster County Election Commissioner</a>', '']])

MAIN = f'''<h1>What Lincoln Leaves Blank</h1>
<p class="sub">The contests voters skip, 2022 to 2026 &#183; {UPDATED}</p>
<p><em>Published {UPDATED} by STARCITY, starcitylincoln.org. It covers six elections from November 2022 to November 2026.</em></p>
<h2>Summary</h2>
<p>A voter does not have to mark every contest on a ballot. Two county election reports count, precinct by precinct, how many ballots left each contest blank. For four other elections the count can be worked out from the ballots cast. This paper adds them up for Lincoln. It describes ballots. It cannot say why anyone left a contest blank, and leaving one blank is a voter&#8217;s choice to make, not a mistake.</p>
<ol>
<li><strong>Almost everyone votes at the top.</strong> In November 2024, {p1(pres['pct'])} of Lincoln ballots were blank for president. In May 2023, {n0(mayor['blank'])} of {n0(mayor['ballots'])} were blank for mayor.</li>
<li><strong>The average ballot skips about four contests.</strong> Every Lincoln ballot in November 2024 carried the same {ALL['contests']} contests. The average ballot voted in {ALL['per_ballot']:.0f} of them.</li>
<li><strong>Judges and boards are left blank far more than ballot questions.</strong> Each of nine judges was left blank on {p0(ALL['judges']['low'])} to {p0(ALL['judges']['high'])} of ballots. The six statewide questions were left blank on {p0(ALL['questions']['low'])} to {p0(ALL['questions']['high'])}.</li>
<li><strong>One name on the ballot, or no party beside the names, goes with more blanks.</strong> Races with one candidate were left blank on {p0(one_low)} to {p0(one_high)} of ballots. Races with two were left blank on {p0(D[('County Board', 2)]['low'])} to {p0(D[('County Board', 2)]['high'])} for the County Board, where the county&#8217;s report shows a party beside each name, and on {p0(D[('Legislature', 2)]['low'])} to {p0(D[('Legislature', 2)]['high'])} for the Legislature, where it does not.</li>
<li><strong>On long November ballots, city questions are left blank more often than statewide ones.</strong> In 2024 the city&#8217;s stormwater bond was blank on {p1(bond['pct'])} of ballots and the six statewide questions on {p1(ALL['questions']['avg'])} on average. In 2026 the six city questions ran from {p1(min(e['pct'] for e in city26))} to {p1(max(e['pct'] for e in city26))} and the four statewide ones from {p1(min(e['pct'] for e in state26))} to {p1(max(e['pct'] for e in state26))}.</li>
<li><strong>Blanks can outnumber the margin.</strong> The 2024 stormwater bond passed by {n0(bondm['margin'])} votes, and {n0(bondm['blank'])} ballots left it blank. In 2026, Question 6 failed by {n0(q6['margin'])} votes, and {n0(q6['blank'])} ballots left it blank.</li>
<li><strong>Unlike turnout, it does not follow home value.</strong> Turnout in November 2024 averaged {p0(Q['turnout'][0])} in the lowest-value quarter of precincts and {p0(Q['turnout'][3])} in the highest. The average ballot voted in {p0(min(Q['voted']))} to {p0(max(Q['voted']))} of the contests in all four.</li>
</ol>
<h2>Down the ballot, November 2024</h2>
<p>Every ballot cast in Lincoln&#8217;s 175 precincts in November 2024 carried these {ALL['contests']} contests. Races that differ by district are in the next section.</p>
{ballot_chart}
<p>Of {n0(ALL['possible'])} votes that could have been cast in these contests, {n0(ALL['blank'])} were left blank: {p1(100 - ALL['voted'])}. The report has a line of its own called Ballots Cast - Blank, which this paper takes to mean ballots with nothing marked at all. It shows {ALL['wholly_blank']} in these precincts.</p>
<p>Blanks do not simply pile up toward the end of the list. The six statewide questions come last in the county&#8217;s report and were left blank far less often than the judges and boards before them. Of the six, the two on abortion were left blank least, {p1(min(x['pct'] for x in abortion))} and {p1(max(x['pct'] for x in abortion))}. The other four ran from {p1(min(x['pct'] for x in other4))} to {p1(max(x['pct'] for x in other4))}.</p>
{t24}
<h2>A party beside the name, and one name or two</h2>
<p>Races that differ by district cannot be added up for the whole city. These rows cover every precinct in Lancaster County where each race was on the ballot. The county&#8217;s report shows a party beside the names for the County Board, as it does for president, Congress and the Public Service Commission. It shows none for the other races here.</p>
{dist}
<p>Where a party is shown and two candidates ran, as for the County Board, {p0(D[('County Board', 2)]['low'])} to {p0(D[('County Board', 2)]['high'])} of ballots left the race blank. In two-candidate races for the Legislature, where no party is shown, {p0(D[('Legislature', 2)]['low'])} to {p0(D[('Legislature', 2)]['high'])} did. For the State Board of Education it was {p0(D[('State Board of Education', 2)]['low'])}. These races cover different districts and sit at different places on the ballot, so this is a description and not a test.</p>
<p>For the Board of Regents, the community college board and the natural resources district, {p0(min(d['low'] for d in two_boards))} to {p0(max(d['high'] for d in two_boards))} of ballots left a two-candidate race blank. That is about the same as races with one name on the ballot, which ran from {p0(one_low)} to {p0(one_high)}, the two citywide ones included.</p>
<h2>City elections</h2>
<p>May 2023 was a mayor&#8217;s election, and nearly every ballot had a vote for mayor. The council and school board races on the same ballot, one per district, were left blank on {p1(min(e['pct'] for e in council23 + school23))} to {p1(max(e['pct'] for e in council23 + school23))} of ballots.</p>
{t23}
<p>For the Airport Authority, voters could choose two of {WORDS[air['names']]} candidates. They used {air['used']:.2f} of their two votes on average.</p>
<p>In May 2025, voters could choose three of {WORDS[c25['names']]} candidates for the at-large council seats. They used {c25['used']:.2f} of their three votes on average, so {n0(c25['unused'])} of the {n0(3 * c25['ballots'])} votes they could have cast went unused. For scale, {n0(c25['third_over_fourth'])} votes separated third place, which won the last seat, from fourth.</p>
<h2>City questions beside statewide ones</h2>
<p>These are the 21 questions in the tables of the <a href="votes.html">votes paper</a>, counted here on ballots cast in Lincoln&#8217;s 175 precincts.</p>
{questions}
<p>In 2025 the two city questions were on spring city ballots, which are short, and few voters left them blank: {p1(tax25['pct'])} and {p1(house25['pct'])}. On the long November ballots of 2024 and 2026, city questions were left blank two to three times as often as the statewide questions beside them.</p>
<p>In 2026 two changes each came in two versions, one from a petition and one from the City Council. Both times the council&#8217;s version, which has the higher number, was left blank more often.</p>
<h2>Blanks beside the margin</h2>
<p>A blank belongs to neither side, and nothing here says how those voters would have voted. This table is only about scale. It lists the city and county contests in this paper&#8217;s tables that have two sides. The margin is the gap between the top two candidates, or between For and Against.</p>
{margins}
<p>In {WORDS[len(more)]} of these {len(MG)} contests, more ballots were blank than the margin between the two sides: the 2024 stormwater bond, the 2024 race for County Board District 2 ({n0(board2['blank'])} blank, a margin of {n0(board2['margin'])}), and Questions 2 and 6 of 2026. Question 2 passed, but the council&#8217;s version of the same change got more yes votes and is the one that takes effect.</p>
<h2>Across town</h2>
<p>Lincoln&#8217;s precincts sorted into four equal groups by the median assessed value of their homes, as in the votes paper. Median values run from {usd(AC['ranges'][0][0])} to {usd(AC['ranges'][0][1])} in the lowest quarter and from {usd(AC['ranges'][3][0])} to {usd(AC['ranges'][3][1])} in the highest. Figures are averages across the precincts in each group.</p>
{across}
<p>Turnout in November 2024 climbed {Q['turnout'][3] - Q['turnout'][0]:.0f} points from the lowest-value quarter to the highest. The share of the ballot that voters used barely moved. Precinct by precinct it ran from {p0(AC['low'])} to {p0(AC['high'])}, with half of the precincts between {p1(AC['middle'][0])} and {p1(AC['middle'][1])}. Its rank correlation with home value is {sg(LK['voted_home'])}, where turnout&#8217;s is {sg(LK['turnout_home'])}. It does not follow party registration ({sg(LK['voted_democratic'])}) or turnout ({sg(LK['voted_turnout'])}) either.</p>
<p>Single contests lean a little each way. Judges were left blank more often in higher-value precincts. The House race and the one-name race for the Public Service Commission were left blank more often in lower-value ones.</p>
<p>The clearest pattern is about party, not home value. The only candidate for the Public Service Commission was listed as a Republican. In the quarter of precincts with the smallest share of registered Democrats, {p1(AC['psc_by_democratic'][0])} of ballots left that race blank on average. In the quarter with the largest share, {p1(AC['psc_by_democratic'][3])} did (rank correlation {sg(LK['psc_democratic'])}). That describes precincts. It does not show how any group of voters marked their ballots.</p>
<h2>What a blank is</h2>
<ul>
<li><strong>The county calls it an undervote.</strong> The voter marked no choice in a contest, or fewer choices than allowed. Everything else on that ballot still counts.</li>
<li><strong>It is not an error.</strong> A voter may not know the candidates, may not want any of them, may see one name and no choice, or may have no view on a question. No record says which.</li>
<li><strong>Too many marks are counted apart.</strong> A ballot marked for more choices than allowed is an overvote, and no vote on it counts in that contest. There were {n0(ALL['over'])} across the {ALL['contests']} contests of November 2024, {n0(pres['over'])} of them for president.</li>
<li><strong>The pattern has a name.</strong> Election researchers call it roll-off: fewer votes in contests lower on a ballot than at the top.</li>
<li><strong>It describes ballots, not people.</strong> Nothing here can be traced to a voter.</li>
</ul>
<h2>What is missing, and why</h2>
<ul>
<li><strong>The county&#8217;s own count for 2022, 2025 and 2026.</strong> For those elections this project read the posted reports for ballots cast and votes only. A blank there is ballots cast less counted votes, which also takes in overvotes. On the seven ballot questions of November 2024, overvotes were {p2(ALL['question_over'][0])} to {p2(ALL['question_over'][1])} of ballots.</li>
<li><strong>The order on the ballot.</strong> The tables follow the order of the county&#8217;s report, which may not be the order on the ballot. Sample ballots are not in the repository.</li>
<li><strong>Early votes and election day.</strong> The reports do not separate them.</li>
<li><strong>Other races in 2025 and 2026.</strong> The posted reports were read only for the contests in the votes paper. School board races in 2025 and district races in 2026 are not here.</li>
<li><strong>Precinct {T['short_name'][0]} in 2026.</strong> Its counted votes on three statewide questions come to more than its ballots cast, by as many as {T['short_by']}, in the county&#8217;s report as this project read it. That has not been explained. It is one precinct of 175 and moves no citywide figure by a tenth of a point.</li>
<li><strong>Why.</strong> No public record says why a contest was left blank.</li>
</ul>
<h2>Method</h2>
<p>For May 2023 and November 2024, a blank is an undervote as the county&#8217;s Results by Precinct report counts it, and the share is undervotes divided by undervotes, overvotes and counted votes together. Lincoln means the 175 city precincts. The {ALL['contests']} contests are the ones whose votes, undervotes and overvotes add up to the ballots cast in every one of those precincts.</p>
<p>For 2022, 2025 and 2026, a blank is ballots cast less counted votes in the same precincts. On the 2024 stormwater bond, where both counts can be had, ballots less counted votes come to {n0(ALL['bond_less'])}, and the report counts {n0(ALL['bond_under'])} undervotes and {n0(ALL['bond_over'])} overvotes. The bond also shows that every ballot in those precincts carries the city&#8217;s questions: its votes, undervotes and overvotes add up to the ballots cast in all 175.</p>
<p>Quarters are equal numbers of precincts, not of voters, and every average counts each precinct once: {AC['n']} precincts with a median home value and at least 40 ballots. Correlations are Spearman rank correlations across those precincts. A party counts as shown where the county&#8217;s report prints one before each candidate&#8217;s name. The public tables do not say how many choices a contest allowed. For the contests used here the script works it out as the votes that could have been cast for each ballot cast, in precincts that lie wholly inside the contest&#8217;s district.</p>
<p>The files and scripts: <a href="{REPO}/tree/main/tools/analysis/votes" rel="noopener">tools/analysis/votes</a> has <code>blanks.py</code>, and <a href="{REPO}/tree/main/data_public" rel="noopener">data_public</a> has the tables it reads: <code>precinct_results_2023_city_general.csv</code>, <code>precinct_results_2024_general.csv</code>, <code>precinct_votes_2012_2026.csv</code> and <code>precinct_attributes.csv</code>. Every figure here was worked out a second time with separate code, starting from the county&#8217;s reports. Corrections to this and the other papers are listed on the <a href="verification.html">verification page</a>.</p>
<h2>Sources</h2>
{sources}
<p>More papers are at <a href="reports.html">The STARCITY Papers</a>. The map is at <a href="index.html">starcitylincoln.org</a>.</p>
'''
CSS = '''.bl{display:grid;grid-template-columns:minmax(9em,44%) 1fr;gap:.8em;align-items:center;font-size:.9rem;padding:.22em 0}
@media screen and (max-width:620px){.bl{grid-template-columns:1fr;gap:0;padding:.38em 0}
 .tw table{min-width:0;font-size:.8rem}
 .tw th,.tw td{padding:7px 6px}
 .tw.nw td:first-child{white-space:normal}}
'''
s = re.sub(r'(?s)<main>.*</main>', lambda m: '<main>\n' + MAIN + '</main>', SHELL)
s = s.replace('</style>', CSS + '</style>', 1)
title = 'What Lincoln Leaves Blank'
desc = 'How often Lincoln voters leave a contest blank: 1 ballot in 100 for president, 4 in 10 for a community college board seat. By contest and across town, 2022 to 2026, from the county&#8217;s own election reports.'
s = re.sub(r'<title>[^<]*</title>', lambda m: f'<title>{title} · STARCITY</title>', s, count=1)
s = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*', lambda m: m[1] + desc, s)
s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m[1] + title, s)
s = s.replace('https://starcitylincoln.org/votes.html', 'https://starcitylincoln.org/blanks.html')
assert s.count('https://starcitylincoln.org/blanks.html') == 2 and 'Votes and the Ground' not in s and s.count(desc) == 2
open(os.path.join(ROOT, 'blanks.html'), 'w', encoding='utf-8').write(s)
text = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', re.sub(r'(?s)<style>.*?</style>', '', s)))
print('blanks.html', len(s), 'bytes,', len(text.split()), 'words; long dashes:', s.count('\u2014') + s.count('\u2013') + s.count('&#8212;') + s.count('&#8211;'))
