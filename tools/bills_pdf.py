#!/usr/bin/env python3
"""Read the 2021-24 bill PDFs from the IUSG SharePoint archive (sources/sp-archive) into data/bills-2021-24.json.
Bold is added text {+ +}; text crossed by a drawn line is removed text [- -].  Needs PyMuPDF: <venv>/bin/python -I tools/bills_pdf.py"""
import pymupdf,re,os,json,glob,sys,collections
from concurrent.futures import ProcessPoolExecutor
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); R='sources/sp-archive/'
Z=dict.fromkeys(map(ord,'\u200b\u200c\u200d\ufeff\u00ad'),None)
LIST=re.compile(r'^\((?:[a-z]{1,2}|[ivx]{1,5}|\d{1,2}|[A-Z])\)')
def lines(pdf):
    """[(x0, marked text, plain text)] in reading order, without page headers and footers"""
    out=[]; n=0; carry=0
    for pg in pdf:
        H=pg.rect.height; rules=[]
        for d in pg.get_drawings():
            for it in d['items']:
                r=it[1] if it[0]=='re' else pymupdf.Rect(it[1],it[2]) if it[0]=='l' else None
                if r is not None:
                    r=pymupdf.Rect(min(r.x0,r.x1),min(r.y0,r.y1),max(r.x0,r.x1),max(r.y0,r.y1))
                    if r.height<2 and r.width>1.5: rules.append(r)
        L=collections.defaultdict(list)
        for b in pg.get_text('rawdict')['blocks']:
            for l in b.get('lines',[]):
                for s in l['spans']:
                    bold='bold' in s['font'].lower() or bool(s['flags']&16)
                    for c in s['chars']:
                        ch=c['c'].translate(Z).replace('\xa0',' ')
                        if not ch: continue
                        x0,y0,x1,y1=c['bbox']; base=c['origin'][1]; sz=s['size']; mx=(x0+x1)/2
                        cut=any(r.x0-.5<=mx<=r.x1+.5 and base-.5*sz<(r.y0+r.y1)/2<base-.12*sz for r in rules)
                        L[round(base)].append((x0,x1,ch,'-' if cut else '+' if bold else ' '))
        ks=sorted(L); merged=[]
        for k in ks:   # baselines one unit apart are one line
            if merged and k-merged[-1][0]<=2: merged[-1][1].extend(L[k])
            else: merged.append((k,list(L[k])))
        # margin line numbers: digits standing left of the text block
        for _,cs in merged: cs.sort(key=lambda c:c[0])
        full=[''.join(c[2] for c in cs) for _,cs in merged]
        left=[next(c[0] for c in cs if c[2]!=' ') for (_,cs),t in zip(merged,full) if len(t.strip())>25 and not re.match(r'\s*\d+\b',t)]
        inner=[[c[0] for c in cs if c[2]!=' '][len(m[1])] for (_,cs),t in zip(merged,full) if (m:=re.match(r'\s*(\d{1,4})\s*\D.{12}',t))]
        cutn={}; carry=n; n=0
        for (y,cs),t in zip(merged,full):
            w=re.match(r'\s*(\d{1,4})(?!\d|[.:)-]\S)',t)
            if not w: continue
            vis=[c for c in cs if c[2]!=' ']; k=len(w[1]); nx=vis[k][0] if len(vis)>k else None; m0=min(inner) if len(inner)>4 else min(left+inner+[1e9])
            if (n<int(w[1])<=n+14 or not n and carry<int(w[1])<=carry+14) and vis[k-1][1]<m0-2 and (nx is None or nx-vis[k-1][1]>5): cutn[y]=len(w[0]); n=int(w[1])
        for y,cs in merged:
            if y in cutn:
                k=cutn[y]; g=0
                # the number may sit right against the text: drop exactly its digits
                cs=cs[k:]
                while cs and cs[0][2]==' ': cs=cs[1:]
                if not cs: continue
            t=''; m=''; last=None; gap=4.5 if sum(c[2]==' ' for c in cs)>2 else 2
            for x0,x1,ch,k in cs:
                if last is not None and x0-last>gap and ch!=' ' and not t.endswith(' '): t+=' '; m+=k if m and m[-1]==k else ' '
                t+=ch; m+=k; last=x1
            if not t.strip(): continue
            p=re.sub(r'\s+',' ',t).strip()
            if (y<62 or y>H-62) and (re.fullmatch(r'[-– ]*\d{1,3}[-– ]*',p) or re.fullmatch(r'(CEA|CECR|CEIR|C\. ?B\.|CB|C\.? ?C(on)?\.? ?Res\.?|Amdt\.?)[^a-z]{0,40}|.{0,60}\b(INT|RPT|ENR|FINAL|CB|CEA) ?.{0,30}\d',p)): continue
            if (y<62 or y>H-62) and re.match(r'(Jan|Feb|Mar|Apr|May|June?|July?|Aug|Sept?|Oct|Nov|Dec)[a-z]*\.? \d+, 20\d\d .{0,25}(INT|RPT|RPTD|FLR|ENR|AMD)?',p) and len(p)<50: continue
            i=len(t)-len(t.lstrip()); out.append((cs[i][0],t,m))
    return out
def mark(t,m):
    o='';cur=' '
    # word by word, so that a stray character does not split a word
    for w in re.finditer(r'\s+|\S+',t):
        s=m[w.start():w.end()]; k=max('-+ ',key=s.count) if w[0].strip() else None
        if k is None: o+=' '; continue
        if k!=cur:
            sp=o.endswith(' '); o=o.rstrip(' ')
            if cur!=' ': o+={'+':'+}','-':'-]'}[cur]
            if sp: o+=' '
            if k!=' ': o+={'+':'{+','-':'[-'}[k]
            cur=k
        o+=w[0]
    if cur!=' ': o=o.rstrip()+{'+':'+}','-':'-]'}[cur]
    return o.strip()
def paras(ls):
    P=[]; body=None; prev=''
    for x,t,m in ls:
        p=re.sub(r'\s+',' ',t).strip(); ended=bool(re.search(r'([;:.,—”"]|\b(?:and|or))$',prev)) or not prev
        new=not P or bool(re.match(r'(SECTION|Section|ARTICLE|TITLE|CHAPTER) \d',p)) or bool(re.match(r'Sec\. [\d.]+',p) and ended) or bool(LIST.match(p) and ended)
        if not new:
            f,n,c=body   # first-line x, lines so far, continuation x
            if n==1: new=x-f>6 or f-x>30
            else: new=abs(x-c)>6 and ended
        if new: P.append([t,m]); body=(x,1,None)
        else:
            f,n,c=body; P[-1][0]+=' '+t; P[-1][1]+=(m[0] if P[-1][1].rstrip()[-1:]==m.lstrip()[:1] else ' ')+m; body=(f,n+1,x if n==1 else c)
        prev=p
    return [mark(t,m) for t,m in P]
def unnumber(p):   # line numbers that were run into the text: strip k, k+1, k+2 ... in order
    m=re.match(r'(\{\+|\[-)?(\d{1,4}) (?=\S)',p)
    if not m: return p
    n=int(m[2]); o=(m[1] or '')+p[m.end():]; hits=1; i=0
    while (x:=re.compile(rf'(?<= ){n+1} (?=\S)').search(o,i)): o=o[:x.start()]+o[x.end():]; i=x.start(); n+=1; hits+=1
    return o if hits>2 or re.match(r'\W*(SECTION|Sec\.|Be it)',o) else p
def read(p):
    try: d=pymupdf.open(p); L=lines(d)
    except Exception as e: return p,None,str(e)
    return p,[unnumber(re.sub(r' +([,;.])',r'\1',x)) for x in paras(L)],sum(c=='-' for _,_,m in L for c in m)
# ---------- which file is which.  Act numbers from the Recorder's indexes; for 2022-23 matched by the sections each act is credited with
F={1001:(1,'2021-10-22'),1002:(2,'2021-11-02'),1004:(3,'2021-11-10'),1003:(4,'2021-12-01'),1009:(5,'2021-12-01'),1005:(6,'2021-12-05'),1007:(7,'2021-12-05')}
S={1003:(8,'2022-02-01'),1004:(9,'2022-02-08'),1006:(10,'2022-03-02'),1010:(11,'2022-03-29'),1012:(12,'2022-03-29'),1002:(13,'2022-03-31'),1013:(15,'2022-04-07'),1005:(17,'2022-04-13'),1011:(18,'2022-04-13'),1014:(19,'2022-04-15'),1019:(20,'2022-04-19'),1001:(21,'2022-04-26'),1020:(23,'2022-05-06')}
SC={2:(14,'2022-04-04'),4:(16,'2022-04-11'),5:(22,'2022-05-02')}
A24={1001:'2023-10-31',1002:'2023-10-31',1003:'2023-11-06',1004:'2023-11-15',1005:'2023-10-31',1007:'2023-11-06',1010:'2023-11-06',1011:'2023-10-31',1012:'2023-11-15',1013:'2023-11-29',1014:'2023-12-05',1015:'2023-11-15',1016:'2023-11-15',1017:'2024-01-23'}
def classify(p):
    q=p[len(R):]; top=q.split('/')[0]; f=os.path.basename(q)
    if re.search(r'CEIR|C\. In\. Res|CEP|Proc|Index|Rule for|C\. ?Res|CRes|CER|CEHR|Cmte|Rpt[_ ]|Report|Binder|Agenda|Minutes|Nomination|Appt|Final Rpt|Res 1 |Removal',f) and not re.search(r'C\.? ?C(on)?\.? ?Res|CECR|CCRes',f): return None
    r=re.search(r'(CECR|C\.? ?C(?:on)?\.? ?Res\.?|CCRes|CCR) ?(\d+)',f) or re.search(r'(CECR|C\. C\. Res\.) (\d+)',q); b=re.search(r'\b(1\d{3})\b',f) or re.search(r'(?:CEA|C\.? ?B\.?) ?(1\d{3})',q)
    if not b and not r: return None
    kind='CR' if r and not re.search(r'(CEA|C\.? ?B\.?|Amdt\.) ?1\d{3}',f) else 'CB'; num=int((r[2] if kind=='CR' else b[1]))
    st='veto message' if 'Veto Message' in f else 'engrossed' if 'Vetoed' in f else 'amendment' if re.search('Amdt|Amended',f) else 'introduced' if re.search(r'Introduced|\bINT|\b[Ii]nt\b|Initial|INTR',f) else 'reported' if re.search(r'R(e)?p(or)?te?d?\b|RPT|Reported',f) else 'enrolled' if re.search(r'CEA|CECR|Signed',f) else 'latest'
    if top=='single': return dict(term='2024' if num==1010 else '2025',session=None,kind='CB',num=num,stage='enrolled',failed=False,act='IUSG.24-10' if num==1010 else 'IUSG.25-26-4',date=None,title=None)
    fail='(b) Failed' in q; act=dt=None; t=re.search(r'(?:CEA|C\. ?B\.|C\. C\. Res\.|CB|CECR|CCRes) ?\d+ ?- ?([^/]+)/',q); title=t and t[1].replace('_l','’l').replace(' _ ',' & ').strip()
    if top in('2021-fall','2022-spring'):
        ses='Fall' if top=='2021-fall' or 'Fall CEA 1008' in q else 'Spring'; a=(F if ses=='Fall' else S if kind=='CB' else SC).get(num)
        if a and not fail: act,dt=f'IUSG.21-22-{a[0]}',a[1]
        return dict(term='2021-22',session=ses,kind=kind,num=num,stage=st,failed=fail,act=act,date=dt,title=title)
    if top=='2022-23':
        a={1003:1,1006:6,1008:7,1007:9,1017:15,1021:21}.get(num) if kind=='CB' else None
        return dict(term='2022-23',session=None,kind=kind if kind=='CB' else 'CCONRES',num=num,stage='enrolled' if 'SIGNED' in f else st,failed=False,act=a and f'IUSG.22-23-{a}',date={15:'2023-02-11'}.get(a) if 'SIGNED' in f else None,title=None)
    if 'Spring Congress' in q:
        return dict(term='2023',session=None,kind=kind if kind=='CB' else 'CCONRES',num=num,stage=st,failed=False,act=f'IUSG.20-23-{num-1000}' if kind=='CB' and num in(1011,1012,1013) else None,date={1011:'2023-08-08',1012:'2023-09-12',1013:'2023-08-23'}.get(num) if st=='enrolled' else None,title=title)
    if top=='2023-24': return dict(term='2023-24',session=None,kind=kind if kind=='CB' else 'CCONRES',num=num,stage=st,failed=False,act=f'IUSG.23-24-{num-1000}' if kind=='CB' and ('(f) Enacted' in q or num==1038) else None,date=A24.get(num) if st=='enrolled' else None,title=title)
# enrolled prints since 2024 that exist only as PDF (tools/rebuild.py reads the Word files itself)
AX='sources/aim-extracted/'; NEW={'2024':AX+'2024_Term/Legislation__45333994','2024-25':AX+'2024-2025_Term/Legislation__454904ab','2025':AX+'2025_Term/Legislation__8f190a2e','2025-26':AX+'2025-2026_Term/Legislation__7b0f50a6','2026':'sources/sharepoint/2026-legislation'}
def newer():
    for term,r in NEW.items():
        for d,_,fs in sorted(os.walk(r)):
            if any(f.endswith('.docx') and re.search('ENR|CEA|To Sign',f) and 'mendment' not in f for f in fs): continue
            E=[f for f in sorted(fs) if f.endswith('.pdf') and re.search('ENR|CEA|FINAL',f)]; E=[f for f in E if not('Signed' in f and f.replace(' Signed','') in E)]
            for f in E:
                m=re.match(r'(CEA|C\.? ?In\.? ?Res|C\.? ?Con\.? ?Res|C\.? ?Res)\.? *(\d+)',f)
                if not m or (term,m[2]) in(('2024','1010'),('2025','1016')): continue   # those two are in single/
                k={'CEA':'CB','CINRES':'CINRES','CCONRES':'CCONRES','CRES':'CRES'}[re.sub(r'[ .]','',m[1]).upper()]
                yield os.path.join(d,f),dict(term=term,session=None,kind=k,num=int(m[2]),stage='enrolled',failed=False,act=None,date=None,title=None)
def ocr(p):
    import subprocess,tempfile
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(['pdftoppm','-r','200','-gray',p,t+'/p'],check=True)
        x='\n\n'.join(subprocess.run(['tesseract',f,'-','--psm','6'],capture_output=True,text=True).stdout for f in sorted(glob.glob(t+'/*.pgm')))
    ls=[l.strip() for l in x.split('\n')]; P=[]
    for l in ls:
        if not l: continue
        if P and not re.match(r'(SECTION|SEC|Sec\.|\(|[A-Z][a-z]+ \d+(th|st|nd|rd)? ?[-–—])',l) and not re.search(r'[.;:”"]$|and$|or$',P[-1]): P[-1]+=' '+l
        else: P.append(l)
    return P
def read2(p):
    q,t,n=read(p); t=t and [re.sub(r'(§ ?\d+-(?:\d+-)?) (?=\d)',r'\1',x) for x in t]   # a citation that wrapped after its hyphen
    return (q,ocr(p),0) if not t or sum(map(len,t))<200 else (q,t,n)
if __name__=='__main__':
    X=dict(newer())
    ps=[p for p in sorted(glob.glob(R+'20*/**/*.pdf',recursive=True)) if classify(p)]+sorted(glob.glob(R+'single/*.pdf'))+sorted(X)
    out=[]; bad=[]; seen=set()
    with ProcessPoolExecutor(10) as ex:
        for p,t,n in [*ex.map(read,[p for p in ps if p not in X]),*ex.map(read2,sorted(X))]:
            c=X.get(p) or classify(p)
            if not t or sum(map(len,t))<200: bad.append(p); continue
            x='\n'.join(t); h=(c['term'],c['session'],c['kind'],c['num'],re.sub(r'\W','',x))
            if h in seen: continue
            seen.add(h); out.append(dict(c,file=os.path.basename(p),src=p,struck=n,paras=t))
    json.dump(out,open('data/bills-2021-24.json','w'),ensure_ascii=False,indent=0)
    print(len(ps),'files',len(out),'kept'); print(collections.Counter((o['term'],o['stage']) for o in out)); print('no text:',*bad,sep='\n  ')
