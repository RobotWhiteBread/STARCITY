"""Who paid for Lincoln's city campaigns. Reads the Nebraska Accountability and Disclosure Commission bulk
extracts (Contributions and Loans, Expenditures, 2022 to 2026) and writes campaign.html and
data_public/city_campaign_money_2023_2025.csv.
Usage: python3 build_campaign.py <folder with the *_ContributionLoanExtract.csv and *_ExpenditureExtract.csv files> <repo root>
Every candidate and every group gets the same tables. Names appear exactly as the state publishes them.
Votes come from data_public: the 2023 report's own totals, and the 2025 council votes added up over precincts."""
import csv,glob,collections,datetime,re,sys,html,os
csv.field_size_limit(10**9)
D,ROOT=sys.argv[1],sys.argv[2]
JK='Jurisdiction - Office - District or Ballot Description'
# A few records in the state's files have a stray quote mark inside a name or an address. Python's csv module keeps them, with the
# amount, date and type intact; a stricter reader (pandas, for one) drops 21 records, three of them receipts to a committee in these races.
def load(pat,idk):
    seen=set();out=[]
    for f in sorted(glob.glob(os.path.join(D,pat))):
        for r in csv.DictReader(open(f,encoding='utf-8-sig',errors='replace')):
            if r[idk] in seen: continue
            seen.add(r[idk]);out.append(r)
    return out
E=load('*ExpenditureExtract.csv','Expenditure ID');C=load('*ContributionLoanExtract.csv','Receipt ID')
norm=lambda s:re.sub(r'[^A-Z ]','',s.upper()).strip()
num=lambda s:float(s or 0)
city=lambda r:re.match(r'LINCOLN - (MAYOR|CITY COUNCIL)',r[JK].upper().strip())
T=lambda s:' '.join(w if w in('PAC','LLC','INC','II','III') else w.capitalize() for w in s.split())
money=lambda v:'$'+format(int(round(v)),',')
X=[r for r in E if city(r) and r['Expenditure Transaction Type']=='Independent Expenditure']
def kind(d):
    d=d.upper()
    return 'Mail and printing' if re.search(r'MAIL|POSTAGE|POSTCARD|PRINT',d) else 'TV, radio and digital ads' if re.search(r'\bTV\b|TELEVIS|RADIO|DIGITAL|CABLE|STREAMING',d) else 'Advertising, kind not stated' if re.search(r'ADVERT|\bADS?\b|MEDIA',d) else 'Other or not described'
race=lambda r:('Mayor' if 'MAYOR' in r[JK].upper() else 'City Council, '+('at large' if 'AT LARGE' in r[JK].upper() else 'District '+r[JK].strip()[-1]))
yr=lambda r:r['Expenditure Date'][-4:]
tot=sum(num(r['Expenditure Amount']) for r in X)
byk=collections.Counter();
# When a filed item is changed, the state's file keeps the first entry, adds a negative entry that takes it back out, and adds the
# corrected one. The negative entry has no description of its own, so it is sorted with the entry it cancels.
PAYEE='Payee or Recipient or In-Kind Contributor Name';offset=lambda r:'OFFSET DUE TO' in r['Description'].upper()
def kindof(r):
    if not offset(r): return kind(r['Description'])
    o=[q for q in X if not offset(q) and all(q[k]==r[k] for k in ('Filer Name','Expenditure Date',PAYEE)) and abs(num(q['Expenditure Amount'])+num(r['Expenditure Amount']))<.005]
    assert o,r['Expenditure ID'];return kind(sorted(o,key=lambda q:q['Amended']!='Y')[0]['Description'])
for r in X: byk[kindof(r)]+=num(r['Expenditure Amount'])
assert abs(sum(byk.values())-tot)<.01 and all(v>0 for v in byk.values())
grp=collections.defaultdict(list)
for r in X: grp[r['Filer Name']].append(r)
G=sorted(grp.items(),key=lambda q:-sum(num(r['Expenditure Amount']) for r in q[1]))
esc=html.escape
# table 1: each group, each candidate, support or oppose
rows1=[]
for g,rs in G:
    c=collections.Counter()
    for r in rs: c[(yr(r),race(r),T(norm(r['Candidate Name or Ballot Issue'])),r['Support Or Oppose'].capitalize())]+=num(r['Expenditure Amount'])
    for (y,rc,cn,so),v in sorted(c.items(),key=lambda q:-q[1]): rows1.append((T(g),y,rc,cn,so,v))
# chart: plain page elements, so the names stay readable on a phone
top9=G[:9];mx=max(sum(num(r['Expenditure Amount']) for r in rs) for g,rs in top9);so=lambda rs,k:sum(num(r['Expenditure Amount']) for r in rs if r['Support Or Oppose'].upper()==k)
key=lambda c,t:f'<span style="display:inline-flex;align-items:center;gap:6px;margin-right:18px"><i style="display:inline-block;width:13px;height:13px;background:{c}"></i>{t}</span>'
bar=lambda a,b:f'<i style="display:block;height:18px;background:#2b7bba;width:{a:.1f}%"></i><i style="display:block;height:18px;background:#d9822b;width:{b:.1f}%;margin-left:-8px"></i>'
gchart='<div role="img" aria-label="Outside spending in Lincoln city races by group. '+' '.join(f'{T(g)}: {money(so(rs,"SUPPORT"))} to support, {money(so(rs,"OPPOSE"))} to oppose.' for g,rs in top9).replace('"','')+'" style="margin:1.2em 0"><p style="margin:0 0 8px;font-size:.92em">'+key('#2b7bba','spent to support a candidate')+key('#d9822b','spent to oppose')+'</p>'+''.join(f'<div style="display:grid;grid-template-columns:minmax(118px,34%) 1fr;gap:10px;align-items:center;margin:7px 0;line-height:1.3"><span>{esc(T(g))}</span><span style="display:flex;align-items:center;gap:8px">{bar(so(rs,"SUPPORT")/mx*74,so(rs,"OPPOSE")/mx*74)}<b>{money(so(rs,"SUPPORT")+so(rs,"OPPOSE"))}</b></span></div>' for g,rs in top9)+'</div>'
# table 2: who funded each group
def who(r):
    n=(r['First Name']+' '+r['Contributor or Source Name (Individual Last Name)']).strip()
    if 'EACH $250 OR LESS' in n.upper(): return ('Donors of $250 or less, not named in the filing','')
    return (T(n),(T(r['City'])+', '+r['State'].upper()).strip(', '))
sec2=[]
for g,rs in G:
    rec=[r for r in C if r['Filer Name']==g and r['Receipt Transaction/Contribution Type']!='Pledge']
    sp=sum(num(r['Expenditure Amount']) for r in rs)
    if not rec:
        sec2.append(f'<h3>{esc(T(g))}</h3><p>Spent {money(sp)} in these races. <strong>The record stops here.</strong> These files hold no list of who funded this filer. It reported its spending as a business or organization, which files what it spent and not who gave to it.</p>');continue
    t=sum(num(r['Receipt Amount']) for r in rec);c=collections.Counter()
    for r in rec: c[who(r)+(r['Contributor or Transaction Source Type'].split(' (')[0],)]+=num(r['Receipt Amount'])
    ys=sorted(set(r['Receipt Date'][-4:] for r in rec))
    sec2.append(f'<h3>{esc(T(g))}</h3><p>Spent {money(sp)} in these races. Its filings list {money(t)} in receipts dated {ys[0]} to {ys[-1]}, for everything it does statewide, not only Lincoln. Its largest sources:</p><div class="tw"><table><thead><tr><th>Source</th><th>Type</th><th>From</th><th>Amount</th></tr></thead><tbody>'+''.join(f'<tr><td>{esc(n)}</td><td>{esc(ty)}</td><td>{esc(pl)}</td><td>{money(v)}</td></tr>' for (n,pl,ty),v in c.most_common(6))+'</tbody></table></div>')
# ---- the candidates' own committees, one race at a time. A committee can live through several races, so only the two years
# ending June 30 after the election count toward a race. Committees were matched to candidates by hand from the state's own
# candidate names; these are everyone on the May 2023 and May 2025 general election ballots.
RACES=[('Mayor, 2023',2023,1,[('Leirion Gaylor Baird','LEIRION FOR LINCOLN MAYOR','GAYLOR BAIRD'),('Suzanne Geist','SUZANNE GEIST FOR MAYOR','GEIST')]),
 ('Council District 1, 2023',2023,1,[('James Michael Bowers','BOWERS FOR LINCOLN','BOWERS'),('Taylor Wyatt','WYATT FOR NEBRASKA','WYATT')]),
 ('Council District 2, 2023',2023,1,[('Tom Duden','TOM DUDEN FOR LINCOLN','DUDEN'),('Bailey Feit','BAILEY FEIT FOR CITY COUNCIL','FEIT')]),
 ('Council District 3, 2023',2023,1,[('Justin P. Carlson','CARLSON FOR CITY COUNCIL','CARLSON'),('Elina Newman','ELINA NEWMAN FOR CITY COUNCIL','NEWMAN')]),
 ('Council District 4, 2023',2023,1,[('Brodey B. Weber','VOTE WEBER','WEBER'),('Wayne Reinwald','REINWALD FOR CITY COUNCIL','REINWALD')]),
 ('Council at large, 2025',2025,3,[('Sandra J. Washington','WASHINGTON FOR LINCOLN','WASHINGTON'),('Tom Beckius','TOM BECKIUS FOR CITY COUNCIL','BECKIUS'),('Bennie Shobe','BENNIE SHOBE FOR LINCOLN CITY COUNCIL','SHOBE'),
   ('Stan Parker','STAN FOR LINCOLN','PARKER'),('Jerry Shoecraft','CITIZENS FOR SHOECRAFT','SHOECRAFT'),('Maher Aurang Zeb',None,'ZEB')])]
day=lambda t:datetime.datetime.strptime(t,'%m/%d/%Y').date()
inrace=lambda t,y:datetime.date(y-2,7,1)<=day(t)<=datetime.date(y,6,30)
PUB=os.path.join(ROOT,'data_public')
V23={r['choice']:int(r['votes']) for r in csv.DictReader(open(os.path.join(PUB,'precinct_results_2023_city_general.csv'),encoding='utf-8')) if r['precinct']=='Totals' and (r['contest']=='For Mayor' or r['contest'].startswith('City Council Member'))}
P25=list(csv.DictReader(open(os.path.join(PUB,'precinct_votes_2012_2026.csv'),encoding='utf-8')))
V25={k:sum(int(float(r['2025may_council_'+k] or 0)) for r in P25) for k in ('washington','beckius','shobe','parker','shoecraft','zeb')}
ballots25=sum(int(float(r['2025may_ballots'] or 0)) for r in P25 if r['2025may_council_washington'])
# What counts as spending: what the committee paid for, and goods and services given to it. Left out, because the money is already
# counted or was not for the campaign: a vendor's own payments, bills and loans being repaid, office costs, gifts to charity and
# bookkeeping entries. Every row is added up as filed, the negative entries included, so a changed item counts once.
SPEND=('Campaign Expense','In-Kind Contribution (Exp)')
def spent(f,y):
    c=collections.Counter()
    for r in E:
        if r['Filer Name']==f and r['Expenditure Transaction Type'] in SPEND and inrace(r['Expenditure Date'],y): c['paid' if r['Expenditure Transaction Type']=='Campaign Expense' else 'given']+=num(r['Expenditure Amount'])
    return c
# An item can be on file twice: an outside group reports spending for a candidate, and the candidate's committee reports the same
# amount, within a week, as a service given to it. It is counted once in the per-vote figures, in the committee's column.
def both(f,tag,y):
    given=collections.Counter();out=[]
    for r in E:
        if r['Filer Name']==f and r['Expenditure Transaction Type']=='In-Kind Contribution (Exp)': given[r['Expenditure Date']+'|'+r[PAYEE]]+=num(r['Expenditure Amount'])
    for r in X:
        if tag in norm(r['Candidate Name or Ballot Issue']) and r['Support Or Oppose'].upper()=='SUPPORT' and inrace(r['Expenditure Date'],y):
            hit=[k for k,v in given.items() if abs(v-num(r['Expenditure Amount']))<.005 and abs((day(k[:10])-day(r['Expenditure Date'])).days)<=7]
            if hit: out.append((r,hit[0][:10]))
    return out
# The same amount to the same payee more than once on one day, $5,000 or more, with changed items taken back out
def repeats(f,y):
    c=collections.Counter()
    for r in E:
        if r['Filer Name']==f and r['Expenditure Transaction Type'] in SPEND and inrace(r['Expenditure Date'],y):
            a=num(r['Expenditure Amount']);c[(r[PAYEE],r['Expenditure Date'],abs(a))]+=1 if a>0 else -1
    return [(k[2],n) for k,n in c.items() if n>1 and k[2]>=5000]
def outside(tag,y):
    c=collections.Counter()
    for r in X:
        if tag in norm(r['Candidate Name or Ballot Issue']) and inrace(r['Expenditure Date'],y): c[r['Support Or Oppose'].upper()]+=num(r['Expenditure Amount'])
    return c['SUPPORT'],c['OPPOSE']
def raised(f,y):
    rec=[r for r in C if r['Filer Name']==f and r['Receipt Transaction/Contribution Type']!='Pledge'];b=collections.Counter()
    for r in rec:
        a=num(r['Receipt Amount'])
        if not inrace(r['Receipt Date'],y): b['other']+=a;continue
        n=(r['First Name']+r['Contributor or Source Name (Individual Last Name)']).upper();s=r['Contributor or Transaction Source Type'];b['t']+=a
        b['small' if 'EACH $250 OR LESS' in n else 'ind' if s=='Individual' else 'self' if s.startswith('Self') else 'biz' if s.startswith('Business') else 'pol']+=a
        st=r['State'].upper().strip('. ')
        b['g_none' if ('EACH $250 OR LESS' in n or not st) else 'g_lnk' if st=='NE' and r['Zip'][:3]=='685' else 'g_ne' if st=='NE' else 'g_out']+=a
    return b
R=[]
for name,y,seats,L in RACES:
    q=[]
    for cn,f,tag in L:
        v=V23[cn] if y==2023 else V25[tag.lower()];sp=spent(f,y) if f else collections.Counter();fo,ag=outside(tag,y)
        tw=both(f,tag,y) if f else [];rp=repeats(f,y) if f else []
        q.append(dict(race=name,year=y,name=cn,committee=T(f) if f else '',votes=v,paid=sp['paid'],given=sp['given'],own=sp['paid']+sp['given'],fo=fo,ag=ag,both=sum(num(r['Expenditure Amount']) for r,_ in tw),bothrows=tw,rep=rp,rec=raised(f,y) if f else None))
    q.sort(key=lambda c:-c['votes'])
    for i,c in enumerate(q):
        c['won']=i<seats;c['help']=c['fo']-c['both']+(q[1-i]['ag'] if len(q)==2 else 0)
    R.append(dict(name=name,year=y,seats=seats,c=q,money=sum(c['own']+c['fo']+c['ag']-c['both'] for c in q),votes=sum(c['votes'] for c in q)))
M=R[0];mb,mg=M['c'];big=R[-1];pv=lambda a,b:f'${a/b:,.2f}';pd=lambda a,b:f'${a/b:,.0f}'
assert all(c['fo']+c['ag']==0 or c['committee'] for r in R for c in r['c']) and abs(sum(c['fo']+c['ag'] for r in R for c in r['c'])-tot)<1
with open(os.path.join(PUB,'city_campaign_money_2023_2025.csv'),'w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(['race','candidate','elected','votes','committee','committee_paid','goods_and_services_given','committee_spent','outside_for','outside_against','in_both_committee_spent_and_outside_for','raised_for_this_race','raised_outside_these_dates'])
    for r in R:
        for c in r['c']: w.writerow([r['name'],c['name'],'yes' if c['won'] else 'no',c['votes'],c['committee']]+([round(c['paid']),round(c['given']),round(c['own'])] if c['committee'] else ['','',''])+[round(c['fo']),round(c['ag']),round(c['both'])]+([round(c['rec']['t']),round(c['rec']['other'])] if c['committee'] else ['','']))
# bars are plain page elements, so they stay readable on a phone
top=max(r['money']/r['votes'] for r in R)
bars=''.join(f'<div style="display:grid;grid-template-columns:minmax(118px,30%) 1fr;gap:10px;align-items:center;margin:7px 0"><span>{esc(r["name"])}</span><span style="display:flex;align-items:center;gap:8px"><i style="display:block;height:18px;background:#2b303b;width:{r["money"]/r["votes"]/top*78:.1f}%"></i><b>{pd(r["money"],r["votes"])}</b></span></div>' for r in sorted(R,key=lambda r:-r['money']/r['votes']))
vchart='<div role="img" aria-label="All the money in each race divided by the votes for its candidates. '+' '.join(f'{r["name"]}: {pd(r["money"],r["votes"])} a vote.' for r in R)+f'" style="margin:1.2em 0">{bars}</div>'
el=lambda c:esc(c['name'])+(' (elected)' if c['won'] else '')
def vtable(rs,last):
    h=''.join(f'<th>{x}</th>' for x in ('Candidate','Per vote, own committee',last,'Votes','Own committee spent','Outside money that helped'));b=''
    for r in rs:
        b+=f'<tr><th colspan="6">{esc(r["name"])}: {pv(r["money"],r["votes"])} a vote in all</th></tr>'
        for c in r['c']: b+=f'<tr><td>{el(c)}</td>'+(f'<td><strong>{pv(c["own"],c["votes"])}</strong></td><td><strong>{pv(c["own"]+c["help"],c["votes"])}</strong></td><td>{c["votes"]:,}</td><td>{money(c["own"])}</td><td>{money(c["help"])}</td>' if c['committee'] else f'<td colspan="2">no committee on file</td><td>{c["votes"]:,}</td><td></td><td></td>')+'</tr>'
    return f'<div class="tw"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'
def rtable():
    h=''.join(f'<th>{x}</th>' for x in ('Candidate','Raised for this race','Named individuals','Donors of $250 or less','Businesses and organizations','Committees and parties',"Candidate's own money",'From Lincoln ZIP codes','Elsewhere in Nebraska','Out of state','Raised outside these dates, not counted'));b=''
    for r in R:
        b+=f'<tr><th colspan="11">{esc(r["name"])}</th></tr>'
        for c in (c for c in r['c'] if c['committee']):
            k=c['rec'];b+=f'<tr><td>{el(c)}</td><td>{money(k["t"])}</td>'+''.join(f'<td>{100*k[q]/k["t"]:.0f}%</td>' for q in ('ind','small','biz','pol','self','g_lnk','g_ne','g_out'))+f'<td>{money(k["other"])}</td></tr>'
    return f'<div class="tw"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'
# a committee cannot pay out more than it takes in, so the two are compared over the whole life of the files
def cash(f):
    i=sum(num(r['Receipt Amount']) for r in C if r['Filer Name']==f and (r['Receipt Transaction/Contribution Type'] in ('Monetary','Loan') or r['Receipt Transaction/Contribution Type'].startswith('Other Funds')))
    o=sum(num(r['Expenditure Amount']) for r in E if r['Filer Name']==f and r['Expenditure Transaction Type'] not in ('Third Party Expenditure','Debt Payment','In-Kind Contribution (Exp)','Miscellaneous Expenses','Pledge Forgiveness Granted'))
    return i-o
files={cn:f for _,_,_,L in RACES for cn,f,_ in L if f}
bal={c['name']:cash(files[c['name']]) for r in R for c in r['c'] if c['committee']}
short={k:-v for k,v in bal.items() if v<-1};votes={c['name']:c['votes'] for r in R for c in r['c']};worst=max(short[k]/votes[k] for k in short)
WORDS=('none','one','two','three','four','five','six','seven','eight','nine','ten','eleven','twelve','thirteen','fourteen','fifteen')
print('cash in less cash out',{k:round(v) for k,v in bal.items()},'worst per vote',round(worst,2))
# the same count up to the date of the first 2023 filing, which reporters added up at the time
feb={f:sum(num(r['Expenditure Amount']) for r in E if r['Filer Name']==f and r['Expenditure Transaction Type'] in ('Campaign Expense','In-Kind Contribution (Exp)') and day(r['Expenditure Date'])<=datetime.date(2023,2,28)) for f in ('SUZANNE GEIST FOR MAYOR','LEIRION FOR LINCOLN MAYOR')}
febr={f:sum(num(r['Receipt Amount']) for r in C if r['Filer Name']==f and r['Receipt Transaction/Contribution Type']!='Pledge' and day(r['Receipt Date'])<=datetime.date(2023,2,28)) for f in feb}
shoe=next(c for c in big['c'] if 'Shoecraft' in c['name']);byfo=sorted((c for c in big['c'] if c['committee']),key=lambda c:-(c['own']+c['fo']))
assert shoe['name']==big['c'][4]['name']==byfo[0]['name'] and byfo[3]['name']==big['c'][0]['name'] and all(r['c'][0]['own']>r['c'][1]['own'] for r in R[1:5]) and mg['own']+mg['help']>mb['own']+mb['help']
# every changed item in these committees must have its offsetting entry, or adding up the rows as filed would count it twice
mine=[r for r in E if r['Filer Name'] in files.values()];kk=lambda r:(r['Filer Name'],r['Expenditure Transaction Type'],r[PAYEE],round(abs(num(r['Expenditure Amount'])),2))
assert not collections.Counter(kk(r) for r in mine if r['Amended']=='Y')-collections.Counter(kk(r) for r in mine if offset(r)) and all(num(r['Expenditure Amount'])<0 for r in mine if offset(r)) and not [r for r in mine if num(r['Expenditure Amount'])<0 and not offset(r)]
# the one item on file twice, and what was spent against the winner of the mayor's race before the April 4, 2023 primary
tw=[(c,r,d) for r_ in R for c in r_['c'] for r,d in c['bothrows']]
assert len(tw)==1 and tw[0][0] is mb and tw[0][2]==tw[0][1]['Expenditure Date'] and 'PHONE BANK' in tw[0][1]['Description'].upper()
twg,twa=T(tw[0][1]['Filer Name']),num(tw[0][1]['Expenditure Amount'])
early=sum(num(r['Expenditure Amount']) for r in X if 'GAYLOR BAIRD' in norm(r['Candidate Name or Ballot Issue']) and r['Support Or Oppose'].upper()=='OPPOSE' and day(r['Expenditure Date'])<=datetime.date(2023,4,4))
assert 0<early<mb['ag']
# an entry cancelled more often than it was filed: one is known, and it is left as the state's file has it
pos=collections.Counter((kk(r),r['Expenditure Date']) for r in mine if not offset(r));neg=collections.Counter((kk(r),r['Expenditure Date']) for r in mine if offset(r))
extra=[(k,neg[k]-pos[k]) for k in neg if neg[k]>pos[k]]
assert len(extra)==1 and extra[0][1]==1 and extra[0][0][0][0]==files[mb['name']]
# committees that both paid a party organization and reported goods or services given by it, and what that party reported spending on the two largest
def party(f,y):
    c=collections.defaultdict(lambda:[0,0])
    for r in E:
        if r['Filer Name']==f and r['Expenditure Transaction Type'] in SPEND and inrace(r['Expenditure Date'],y) and 'PARTY' in r[PAYEE].upper(): c[r[PAYEE].upper()][r['Expenditure Transaction Type']!='Campaign Expense']+=num(r['Expenditure Amount'])
    return {k:v for k,v in c.items() if v[0]>.005 and v[1]>.005}
pty={c['name']:party(files[c['name']],r['year']) for r in R for c in r['c'] if c['committee']};pty={k:v for k,v in pty.items() if v}
def theirs(cn,y):
    (pn,(paid,given)),=pty[cn].items()
    return pn,paid+given,sum(num(r['Expenditure Amount']) for r in E if r['Filer Name']==pn and r['Expenditure Transaction Type']=='In-Kind Expenditure' and r[PAYEE].upper()==files[cn] and inrace(r['Expenditure Date'],y))
big2=sorted(pty,key=lambda k:-sum(v[1] for v in pty[k].values()))[:2];pc=[theirs(k,2023) for k in big2]
assert len(pty)==7 and big2==[mb['name'],'James Michael Bowers'] and pc[0][0]==pc[1][0]=='NEBRASKA DEMOCRATIC PARTY' and all(.8<a/b<1.25 for _,a,b in pc)
print('paid a party and given by it',{k:{p:[round(x) for x in v] for p,v in d.items()} for k,d in pty.items()},'| the party on its side',[(k,round(a),round(b)) for k,(_,a,b) in zip(big2,pc)],'| cancelled once too often',extra)
# payments that repeat on one day
rp=[c for r in R for c in r['c'] if c.get('rep')]
assert [c['name'] for c in rp]==['Brodey B. Weber','Sandra J. Washington','Tom Beckius'] and all(len(c['rep'])==1 and c['rep'][0][1]==2 for c in rp) and rp[1]['rep']==rp[2]['rep']
cents=sorted(100*c['rep'][0][0]/c['votes'] for c in rp)
# what the groups spent on themselves in a year when they spent in these races
adm=[]
for g,rs in G:
    for y in sorted({yr(r) for r in rs}):
        a=sum(num(r['Expenditure Amount']) for r in E if r['Filer Name']==g and r['Expenditure Transaction Type']=='Administrative Expenses' and r['Expenditure Date'][-4:]==y)
        ie=sum(num(r['Expenditure Amount']) for r in E if r['Filer Name']==g and r['Expenditure Transaction Type']=='Independent Expenditure' and r['Expenditure Date'][-4:]==y)
        if a>0: adm.append(dict(g=T(g),y=y,a=a,share=sum(num(r['Expenditure Amount']) for r in rs if yr(r)==y)/ie))
adm.sort(key=lambda q:-q['a'])
assert [(q['g'],q['y']) for q in adm]==[('Together Nebraska','2023'),('Onward Lincoln','2025'),('Lincoln Independent Business Association PAC','2023')] and abs(adm[0]['share']-1)<1e-9 and .45<adm[1]['share']<.55
print('on file twice',twg,twa,'| against the winner by the primary',round(early),'| repeats',[(c['name'],c['rep']) for c in rp],'| admin',[(q['g'],q['y'],round(q['a']),round(q['share'],2)) for q in adm],'| receipts through Feb 28 2023',{k:round(v) for k,v in febr.items()})
forgiven=sum(num(r['Receipt Amount']) for r in C if r['Filer Name']=='ELINA NEWMAN FOR CITY COUNCIL' and r['Receipt Transaction/Contribution Type']=='Debt Forgiveness' and day(r['Receipt Date'])>datetime.date(2023,6,30))
assert 7000<forgiven<9000
asof='November 21, 2026';updated=sys.argv[3] if len(sys.argv)>3 else 'December 23, 2026'
body=f'''<main>
<h1>Who Paid for Lincoln's City Campaigns</h1>
<p class="sub">Mayor and City Council, 2023 and 2025 &#183; Updated {updated}</p>
<p><em>Published {asof} by STARCITY, starcitylincoln.org. Updated {updated}. The state's campaign finance files are as they stood on {asof}.</em></p>
<h2>Summary</h2>
<p>Candidates raise and spend their own money. Separately, parties, political committees and organizations can spend on their own to support or oppose a candidate. Nebraska calls that an independent expenditure, and it must be reported to the state. This paper adds up every independent expenditure the state has on file for Lincoln's mayor and City Council races in 2023 and 2025, shows what it bought, and follows each group back to its own reported funders as far as the public record goes. It also shows what each candidate's own committee raised and spent for that race, beside the votes the candidate got.</p>
<ol>
<li><strong>{money(tot)}</strong> in independent spending is on file for these races, from {len(G)} groups.</li>
<li><strong>{money(byk['Mail and printing'])}</strong> of it was described as mail or printing, {money(byk['TV, radio and digital ads'])} as TV, radio or digital advertising, and {money(byk['Advertising, kind not stated'])} as advertising with no kind stated. The remaining {money(byk['Other or not described'])} was described another way or not at all.</li>
<li>For {sum(1 for s in sec2 if 'record stops here' in s)} of the {len(G)} groups, <strong>the public record stops at the group's name</strong>. These files show what they spent and not who funded them.</li>
<li><strong>The 2023 mayor's race cost about {pd(M['money'],M['votes'])} a vote</strong>, counting both finalists' committees and every outside group. The council races came to between {pd(min(r['money']/r['votes'] for r in R[1:]),1)} and {pd(max(r['money']/r['votes'] for r in R[1:]),1)} a vote. That is an average and not a price; see What each vote cost.</li>
</ol>
<p>This paper reports what was filed. It does not say whether any of the spending was right or wrong, and it treats every candidate and every group the same way.</p>
<h2>Who spent, for and against whom</h2>
{gchart}
<div class="tw"><table><thead><tr><th>Group</th><th>Year</th><th>Race</th><th>Candidate</th><th>Position</th><th>Amount</th></tr></thead><tbody>
{''.join(f'<tr><td>{esc(a)}</td><td>{b}</td><td>{esc(c)}</td><td>{esc(d)}</td><td>{e}</td><td>{money(v)}</td></tr>' for a,b,c,d,e,v in rows1)}
</tbody></table></div>
<h2>Who funded the groups</h2>
<p>A group's donors paid for everything the group did, across the state and across several years. No filing ties a particular donor to a particular mailer or ad. Read these lists as who stood behind each group, not as who paid for a specific message. Names are spelled as the state's files spell them, so one person can appear on two lines.</p>
{''.join(sec2)}
<h2>The candidates' own committees</h2>
<p>This is what each candidate on the May 2023 and May 2025 general election ballots raised through a committee of their own. A committee can last through several races, so only the two years ending June 30 after the election are counted, and what it took in at other times is in the last column. Loans and donated goods and services are included. Candidates are named here as on the ballot. The table above spells them as the state's files do, so Tom Beckius is Thomas Beckius there.</p>
{rtable()}
<p>The last column matters most for two people. Leirion Gaylor Baird's committee took in {money(mb['rec']['other'])} outside the two years counted for the 2023 race, most of it from 2024 on. Stan Parker ran for mayor in 2023 and for council in 2025 with the same committee, and only the 2025 race is shown here. For Elina Newman the column includes {money(forgiven)} of debt forgiven after the 2023 election.</p>
<p>Shares may not add to 100% because of rounding. The three columns for place also leave out gifts with no address on file, such as donors of $250 or less.</p>
<h2>What each vote cost</h2>
<p>Dollars per vote is the money in a race divided by the votes. Counting the candidates' own committees and every outside group, the 2023 mayor's race came to {pv(M['money'],M['votes'])} for each vote cast for the two finalists.</p>
{vchart}
<p>All the money in each race, divided by the votes for its candidates. In the 2025 council race each voter could choose three people, so it also comes to about {pd(big['money'],ballots25)} for each ballot cast in the city's precincts.</p>
<h3>Races between two people</h3>
{vtable(R[:5],'Per vote, with outside money')}
<p>Outside money that helped is what outside groups spent for that candidate, plus what they spent against the opponent. One item is on file twice. {esc(twg)} reported {money(twa)} for phone banks as its own spending for {esc(mb['name'])}, and her committee reported the same amount on the same day as a service given to it. It is counted once here, in her committee's column.</p>
<p>Of the {money(mb['ag'])} spent against {esc(mb['name'])}, {money(early)} was spent by the April 4 primary, when Stan Parker was also on the ballot. All of it is credited here to {esc(mg['name'])}, the other finalist.</p>
<h3>Council at large, six people for three seats</h3>
{vtable([big],'Per vote, with outside money')}
<p>Here outside money that helped is only what was spent for that candidate. The {money(shoe['ag'])} spent against Jerry Shoecraft cannot be credited to any one of the others. It is counted in the race's total and in no candidate's row.</p>
<h3>How to read these numbers</h3>
<ul>
<li><strong>It is an average, not a price.</strong> It does not mean a vote was bought, and it does not say what one more vote would have cost. Many people would have voted the same way with no campaign at all.</li>
<li><strong>The money is for the whole campaign.</strong> It covers the two years ending June 30 after the election, so the April primary is included. The votes are from the May general election alone. People who ran only in a primary are not counted.</li>
<li><strong>A losing campaign looks more expensive,</strong> because its money is divided by fewer votes.</li>
<li><strong>Money and winning did not always go together.</strong> In the mayor's race the candidate with more money behind her lost. In all four council districts the candidate whose committee spent more won. In 2025 the candidate with the most money behind him, about {money(round(byfo[0]['own']+byfo[0]['fo'],-3))}, finished fifth of six, and the candidate with the most votes ranked fourth in money. Six races are too few to show what money does.</li>
<li><strong>The cost of one more voter is a different question,</strong> and researchers answer it with field experiments. A <a href="https://www.philanthropy.com/article/cost-of-door-to-door-canvassing-is-19-per-vote-research-finds/" rel="noopener">2004 summary of that work</a> put knocking on doors at about $19 for each added vote, with canvassers paid $16 an hour.</li>
<li><strong>It cannot be worked out by precinct.</strong> The filings do not say where the money was aimed. The <a href="votes.html">votes paper</a> has the results by precinct.</li>
</ul>
<h2>Who paid for the mailer in your mailbox?</h2>
<ol>
<li>Find the line on the mailer that says who paid for it. Campaign material in Nebraska generally has to carry one.</li>
<li>Search that exact name in the state's <a href="https://nadc-e.nebraska.gov/PublicSite/Search.aspx" rel="noopener">campaign filing search</a>.</li>
<li>If it is a candidate's committee, its donors are listed. If it is a party or political committee, its donors are listed too, as in the section above.</li>
<li>If it is a business or nonprofit organization, the search shows what it spent and stops there. That is where disclosed money ends.</li>
</ol>
<h2>Method and limits</h2>
<ul>
<li><strong>Source.</strong> Nebraska Accountability and Disclosure Commission bulk data: Contributions and Loans, and Expenditures, for 2022 through 2026, downloaded {asof}. {len(E):,} expenditure records and {len(C):,} receipt records after removing repeated record IDs across the yearly files. A few records have a stray quote mark inside a name or an address. This script keeps them. A stricter reader drops 21, which would take $304 from one committee's receipts here and change nothing else.</li>
<li><strong>Which races.</strong> Records whose office field reads "Lincoln - Mayor" or "Lincoln - City Council", and whose type is Independent Expenditure. The office label is the state's own.</li>
<li><strong>Candidates' committees.</strong> Matched by hand to everyone on the May 2023 and May 2025 general election ballots, from the candidate names in the state's files. People who ran only in an April primary are not shown. Taylor Wyatt's committee is registered as Wyatt for Nebraska; all of its filings are from 2023 on, and it is counted for the council race.</li>
<li><strong>What counts as a committee's spending.</strong> What it paid for, plus goods and services given to it. Left out are a vendor's own payments, which repeat a payment already counted, and repaid bills and loans, office costs, gifts to charity and bookkeeping entries. When a filing is changed, the state's file keeps the first entry, adds a negative entry that cancels it and adds the corrected one. All of them are added up, so a changed item counts once.</li>
<li><strong>One item reported two ways.</strong> When an outside group reports spending for a candidate and that candidate's committee reports the same amount, within a week, as a service given to it, the per-vote figures count it once. There is one such item, the {money(twa)} described above. The spreadsheet has a column for it.</li>
<li><strong>What a group spent on itself.</strong> Only spending that a group reported for or against a named candidate is counted. Three groups also reported administrative expenses in the same year, such as research, consulting and polling, which the filings do not tie to a race: {esc(adm[0]['g'])} {money(adm[0]['a'])} in {adm[0]['y']}, {esc(adm[1]['g'])} {money(adm[1]['a'])} in {adm[1]['y']} and {esc(adm[2]['g'])} {money(adm[2]['a'])} in {adm[2]['y']}. The mayor's race was the only race {esc(adm[0]['g'])} reported spending on in {adm[0]['y']}; adding its administrative expenses would raise that race by about {pv(adm[0]['a'],M['votes'])} a vote. About half of {esc(adm[1]['g'])}'s independent spending in {adm[1]['y']} was in the council race.</li>
<li><strong>How the spending was checked.</strong> A committee cannot pay out more than it takes in, so cash in and cash out were compared for all {WORDS[len(bal)]}. In {WORDS[len(bal)-len(short)]}, cash in covers it. In {WORDS[len(short)]}, cash out is higher by {money(min(short.values()))} to {money(max(short.values()))}. Money on hand before these files begin, bills not yet paid or later forgiven, and a payment entered twice can each cause that. None of it would move a per-vote figure by more than about ${worst:.2f}. Counted the same way, spending through February 28, 2023 comes to {money(feb['SUZANNE GEIST FOR MAYOR'])} for Suzanne Geist and {money(feb['LEIRION FOR LINCOLN MAYOR'])} for Leirion Gaylor Baird. That March <a href="https://www.1011now.com/2023/03/20/mudslinging-money-spent-closer-look-mayors-race/" rel="noopener">10/11 News</a> reported nearly $742,000 and $189,000 from the state's filings. Money raised does not match as closely. The same report gave $1.1 million and $820,000, and receipts dated through February 28, 2023 in these files come to {money(febr['SUZANNE GEIST FOR MAYOR'])} and {money(febr['LEIRION FOR LINCOLN MAYOR'])}. The second is about {money(round(820000-febr['LEIRION FOR LINCOLN MAYOR'],-3))} below the reported figure, and that gap was not resolved. Money raised before these files begin would not be in them.</li>
<li><strong>Votes.</strong> For 2023, the totals in the Election Commissioner's Results by Precinct. For 2025, the official precinct results added up. Both are in the project's repository.</li>
<li><strong>What it bought.</strong> Sorted by keywords in each record's description (mail, postage, print; TV, radio, digital). A record that says only "advertising" is counted as advertising with no kind stated.</li>
<li><strong>Geography.</strong> Lincoln means a Nebraska address with a ZIP code starting 685. Donors of $250 or less are reported as a lump with no address.</li>
<li><strong>Not checked against paper filings.</strong> Amended filings are included as the state's file holds them. Two pairs of outside spending records share the same date, amount and payee and were kept as filed. So were payments that repeat on one day in three committees' filings: {money(rp[0]['rep'][0][0])} twice to one vendor for {esc(rp[0]['name'])}, and {money(rp[1]['rep'][0][0])} twice for {esc(rp[1]['name'])} and for {esc(rp[2]['name'])}. Those may be two mailings or one payment entered twice. Counted once, those three per-vote figures would be {cents[0]:.0f} to {cents[-1]:.0f} cents lower. One deleted {money(extra[0][0][0][3])} entry in {esc(mb['name'])}'s filings is cancelled twice in the state's file and was left that way.</li>
<li><strong>Committees and parties.</strong> {WORDS[len(pty)].capitalize()} committees both paid a party organization and reported goods or services given by it, and both are counted as filed. The party's own filings give a check on the two largest. The {esc(T(pc[0][0]))} reported spending {money(pc[0][2])} on {esc(big2[0])}'s campaign and {money(pc[1][2])} on {esc(big2[1])}'s. Counted here as paid to the party or given by it are {money(pc[0][1])} and {money(pc[1][1])}.</li>
<li><strong>What this cannot show.</strong> Spending that was never reported, spending described as education and not as support or opposition, federal races, and the donors behind organizations that are not required to list them.</li>
<li><strong>Names.</strong> Campaign donors and filers are public record under Nebraska law. They appear here only as the state publishes them. If a record here is wrong, report it on the project's <a href="https://github.com/RobotWhiteBread/STARCITY/issues" rel="noopener">issues page</a> and it will be checked against the state's file and corrected.</li>
</ul>
<h2>Sources and where to go</h2>
<div class="tw"><table><thead><tr><th>What</th><th>Where</th></tr></thead><tbody>
<tr><td>Search any candidate, committee or donor</td><td><a href="https://nadc-e.nebraska.gov/PublicSite/Search.aspx" rel="noopener">NADC campaign filing search</a></td></tr>
<tr><td>These races as a spreadsheet</td><td><a href="https://github.com/RobotWhiteBread/STARCITY/blob/main/data_public/city_campaign_money_2023_2025.csv" rel="noopener">city_campaign_money_2023_2025.csv</a></td></tr>
<tr><td>The bulk files used here</td><td><a href="https://nadc-e.nebraska.gov/PublicSite/DataDownload.aspx" rel="noopener">NADC data download</a></td></tr>
<tr><td>Rules, forms and complaints</td><td><a href="https://nadc.nebraska.gov/" rel="noopener">Nebraska Accountability and Disclosure Commission</a>, 402-471-2522</td></tr>
<tr><td>Federal races</td><td><a href="https://www.fec.gov/data/" rel="noopener">Federal Election Commission</a></td></tr>
<tr><td>The script behind every number</td><td><a href="https://github.com/RobotWhiteBread/STARCITY" rel="noopener">github.com/RobotWhiteBread/STARCITY</a>, tools/analysis/campaign</td></tr>
</tbody></table></div>
<p>More papers are at <a href="reports.html">The STARCITY Papers</a>. The map is at <a href="index.html">starcitylincoln.org</a>.</p>
</main>'''
s=open(os.path.join(ROOT,'reports.html')).read()
a=s.index('<main>');b=s.index('</main>')+7;s=s[:a]+body+s[b:]
s=s.replace('<title>The STARCITY Papers · STARCITY</title>',"<title>Who Paid for Lincoln's City Campaigns · STARCITY</title>")
desc="Every independent expenditure on file for Lincoln's mayor and City Council races in 2023 and 2025: who spent, for and against whom, what it bought, who funded each group, and what each vote cost, from Nebraska's public campaign filings."
s=re.sub(r'<meta name="description" content="[^"]*">',lambda m:f'<meta name="description" content="{esc(desc)}">',s,count=1)
s=re.sub(r'<meta property="og:title" content="[^"]*">',lambda m:'<meta property="og:title" content="Who Paid for Lincoln\'s City Campaigns">',s)
s=re.sub(r'<meta property="og:description" content="[^"]*">',lambda m:f'<meta property="og:description" content="{esc(desc)}">',s)
s=re.sub(r'<meta property="og:url" content="[^"]*">',lambda m:'<meta property="og:url" content="https://starcitylincoln.org/campaign.html">',s)
s=re.sub(r'<link rel="canonical" href="[^"]*">',lambda m:'<link rel="canonical" href="https://starcitylincoln.org/campaign.html">',s)
s=s.replace('https://robotwhitebread.github.io/STARCITY/og.jpg','https://starcitylincoln.org/og.jpg')
open(os.path.join(ROOT,'campaign.html'),'w').write(s)
print('total',money(tot),dict((k,money(v)) for k,v in byk.items()),'groups',len(G))
for r in R:
    print(r['name'],money(r['money']),pv(r['money'],r['votes']))
    for c in r['c']:print('   ',c['name'],c['votes'],money(c['own']),pv(c['own'],c['votes']),'helped by',money(c['help']),pv(c['own']+c['help'],c['votes']),'raised',money(c['rec']['t']) if c['rec'] else '')
