#!/usr/bin/env python3
"""Constitutions, bylaws and election rules from before the current text, split like the modern ones.
Reads viewer/archive.js (tools/iudc_read.py). Imported by tools/rebuild.py; run alone, it prints an outline.
editions(T) -> [{doc,key,label,date,src,note,units:[{id,h,t,prev}]}]; codes(T) -> election rules in the form of the modern codes."""
import re,json,os
ROM=dict(I=1,V=5,X=10)
def rn(s):
    s=re.sub(r'[l1|]','I',s.upper()); n=0
    for a,b in zip(s,s[1:]+' '): n+=-ROM[a] if ROM.get(b,0)>ROM[a] else ROM[a]
    return n
WD=dict(One=1,Two=2,Three=3,Four=4,Five=5,Six=6)
def unnumber(L):
    """take out the line numbers of 1993 and 1995 (up to 2150, mixed into the text by the reader) and join the lines again"""
    J='\n'.join(l for l in L if not re.match(r'\W*CONGRESS RESOLUTION (NO\. )?\d\d[-=]+\d+[-=]+\d+\W*$',l))
    M=[m for m in re.finditer(r'(?m)(?<!\S)\d{3,4}(?!\S)',J) if not re.search(r'(Sections?|Title|Resolution|No\.|and|or|to|\$)\s*$',J[:m.start()][-14:])]; N=[int(m[0]) for m in M]; cut=[]
    for i,m in enumerate(M):
        near=sum(0<N[i]-n<=45 for n in N[max(0,i-6):i])+sum(0<n-N[i]<=45 for n in N[i+1:i+7])
        if near>=3 or (m.start()==0 or J[m.start()-1]=='\n') and any(abs(j-i)<4 and j!=i and J[M[j].start()-1]=='\n' for j in range(max(0,i-3),min(len(M),i+4))): cut.append(m)
    for m in reversed(cut): J=J[:m.start()]+J[m.end():]
    J=re.sub(r'(?m)^1\.60 |\bW717 |(?<=\s)(~v4l|1u36|\. 236) ?','',J); o=[]
    for l in J.split('\n'):
        l=re.sub(r'\s+',' ',l).strip(); mk=re.match(r"(\W{0,2}[A-Za-z][a-z]?[.,)]|\d{1,2}[.)]|[ivx]+[.)]|Section|Title|Article|Appendix|APPENDIX|IUSA Bylaws) ?",l)
        if not l or re.fullmatch(r'[\W\d]+|\W*IUSA Bylaws',l): continue
        if o and (l[0].islower() and not mk or not mk and len(o[-1])>50 and not re.search(r'[.;:]$',o[-1])): o[-1]+=' '+l
        else: o.append(l)
    return o
def title(l):
    """a lettered paragraph's heading, if it has one: (heading, rest)"""
    if not l: return None,l
    d=re.match(r'([A-Z][^.:;—–]{2,50}) ?[—–] (?=\S)|((?:[A-Z][\w’\']+|and|of|for|the|to|&| )+)\. (?=\S)',l)
    if d: return (d[1] or d[2]).strip(),l[d.end():]
    if len(l)<=75 and not re.search(r'\b(shall|will|should)\b',l): return l.rstrip(' .:-'),''
    m=re.match(r'([A-Z][^.:;]{2,58})[.:] (?=\S)',l)
    return (m[1],l[m.end():]) if m and not re.search(r'\b(shall|should|will|may|must|is|are)\b',m[1]) else (None,l)
def letters(L):
    """split at A., B., C. in sequence; None unless nearly all parts have headings"""
    pre=[]; P=[]; want=0
    for l in L:
        m=re.match(r"\W{0,2}([A-Z])[a-z]?[.,] ?(.*)$",l)
        if m and (ord(m[1])-65==want or (want and ord(m[1])-65==want+1)): P.append((m[1],m[2],[])); want=ord(m[1])-64
        elif P: P[-1][2].append(l)
        else: pre.append(l)
    if len(P)<2: return L,None
    H=[title(a) for _,a,_ in P]
    if sum(h is None for h,_ in H)>len(H)*.34: return L,None
    return pre,[(k,h or a[:60].rsplit(' ',1)[0]+'…',([r] if r else [])+b) for (k,a,b),(h,r) in zip(P,H)]
def tree(L,rx,word,num=rn):
    """level 1 at rx (number, heading), level 2 at lettered parts"""
    S=[]
    for l in L:
        m=re.match(rx,l)
        if m and (not S or num(m[1])!=S[-1][0]): 
            h,r=title(m[2]) if m[2] else ('','')
            S.append((num(m[1]),h or m[2][:60].rsplit(' ',1)[0]+'…',[r] if r else ([] if h else [m[2]])))
        elif S: S[-1][2].append(l)
    U=[]
    for n,h,b in S:
        pre,P=letters(b); U.append((str(n),f'{word} {n}. {h}'.rstrip('. '),pre if P else b))
        for k,hh,t in P or []: U.append((f'{n}-{k}',f'{k}. {hh}',t))
    return U
def cap(h):
    p,q,r=h.partition('. ')
    if q and len(p)<12: return p+q+cap(r)
    if sum(c.isupper() for c in h)>.6*sum(c.isalpha() for c in h): h=re.sub(r"[A-Za-z][A-Za-z']*",lambda m:m[0] if m[0]=='IUSA' or re.fullmatch('[IVX]+|IU|FCE|CASI|[A-Z]',m[0]) else m[0].capitalize(),h)
    h=re.sub(r'\b(Of|And|The|To|In|For)\b',lambda m:m[0].lower() if m.start() and h[m.start()-2] not in '.:' else m[0],h)
    return h.replace('Leqislative','Legislative').replace('cConst','Const').replace('Iusa','IUSA')
SRC='ids-1973-04-11 xp68m278f br86bq87f td96kn407 rn301m82r 7m01c5198 1j92gt75s 3n204j955 g732dv43k 2f75rw422 fq978g002 gh93hj37d mp48sz91q qn59qp90q'.split()
FIXH={'1991a/10':'Section 10. Congressional Finance Committee and Assembly Internal Budgetary Affairs Committee','1991a/15':'Section 15. President Pro Tempore of the Senate, Speaker of the Assembly, Standing Committees','1991b/8':'Section 8. President Pro Tempore of the Senate, Speaker of the Assembly, Standing Committees','1993/10':'Section 10. Parliamentary Authority','1995/12':'Section 12. Congressional Academic Standing Committees','1973/2-A':'A. Voting Members','1993/2':'Section 2. President Pro Tempore of the Senate','1991/6-I':'I. Removal from Office','1994/5':'Article 5. Executive Branch','1995/14':'Section 14. Organizational Affairs Standing Committee'}
def join(p,e):
    """tie each part of edition e to the part of the edition before it (p) that it continues"""
    W=lambda s:set(re.findall(r'[a-z]{3,}',s.lower()))-{'the','and','section','article','title','chapter','appendix'}
    sim=lambda a,b:len(a&b)/max(1,min(len(a),len(b))) if a and b else 0
    d=lambda x:x['id'].split('/')[1].replace('app-','').count('-'); C=[]
    for u in e['units']:
        for q in p['units'] if p else []:
            hs=sim(W(u['h']),W(q['h'])); a,b=W(u['t']),W(q['t']); ts=len(a&b)/max(1,len(a|b)) if a or b else .3; v=ts+(.45*hs if hs>=.6 else 0)
            if v>=.5 and (d(q)==d(u) or a and b): C.append((v,u['id'],q['id'],u))
    ua,qa=set(),set()
    for v,x,y,u in sorted(C,key=lambda z:-z[0]):
        if x not in ua and y not in qa: u['prev']=y; ua.add(x); qa.add(y)
def build(T):
    T={i:re.sub(r'I?\[USA|\bUSA(?= (Congress|Constitution|Supreme|Finance|Executive|Election|web|Bylaws))','IUSA',t) for i,t in T.items() if i in SRC}
    T['xp68m278f']=T['xp68m278f'].replace('\nB.\nc.\n4. The summer Senate','\n4. The summer Senate').replace('\nStipends.\n1. The stipend for','\nB. Stipends.\n1. The stipend for').replace('\nJudicial.\n1. During','\nC. Judicial.\n1. During')
    X=lambda i,a=0,b=None:[l.strip() for l in T[i].split('\n')[a:b] if l.strip()]
    at=lambda i,p,a=0:next(k for k,l in enumerate(T[i].split('\n')) if k>=a and re.search(p,l))
    E=[]; add=lambda doc,key,label,date,src,note,U:E.append(dict(doc=doc,key=key,label=label,date=date,src=src,note=note,units=U))
    ART=r'(?:ARTICLE|Article) ([IVX]+)[.:]?\s*(.*)$'
    add('con','1973','1973 constitution','1973-04-12','ids-1973-04-11','Approved by the students on April 12, 1973, 2,323 to 1,633. Typed out from the Indiana Daily Student of April 11, 1973.',tree(X('ids-1973-04-11',2),ART,'Article'))
    i='xp68m278f'; a=at(i,r'^PREAMBLE'); b=at(i,r'^Article I\.'); s=at(i,r'^SECTION I\.')
    body=X(i,b,s-1); k=next(j for j,l in enumerate(body) if l.startswith('Article IV, excluding')); body[k-1]+=' '+body.pop(k)
    add('con','1991','1973 constitution as amended to 1991','1991-03-19',i,'The 1973 constitution with its amendments to March 31, 1988 and the revision that the Senate passed on March 19, 1991. The student vote on the revision has not been found; a resolution of 1994 dates the last amendment to March 1991.',[('0','Preamble',X(i,a+1,b))]+tree(body,ART,'Article'))
    add('byl','1991a','Bylaws of March 1991','1991-03-19',i,'Passed by the Senate with the constitution.',tree(X(i,s),r'(?:SECTION|Section) ([IVX]+)\. ?(.*)$','Section'))
    i='br86bq87f'; a=at(i,r'^ARTICLE I '); L=X(i,a); U=[]; n=0
    for l in L:
        m=re.match(r'ARTICLE ([IVX]+)\b ?(.*)$',l); s=re.match(r'\W*Section (\d+)\. ?(.*)$',l)
        if m: n=rn(m[1]); U.append([str(n),f'Article {n}. {m[2].strip().title()}'.rstrip('. '),[]]); fresh=not m[2]
        elif s: h,r=title(s[2]); U.append([f'{n}-{s[1]}',f'§ {s[1]}. {h or "…"}',[r] if r else []]); fresh=False
        elif fresh and l.isupper(): U[-1][1]+='. '+l.title(); fresh=False
        else: U[-1][2].append(l); fresh=False
    add('con','1994','1994 constitution','1994-02-16',i,'The text proposed in resolution 94-2-11, under the date it was filed. The student vote is not on file, but resolutions of 1996 and 1999 cite these articles as the constitution in force. A change of 1996 that joined the two houses was struck down that summer; they were joined in April 1997, and that text has not been found.',[tuple(u) for u in U])
    i='td96kn407'; L=T[i].split('\n'); H=[(1,1,'Student Elections Agency'),(3,2,'Personnel'),(11,3,'Candidates'),(21,4,'Ballots'),(26,5,'Polls'),(40,6,'Tabulation'),(47,7,'Past Legislation'),(49,8,'Student Assembly Districts'),(59,9,'Election Schedule for District Seats'),(71,10,'Parliamentary Authority (added 9-23-73 and 11-12-75)'),(75,11,'Agenda Committee (added 1-19-77)'),(84,12,'Travel Service'),(87,13,'Budget Committee')]
    assert 'BUDGET' in L[87] and 'TRAVEL' in L[84] and 'BALLOTS' in L[22],'SEA 322 was read differently; check its headings'
    skip=re.compile(r'\W*(i |[a-z] )?SEA 0322\W*$|(III|V) \(continued\)|i$|ve$|BALLOTS$|POLLS$|AGENDA COMMITTEE \(added')
    add('byl','1977','Bylaws of 1974 with additions to 1977','1977-01-19',i,'Articles 1 to 9 were approved on March 7, 1974. The latest addition with a date is of January 19, 1977. The scan is poor and the copy breaks off.',[(str(n),f'Article {n}. {h}',[l for l in L[a+1:(H+[(len(L),0,'')])[j+1][0]] if l.strip() and not skip.match(l)]) for j,(a,n,h) in enumerate(H)])
    i='rn301m82r'; add('byl','1991b','Bylaws of August 1991','1991-08-07',i,'Adopted 19-0-1.',tree(X(i,at(i,r'^SECTION I\. ')),r'(?:SECTION|Section) ([IVX]+)\.? (.*)$','Section'))
    SEC=r'(?:Section) ([IVXx]+)\. ?(.*)$'
    def appendix(U,k,name,L,rx,num=None):
        U.append((f'app-{k}',f'Appendix {k}. {name}',[])); cur=U[-1]
        for l in L:
            m=re.match(rx,l)
            if m: n=num(m[1]) if num else rn(m[1].replace('Vv','V')); cur=(f'app-{k}-{n}',f'{"Title" if not num else "Article"} {n}. {m[2].strip(" .")}',[]); U.append(cur)
            else: cur[2].append(l)
    i='7m01c5198'; L=unnumber(X(i,at(i,r'^Section I\. '))); ix=lambda p:next(j for j,l in enumerate(L) if re.search(p,l)); a,b,c=ix('APPENDIX A$'),ix('APPENDIX B$'),ix('APPENDIX C$')
    U=tree(L[:a],SEC,'Section'); appendix(U,'A','Elections Code',[re.sub(r'^Title VIII: Resp','Title VII: Resp',re.sub(r'^Title VII: Campaigning Off','Title XVII: Campaigning Off',l)) for l in L[a+2:b]],r'Title ([IVXv]+)[.:] ?(.*)$'); appendix(U,'B','Summer Charter',[l for l in L[b+1:c] if not l.startswith('INDIANA UNIV')],r'Article (One|Two|Three|Four|Five|Six)\. ?(.*)$',lambda x:WD[x]); appendix(U,'C','Unethical Financial Actions',L[c+2:],r'$^()()')
    add('byl','1993','Bylaws of December 1993','1993-12-09',i,'Adopted 19-0-1. In summer 1996 the bylaws went back to this version.',U); codeA=[re.sub(r'^Title VIII: Resp','Title VII: Resp',re.sub(r'^Title VII: Campaigning Off','Title XVII: Campaigning Off',l)) for l in L[a+1:b]]
    i='1j92gt75s'; k=at(i,r'^Section I\. IUSA',50); L=unnumber(X(i,k)); m=[j for j,l in enumerate(L) if re.search(r'(?i)^\W*(IUSA Bylaws )?appendix [a-d]\W*$',l)]
    add('byl','1995','Bylaws of November 1995','1995-11-16',i,'Adopted 19-7-1 for a single house of Congress. The IUSA Supreme Court found the student vote behind it invalid in summer 1996, and the bylaws went back to those of December 1993.',tree(L[:m[0]] if m else L,SEC,'Section'))
    i='3n204j955'; L=X(i,at(i,r'^Chapter 1\. ')); U=[('1','Title 1. Executive Branch',[])]; t,c=1,0
    for l in L:
        m=re.match(r'Title ([IVX]+): ?(.*)$',l); h=re.match(r'Chapter (\d+)\. ?(.*)$',l); s=re.match(r'\W{0,3}Section (\d+)\.(\d+)\s*(.*)$',l)
        if m:
            v=re.match(r'(.*?) (Left [Vv]acant.*)$',m[2]); t=rn(m[1]); U.append((str(t),f'Title {t}. {v[1] if v else m[2]}',[v[2]] if v else [])); c=0
        elif h: c=int(h[1]); U.append((f'{t}-{c}',f'Chapter {c}. {h[2].strip(" .")}',[]))
        elif s and int(s[1])==c:
            q=s[3]; d=re.match(r'((?:[A-Z][\w,’\']*|and|of|to|the) ?){1,6}(?=(?:The|All|There) )',q); hh=d[0].strip() if d else ''
            U.append((f'{t}-{c}-{s[2]}',f'§ {c}.{s[2]} {hh}'.strip(),[q[len(hh):].strip()] if q[len(hh):].strip() else []))
        elif l.startswith(('Section XVIII','Figure')): pass
        else: U[-1][2].append(l)
    add('byl','2003','Bylaws of October 2003','2003-10-07',i,'Adopted 35-0-0 to fit the 2002 constitution. Titles 3, 4 and 5 were left vacant; the election code followed in November 2003. The next copy found is of April 2010.',U)
    for e in json.load(open('data/scribd.json'))['editions']+json.load(open('data/ia.json'))['editions']: add('byl',e['key'],e['label'],e['date'],None,e['note'],[tuple(u) for u in e['units']]); E[-1].update(url=e['url'],links=[[e['label'],e['url']]])   # tools/scribd_read.py, tools/ia_read.py
    # election rules, written like the modern codes: "Title N: Heading" and "Section N: Heading" on lines of their own
    C=[]; ROMAN='I II III IV V VI VII VIII IX X XI XII'.split()
    def rules(i,label,date,how):
        N=[('Security','Security'),('Elections Commissioner','Elections Commissioner'),('Dates','Dates'),('Locations and Poll Times','Locations and Poll Times'),('Responsibility for Polling Place','Responsibility for Polling Places'),('Contestment Procedures','Contestment Procedures'),('Damage to University Property','Damage to University Property'),('Campaigning Within the Residence Halls','Campaigning Within the Residence Halls'),('Campaigning Off','Campaigning Off Campus'),('On.Campus Advertising','On-Campus Advertising'),('Violations','Violations')]
        o=[]; n=0; L=X(i,at(i,'ELECTIONS? RULES',8)+1)
        for l in L:
            hit=next((j for j in range(n,min(n+3,len(N))) if re.match(r'(?i)[^A-Za-z]{0,3}([a-z] )?([ivxlt]+[.,]\W*)?'+N[j][0],l) and not re.match(r'[A-HJ-UWYZ]\. ',l)),None)
            if hit is not None and (len(l)<75 or re.match(r'(?i)\W*[ivxlt]+\. ',l) or re.match(r'(?i).{0,60}?[:\-–]',l)):
                o.append(f'Title {ROMAN[hit]}: {N[hit][1]}'); r=re.split(r' ?[:\-–] ',l,maxsplit=1) if len(l)<75 or re.match(r'.{0,60}?[:\-–] ',l) else ['',re.sub(r'(?i)^.{0,12}?'+N[hit][0]+r'\W*','',l)]; n=hit+1
                if len(r)>1 and r[1].strip(): o.append(r[1].strip())
            elif not re.fullmatch(r'(?i)\W*[ivxlt]+\W*',l): o.append(l)
        C.append(dict(doc='Election Code',label=label,date=date,how=how+'; read from a scan, with errors',text='\n'.join([label]+o)))
    def code(L,label,date,how):
        o=[label]
        L=[l+' '+L[j+1] if re.fullmatch(r'Section \d+:',l) and j+1<len(L) else l for j,l in enumerate(L)]; L=[l for j,l in enumerate(L) if not(j and re.match(r'Section \d+: ',L[j-1]) and L[j-1].endswith(': '+l))]
        for l in L:
            m=re.match(r'\W{0,2}(Section \d+): ?(.*)$',l); t=re.match(r'(?i)(Title [IVX]+)[.:] ?(.*)$',l)
            if t: o.append(f"Title {t[1][6:].replace('Vv','V').upper()}: {t[2].strip()}")
            elif m:
                h,r=title(m[2]) if len(m[2])>75 or '. ' in m[2] else (m[2],''); h2=re.match(r'([^.]{3,90})\. (.*)$',m[2])
                if h2: h,r=h2[1],h2[2]
                o.append(f'{m[1]}: {(h or m[2][:60]+"…").strip(" .")}'); o+= [r] if r else []
            else: o.append(l)
        C.append(dict(doc='Election Code',label=label,date=date,how=how+'; read from a scan, with errors',text='\n'.join(o)))
    rules('g732dv43k','1990 election rules','1990-02-20','passed by the Senate'); rules('2f75rw422','1991 election rules','1991-02-19','passed by the Senate'); rules('fq978g002','1992 election rules','1992-02-25','passed 23-1-2'); rules('gh93hj37d','1993 election rules','1993-02-04','passed 22-0-0')
    code(codeA,'Elections Code of December 1993','1993-12-09','adopted 19-0-1 as Appendix A of the bylaws')
    for i,l,d,h in[('mp48sz91q','Elections Code of October 1998','1998-10-15','adopted 49-1-1 as Appendix A of the bylaws'),('qn59qp90q','Elections Code of October 1999','1999-10-14','adopted 42-3-1 as Appendix A of the bylaws')]: code(X(i,at(i,'^APPENDIX A')+1),l,d,h)
    # join each part to the part of the edition before it that it continues
    last={}
    for e in sorted(E,key=lambda e:e['date']):
        e['units']=[dict(id=f"{e['doc']}@{e['key']}/{k}",h=FIXH.get(f"{e['key']}/{k}") or cap(h),t='\n'.join(t),prev=None) for k,h,t in e['units']]; p=last.get(e['doc'])
        join(p,e); last[e['doc']]=e
    for e in E:
        if e['doc']=='con':
            for u in e['units']: u['h']=re.sub(r'^Article (\d+)',lambda m:'Article '+ROMAN[int(m[1])-1],u['h'])
    ids=[u['id'] for e in E for u in e['units']]; assert len(ids)==len(set(ids)),[i for i in ids if ids.count(i)>1]
    return sorted(E,key=lambda e:(e['doc'],e['date'])),C
if __name__=='__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); E,C=build(json.loads(open('viewer/archive.js').read()[9:-1])['text'])
    for e in E:
        print('=====',e['doc'],e['label'],e['date'],len(e['units']),'units, linked back',sum(bool(u['prev']) for u in e['units']))
        for u in e['units']: print('  ',u['id'].split('/')[1],'|',u['h'][:80],'|',len(u['t'].split()),'|',(u['prev'] or '').split('@')[-1])
    for c in C: print('=====',c['label'],c['date'],len(c['text'].split())); print('\n'.join('   '+l[:90] for l in c['text'].split('\n') if re.match(r'(?i)(Title|Section) \w+:',l)))
