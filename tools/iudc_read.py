#!/usr/bin/env python3
"""IUSA records 1973-2010 from IU Digital Collections -> data/iudc.json (list, votes) and viewer/archive.js (list and texts).
Works on whatever tools/fetch_iudc.py has read so far; run it again after fetching more."""
import json,re,os,sys,datetime,collections
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); I='sources/iudc/items/'
MON='January February March April May June July August September October November December'.split()
def iso(y,m,d):
    try: return datetime.date(y,m,d).isoformat()
    except ValueError: return None
def unwrap(t):
    """drop printed line numbers and join wrapped lines"""
    L=[l.strip() for l in t.split('\n')]; num=sum(bool(re.match(r'\d{1,3}(\s|$|[A-Z])',l)) for l in L)>max(6,len(L)*.25); out=[]; gap=True
    for l in L:
        if num: l=re.sub(r'^(?:\d{1,3}(?=\s|$|[A-Z])|[\W_]{0,2}[\dA-Za-z]{0,2}\d(?=\s))\s*','',l)
        l=re.sub(r'\s+',' ',l).strip()
        if not l or re.fullmatch(r'[\W_\d]{1,4}',l): gap=True; continue
        if out and (not gap or re.match(r'[a-z]',l) and not re.search(r'[.:;]$',out[-1])) and not re.match(r'(WHEREAS|Whereas|THEREFORE|Therefore|RESOLVED|BE IT|Section|SECTION|ARTICLE|Article|Title|TITLE|Chapter|\(?[A-Za-z0-9]{1,3}[.)] |[-•*] )',l) and not (out[-1].isupper() and not l.isupper()):
            out[-1]=out[-1][:-1]+l if re.search(r'[a-z]-$',out[-1]) and l[0].islower() else out[-1]+' '+l
        else: out.append(l)
        gap=False
    return '\n'.join(out)
def meta(t):
    """number, year and date from the archive's own title"""
    m=re.match(r'(?:Senate|Congress|Assembly)?,? ?(\d{1,2}) (\w+)(?: \d+)?,? (\d{4})$',t) or None
    if m and m[2] in MON: return 'minutes',None,iso(int(m[3]),MON.index(m[2])+1,int(m[1])),int(m[3])
    m=re.match(r'(\w+) (\d+), ?(\d{4})$',t)
    if m and m[1] in MON: return 'minutes',None,iso(int(m[3]),MON.index(m[1])+1,int(m[2])),int(m[3])
    s=re.match(r'SEA (\d+)',t); m=re.search(r'\((\d\d)-(\d{1,2})-?\w*\)',t) if s else re.match(r'(\d\d)-(\d{1,2})(?:-\w+)?\b',t); y=None
    if m: y=int(m[1])+(1900 if int(m[1])>50 else 2000)
    n='SEA '+s[1] if s else t.split(' ')[0] if m or t.startswith('IUSA56') else None
    if t.startswith('IUSA56'): y=2004
    ti=t[len(n):].strip() if n else t; ti=re.sub(r'^\(\d\d-[^)]*\)\s*','',ti)
    other=re.search(r'Net-10|Minority Forum|SLCC|Town Council|IUTV',t)
    k='constitution' if re.search(r'onstitution(al)? ?(Amend|and By|for the Ind|al Dut|al Req)|(Amend|to|Amendment to) (the )?(IUSA )?Constitution\b|IUSA Constitution|Change the Constitution|Constitution Amend|onstitutional Amend|IUSA 02|Constitutional Duties',t) and not other and not re.search('Committee',t) else 'bylaws' if re.search(r'y-?[Ll]aw|IPSA',t) and not other and not re.search('Review Comm|Distribute|Interpretation',t) else 'elections' if re.search(r'lections? Codes?|(Approve|Filing|Fall|IUSA|Change|Amend the) (Elections? |Voting )(Filing )?Rules|SEA 073 ',t) and not re.search('to Govern',t) else 'resolution' if n else 'files'
    return k,n,None,y
# read by eye from the scan, where the text recognition failed: (date considered, outcome)
EYE={'fj236m369':('1984-11-13','Failed 9-23-0'),'9p290w200':('1981-03-31','Passed unanimously'),'0r967p289':('1985-03-05','Failed 10-12-3'),'pz50hf84f':('2008-12-02', 'Passed unanimously'),'s7526z24g':('2008-12-02', 'Passed unanimously as amended'),'3r075f55q':('2009-02-10', 'Passed unanimously'),'sb397t54h':('2009-02-10', 'Passed unanimously as amended'),'pc28b4123':('2009-02-10', 'Passed unanimously'),'mw22vs40x':('2009-02-10', 'Passed unanimously'),'2j62sq788':('2009-02-24', 'Passed unanimously'),'jq086586r':('2009-02-24', '24-11'),'05742c24t':('2009-03-10', 'Passed unanimously'),'vt1514832':('2009-03-10', 'Passed unanimously'),'4q77gb827':('2009-03-24', 'Passed unanimously'),'4x51j459x':('2009-03-24', 'Passed unanimously'),'g445d0793':('2009-04-14', 'Passed unanimously'),'9w032q09p':('2009-10-06', 'Passed unanimously'),'3j333n02x':('2010-01-19', 'Withdrawn'),'6682xq40p':('2010-03-30', 'Passed unanimously'),'ks65hz46g':('2010-03-30', 'Passed unanimously'),'6395wt44j':('2010-02-02', '31-7'),'ms35tv79p':('2010-02-02', '29-9'),'js957201n':('2010-02-16', 'Failed 15-15; the Vice President for Congress broke the tie'),
 'p5548b36x':('1985-10-22','Passed in twelve parts, the closest 15-9-3'),'fb494w62v':('1984-03-27', 'Passed, as recalled at the next meeting; the page with the vote is missing'),'qr46rm02j':('1984-03-27', '21-2-0, as amended'),'vq280799q':('1984-03-27', 'Failed 6-17-0'),'tt44q6387':('1983-09-20', '19-0-0'),'sq87cd72n':('1984-01-24', '29-0-0'),'fj236m440':('1983-05-17', '22-0-1'),'xp68m177z':('1984-05-09', '25-0-0, as amended'),'6q1835194':('1983-01-25', '25-1-0'),'6q1835878':('1982-09-21', 'Passed'),'6q1835860':('1982-01-26', 'Passed unanimously'),'vq2807975':('1981-06-23', 'Passed unanimously'),'1j92gt605':('1981-09-15', 'Passed'),'jh344c49v':('1982-02-09', 'Passed'),'mw22vs31z':('1982-06-29', 'Passed unanimously'),'hm50vd02m':(None, 'Passed'),'sj139n07t':(None, '18-0-2'),'vt151467p':('1979-09-25', 'Passed'),'ks65hx41w':(None, 'Passed'),'qn59qq87m':('1983-04-26', '20-0-0'),'xg94j9417':('1983-04-26', '22-0-0'),'db78tz68h':('1974-09-08', 'Passed unanimously'),
 'xg94j8365':('1985-07-02', '11-7-0'),'p2677f921':('1985-05-07', '22-2-0'),'w3763t02p':('1985-11-19', '21-2-0, on a second vote'),'vq280724n':('1985-12-10', '19-1-0'),'3t946b13d':(None, '20-0-0'),'rx914898d':('1986-07-01', '14-7-1'),'8049gr46h':('1986-11-11', '29-0-0'),'c821h428c':('1986-12-09', '24-1-0'),'h415pw550':('1987-04-28', '27-2-0'),'4x51j4538':('1987-09-29', '29-0-0'),'rb68xx97h':('1986-09-30', '26-0-1'),'db78tz06h':('1986-09-30', '27-0-0'),'wh247b416':('1986-09-30', '26-1-0'),'mk61s265r':('1986-09-30', '27-0-0'),'6969zk55m':('1986-09-30', '24-0-1'),'m613ng88v':('1986-09-30', '25-0-2'),'9593vf07x':('1986-09-30', '24-0-0'),'6108vw82j':('1986-09-30', '25-2-0'),'sf268r81v':('1986-09-30', '27-1-0'),'sq87cf81t':('1986-09-30', '24-3-1'),'st74d9913':('1986-10-28', 'Passed'),'4m90fg05t':(None, '26-0-0'),'5m60rc67g':(None, '21-4-3'),'kw52jv908':(None, 'Passed'),'xg94j8454':('1985-10-22', '25-0-0'),
 'q524k8992':('1992-03-24','12-4-3 (failed)'),'6w924x684':(None,None),'v979vp12p':(None,'21-4-0, after both rules were struck out and the question sent to Organizational Affairs instead'),'6q183501p':(None,'Passed 17-8-1, with handwritten changes'),
 'p5548b45w':('1975-03-12','Passed, then rescinded on March 12, 1975'),'8w32rs295':('1996-02-29','32-0-0, reconsidered 28-0-0'),
 'df65vv071':('1996-03-07','30-3-2'),'4m90fg13h':('1999-06-10','Tabled'),'6108vx806':('2009-03-24','Failed 23-13'),'xp68m278f':('1991-03-19','Passed'),'vq280720j':('1995-03-23','Withdrawn'),'1257bc16j':(None,'Withdrawn'),'br86bq87f':(None,None),
 '5138k052b':('1999-08-05','Failed'),'kk91g535c':('1999-08-05','Failed'),'0v838k47r':('1999-08-05','Failed'),'2z10x898s':('2000-08-31','Tabled'),'1831d5225':('2000-08-31','Tabled'),
 'gq67kb54t':('1993-10-21','5-0-0 (Academic Assembly), 20-0-0 (Senate)'),'ff365s381':(None,'Failed'),'kp78h207q':('2009-02-10','Passed unanimously as amended'),'6t0542892':(None,'Failed in committee'),'nz806j895':(None,'Withdrawn'),'k643bm81g':('2010-02-02','Passed by majority'),
 # handwritten on the acts of 1973-87 (SEA 170 and SEA 777 have notes that cannot be read)
 '5t34t562v':(None,'Phone vote after 1973-11-11: 15 yes tallied'),'mk61s328t':(None,'Passed'),'hh63tg03f':('2009-03-24','Passed unanimously'),'b8516805m':('2008-12-02','Passed unanimously'),'v979vn97s':('2008-12-02','Passed unanimously'),'j6731q81t':('2000-05-11','26-1-0'),'m900pf656':('2000-05-11','25-0-0'),'rr172j68n':('1995-05-18','20-0-0'),'1c18f225h':('1995-05-18','16-0-0'),'rj430r11r':('1994-10-06','27-0-4'),'p5548b53k':(None,'Passed'),'d504s6129':(None,'Failed'),'hq37w6840':(None,'Failed'),'kd17dd54b':(None,'Passed'),'v979vp52n':(None,'Amended 17-4-4, then referred to committee'),'n8710b02p':('1977-01-19','Failed 5-15-0'),
 'jq086498b':(None,'Passed'),'9s161r89z':(None,'Passed 19-0-2'),'jm215785r':(None,'Passed 21-1'),'vx022187d':(None,'Passed 25-0-1'),'tb09js033':(None,'Withdrawn'),'qz20tc28z':(None,'Outcome not written; at least 21 yes tallied'),'qv33sf943':(None,'Passed 23-2-1'),
 'f18825234':(None,'Referred to committee'),'3197z7256':(None,'Passed 20-3-3'),'gm80jg19x':(None,'Deferred to the next meeting'),'r781x2407':(None,'Passed 20-0-0'),'37721043j':(None,'Introduced, no action')}
# read from the minutes of a meeting: act -> (meeting, outcome)
BY={'2514p557p':('c247fc26j','Defeated'),'5t34t562v':('wm118808m',None),'8336hm27b':('3f462r489','Sent back to the election committee'),'8s45qw91d':('rn301m18q','Passed for that year only, after a move from committee'),'ft849929v':('jw827x26c','Passed in a new wording and sent to the student vote'),
 '3x8178080':('z603rh957','Passed 22-0-0'),'1z40md220':('z603rh957','Passed 20-0-0'),'jd473g803':('z603rh957','Passed 20-0-0'),'sq87cd93d':('z603rh957','Passed 20-0-0'),'6969zm474':('4f16cn322','Passed 26-0-0'),'w9505m271':('4f16cn322','Passed 26-0-0'),'1z40md238':('4f16cn322','Passed 26-0-0'),'jd473h55z':('4f16cn322','Passed 26-0-0'),'73666q18q':('4f16cn322','Passed 25-0-0'),'n296xj76v':('4f16cn322','Failed 2-21-3'),
 '6q183495r':('5712ms37j','Passed 20-0-0'),'w3763s946':('rj430q65v','Passed in part: Article II, II B.5, IV A.1 and IV A.3 by 23-0-0; IV A.2 failed 20-2-1; Article I not brought up'),
 'kw52jt87r':('3b591v34q','Passed 24-0-0'),'2b88qz10b':('3b591v34q','Passed 22-2-0'),'bn999s05h':('3b591v34q','Failed 19-6-0, then reconsidered 21-4-0; by the Daily Student of March 28, 1985, it went on the ballot'),'qz20tc28z':('3b591v34q','Passed 21-0-0'),
 '7m01c6143':('cj82ks88d','Passed in part: Advertising A 21-1-0 and Article IV D 19-0-0; Advertising B failed 9-13-0 and C failed 14-7-1; the constitution change was withdrawn'),'0c484488x':('db78tz171','Withdrawn'),'2j62sq681':('rj430q67d','Failed 13-7-0 (17 yes votes needed)'),
 'vx022090h':('rj430q67d','Withdrawn'),'9s161r864':('rj430q67d','Failed 11-8-0 (17 yes votes needed)'),'hh63td99v':('rj430q67d','Passed 17-2-0, as a bylaw instead of a constitution change'),'k930cg94k':('rj430q67d','Withdrawn'),'pc28b418r':('rj430q67d','Passed 19-0-0'),'sq87cd82w':('rj430q67d','Passed 17-0-1'),'6w924x60x':('rj430q67d','Withdrawn'),
 'gm80jg19x':('8336hm78t','Not considered: nobody seconded it'),'d504s644k':('tt44q6590','Passed 25-0-0'),'pn89ds457':('9g54z365m','Passed 29-0-1'),'pr76fq124':('s17856543','Passed 31-0-0'),'jd473h58s':('h702qs52d','Tabled indefinitely 27-2-2; brought back as 88-2-8'),'sx61f710b':('b56459687','Passed 27-0-0; approved by the students 1,513 to 411')}
# resolutions whose text changes the bylaws or the election rules, whatever their title says
BL=r"(by-? ?laws?|elections? (?:code|rules)|summer charter|appendix [ab]\b)"
CH=re.compile(r"(?:RESOLVED|enacted|approved)\b.{0,350}?(?:\b(?:amend(?:ed|s|ments?)?|strike|replace[ds]?|insert(?:ed)?|add(?:ed)?|change[sd]?|deleted?|suspend(?:ed)?|revis\w+)\b.{0,160}?"+BL+'|'+BL+r".{0,120}?\b(?:amended|changed|deleted|suspended|replaced|to read|as follows|revised)\b)",re.I)
NOT={**dict.fromkeys(['br86bp84d','bz60df603','rf55zt01x'],'elections'),**dict.fromkeys(['rb68xz88r','cf95jx67m','9k420086r','qr46rm02j','vq280799q'],'bylaws')}   # id -> kind, where that rule is wrong
def vote(t,y):
    h=re.sub(r'[\s_]+',' ',t)[:1500]; d=dt=fd=None
    for m in re.finditer(r'(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})',h[:h.lower().find('dispos') if 'dispos' in h.lower() else 700]):
        z=int(m[3]); z+=0 if z>99 else 1900 if z>50 else 2000; q=iso(z,int(m[1]),int(m[2])) if int(m[1])<13 else None
        if q and y and abs(z-y)<=1:
            if re.search('onsider',h[:m.start()]): dt=dt or q
            else: fd=fd or q
    m=re.search(r'ispos\w+ (?:of|:)?(.{0,60})',h)
    if m:
        s=m[1]; v=re.search(r'(?<!\d)(\d{1,3}) ?[-–—] ?(\d{1,3})(?: ?[-–—] ?(\d{1,3}))?(?!\d)',s); v=None if v and (re.match(r'0\d',v[1]) or sum(int(k or 0) for k in v.groups())>75) else v; w=re.search(r'withdrawn|failed|tabled|passed|unanimous|acc[l1i]amation|voice|consent|defeated|approved',s.split(' RESOLUTION')[0],re.I)
        if re.search('Clause',s): d='Voted on clause by clause; see the text'
        elif v and re.match(r'\s*[-–—]',s): d=None      # a figure is missing in front
        elif v and (v[3] is not None or not w): d=f"{v[1]}-{v[2]}"+(f"-{v[3]}" if v[3] else '')+(' (failed)' if re.search('fail',s,re.I) else '')
        elif w: d={'accl':'Passed by acclamation','acci':'Passed by acclamation','acc1':'Passed by acclamation','unan':'Passed unanimously','voic':'Passed by voice vote','cons':'Passed by consent'}.get(w[0].lower()[:4],w[0].capitalize())
    return dt,fd,d
R=[]; X={}; AUTO=[]
WITHHELD='The text of this folder is not included here, because it holds letters, newspaper stories and working papers rather than records of the law. It can be read at the archive.'
sys.path.insert(0,'tools'); from iudc_hide import hide
for c in json.load(open('data/iudc-catalogue.json')):
    if c['id'] in('xp68m177z','x633fj63w'): c['title']=c['title'].replace('(85-5-','(84-5-')   # numbered 84-5 on the page itself
    k,n,d,y=meta(c['title']); r=dict(id=c['id'],title=c['title'],kind=k,num=n,year=y,date=d,vote=None,pages=0); D=I+c['id']
    try:
        M=json.load(open(D+'/manifest.json')); N=len(M['sequences'][0]['canvases']); T=[open(f'{D}/{i:03d}.txt').read() for i in range(1,N+1)]
    except (FileNotFoundError,ValueError): T=None
    if T is not None and sum(len(x.split()) for x in T)>15:
        r['pages']=N; u=[v for m in M['metadata'] if m['label']=='Persistent URL' for v in m['value']]; r['url']=re.sub('<[^>]+>','',u[0]) if u else None
        if k not in('minutes','files'):
            a,fd,b=vote('\n'.join(T[:1]) if len(T[0].split())>60 else '\n'.join(T[:2]),y); a,b=EYE.get(c['id'],(a,b)); r['date']=a; r['filed']=fd
            st=re.match(r'[\W_]*(?:FINAL?\W*)?(FAILED|WITHDRAWN|TABLED)\b',T[0])   # stamped at the top of the page
            if st and c['id'] not in EYE and st[1].lower() not in (b or '').lower(): b=b+f' ({st[1].lower()})' if b else st[1].capitalize()
            r['vote']=b
            if k=='resolution' and n:
                h=CH.search(re.sub(r'\s+',' ',' '.join(T)))
                if h or c['id'] in NOT: r['kind']=NOT.get(c['id']) or ('elections' if 'lection' in (h[1] or h[2]) and not re.search('by-?laws',h[0].split('ppendix')[0],re.I) or re.search('elections? code',h[0],re.I) else 'bylaws'); AUTO.append((c['id'],r['kind'],c['title']))
            if a and not y: r['year']=int(a[:4])
        X[c['id']]=WITHHELD if k=='files' and not c['title'].startswith('Academic Assembly') else hide(unwrap('\n\n'.join(T)),k in('minutes','files'))
    R.append(r)
D={r['id']:r for r in R}
for a,(m,v) in BY.items():
    if v and D[a]['pages']: D[a].update(vote=v,date=D[m]['date'],by=m)
for a,(d,v,m) in json.load(open('data/minute-votes.json')).items():   # from tools/minute_votes.py
    if D[a]['pages'] and not D[a]['vote'] and a not in EYE: D[a].update(vote=v,date=d,by=m,mv=1)
# acts of 1973-83 carry only a serial number: place an undated one between its dated neighbours
S=sorted([(int(r['num'][4:]),r['year']) for r in R if (r['num'] or '').startswith('SEA') and r['year']])
for r in R:
    if (r['num'] or '').startswith('SEA') and not r['year']:
        q=int(r['num'][4:]); lo=[y for n,y in S if n<q]; hi=[y for n,y in S if n>q]; md=lambda l,z:sorted(l)[len(l)//2] if l else z; r['between']=[md(lo[-7:],1973),md(hi[:7],1983)]
        if r['between'][0]==r['between'][1]: r['year']=r['between'][0]
# not in the collection: the 1973 constitution, typed out from the Indiana Daily Student (tools/fetch_ids.py)
R.append(dict(id='ids-1973-04-11',title='Constitution of 1973, as printed in the Indiana Daily Student before the student vote',kind='constitution',num=None,year=1973,date='1973-04-12',vote='Approved by the students, 2,323 to 1,633',pages=1,filed=None,typed=True,url='https://digitalcollections.iu.edu/concern/paged_resources/v118t626n'))
X['ids-1973-04-11']=re.sub(r'\n(?=(\d+|[A-E])\. )','\n\n',open('data/constitution-1973.txt').read().strip())
# session, short name and title as the modern bills have them, and whether it passed
for r in R:
    m=re.search(r'\b(\d\d)-(\d{1,2})-?\d*',r['title']) if r['num'] else None; y=r['year']; mo=int(m[2]) if m and 0<int(m[2])<13 else None; d=r['date'] or r.get('filed')
    if d and mo is None: y,mo=int(d[:4]),int(d[5:7])
    b=r.get('between'); ses=lambda y,mo:f"{y-(mo<7)}-{(y-(mo<7)+1)%100:02d}"
    r['term']=ses(y,mo) if y and mo else str(y) if y else f'About {b[0]} to {b[1]}' if b else 'Undated'
    if r['num']:
        q=re.search(r'\((\d\d-[^)]*)\)',r['title']) if r['num'].startswith('SEA') else None; r['name']=(r['num'] if r['num'][0] in 'SI' else 'Resolution '+r['num'])+(f' (Resolution {q[1]})' if q else '')
        r['short']=re.sub(r'^\(\d\d-[^)]*\)\s*','',r['title'][len(r['num']):].strip()) or r['title']
    v=r['vote'] or ''; n=re.search(r'(\d+)-(\d+)',v); bad=re.search(r'(?i)fail|withdr|defeat|tabled|referred|not considered|rescinded|introduced|deferred|sent back|not written|struck out',v)
    r['passed']=bool(v) and not bad and (not n or int(n[1])>int(n[2])) and bool(n or re.search(r'(?i)pass|approv|accept',v))
json.dump(R,open('data/iudc.json','w'),ensure_ascii=False,indent=0)
open('viewer/archive.js','w').write('window.A='+json.dumps(dict(items=R,text=X),ensure_ascii=False)+';')
print(len(R),'items',len(X),'read',collections.Counter(r['kind'] for r in R)); print('no year',sum(not r['year'] for r in R)); G=[r for r in R if r['pages'] and r['kind'] in('constitution','bylaws','elections')]
print('governing read',len(G),'with vote',sum(bool(r['vote']) for r in G),'with date',sum(bool(r['date']) for r in G))
if __import__('sys').argv[1:]:
    for a in AUTO: print('by text:',*a)
    for r in G: print(r['num'],r['year'],r['date'],r['vote'],'|',r['title'][:70])
