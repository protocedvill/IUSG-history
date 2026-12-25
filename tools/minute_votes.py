#!/usr/bin/env python3
"""Votes that the minutes of 1983-1991 record for resolutions whose own page leaves the result blank -> data/minute-votes.json.
Reads the texts kept by tools/fetch_iudc.py; tools/iudc_read.py uses the result. Run with -v to compare against the votes already known.
The typewriter of 1983-88 crossed its zeros, which the text recognition often reads as 9, so a count with a 9 in it is left out and only the outcome kept."""
import json,re,os,sys,collections
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B=json.load(open('data/iudc.json'))
def txt(i):
    d=f'sources/iudc/items/{i}'; return re.sub(r'\s+',' ',' '.join(open(f'{d}/{f}').read() for f in sorted(os.listdir(d)) if re.fullmatch(r'\d+\.txt',f))) if os.path.isdir(d) else ''
def key(n):
    m=re.search(r'(?<!\d)(\d\d)-(\d{1,2})-(\d{1,2})\b',n or ''); return (m[1],int(m[2]),int(m[3])) if m else None
R=collections.defaultdict(list)
for x in B:
    if x['kind'] in('minutes','files'): continue
    k=key(x['num']) or key(x['title']); 
    if k: R[k].append(x)
dup=[k for k in R if len(R[k])>1]
H=re.compile(r'(?:Resolution|Resclution|Res\.|Bill)[\s:#]*(?:No\.?)?\s*(?:SS-)?(\d\d)-(\d{1,2})-(\d{1,2})\b')
OUT=re.compile(r'(?i)\b(?:the |this )?(?:resolution|bill)(?: \d\d-\d+-\d+)?(?: as amended| as a whole)?,? (?:was |is |has )?(?:then )?(?:(unanimously) )?(passed|passes|approved|failed|fails|defeated|withdrawn|tabled)(?: (unanimously|by acclamation|by voice vote|by a vote of|with a vote of|by a roll call vote of|by roll call vote))?[ ,(]*(\S{0,12})')
found=collections.defaultdict(list)
def good(seg,m,d):
    if d>='1992': return False
    b=seg[max(0,m.start()-170):m.start()]; own=seg[max(0,m.start()-14):m.start()]
    if re.search(r'(?i)\b(if|unless|when|whether|that|once|before|after|until|unofficially|motion to \w+)\W*(the |this )?$',own+' '): return False
    if re.search(r'(?i)(committee|by) (that )?(the )?$',own): return False
    if re.search(r'(?i)(motion|vote|moved|motioned) (to|on)\b[^.]*$',b[-70:]) and not re.search(r'(?i)and (the |this )?$',own): return False
    aft=seg[m.end()-len(m[4]):m.end()+60]
    if re.search(r'(?i)(out of|in|by|through|from) (the )?\w* ?committee',aft): return False
    v=bool(re.match(r'\(?\S{1,3}[-–]\S{1,3}[-–.]',m[4])); u=m[1] or m[3]
    if m[2].lower() in('withdrawn','tabled'): return False
    return bool(v or u or re.search(r'(?i)(vote|roll|called the question|question (was )?called|no objections?|seconded|acclamation)',b))
for x in B:
    if x['kind']!='minutes' or not x['date']: continue
    t=txt(x['id']); hs=[(m.start(),m.end(),(m[1],int(m[2]),int(m[3]))) for m in H.finditer(t)]
    for n,(a,b,k) in enumerate(hs):
        if k not in R: continue
        e=next((h[0] for h in hs[n+1:] if h[2]!=k),len(t)); seg=re.split(r'(?i)called to order',t[b:min(e,b+9000)])[0]   # an agenda ends where the minutes begin
        os_=[m for m in OUT.finditer(seg) if good(seg,m,x['date'])]
        if not os_: continue
        m=os_[-1]; w=m[2].lower(); v=re.match(r'\(?(\d{1,2})[-–](\d{1,2})[-–](\d{1,2})(?!\d)',m[4]); v=None if v and (x['date']<'1989' and '9' in v[0] or int(v[3])>7 or not 8<=sum(map(int,v.groups()))<=65) else v; un=m[1] or (m[3] or '').lower()=='unanimously'
        if w in('passed','passes','approved'): o='P'
        elif w in('failed','fails','defeated'): o='F'
        elif w=='withdrawn': o='W'
        else: o='T'
        found[k].append((x['date'],x['id'],o,tuple(map(int,v.groups())) if v else None,bool(un),seg[max(0,m.start()-30):m.end()+20]))
O={}; agree=differ=0
for k,L in found.items():
    if len(R[k])>1: continue
    x=R[k][0]; d,m,o,n,un,_=sorted(L,key=lambda l:l[0])[-1];
    if x['vote'] and not x.get('mv'):
        same=(o=='F')==bool(re.search('(?i)fail|defeat',x['vote'])); agree+=same; differ+=not same
        if '-v' in sys.argv and not same: print(x['num'],x['vote'],L[-1])
    O[x['id']]=[d,('Passed' if o=='P' else 'Failed')+(f' {n[0]}-{n[1]}-{n[2]}' if n else ' unanimously' if un else ''),m]
json.dump(dict(sorted(O.items())),open('data/minute-votes.json','w'),indent=0)
print('votes from minutes',len(O),'| known outcomes: agree',agree,'differ',differ)
