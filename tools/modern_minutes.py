#!/usr/bin/env python3
"""Minutes of Congress from 2008 on (IU Institutional Memory and the IUSG SharePoint) -> added to viewer/archive.js,
With the argument "floor" it only lists the floor amendments and consent changes they record; checked ones are in data/minutes.json by hand.
Run after tools/iudc_read.py, which rewrites archive.js. Meeting binders also hold bills and résumés: only the pages of minutes are used."""
import re,os,sys,json,glob,hashlib,subprocess,collections,html,concurrent.futures as cf
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,'tools')
from docx_text import conv
MON='January February March April May June July August September October November December'.split(); MRX='('+'|'.join(MON)+')'
C='sources/.cache/meet2/'; os.makedirs(C,exist_ok=True)
def columns(p):   # text of a PDF, page by page, each column read to its end before the next
    x=subprocess.run(['pdftotext','-bbox',p,'-'],capture_output=True,text=True,errors='replace').stdout; out=[]
    for pg in x.split('<page ')[1:]:
        W=float(re.search(r'width="([\d.]+)"',pg)[1]); w=[(float(a),float(b),float(c),float(d),html.unescape(t)) for a,b,c,d,t in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>',pg)]
        w=[t for t in w if re.sub('[\u200b-\u200f\ufeff]','',t[4]).strip()]; L=[]
        for t in sorted(w,key=lambda t:((t[1]+t[3])/2,t[0])):
            y=(t[1]+t[3])/2
            if L and abs(L[-1][0]-y)<3.5: L[-1][1].append(t)
            else: L.append([y,[t]])
        best=1
        for n in(3,2):   # a column layout has clear gutters on most lines
            G=[W*k/n for k in range(1,n)]; body=[l for _,l in L if len(l)>1 or n]
            if n==3: G=[W*(.36),W*(.64)]
            ok=sum(all(not(t[0]<g-2 and t[2]>g+2) for t in l for g in G) for l in body); full=sum(max(t[2] for t in l)>G[-1]+8 and min(t[0] for t in l)<G[0]-8 for l in body)
            if body and ok/len(body)>.88 and full>4: best=n; break
        if best==1: out.append('\n'.join(' '.join(t[4] for t in sorted(l)) for _,l in L)); continue
        G=[W*.36,W*.64] if best==3 else [W/2]; res=[]; cols=[[] for _ in range(best)]
        def flush():
            for c in cols: res.extend(c); c.clear()
        for _,l in L:
            l.sort()
            if any(t[0]<g-2 and t[2]>g+2 for t in l for g in G): flush(); res.append(' '.join(t[4] for t in l)); continue
            for i in range(best):
                s=[t[4] for t in l if sum((t[0]+t[2])/2>g for g in G)==i]
                if s: cols[i].append(' '.join(s))
        flush(); out.append('\n'.join(res))
    return '\f'.join(out)
def text(p):
    h=hashlib.md5(open(p,'rb').read()).hexdigest(); c=C+h+'.txt'
    if not os.path.exists(c): t=conv(p) if p.endswith('.docx') else columns(p); open(c,'w').write(t)
    return re.sub('[\u200b-\u200f\ufeff]','',open(c).read())
def isodate(m,d,y): return f'{int(y)}-{MON.index(m.title())+1:02d}-{int(d):02d}'
def term(d):
    y=int(d[:4]); 
    if d<'2010-07': return f'{y}-{y%100+1:02d}' if d[5:]>='07' else f'{y-1}-{y%100:02d}'
    if d<'2023-04': return f'{y}-{y%100+1}' if d[5:]>='10' else f'{y-1}-{y%100:02d}'
    return f'{y}-{y%100+1}' if d[5:]>='10' else str(y) if d[5:]>='04' else f'{y-1}-{y%100:02d}'
IM='https://institutionalmemory.iu.edu/aim/items/'; CAT={i['id'][:8]:i['id'] for i in json.load(open('data/iu-archive-catalogue.json'))}
def source(p):
    m=re.search(r'_+([0-9a-f]{8})/',p); return (IM+CAT[m[1]],'IU Institutional Memory') if m and m[1] in CAT else (None,'IUSG SharePoint')
F=[os.path.join(a,f) for r in('sources/aim','sources/aim2','sources/aim-extracted','sources/sp-archive','sources/sp-batch1','sources/sp-batch3','sources/court') for a,_,fs in os.walk(r) for f in fs if f.lower().endswith(('.pdf','.docx'))]
F=[p for p in F if not re.search(r'Vote Forms|Nominations|/Prior|Transition Docs|/Bills?/|/C\. ?B|/CEA|Header\.docx',p)]
M={}   # date -> (rank, title, kind, text, path)
def put(d,rank,t,p,title=None,end=None):
    if len(t.split())<60: return
    if d not in M or rank<M[d][0]: M[d]=(rank,title or f'Congress, {MON[int(d[5:7])-1]} {int(d[8:10])}, {d[:4]}',t,p,end)
def folderdate(p):
    for s in reversed(p.split('/')[:-1]):
        m=re.search(MRX+r' (\d{1,2})(?:st|nd|rd|th)?, (20\d\d)',s)
        if m: return isodate(*m.groups())
VOL=[('sources/aim/2019-2020/*/2019_Fall_Minutes.docx','2019-10-07','2019-12-09','Fall session 2019 (rebuilt in 2022 from other records)'),
 ('OCR','2021-02-01','2021-05-03','Spring session 2021'),
 ('sources/sp-archive/2021-fall/*Fall Minutes.pdf','2021-10-04','2021-12-06','Fall session 2021'),('sources/sp-archive/2022-spring/*Spring Minutes.pdf','2022-01-10','2022-05-02','Spring session 2022'),
 ('sources/sp-archive/2022-summer/*Summer Minutes.pdf','2022-05-23','2022-09-12','Summer session 2022'),
 ('sources/aim/2022-2023_Term/*603974c2/*.pdf','2022-10-03','2023-02-20','Journal, October 3, 2022 to February 20, 2023')]
def pages_of_minutes(t):   # the pages of a binder from the heading of the last meeting's minutes to its adjournment
    P=t.split('\f'); s=None
    for i,x in enumerate(P):
        y=re.sub(r'\s+',' ',x)
        if s is None and (re.search(r'DAILY MINUTES',y) or re.search(r'(?i)called the (?:Student Body )?Congress to order|Congress (?:was called|convened)',y) and not re.search(r'BE IT ENACTED',y)): s=i
        if s is not None and re.search(r'(?i)(?:Congress|Speaker declared (?:the )?Congress) (?:stand )?adjourn|adjourned? (?:to convene|under the previous)|ADJOURNMENT',y): return P[s:i+1]
        if s is not None and i-s>14: return None
    return None
def build():
    for g,a,b,title in VOL:
        if g=='OCR': p=glob.glob('sources/aim/2020-2021/*b9fa33ed/_a_*.pdf')[0]; t='\f'.join(open(x).read() for x in sorted(glob.glob('sources/.cache/ocr21/p-*.txt'))); title+=' (read from the pages by software, with errors)'
        else: p=glob.glob(g)[0]; t=text(p)
        put(a,0,t,p,title,b)
    with cf.ThreadPoolExecutor(6) as x: list(x.map(text,F))
    for p in F:
        b=p.split('/')[-1]
        if any(M[a][3]==p for a in M): continue
        t=None
        m=re.fullmatch(r'Minutes_(\d{4})_(\d\d)_(\d\d)\.pdf',b)
        if m: put('-'.join(m.groups()),1,text(p),p); continue
        if re.search(r'(?i)minutes',b) and '/court/' not in p and not re.search(r'(?i)session|(19|21|22) .*minutes|starter|handbook',b):
            t=text(p); d='2023-02-06' if re.match(r'2[_-]6',b) else folderdate(p)
            if not d:
                y=re.search(r'(?:2\d_)?(20\d\d)',re.sub(r'20\d\d-?(?:20)?\d\d','',p)); s=re.sub(r'\s+',' ',t[:1500]); q=re.search('(?i)'+MRX+r' (\d{1,2}),? (20\d\d)',s)
                z=re.search('(?i)'+MRX+r'[_ ]+(\d{1,2})(?:st|nd|rd|th)?',b) or re.search('(?i)(Jun|Jul|Aug|Sep) (\\d{1,2})',b)
                if z:
                    mo=next(x for x in MON if x.lower().startswith(z[1].lower()[:3]))
                    yr=re.search(r', (20\d\d)',b); yr=yr[1] if yr else q[3] if q else None
                    if '2023-24/(Congress A)' in p: yr='2023' if MON.index(mo)>8 else '2024'
                    if '2023 Spring' in p: yr='2023'
                    if '2022-23/' in p: yr='2022' if MON.index(mo)>8 else '2023'
                    if '/2024_Term/' in p: yr='2024'
                    if 'Summer_Session_2021' in p: yr='2021'
                    if '2026 Term' in p: yr='2026'
                    d=isodate(mo,z[2],yr) if yr else None
                elif q: d=isodate(q[1],q[2],q[3])
            if d: put(d,1 if p.endswith('.docx') else 2,t,p)
            else: print('no date',p[-70:])
        elif ('/court/' not in p or 'Exhibit' in b) and re.search(r'(?i)binder|agenda|^\d+-\d+-2026',b) and p.endswith('.pdf'):
            P=pages_of_minutes(text(p))
            if not P: continue
            s=re.sub(r'\s+',' ',' '.join(P)); q=re.search('(?i)DAILY MINUTES (?:\\w+day,? )?'+MRX+r' (\d{1,2}),? (20\d\d)',s) or re.search('(?i)(?:MON|TUES|WEDNES|THURS|FRI|SATUR|SUN)DAY,? '+MRX+r' (\d{1,2}),? (20\d\d)',s)
            if q: put(isodate(q[1],q[2],q[3]),3,'\n\n'.join(P),p)
            elif p.endswith('6-15-2026.pdf'): put('2026-06-01',3,'\n\n'.join(P),p)
            else: print('no date in binder',p[-60:])
# ---------- what the minutes say was changed on the floor
BN=re.compile(r'C\. ?(B|J\. ?Res|Con\. ?Res|C\. ?R|In\. ?Res|Int\. ?Res|Proc|Res)\. ?(?:No\. ?)?(\d{1,4})\b'); KEY={'B':'CB','J.Res':'CJRes','Con.Res':'CConRes','C.R':'CCR','In.Res':'CINRES','Int.Res':'CINRES','Proc':'CProc','Res':'CRes'}
HEAD=re.compile(r"(?i)\b(?:second(?:ary|-degree) )?(?:AMDT|AMNT|AMENDMENT)\.?,? ?(?:NO\.? ?|#)?(\d{1,2})?\.? ?(?:[-–—:]* ?\(?([A-Z][A-Za-z.' ]+(?:-[A-Z][A-Za-z]+)?)\)?)?")
def one(s): return re.sub(r'\s+',' ',s).strip()
def floor(t,d):
    s=one(re.sub(r'(\w)-\n(?=[a-z])',r'\1',t)); s=re.sub(r'\[Roll Call No[^\]]*\]','',s); out=[]; cur=None; ev=[]
    for m in BN.finditer(s): ev.append((m.start(),'b',(KEY[m[1].replace(' ','')],int(m[2])),m))
    for m in re.finditer(r'(?i)(?:moved?|motioned|made a motion|offered|proposed|asked(?: for)? unanimous consent|requests? unanimous consent|made (?:a|an)(?: \w+)? amendment|made a unanimous consent request|called up by|By unanimous consent on (?:the )?request)[^.;]{0,90}?\b(?:amend(?:ment|ments|ed)?|strik(?:e|ing)|insert|technical|clerical|chang(?:e|ing)|correct(?:ion|ions)?)\b',s): ev.append((m.start(),'a',None,m))
    ev.sort(key=lambda e:e[0])
    for i,(p,k,v,m) in enumerate(ev):
        if k=='b':
            pre=s[max(0,p-160):p]; 
            if re.search(r'(?i)consider|second time|called down|under discussion|debate on|pending|question|business was|consideration of',pre) or cur is None: cur=v
            continue
        a=max(s.rfind('. ',0,p)+2,p-160); nx=next((e[0] for e in ev[i+1:] if e[1]=='a'),len(s)); body=s[a:min(nx,p+900)]
        r=re.search(r'(?i)(not agreed to|disagreed to|agreed to (?:by|via|without)[^.;]{0,40}|agreed to|without objection|objection (?:was|being) heard|an objection|with objection|withdr[ae]wn?|was adopted|adopted|fell|died|failed|no second|\d+ (?:yeas|nays)[^.;]{0,30}|yeas:? \d+[^.;]{0,20})',body[p-a+30:])
        out.append(dict(bill=cur,date=d,text=one(s[a:min(p+330,nx,len(s))]),res=r and r[1]))
    return out
def extra():   # minutes that the reader above misses: a scan, a file with a wrong heading, and binders whose minutes lack the usual closing line
    J=json.load(open('data/minutes-2023-spring.json')); p=glob.glob('sources/aim/2022-2023_Term/*6d9f5e9c/*')[0]
    for d,t in J['text'].items(): put(d,1,t,p,f'Congress, {MON[int(d[5:7])-1]} {int(d[8:])}, 2023 (read from a scan by software, with errors)')
    for d,end,pp in(('2024-04-22','April 22 Minutes.pdf',None),('2026-01-26','February 2, 2026 Binder.pdf',(5,8)),('2026-07-27','/8-10-2026.pdf',(6,8))):
        p=next(p for p in F if p.endswith(end)); t=text(p); M.pop(d,None); put(d,3 if pp else 2,'\n\n'.join(t.split('\f')[slice(*pp)]) if pp else t,p)
def drive():   # the minutes of 2019-20 from the public Google Drive folder of Congress, kept by the Internet Archive
    for j in json.load(open('sources/gdrive/jobs-drive.json')):
        f=j.get('file') or ''; p='sources/'+f if f.startswith('gdrive/') else 'sources/gdrive/files/'+f.split('/')[-1]
        g=re.search(r'Agenda_(0[3-6])\.(\d\d)\.20(?:_?)\.(?:docx|pdf)$',p)
        if g and '-'.join(g.groups()) in('03-30','04-06','04-20','04-27','05-04','05-09','06-29') and os.path.exists(p):   # meetings whose minutes are lost
            t=conv(p) if p.endswith('.docx') else subprocess.run(['pdftotext','-layout',p,'-'],capture_output=True,text=True).stdout
            put(f'2020-{g[1]}-{g[2]}',2,'\n'.join(l.strip() for l in t.replace('\f','\n').split('\n')),next(u for u in j['urls'] if 'web.archive.org' in u),f'Agenda only: Congress, {MON[int(g[1])-1]} {int(g[2])}, 2020'); continue
        if 'Minutes__' not in p or not re.search('/(F19|S20|Su20)_',p) or not os.path.exists(p): continue
        t=conv(p) if p.endswith('.docx') else subprocess.run(['pdftotext','-layout',p,'-'],capture_output=True,text=True).stdout
        b=p.split('__',1)[1]; m=re.search(r'(1[0-2])[-.](\d\d?)(?=[-.])',b); w=re.search(r'([A-Z][a-z]{2,8})\.?[ _]+(\d{1,2})(?!\d)',b)
        d='2019-10-06' if 'Retreat' in b else f'2019-{int(m[1]):02d}-{int(m[2]):02d}' if m else (lambda n:f"{2019 if n>8 else 2020}-{n:02d}-{int(w[2]):02d}")(next(i for i,x in enumerate(MON,1) if x.startswith(w[1][:3])))
        put(d+('b' if d in M and M[d][0]==0 else ''),1,'\n'.join(l.strip() for l in t.replace('\f','\n').split('\n')),next(u for u in j['urls'] if 'web.archive.org' in u),'Congress retreat, October 6, 2019' if 'Retreat' in b else None)
def scribd():   # minutes that IUSA posted on Scribd (tools/scribd_read.py)
    for x in json.load(open('data/scribd.json'))['minutes']: put(x['date'],1,x['text'],x['url'])
def site():   # one agenda from the old website; its minutes have not been found
    p='sources/iustug2/files/uploads__2010__04__IUSA_Agenda-11.30.11.pdf'; put('2010-11-30',2,text(p),'https://web.archive.org/web/20101214205526/http://iusa.indiana.edu/wp-content/uploads/2010/04/IUSA_Agenda-11.30.11.pdf','Agenda only: Congress, November 30, 2010')
def merge():
    p='viewer/archive.js'; A=json.loads(open(p).read()[9:-1]); A['items']=[r for r in A['items'] if not r['id'].startswith('m-')]; A['text']={k:v for k,v in A['text'].items() if not k.startswith('m-')}
    from iudc_hide import hide
    for d in sorted(M):
        rk,title,t,src,end=M[d]; url,where=(src,'the Internet Archive (Google Drive of Congress)' if 'google.com' in src else 'the Internet Archive (old website of student government)' if 'web.archive.org' in src else 'Scribd, posted by IUSA') if src.startswith('https:') else source(src); i='m-'+d
        A['items'].append(dict(id=i,title=title,kind='minutes',num=None,year=int(d[:4]),date=d[:10],vote=None,pages=1,url=url,filed=None,term=term(d),passed=False,modern=1,where=where,end=end,part=rk==3)); A['text'][i]=hide(t.replace('\f','\n\n'),True)
    A['items']=[r for r in A['items'] if not r['id'].startswith('rp-')]; A['text']={k:v for k,v in A['text'].items() if not k.startswith('rp-')}
    for r in json.load(open('data/reports.json')):   # tools/reports.py
        A['text'][r['id']]=r['text']; A['items'].append(dict(id=r['id'],title=r['title'],kind='report',num=None,year=int((r['date'] or r['term'])[:4]),date=r['date'],vote=None,pages=1,url=r['url'],filed=None,term=r['term'],passed=False,where=r['where'],note=r['note'],cat=r['cat']))
    open(p,'w').write('window.A='+json.dumps(A,ensure_ascii=False)+';')
if __name__=='__main__':
    build(); extra(); scribd(); drive(); site(); FL=[x for d in sorted(M) for x in floor(M[d][2],d)]
    if sys.argv[1:]==['floor']:
        for x in FL: print(x['date'],x['bill'],'=>',x['res'],'|',x['text'][:300])
        sys.exit()
    merge()
    for d in sorted(M): print(d,M[d][0],M[d][1][:40],len(M[d][2].split()),'|',M[d][3].split('/')[-1][:50])
