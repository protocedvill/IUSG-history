#!/usr/bin/env python3
"""Standing Rules and Election Code, split and dated like the Constitution and the Bylaws. Imported by tools/rebuild.py.
split(text) cuts one copy of the rules of 2021 or later into rules and clauses. history(copies, measures) follows every clause from
copy to copy and gives each reworded passage to the resolution whose text has it. parts() and code() cut the older rules and the election codes."""
import re,difflib,collections
ROM=dict(I=1,V=5,X=10,L=50)
def rn(s):
    if s.isdigit(): return int(s)
    n=0; s=s.upper()
    for a,b in zip(s,s[1:]+' '): n+=-ROM[a] if ROM.get(b,0)>ROM[a] else ROM[a]
    return n
def roman(n):
    o=''
    for v,s in((10,'X'),(9,'IX'),(5,'V'),(4,'IV'),(1,'I')):
        while n>=v: o+=s; n-=v
    return o
W=lambda s:re.findall(r"[a-z0-9']+",s.lower().replace('’',"'"))
bare=lambda s:re.sub(r'\W','',s.lower())
CAPS=r"(\d+)\. ([A-Z][A-Z ,\-–—’'&/]{2,}[A-Z])(?=[.:]|$| \()"
def tidy(t):
    """drop the contents list, the running heads and the page numbers of the PDF copies"""
    o=[]
    for l in t.split('\n'):
        m=re.match(r'STANDING RULES OF THE \d{4}-\d{4} IU STUDENT BODY CONGRESS ?(.*)$',l)
        if m:
            if o: o[-1]=re.sub(r' \d{1,2}$','',o[-1])
            l=m[1]
        if l: o.append(l)
    if o: o[-1]=re.sub(r'(?<=[.;]) \d{1,2}$','',o[-1])
    i=max(k for k,l in enumerate(o) if re.match(r'RULE I\.',l)); return o[i:]
def split(t):
    """[(rule number, heading, [(clause, text)])]; clause 0 is what stands under the heading itself"""
    R=[]; app=None
    for l in tidy(t):
        m=re.match(r'RULE ([IVXL]+)\. ?(.*)$',l)
        if m: R.append((rn(m[1]),m[2],[[0,'']])); continue
        if l.startswith('APPENDIX. SELECT'): app=[l.replace(' C. In. Res. 5, SEC. 1, as adopted 10/4/21','\nC. In. Res. 5, SEC. 1, as adopted 10/4/21')]; continue
        if app: app.append(l); continue
        n,h,C=R[-1]; l=re.sub(r'^(\d+)\. (?=\d+\. [A-Z]{3})','',l); c=re.match(CAPS,l)
        if c: C.append([int(c[1]),c[0]+'.\n'+l[c.end():].lstrip('. :')])
        elif len(C)==1 and not C[0][1] and l.isupper(): R[-1]=(n,h+' '+l,C)
        else: C[-1][1]+=('\n' if C[-1][1] else '')+l
    return R,'\n'.join(app) if app else None
def refs(t):
    """clauses that a resolution names: {(rule, clause)}"""
    r=set(); D=r'([IVXL]+|\d+)'
    for m in re.finditer(r'(?i)\brule '+D+r'(?: of the standing rules[^.]{0,40}?)?[,\s]*(?:§+ ?|section |sec\. |clause |cl\. |\()(\d+)',t): r.add((rn(m[1]),int(m[2])))
    for m in re.finditer(r'(?i)\b(?:clause|section|cl\.) (\d+)(?:\(\w+\))* (?:of|or|to|is added to) rule '+D+r'\b',t): r.add((rn(m[2]),int(m[1])))
    for m in re.finditer(r'(?i)\bclause (\d+) and clause \d+ of rule '+D+r'\b',t): r.add((rn(m[2]),int(m[1])))
    return r
class Measure:
    def __init__(s,id,short,name,title,date,bill,text,full=False,extra=(),every=(),note=None,whole=None):
        s.whole=whole   # the rule it rewrites from top to bottom
        s.id,s.short,s.name,s.title,s.date,s.bill,s.full,s.every,s.note=id,short,name,title,date,bill,full,[(' '.join(W(a)),' '.join(W(b))) for a,b in every],note
        s.ins=' '+' '.join(W(re.sub(r'\{\+|\+\}','',re.sub(r'\[-.*?-\]',' ',text,flags=re.S))))+' '; s.all=' '+' '.join(W(re.sub(r'\{\+|\+\}|\[-|-\]','',text)))+' '
        s.pairs={(' '.join(W(a)),' '.join(W(b))) for a,b in re.findall(r'strik(?:e|ing) “([^”]+?),?”[^“”.]{0,60}insert(?:ing)?[^“”.]{0,30}“([^”]+?)[.,]?”',text)}; s.rules=set()
        s.refs=refs(re.sub(r'\s+',' ',re.sub(r'\{\+|\+\}','',text)))|set(extra); s.rules={a for a,_ in s.refs}
def share(w,t):
    """how much of the phrase w stands in the text t, by runs of three words"""
    if not w: return 0
    if len(w)<4: return float(' '+' '.join(w)+' ' in t)
    g=[' '+' '.join(w[i:i+3])+' ' for i in range(len(w)-2)]; return sum(x in t for x in g)/len(g)
PRO={'proclamation','proclamations','enrolled','or','and'}
def score(m,key,d,i,pre,post):
    dw,iw=W(d),W(i); named=key in m.refs
    if (' '.join(dw),' '.join(iw)) in m.every: return 1
    x,y=(' '+' '.join(pre[-4:]+q+post[:3])+' ' for q in(dw,iw)); near=lambda a,b:a and f' {a} ' in x and x.replace(f' {a} ',f' {b} ' if b else ' ')==y
    for a,b in m.every:
        if near(a,b): return 1
        if not b and a in dw and [z for z in dw if z not in PRO]==[z for z in iw if z not in PRO]: return 1
    if any(near(a,b) for a,b in m.pairs): return .9 if named else .75 if key[0] in m.rules else .62
    if iw:
        c=share(pre[-2:]+iw+post[:2],m.ins); s=share(iw,m.ins)
        if len(iw)>=6: return max(c,s*(1 if named else .95))
        return max(c if len(pre[-2:]+post[:2])>1 else 0,s*(.9 if named else .3))
    c=share(pre[-3:]+post[:3],m.ins); s=share(dw,m.all)
    return max(c*(1 if named or m.full else .7),s*(.9 if named else .65 if len(dw)>3 else .2))
TK=re.compile(r"[\w’']+|[^\s\w]")
def hunks(a,b):
    A=[(x[0].lower().replace('’',"'"),x.start()) for x in TK.finditer(a)]; B=[(x[0].lower().replace('’',"'"),x.start()) for x in TK.finditer(b)]
    op=[list(o) for o in difflib.SequenceMatcher(None,[x for x,_ in A],[x for x,_ in B],False).get_opcodes()]; L=[]
    for t,i,j,k,l in op:
        if L and t!='equal' and L[-1][0]=='equal' and len(L)>1 and L[-1][2]-L[-1][1]<=2: _,p,q,r,s=L.pop(); L[-1][2],L[-1][4]=j,l
        elif t=='equal' or not L or L[-1][0]=='equal': L.append(['equal' if t=='equal' else 'x',i,j,k,l])
        else: L[-1][2],L[-1][4]=j,l
    at=lambda T,s,i:T[i][1] if i<len(T) else len(s)
    return [(t!='equal',a[at(A,a,i):at(A,a,j)],b[at(B,b,k):at(B,b,l)]) for t,i,j,k,l in L]
def attribute(key,a,b,M):
    """[(changed, old, new, owner)]: owner is a measure, None if no measure has it, or 0 if only signs, capitals or numbering differ"""
    H=hunks(a,b); o=[]
    for n,(c,x,y) in enumerate(H):
        w=0
        if c and not re.fullmatch(r'\W*(\d{1,2}|[a-z]|[ivx]+)?\W*\|\W*(\d{1,2}|[a-z]|[ivx]+)?\W*',x+'|'+y) and bare(re.sub(r'^\d+\.|\((?:\w|[ivx]+)\)|\b\d\. ','',x))!=bare(re.sub(r'^\d+\.|\((?:\w|[ivx]+)\)|\b\d\. ','',y)):
            pre=W(H[n-1][2]) if n else []; post=W(H[n+1][2]) if n+1<len(H) else []; w=None
            x1,y1=(re.sub(r'\((?:\w|[ivx]+)\)','',z) for z in(x,y))
            S=sorted(((max(score(m,key,x,y,pre,post),score(m,key,x1,y1,pre,post) if W(x1) and W(y1) else 0),not m.full,-k,m) for k,m in enumerate(M)),key=lambda z:(z[0]>=.8 and z[1] and (key in z[3].refs or len(W(x+' '+y))>2),z[0],z[2]),reverse=True)
            if re.fullmatch(r'[\d\s\-–—]*',x+y) or re.fullmatch(r'\(?\w\)\s*\(?',(x+y).strip()): w=0   # only the years of the session
            elif S and S[0][0]>=.6: w=S[0][3]
            else:
                N=[m for m in M if key in m.refs or m.whole and m.whole==key[0]]
                if len(N)==1 and (not W(y) or score(N[0],key,x,y,pre,post)>=.3 or N[0].whole): w=N[0]
        o.append((c,x,y,w))
    # a word or two beside a change of a resolution that names this clause belongs to it
    N=[m for m in M if key in m.refs]
    if len(N)==1 and any(z[3] is N[0] for z in o): o=[(c,x,y,N[0] if w is None and len(W(x+' '+y))<=6 else w) for c,x,y,w in o]
    return o
hsim=lambda a,b:difflib.SequenceMatcher(None,W(a.split('\n')[0]),W(b.split('\n')[0])).ratio()
def tsim(a,b): a,b=set(W(a)),set(W(b)); return len(a&b)/max(1,len(a|b))
def history(copies,M,why):
    """copies: [(date, text)] oldest first. Returns {unit: [version]} and {measure id: [(unit, conf)]}"""
    V=collections.OrderedDict(); live={}; used=collections.defaultdict(list); first=copies[0][0]
    def add(u,d,act,kind,text,**k): V.setdefault(u,[]).append(dict(date=d,rec=d,act=act,kind=kind,conf='uncredited' if act=='checkpoint' else 'inferred',text=text,src=None,**k))
    def give(u,m,kind,text,**k): add(u,m.date,m.id,kind,text,**k); used[m.id].append(u)
    ids=collections.Counter()
    def new(r,n):
        u=f'{r}-{n}' if n else str(r); ids[u]+=1; return u if ids[u]==1 else f'{r}-{n}.{ids[u]}'
    prev=None
    for ci,(d,t) in enumerate(copies):
        R,app=split(t); now={}; ms=[m for m in M if (prev or '')<m.date<=d]; seen=set()
        if app or live.get('A'):
            old=live.get('A')
            if app and not old: give('app-A',next(m for m in ms if m.id.endswith('F5')),'added','APPENDIX A. SELECT COMMITTEES OF FALL 2021\n'+app); live['A']='app-A'
            elif old and not app: add('app-A',d,'checkpoint','no longer printed','',why='The select committees of the fall 2021 session ended with it. The spring session set up its own by C. In. Res. 2 and 3.'); live.pop('A')
        for r,h,C in R:
            C=[(0,0,f'RULE {roman(r)}. {h}\n{C[0][1]}'.rstrip())]+[(c[0],sum(z[0]==c[0] for z in C[1:i]),c[1]) for i,c in enumerate(C) if i]; O={k:u for k,u in live.items() if k!='A' and k[0]==r}; pairs={}
            L=sorted(((1 if n==0==k[1] else 0 if 0 in(n,k[1]) else hsim(x,V[u][-1]['text'])+.6*tsim(x,V[u][-1]['text'])+(.1 if n==k[1] else 0),i,k) for i,(n,_,x) in enumerate(C) for k,u in O.items()),key=lambda z:-z[0])
            for s,i,k in L:
                if s>=.62 and i not in pairs and k not in pairs.values(): pairs[i]=k
            for i,(n,oc,x) in enumerate(C):
                if i in pairs:
                    u=O[pairs[i]]; now[(r,n,oc)]=u; o=V[u][-1]; a=o['text']; seen.add(pairs[i])
                    if a==x: continue
                    if re.sub(r'\s','',a)==re.sub(r'\s','',x): o['text']=x; continue    # only the line breaks differ
                    keys={(r,n),pairs[i][:2]}; J=attribute((r,n),a,x,ms) if len(keys)==1 else min((attribute(k,a,x,ms) for k in keys),key=lambda j:sum(z[3] is None for z in j)); own=[z[3] for z in J if z[0]]
                    ow=sorted({m for m in own if m},key=lambda m:ms.index(m)); lost=any(m is None for m in own)
                    for q,m in enumerate(ow):
                        G=set(ow[:q+1]); done=q==len(ow)-1 and not lost
                        give(u,m,'amended',''.join(y if not c or w in G or w==0 and done else z for c,z,y,w in J))
                    if lost: add(u,d,'checkpoint','unexplained',x,why=why(d,prev))
                    elif not ow: add(u,d,'checkpoint','clerical',x)
                else:
                    u=new(r,n); now[(r,n,oc)]=u; w=W(x); S=sorted(((share(w,m.ins),not m.full,k) for k,m in enumerate(ms)),key=lambda z:(z[0]>=.8 and z[1],z[0]),reverse=True); m=ms[S[0][2]] if S and S[0][0]>=.55 else next((m for m in ms if (r,n) in m.refs),None) if n else next((m for m in ms if any(z[0]==r for z in m.refs)),None)
                    if m: give(u,m,'added',x)
                    else: add(u,d,'checkpoint','first seen' if not ci else 'unexplained',x,**({'why':why(d,prev)} if ci else {}))
        for k,u in live.items():
            if k=='A' or k in seen: continue
            m=next((m for m in ms if k[:2] in m.refs and (m.id.endswith('floor') or re.search(r'strik|repeal',m.ins))),None) or next((m for m in ms if m.whole==k[0]),None) or next((m for m in ms if m.full),None)
            if m: give(u,m,'repealed','',why='Struck out.' if not m.full and m.whole!=k[0] else 'Left out when the rules were rewritten.')
            else: add(u,d,'checkpoint','no longer printed','',why=why(d,prev))
        live={**now,**({'A':live['A']} if 'A' in live else {})}; prev=d
    # number the clauses as the last copy does; one that is gone gives way to one in force
    ren={}; taken=set()
    for u in sorted(V,key=lambda u:(V[u][-1]['text']=='',)):
        if u.startswith('app') or '-' not in u: ren[u]=u; continue
        n=next(v['text'] for v in reversed(V[u]) if v['text']).split('.')[0]; k=f"{u.split('-')[0]}-{n}"; j=2
        while k in taken: k=f"{u.split('-')[0]}-{n}.{j}"; j+=1
        taken.add(k); ren[u]=k
    return {ren[u]:v for u,v in V.items()},{m:[ren[u] for u in L] for m,L in used.items()}
def parts(t):
    """the rules of 2020 and early 2021: [(key, heading, text)], keys like 8 (Part VIII) and 8-A6 (its section A, rule 6)"""
    o=[]; p=0; s=None; want=1
    def cut():   # a section heading that ran into the line before it
        nonlocal s
        m=re.search(r'(?:^|\s)([A-F])\. ([A-Z][A-Z ,&\-]{5,}[A-Z])$',o[-1][2].rstrip())
        if m: o[-1][2]=o[-1][2].rstrip()[:m.start()].rstrip(); s=m[1]; T.setdefault(p,{})[s]=m[2]
        return bool(m)
    T={}; inner=False   # inside a numbered list that is part of a rule
    for l in re.sub(r'\s*_{6,}\s*$','',t.strip()).split('\n'):
        if re.match(r'(?:[a-z]|[ivx]+)\. ',l): inner=bool(re.match(r'[ivx]+\. Subcommittee',l))
        l=re.sub(r'^\d{1,2} (?=[A-F]\. [A-Z]{5})','',l); m=re.match(r'PART ([IVX]+)\. (.*)$',l)
        if m:
            p=rn(m[1]); s=None; want=1; q=re.match(r'(.*?) ([A-F])\. ([A-Z ,&\-]+)$',m[2]); o.append([str(p),f'Part {m[1]}. {q[1] if q else m[2]}','']); 
            if q: s=q[2]; T.setdefault(p,{})[s]=q[3]
            continue
        if not p: continue
        a=re.fullmatch(r'([A-F])\. ([A-Z][A-Z ,&\-]{5,})',l)
        if a: s=a[1]; T.setdefault(p,{})[s]=a[2]; want=1; continue
        r=re.match(r'(\d+)\. ?([A-Z][^.:]{2,90})[.:](.*)$',l) or re.match(r'(\d+)\. ?()(.*)$',l)
        if r and inner and not s: r=None
        if r and int(r[1])==1 and want>1 and not cut() and s: s=chr(ord(s)+1)
        if r and int(r[1]) in(1,want):
            want=int(r[1])+1; o.append([f'{p}-{s or ""}{r[1]}',(f'Section {s}, ' if s else '')+f'Rule {r[1]}'+(f'. {r[2]}' if r[2] else ''),r[3].strip()]); continue
        o[-1][2]+=('\n' if o[-1][2] else '')+l
    return [(k,h,x) for k,h,x in o]
def code(t,gaps=False):
    """an election code: [(key, heading, text)], keys like 3 (Title III) and 3-301"""
    o=[]; p=None; fold=lambda h:h.strip(' .:').capitalize() if h.isupper() else h.strip(' .:')
    for l in t.split('\n')[1:]:
        m=re.match(r'(?i)TITLE ([IVX]+|\d+): ?(.*)$',l); s=re.match(r'Section \(?(\d+)\)?\s*[:.]? ?(.*)$',l)
        if m: p=rn(m[1]); o.append([str(p),f'Title {roman(p)}. {fold(m[2])}','']); continue
        if s and gaps and p is not None and int(s[1])//100==p+1 and not any(z[0]==str(p+1) for z in o): p+=1; o.append([str(p),f'Title {roman(p)}',''])
        if s:
            if p is None: p=0; o.append(['0','Opening sections',''])
            k=f'{p}-{s[1]}'; k+='x'*sum(re.sub('x','',z[0])==k for z in o); o.append([k,f'§ {s[1]}. {fold(s[2])}'.rstrip('. '),'']); continue
        if not o: o.append(['0','Opening text','']); p=0
        o[-1][2]+=('\n' if o[-1][2] else '')+l
    return [tuple(x) for x in o if x[2] or x[0]!='0' or any(z[0].startswith('0-') for z in o)]
