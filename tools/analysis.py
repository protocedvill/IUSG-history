#!/usr/bin/env python3
"""Numbers for the Data Analysis page -> data/analysis.json (tools/rebuild.py puts it in viewer/data.js).
Run after tools/rebuild.py, which writes the viewer files that this reads; then run rebuild.py again.   -v prints what was found.
Attendance is for Congress as a whole. The best record of each meeting is used, in this order:
  roll   the minutes list or count who was present     sheet  an attendance sheet of Congress
  vote   the most members who took part in one vote; people can be there and not vote, so this is a minimum"""
import collections,datetime,glob,html,json,os,re,statistics as st,sys,zipfile
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A=json.loads(open('viewer/archive.js').read()[9:-1]); s=open('viewer/data.js').read(); H=json.loads(s[s.index('=')+1:].strip().rstrip(';')); T=A['text']; one=lambda t:re.sub(r'\s+',' ',t)
MON='January February March April May June July August September October November December'.split(); MX={m[:3].lower():i for i,m in enumerate(MON,1)}
yr=lambda d:int(d[:4])-(int(d[5:7])<7); lab=lambda y:f'{y}-{(y+1)%100:02d}'   # school years, July to June
P=re.compile(r'(\d{1,2}) ?(?:yeas|yea|ayes)\b[,;]? ?(?:and )?(\d{1,2}) ?(?:nays|nay|noes)\b(?:[,;]? ?(?:and )?(\d{1,2}) ?[“"”\']?present)?|yeas ?[-–—~:]? ?(\d{1,2})[,;.]? ?(?:and )?nays ?[-–—~:]? ?(\d{1,2})(?:[,;.]? ?(?:and )?present ?[-–—~:]? ?(\d{1,2}))?|(?<![\d-])(\d{1,2})[-–](\d{1,2})(?:[-–](\d{1,2}))? ?\(Roll',re.I)
Z=re.compile(r'In Favor:? ?(\d+).{0,12}?Against:? ?(\d+).{0,12}?Abstain:? ?(\d+)',re.I)
def votes(t):
    L=[]
    for m in P.finditer(t): g=m.groups(); g=next(g[i:i+3] for i in(0,3,6) if g[i] is not None); L.append((m.start(),[int(x or 0) for x in g]))
    for m in Z.finditer(t): L.append((m.start(),[int(x) for x in m.groups()]))
    return [(p,v) for p,v in L if 5<=sum(v)<=75]
BT=re.compile(r'(?<![A-Za-z])(NOT PRESENT|PRESENT, NOT VOTING|NOT VOTING|PRESENT|YEAS?|AYES?|NAYS?|NOES)[”"]? ?[-–—] ?(\d{1,2})(?!\d)')
def blocks(t):   # one dict per roll call: Y, N, P (present, not voting), X (not present)
    B=[]; last=-9999
    for m in BT.finditer(t):
        k={'YE':'Y','AY':'Y','NA':'N','NOE':'N','PR':'P','PRESENT, N':'P','NOT P':'X','NOT V':'Q'}; k=next(v for a,v in sorted(k.items(),key=lambda z:-len(z[0])) if m[1].startswith(a))
        if not B or k in B[-1][1] or k=='Y' or m.start()-last>2500: B.append((m.start(),{}))
        B[-1][1][k]=int(m[2]); last=m.start()
    return [(p,b) for p,b in B if 'Y' in b or b.get('P',0)>=15]
R=collections.defaultdict(dict); V=collections.defaultdict(list)   # date -> source -> (present, absent); date -> [(yes, no, abstained, item)]
def put(d,k,n,ab=None):
    if n>4 and (k not in R[d] or n>R[d][k][0]): R[d][k]=(n,ab)
HD=re.compile(r'(?:MONDAY|TUESDAY|WEDNESDAY|THURSDAY|SUNDAY|Monday|Tuesday|Sunday),? ('+'|'.join(MON)+'|'+'|'.join(m.upper() for m in MON)+r') (\d{1,2})(?:st|nd|rd|th)?,? (20\d\d)')
MIN={}; LEN=[]
def clock(h,m,ap,ref=None):
    x=int(h)%12*60+int(m or 0); return x+720 if (ap or 'p').lower().startswith('p') else x if x>300 else x+1440
for r in A['items']:
    if r['kind']!='minutes' or not r.get('pages') or not r.get('date'): continue
    t=one(T[r['id']]); d=r['date'][:10]; MIN.setdefault(d,r['id'])
    if r['title'].startswith('Agenda only'): continue
    if r.get('modern'):
        hs=[(m.start(),f"{m[3]}-{MX[m[1][:3].lower()]:02d}-{int(m[2]):02d}") for m in HD.finditer(t)] if r.get('end') else []
        hs=[h for h in hs if d<=h[1]<=r['end'][:10]] if r.get('end') else []; at=lambda p:next((h[1] for h in reversed(hs) if h[0]<=p),d)
        for p,v in votes(t): V[at(p)].append((*v,r['id'])); put(at(p),'vote',sum(v))
        W=[p for p,_ in votes(t)]
        for p,b in blocks(t):
            n=b.get('Y',0)+b.get('N',0)+b.get('P',0)
            if not 5<=n<=75: continue
            put(at(p),'names' if 'X' in b else 'vote',n,b.get('X'))
            if 'Y' in b and 'N' in b and not any(p-700<w<p+100 for w in W): V[at(p)].append((b['Y'],b['N'],b.get('P',0),r['id']))
        for m in re.finditer(r'(?i)quorum[^\[]{0,260}\[Roll Call No\.? ?\d+\] ?[“"]?PRESENT[”"]? ?[-–] ?(\d+)',t): put(at(m.start()),'roll',int(m[1]))
        m=re.search(r'(\d+) (?:members? )?present[,;.]? ?(?:B\. ?|and )?(\d+) (?:members? )?absent',t)
        if m: put(d,'roll',int(m[1]),int(m[2]))
        m=re.search(r'Roll Call.{0,12}?Present ?(?:\(\d+\))?:? ?(.*?) (?:[a-c]\. )?Absent.{0,40}?:(.*?) (?:III|II|IV|Approv)',t)
        if m and d<'2011':
            c=lambda x:len([y for y in re.split(r',|\b[a-c]\. ?Absent[^:]*:',x) if re.search(r'[A-Z][a-z]+ .*[A-Z]',y)]); put(d,'roll',c(m[1]),c(m[2]))
    if not r.get('end') or r['end'][:10]==d:   # how long it lasted
        a=re.search(r'(?i)(?:call(?:ed)?(?: the (?:Congress|meeting))? to order|meeting called)[^\d]{0,25}(\d{1,2}):(\d\d) ?([ap])?',t); bs=list(re.finditer(r'(?i)adjourn\w*[^\d]{0,40}?(\d{1,2}):(\d\d) ?([ap])?|(?:at )(\d{1,2}):(\d\d) ?([ap])\.?m\.?,?[^\d.]{0,70}adjourned',t))
        if a and bs:
            g=[x for x in bs[-1].groups()]; g=g[:3] if g[0] else g[3:]; x=clock(*a.groups()); y=clock(*g); y+=720 if y<x and y+720-x<420 else 0
            if 5<=y-x<=420 and 1020<=x<=1320: LEN.append((d,y-x,r['id']))
VO=re.compile(r'(?<!\d)(\d{1,2})-(\d{1,2})(?:-(\d{1,2}))?(?!\d)')
for r in A['items']:   # measures of 1976 to 2010 with a count
    if not r['num'] or not r.get('date') or len(r['date'])<10: continue
    m=VO.search(str(r.get('vote') or ''))
    if m:
        v=[int(x or 0) for x in m.groups()]
        if 5<=sum(v)<=75: V[r['date']].append((*v,'arc-'+r['id'])); put(r['date'],'vote',sum(v))
for r in H['newsm']:
    m=VO.search(r['outcome'])
    if m and len(r['date'])==10: v=[int(x or 0) for x in m.groups()]; V[r['date']].append((*v,'arc-'+r['id'])); put(r['date'],'vote',sum(v))
def sheet(p):
    z=zipfile.ZipFile(p); ss=[html.unescape(''.join(re.findall(r'<t[^>]*>([^<]*)</t>',x))) for x in re.findall(r'<si>(.*?)</si>',z.read('xl/sharedStrings.xml').decode(),re.S)]; O=[]
    for r in re.findall(r'<row[^>]*>(.*?)</row>',z.read('xl/worksheets/sheet1.xml').decode(),re.S):
        O.append({a:ss[int(v)] if 't="s"' in at else v for a,at,v in re.findall(r'<c r="([A-Z]+)\d+"([^>]*)>(?:<f[^>]*>[^<]*</f>|<f[^>]*/>)?<v>([^<]*)</v>',r)})
    return O
xl=lambda v:(datetime.date(1899,12,30)+datetime.timedelta(int(float(v)))).isoformat()
SH={}
for p in glob.glob('sources/gdrive/files/*Attendance*.xlsx')+glob.glob('sources/sp-batch1/**/Congress Attendance Tracker*.xlsx',recursive=True):
    S=sheet(p); h=next((r for r in S if sum(bool(re.fullmatch(r'4\d{4}(\.0)?',v) or re.match(r'(Oct|Nov|Dec)\.? ',v)) for v in r.values())>=5),None)
    if '-v' in sys.argv: print(p[-50:],h and list(h.items())[:16])
    if not h: continue
    for c,v in h.items():
        d=xl(v) if re.fullmatch(r'4\d{4}(\.0)?',v) else f"2020-{MX[v[:3].lower()]:02d}-{int(re.search(r'[0-9]+',v)[0]):02d}" if re.match(r'(Oct|Nov|Dec)\.? ',v) else None
        if d: k=collections.Counter(r[c].strip().lower() for r in S[S.index(h)+1:] if r.get(c)); SH[d]=(os.path.basename(p)[:30],dict(k))
if '-v' in sys.argv:
    for d in sorted(SH): print('  sheet',d,SH[d],'| other:',R.get(d))

# ---------- this year's sheet: one letter for each member and meeting
p=glob.glob('sources/sp-batch1/**/Congress Attendance Tracker*.xlsx',recursive=True)
if p:
    S=sheet(p[0]); h=next(r for r in S if sum(bool(re.fullmatch(r'\d{1,2}-[A-Z][a-z]{2}-20\d\d',v)) for v in r.values())>4)
    for c,v in h.items():
        m=re.fullmatch(r'(\d{1,2})-([A-Z][a-z]{2})-20\d\d',v)
        if m:
            k=collections.Counter(r[c][0] for r in S[S.index(h)+1:] if re.match(r'[PEU] - ',r.get(c,'')))
            if k['P']: put(f"2026-{MX[m[2].lower()]:02d}-{int(m[1]):02d}",'sheet',k['P'],k['E']+k['U'])   # one heading says 2027 by mistake
# ---------- the sheet of fall 2019: x is present
for d,(p,k) in SH.items():
    if d<'2020-06': put(d,'sheet',k.get('x',0))
meet=[]
for d,v in sorted(R.items()):
    if '1991-07'<d<'1996' and max(x[0] for x in v.values())<14: continue   # two houses: only the small Academic Assembly's vote was written down
    if v.get('roll',(0,0))[1]: k='roll'; sh=v[k]   # said outright; votes can also count proxies
    else:
        k=max(v,key=lambda k:(v[k][0],k!='vote')); n=v[k][0]; sh=next((v[q] for q in('sheet','names') if q in v and v[q][1] is not None),None)
        sh=(n,sum(sh)-n) if sh and sum(sh)>=n and sum(sh)-n<=n*2 else None
    meet.append(dict(d=d,n=v[k][0],by='vote' if k=='vote' else 'count',**(dict(s=list(sh)) if sh else {}),**(dict(id=MIN[d]) if d in MIN else {})))
both=[(v['roll'][0],v['vote'][0]) for v in R.values() if 'roll' in v and 'vote' in v]
# ---------- measures and what became of them
def known(v):
    v=str(v or '').lower()
    if not v or v=='none': return 'unknown'
    if re.search(r'fail|defeat|reject|not pass',v): return 'failed'
    if re.search(r'withdr|tabled|sent back|died|no second|postpon|refer',v): return 'dropped'
    if re.search(r'pass|adopt|approv|unanim|accl|enact|confirm',v): return 'passed'
    m=VO.search(v); return ('passed' if int(m[1])>int(m[2]) else 'failed') if m else 'unknown'
def ty(t): m=re.search(r'(1[89]|20)\d\d',t or ''); return int(m[0]) if m else None
def purpose(b):   # bills without a short title: "A RESOLUTION TO ..."
    t=one(re.sub(r'\{-.*?-\}|\{\+|\+\}','',b['stages'][-1]['text'])); m=re.search(r'\b(?:RESOLUTION|BILL FOR AN ACT|AN ACT|A BILL|Resolution)\b,? (?:TO|to|To) (.{8,170}?)(?:\.|Financial Impact|Be it|$)',t)
    if m: return 'To '+m[1]
    m=re.search(r'TO (?:THE )?(?:IUSG|IUSA) (?:BYLAWS|CONSTITUTION)|R\.B\. § ',t); return 'To amend the Bylaws' if m else None
MS=[]
for r in A['items']:
    if r['num'] and r['kind'] in('resolution','bylaws','elections','constitution') and not (r['term'] or 'About').startswith('About'): MS.append((yr(r['date']) if len(r.get('date') or '')==10 else ty(r['term']),known(r['vote']),r.get('short') or r['title'],'arc-'+r['id']))
for r in H['newsm']: MS.append((yr(r['date']) if len(r['date'])==10 else ty(r['term']),known(r['outcome']),r['title'],'arc-'+r['id']))
for b in H['bills']:
    d=next((x['date'] for x in b['stages'] if x['date'] and x.get('dated')),None) or next((x['date'] for x in b['stages'] if x['date']),None); y=yr(d) if d and len(d)==10 else ty(b['term']); g=b['stages'][-1]
    o='passed' if any(x['stage']=='enrolled' for x in b['stages']) else known(((g.get('action') or '')+' '+(b['log'] or '' if isinstance(b['log'],str) else '')).split('final disposition:')[-1]) if 'final disposition:' in (g.get('action') or '') else 'nolaw'
    if y: MS.append((y,o,b['title'] or purpose(b) or b['name'],b['id']))
SUB=[('people','Appointments and removals',r'\bappoint|\bappt|\bconfirm|nominat|\bremov\w+ .*(member|senator|represent|director|justice|from the committee|from committee)|vacanc|reassign membership|membership of|sponsor on any|new senator|election of (a |the )?(speaker|officers?|clerk)|commissioner'),
('rules','Its own laws and rules',r'by-?laws?\b|constitution|standing rules|\br\.b\. |election(s)? (code|date|rules|law)|elections?\b|reapportion|quorum|proxy|proxies|act numbering|impeach|succession|judicial|supreme court (of|rules)|court rules|judiciary|referendum|meeting(s)? (time|schedule|calendar)|adjourn|public access|record-?keeping|congress(ional)? (rules|procedure|seat|district)|districts?\b|recodif|code of (conduct|ethics)|calendar for|rules of|executive (order|action|branch)|ad hoc committee|select committee|standing committee|(establish|creat|reform|abolish)\w* .{0,40}(committee|department|office|position|director|secretary|iusa|iusg)|directorship|stipend|duties|internal|oath|attendance'),
('money','Money and funding',r'budget|appropriat|rescission|\bfund(s|ed|ing)?\b|allocat|expend|\bfees?\b|scholarship|salar|\bloans?\b|donat|\bgrants?\b|co-?sponsor|sponsorship|financ|purchase|\$|contribut|reimburs|honorari|\bpay\b|\bbuy\b|\bspend'),
('world','City, state and beyond',r'apartheid|south africa|soviet|israel|palestin|gaza|iraq|\bwar\b|nuclear|\biran\b|\bchina\b|tibet|congress of the united|u\.?s\.? (congress|senate|house)|federal|indiana (general|state (leg|house|sen|gov)|house|senate)|(house|senate) (joint )?(bill|resolution)|\b(h|s)b ?\d|statehouse|legislat(ure|ion|ors?)\b|\blobby|city (council|of|and)|city-?wide|bloomington (city|hospital|transit|police)|monroe county|governor|abortion|gun (control|violence|law)|marriage|immigra|\bdaca\b|voting rights|voter|president (bush|clinton|reagan|trump|biden|obama)|reagan|ukrain|drinking age|\bdraft\b|census|title ix|\busxa|\bussa\b|sales tax'),
('campus','University and student life',r'\w')]
def subj(t):
    t=(t or '').lower()
    if not t or re.fullmatch(r'(c\.? ?(b|r|res|j|con)[\w. ]*|bill|resolution|iusg)[ .]*(no\.?)? ?[\d.-]+( \([\d-]+\))?\W*',t): return 'none'
    for k,_,p in SUB:
        if re.search(p,t): return k
SQ=collections.defaultdict(collections.Counter); OQ=collections.defaultdict(collections.Counter)
for y,o,t,i in MS: OQ[y][o]+=1; SQ[y][subj(t)]+=1
# ---------- how fast: first reading to enrollment, for bills of Congress since 2021 with both dates printed
SP=collections.defaultdict(list); day=lambda d:datetime.date.fromisoformat(d)
for b in H['bills']:
    i=next((x for x in b['stages'] if x['stage']=='introduced' and x['dated']),None); e=next((x for x in b['stages'] if x['stage']=='enrolled' and x['dated']),None)
    if i and e and b['term']>='2021':
        n=(day(e['date'])-day(i['date'])).days
        if 0<=n<=300: SP[yr(i['date'])].append((n,b['id']))
YR={}
for y in range(1982,max(yr(m['d']) for m in meet)+1):
    M=[m for m in meet if yr(m['d'])==y]; W=[x for d,L in V.items() if yr(d)==y for x in L]; ln=[n for d,n,_ in LEN if yr(d)==y]
    YR[lab(y)]=dict(votes=[len(W),sum(w[1]>0 for w in W)],len=[round(st.median(ln)),len(ln)] if ln else None,out=dict(OQ.get(y,{})),sub=dict(SQ.get(y,{})),sp=[st.median(x[0] for x in SP[y]),len(SP[y])] if y in SP else None)
for y in YR.values(): u=y['out']; u['unknown']=u.pop('unknown',0)+u.pop('nolaw',0)
for m in meet:
    w=[x for x in V.get(m['d'],[])]
    if w: m['v']=[len(w),sum(x[1]>0 for x in w)]
json.dump(dict(meet=meet,years=YR,subs=[[k,t] for k,t,_ in SUB]),open('data/analysis.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(meet),'meetings,',sum(len(x) for x in V.values()),'counted votes,',len(MS),'measures,',len(LEN),'meeting lengths')
if '-t' in sys.argv:
    print('roll against vote',both); print('OUT'); [print(' ',lab(y),dict(OQ[y]),dict(SQ[y]),len(SP.get(y,[])),SP.get(y) and st.median(x[0] for x in SP[y])) for y in sorted(OQ)]
    import random; random.seed(4)
    for k in[*[x[0] for x in SUB],'none']: L=[t for y,o,t,i in MS if subj(t)==k]; print('##',k,len(L)); [print('    ',str(t)[:88]) for t in random.sample(L,min(len(L),26))]
    for y in sorted({yr(m['d']) for m in meet}):
        M=[m for m in meet if yr(m['d'])==y]; W=[x for d,L in V.items() if yr(d)==y for x in L]; print(lab(y),len(M),'median',st.median(m['n'] for m in M),'counted',sum(m['by']=='count' for m in M),'share',[f"{m['s'][0]}/{sum(m['s'])}" for m in M if 's' in m][:16],'votes',len(W),'with no',sum(w[1]>0 for w in W))
