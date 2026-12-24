#!/usr/bin/env python3
"""Decode the 2020-21 Acts volume. Its PDF maps characters wrongly, but glyph numbers in its fonts are
standard (glyph = ASCII - 29), so the text is recovered exactly, not guessed. Needs pymupdf.
Also splits the 2019-20 volume (Word). Bold = added, struck = removed, as the volumes' printing code says.
Usage: acts_2020.py [PAGES.json]   Writes data/acts-2019-21.json: {act: [paragraph, ...]} with {+added+} [-struck-]"""
import pymupdf,glob,sys,json,collections,re,os,unicodedata
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import docx_text
from docx_text import conv
HI={1151:'⅓',134:'§',171:'…',177:'–',178:'—',179:'“',180:'”',181:'‘',182:'’',404:'●'}
unk=collections.Counter()
def decode(path,byglyph=True):   # byglyph=False trusts the PDF's own character map
  pages=[]
  for n,p in enumerate(pymupdf.open(path)):
    rules=[r['rect'] for r in p.get_drawings() if r['rect'].width>1 and r['rect'].height<2]
    ch={}
    for s in p.get_texttrace():
        for u,gid,o,b in s['chars']:
            c=(chr(gid+29) if 3<=gid<=97 else HI.get(gid)) if byglyph else unicodedata.normalize('NFKC',chr(u)) if chr(u).isprintable() and u!=0xfffd else (' ' if u<33 or u in (0xa0,0xad) else None)
            if c is None: unk[(s['font'],gid,n+1)]+=1; c='\ufffd'
            if not c.strip(): continue
            x0,x1,y=b[0],b[2],o[1]; mid=(x0+x1)/2
            st=any(r.x0-1<=mid<=r.x1+1 and y-0.45*s['size']<=r.y0<=y-0.1*s['size'] for r in rules)
            ch[(round(y,1),round(x0,1),c)]=(y,x0,x1,c,'Bold' in s['font'],'Italic' in s['font'],st,s['size'])
    L=[]
    for c in sorted(ch.values(),key=lambda c:(c[0],c[1])):
        if L and abs(L[-1][0][0]-c[0])<3: L[-1].append(c)
        else: L.append([c])
    out=[]
    for l in L:
        l.sort(key=lambda c:c[1]); runs=[]; px=None
        for y,x0,x1,c,b,i,st,z in l:
            sp=' ' if px is not None and x0-px>0.13*z else ''
            if runs and runs[-1][1:]==[b,i,st]: runs[-1][0]+=sp+c
            else:
                if runs and sp: runs[-1][0]+=' '
                runs.append([c,b,i,st])
            px=x1
        out.append(dict(y=round(l[0][0],1),x0=round(l[0][1],1),x1=round(l[-1][2],1),runs=runs))
    pages.append(out)
  return pages
P=glob.glob('sources/aim/2020-2021/Acts*/*.pdf')[0]; pages=decode(P)
if len(sys.argv)>1: json.dump(pages,open(sys.argv[1],'w'),ensure_ascii=False)
print('pages',len(pages),'unmapped glyphs',dict(unk))
EN=re.compile(r'^(\(?[A-Za-z0-9]{1,4}[.)]|SECTION \d+|Sec\. \d|WHEREAS|THEREFORE|BE IT|●)')
def mk(runs):
    o=''
    for t,b,i,s in runs:
        k=t.strip()
        if not k: o+=t; continue
        l=t[:len(t)-len(t.lstrip())]; r=t[len(t.rstrip()):]
        o+=l+(f'[-{k}-]' if s else f'{{+{k}+}}' if b else k)+r
    return o
def paragraphs(pages,top=60):
    lines=[]
    for n,p in enumerate(pages,1):
        p=[l for l in p if l['y']>=top and (top or not re.fullmatch(r'\W*\d{1,2}\W*',''.join(r[0] for r in l['runs'])))]
        if not p: continue
        X=sorted(l['x1'] for l in p); R=X[-1] if top else X[int(len(X)*.88)]
        num=[l for l in p if re.match(r'[\d:;<=>?@]{1,3} ?$',l['runs'][0][0]+' ') or re.match(r'[\d:;<=>?@]{1,3} ',l['runs'][0][0])]
        if not top and len(num)>.6*len(p):   # printed line numbers
            for l in num: l['runs'][0][0]=re.sub(r'^[\d:;<=>?@]{1,3} ?','',l['runs'][0][0]); l['x0']+=20
        for l in p: lines.append(dict(l,n=n,R=R,raw=''.join(r[0] for r in l['runs'])))
    paras=[]; prev=None
    for l in lines:
        raw=l['raw'].strip(); brk=True
        if prev:
            w=len(raw.split()[0])*5.6+3 if raw else 0
            same=l['n']==prev['n']; gap=same and l['y']-prev['y']>20
            fit=prev['x1']+w<prev['R']-6
            brk=gap or fit or (l['x0']>prev['x0']+10 and not EN.match(paras[-1]['raw']) and l['x0']>150) or bool(EN.match(raw) and l['x0']>150 and (l['x0']!=prev['x0'] or EN.match(prev['raw'].strip())))
        if re.fullmatch(r'_{10,}|(IUSG|PR)\.20-21-\d+',raw) or (prev and re.fullmatch(r'_{10,}|(IUSG|PR)\.20-21-\d+',prev['raw'].strip())): brk=True
        if re.match(r'Sec\. \d+(\.\d+)?\. ?(\(|[A-Z])|Section \d+(?: ?\d+)? ?: |(ARTICLE|TITLE) \d+\. [A-Z]{3}',raw) and not (prev and re.search(r'(SECTION|FOLLOWS|\])\W*$',prev['raw'].strip()) and raw.startswith('Section')): brk=True
        if brk: paras.append(dict(raw=raw,runs=[list(r) for r in l['runs']],n=l['n'],x0=l['x0']))
        else:
            q=paras[-1]; sp='' if q['raw'].endswith('-') else ' '; q['raw']+=sp+raw; q['runs'][-1][0]+=sp
            for r in l['runs']:
                if q['runs'][-1][1:]==r[1:]: q['runs'][-1][0]+=r[0]
                else: q['runs'].append(list(r))
        prev=l
    return paras
paras=paragraphs(pages)
A=collections.OrderedDict(); cur=None
for i,q in enumerate(paras):
    if re.fullmatch(r'_{10,}',q['raw']): cur=None; continue
    m=re.fullmatch(r'(IUSG|PR)\.20-21-(\d+)',q['raw'])
    if m and q['n']>10 and paras[i+1]['raw'].startswith('['): cur=f'{m[1]}.20-21-{m[2]}'; A[cur]=[]; continue
    if q['n']>=194: break
    if cur: A[cur].append(q)

OUT={k:[re.sub(r' +',' ',mk(q['runs'])).strip() for q in v] for k,v in A.items()}
f=[x for x in glob.glob('sources/aim/2019-2020/**/*.docx',recursive=True)+glob.glob('sources/aim-extracted/2019-2020*/**/*.docx',recursive=True) if 'Acts' in x][0]
docx_text.BOLD=True
L=[re.sub(r' +',' ',re.sub(r'\{\+(\s*)\+\}',r'\1',re.sub(r'[ \t\xa0]+',' ',l))).strip() for l in conv(f,True).split('\n')]; cur=None
for i,l in enumerate(L):
    l0=re.sub(r'[{}+]','',l).strip()
    if re.fullmatch(r'(IUSG|PR)\.19-20-\d+',l0) and any('[Formerly' in x[:14] for x in L[i+1:i+4]): cur=l0; OUT[cur]=[]; continue
    if re.fullmatch(r'_{8,}',l0) or l0.startswith('PROCLAMATIONS OF INDIANA') or l0.startswith('TABLE OF CITATIONS') or l0.startswith('CONFIRMED APPOINTMENTS'): cur=None
    if cur and l: OUT[cur].append(l)
json.dump(OUT,open('data/acts-2019-21.json','w'),ensure_ascii=False,indent=0)
c=collections.Counter(k.rsplit('-',1)[0] for k in OUT); print(dict(c))
for t in('IUSG.19-20','IUSG.20-21','PR.19-20','PR.20-21'):
    n=sorted(int(k.rsplit('-',1)[1]) for k in OUT if k.startswith(t)); print(t,'missing',[x for x in range(1,n[-1]+1) if x not in n])

# ---------- individual bill files, 2020-21
BASE='sources/aim-extracted/2020-2021/'; BO=[]; words=set(w for v in OUT.values() for p in v for w in re.findall('[a-z]{3,}',p.lower()))
for f in sorted(glob.glob(BASE+'**/*.pdf',recursive=True)):
    r=f[len(BASE):]; ses=r.split('_')[0]; nm=os.path.basename(f)
    if not re.search(r'/(\(.\) )?(Acts|Bills|Constitution Resolutions|Failed)/',r) or re.search('Nominat|Proclam|Internal|Index|Agendas',r): continue
    m=re.search(r'/(?:C?EA|Bill|C\. ?B\.|CB|C?ECR|C\.C\.R\.) ?(\d+) - ([^/]+)/',r)
    if not m: print('skip',r); continue
    cr=bool(re.search(r'/C?ECR ',r)); rpt=re.search(r'(Rpt|Report)\.pdf$',nm)
    if rpt and 'Reported' not in nm: continue
    st='amendment' if re.search('Am(en)?dt',nm) else 'introduced' if re.search('Filed|Introduced',nm) else 'reported' if re.search('Reported|S\\. Rep',nm) else 'engrossed' if re.search('Engrossed|^EB',nm) else 'enrolled'
    best=None
    for mode in (True,False):
        n0=unk.copy(); ps=[re.sub(r' +',' ',mk(q['runs'])).strip() for q in paragraphs(decode(f,mode),0)]; ps=[re.sub(r' +',' ',re.sub('[\ufff0-\uffff\ue000-\uf8ff]','',p)).strip() for p in ps]; ps=[p for p in ps if re.search(r'\w',p) and not re.fullmatch(r'\W*_{5,}\W*',p)]
        un=sum((unk-n0).values()); tx=re.sub(r'\[-|-\]|\{\+|\+\}','',' '.join(ps)).lower(); w=re.findall('[a-z]{3,}',tx); q=sum(x in words for x in w)/max(1,len(w)) if len(w)>20 else 0
        q-=un/max(1,len(tx))
        if best is None or q>best[0]: best=(q,ps,mode,un)
    q,ps,mode,un=best
    BO.append(dict(session=ses,kind='CR' if cr else 'CB',num=int(m[1]),name=m[2],failed='Failed/' in r and 'Passed/' not in r,rejected='Amdts Failed' in r,stage=st,file=nm,src=f,quality=round(q,3),unmapped=un,mode='glyph' if mode else 'pdf',text='\n\n'.join(ps)))
json.dump(BO,open('data/bills-2020-21.json','w'),ensure_ascii=False,indent=0)
print(len(BO),'bill files; low quality:',[(b['file'],b['quality'],b['mode'],b['unmapped'],len(b['text'])) for b in BO if b['quality']<.95])
print(collections.Counter((b['session'],b['stage']) for b in BO))
