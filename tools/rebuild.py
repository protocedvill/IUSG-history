#!/usr/bin/env python3
"""Rebuild IUSG legal history as git commits (ref: refs/heads/rebuild) and viewer data.
Usage: python3 tools/rebuild.py     Sources are read from sources/ (not tracked; see data/sources.csv)."""
import difflib,re,os,sys,json,glob,subprocess,collections,datetime,csv,hashlib,zipfile
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path.insert(0,ROOT+'/tools')
from docx_text import conv
AX='sources/aim-extracted/'; SP='sources/sharepoint/'
g=lambda p:(sorted(glob.glob(p,recursive=True)) or [None])[0]
D=datetime.date; iso=lambda s:D.fromisoformat(s)
# ---------- official copies (checkpoints): (date used, label printed on it, path)
SA='sources/sp-archive/'; IMP=SA+'2023-24/(Congress H) Important Documents/'
# the copy marked May 15, 2024 does not contain the act of May 13, 2024 (IUSG.24-10), so it is placed just before that act
BYL=[('2024-05-12','marked "As amended May 15, 2024", but printed without the act of May 13, 2024 (IUSG.24-10)',IMP+'(y) IUSG Bylaws.docx'),
('2024-10-15','"As amended September 25, 2024" (file saved Oct 15, 2024)',g(AX+'2024_Term/**/(b) IUSG Bylaws.docx')),
('2025-04-03','"Last Revised April 3, 2025"',g(AX+'2024-2025_Term/**/IUSG Bylaws.docx')),
('2025-04-27','"Last Revised April 27, 2025"',SP+'governing/bylaws-2025-04-27.docx'),
('2025-08-28','"Through July 1, 2025" (file saved Aug 28, 2025)',g(AX+'2025_Term/**/IUSG Bylaws.docx')),
('2026-02-06','"Through February 6, 2026" (IU archive copy)',g(AX+'2025-2026_Term/**/IUSG Bylaws.docx')),
('2026-07-12','"Through February 6, 2026" (SharePoint copy saved July 12, 2026)',SP+'governing/bylaws-2026-07-12.docx'),
('2026-08-08','"Through February 6, 2026" (SharePoint copy saved Aug 8, 2026)',SP+'governing/bylaws-2026-08-08.docx'),
('2026-12-16','"Through October 5, 2026" (SharePoint copy saved Dec 16, 2026)',SP+'governing/bylaws-2026-12-16.docx'),
('2026-12-23','"Through January 1, 2027" (SharePoint copy saved Dec 23, 2026; the changes taking effect January 1, 2027 are still marked in it as tracked changes, and are read here as made)',SP+'governing/bylaws-2026-12-23.docx')]
CON=[('2024-08-12','"last amended 10/1/23" (file saved Aug 12, 2024)',IMP+'(z) IUSG Constitution.docx'),
('2024-10-09','2024 Term copy',g(AX+'2024_Term/**/(a) IUSG Constitution.docx')),
('2025-04-07','2024-25 Term copy',g(AX+'2024-2025_Term/**/IUSG Constitution.docx')),
('2026-02-12','"Last Amended on October 3, 2025"',g(AX+'2025-2026_Term/**/IUSG Constitution.docx')),
('2026-11-18','SharePoint copy saved Nov 18, 2026',SP+'governing/constitution-2026-11-18.docx')]
TITLES={'IUSG.21-22-24':'Additional ABTS Conference Funding','IUSG.21-22-25':'Congressional Reapportionment','IUSG.21-22-26':'Donation for Emergency Contraceptives','IUSG.21-22-27':'Government Relations Departments','IUSG.21-22-28':'Department of Academic Affairs','IUSG.21-22-29':'Terms of Representatives','IUSG.21-22-30':'Bylaws Technical Corrections'}
TITLES|={'IUSG.20-21-%d'%k:v for k,v in {1:'First Bylaws Reorganization Act of 2020',2:'Judicial Nominations Act of 2020',3:'Second Bylaws Reorganization Act of 2020',4:'Online Accessibility Act of 2020',5:'Amending the Preamble and Articles II, III, and V Concerning Representation in IUSG',6:'Multicultural Bylaw Amendments',7:'Make the Bylaws Make Sense Act',8:'Come to Congress Act',9:'Continued Emergency Relief for Students Act of 2021',10:'Election Reform Act of 2021 Part 1/3',11:'Election Reform Act of 2021 Part 2/3',12:'To Amend the IUSG Bylaws Concerning the Congress',13:'Resident Assistant Direct Relief Act of 2021',14:'Concerning Elections and to Make an Appropriation',15:'Concerning Student Services',16:'Financial Accountability Act of 2021',17:'Concerning Student Activities and to Make an Appropriation',18:'To Amend the IUSG Bylaws Concerning the Judiciary',19:'To Amend the IUSG Bylaws Concerning Conduct',20:'Making Budgets Easier Act of 2021',21:'Proposing an Amendment to Article II, Section 8 (congressional legitimacy)',22:'Fiscal Year 2022 IUSG Budget Act',23:'To Amend the IUSG Bylaws Concerning the Congress',24:'To Amend the IUSG Bylaws Concerning Executive Offices and Administration',25:'Court Quorum Fix Act of 2021',26:'To Amend the IUSG Bylaws Concerning Elections',27:'Proposing an Amendment to Article II, Section 8 (congressional legitimacy)',28:'To Amend the IUSG Bylaws Concerning the Congress'}.items()}
# ---------- act number -> bill. Tables printed by the Recorder, except where noted.
LINK={}
for a,b in {1:1001,2:1006,3:1003,4:1015,5:1016,6:1023,7:1022,8:1019,9:1025,10:1028,11:1029,12:1035,13:1039}.items(): LINK['IUSG.24-25-%d'%a]=('2024-25','CB',b)
for a,b in {1:1012,2:1003,3:1015,4:1002}.items(): LINK['IUSG.25-%d'%a]=('2025','CB',b)
LINK['IUSG.25-26-4']=('2025','CB',1016)
for a in (1,5,7,10,13): LINK['IUSG.25-26-%d'%a]=('2025-26','CB',1000+a)
for a,b in {1:1001,2:1004,3:1006,4:1007,5:1008,6:1009,7:1011,8:1012}.items(): LINK['PL.26-%d'%a]=('2026','CB',b)
for n in (1,10,12,14,17,19,20,21,24): LINK['IUSG.24-%d'%n]=('2024','CB',1000+n)
ALIAS={'IUSG.25':'IUSG.25-1','IUSG.24-24-4':'IUSG.24-25-4','PL.24-25-1':'IUSG.24-25-1','IUSG.22-22-4':'IUSG.21-22-4','IUSG.24-21-19':'IUSG.24-19'}
ANOM={'IUSG.20-21-24@4-6':'R.B. §§ 4-6-1 to 4-6-7 credit IUSG.20-21-24, SEC. 4, but that section adds Article 7 (Technology). IUSG.20-21-20, SEC. 9, effective the same day, adds Article 6, and is used instead.',
'IUSG.20-21-7@2022-01-01':'Printed as a 2020-21 act but dated Jan 1, 2022; the real 20-21-7 (Feb 13, 2021) does not touch these sections. Read as 21-22-7.',
'IUSG.20-21-4@2022-01-01':'Printed as a 2020-21 act but dated Jan 1, 2022; the real 20-21-4 (Dec 2020) concerns the Chief Technology Officer. Read as 21-22-4.',
'REF.2021-09-24':'The history notes in the official Constitution omit the amendment to Art. II, § 8 ratified September 23-24, 2021 (1,256 to 155). Added from IUSG.20-21-27.',
'REF.2022-09-21':'The history note for Const. art. II, § 2 omits a change made by September 2022: a February 2023 resolution (C. Con. Res. 4) prints different wording from the January 2021 text. Added from that resolution and dated to the September 2022 vote on terms of representatives.',
'REF.2021-01-22':'The history notes omit several sections changed by the amendment ratified January 22, 2021. Added from IUSG.20-21-5.',
'REF.2020-09-23':'The history notes omit several sections changed by IUSG.19-20-12, the amendments voted on in September 2020. Added from that resolution.',
'IUSG.25':'Truncated citation; R.B. § 4-1-6 is named in CEA 1012 (IUSG.25-1), same date.',
'IUSG.25-26-10@3-6-4':'The copy of February 2026 credits SEC. 2 of this act; SEC. 24 is the one that amends R.B. § 3-6-4, and the July 2026 copy says so.',
'IUSG.24-25-13@4-16-3':'R.B. § 4-16-3 credits IUSG.24-25-13, SEC. 6, as the act that added it, but that section contains only the office itself (now § 4-16-1). IUSG.25-26-7 says it adds § 4-16-3, and no copy before that act prints it, so the earlier credit is left out.',
'IUSG.24-24-4':'Printed "IUSG.24-24-04"; treated as 24-25-04 (CEA 1015 names that section).',
'IUSG.22-22-4':'Term "22-22" does not exist; treated as 21-22-4, same effective date.',
'IUSG.24-21-19':'Treated as 24-19: C.B. 1019 (2024) contains exactly these sections.',
'IUSG.25-26-4':'Printed as a 2025-26 act but dated Sept 22, 2025, before that term. Linked to C.B. 1016 (2025), whose listed sections match; that act is Pub. L. 25-05.',
'IUSG.25-26-7':'All credits print "2/5/25". The act (CEA 1007) belongs to 2025-26 and the bylaws copy covering it runs through Feb 6, 2026, so 2026-02-05 is used.',
'IUSG.25-26-5@2026-01-12':'Election sections credited to 25-26-5 on 1/12/2026 are treated as 25-26-10: CEA 1010 passed Jan 12, 2026 and names them; CEA 1005 passed Nov 3, 2025 and concerns Title 7.',
'IUSG.24-10@2024-06-26':'Credits to 24-10 dated 6/26/24 are treated as 24-12, the "Correction to CEA 1010 Act".',
'IUSG.21-22-6@2021-04-15':'One credit printed 4/15/21, before the 2021-22 term; treated as 4/15/22.',
'IUSG.20-23-*':'Four act numbers print an impossible term "20-23" (all dated Aug-Oct 2023). Kept as printed. Numbers 11 to 13 are the 2023 term’s CEA 1011 to 1013; no bill for number 3 has been found.'}
used=collections.Counter()
def canon(s):
    s=re.sub(r'\s','',s); m=re.match(r'IUSG[.,]?([\d.\-]+)$',s)
    nums=lambda x:'-'.join(str(int(y)) for y in re.split(r'[.\-]',x) if y)
    return 'IUSG.'+nums(m[1]) if m else 'PL.'+nums(re.search(r'([\d\-]+)$',s)[1])
def fixact(a,d):
    if d=='2022-01-01' and a in('IUSG.20-21-7','IUSG.20-21-4'): used[a+'@2022-01-01']+=1; return a.replace('20-21','21-22'),d
    k=f'{a}@{d}'
    if k=='IUSG.25-26-5@2026-01-12': used[k]+=1; return 'IUSG.25-26-10',d
    if k=='IUSG.24-10@2024-06-26': used[k]+=1; return 'IUSG.24-12',d
    if k=='IUSG.21-22-6@2021-04-15': used[k]+=1; return a,'2022-04-15'
    if a=='IUSG.25-26-7': used[a]+=1; return a,'2026-02-05'
    if a.startswith('IUSG.20-23-'): used['IUSG.20-23-*']+=1
    if a in ANOM: used[a]+=1
    return ALIAS.get(a,a),d
CR=re.compile(r'^\s*\(\s*(As |Amended|Repealed|Added|History|Clerical|Article repealed)')
TOK=re.compile(r'(IUSG[.,]? ?\d[\d.\-]*\d|IUSG\.25(?=,)|Pub\. ?L\. ?(?:No\. ?)?\d[\d\-]*\d)')
def pd(s):
    m,d,y=map(int,s.split('/')); return D(y+2000 if y<100 else y,m,d).isoformat()
def events(lines):
    out=[]
    for l in lines:
        if not CR.match(l): continue
        ms=list(TOK.finditer(l))
        for j,m in enumerate(ms):
            seg=l[m.end():ms[j+1].start() if j+1<len(ms) else len(l)]; pre=l[ms[j-1].end() if j else 0:m.start()]
            a=canon(m[1]); dt=re.search(r'\d{1,2}/\d{1,2}/\d{2,4}',seg); dt=pd(dt[0]) if dt else None
            if a.startswith('PL.') and out and out[-1]['raw'].startswith('IUSG') and out[-1]['bare']:
                out[-1]['bare']=False; out[-1]['date']=dt; out[-1]['act'],out[-1]['date']=fixact(out[-1]['raw'],dt); continue
            kind='repealed' if re.search('epeal',pre) else 'added' if re.search('dded',pre) else 'amended'
            s=re.search(r'SECS?\.?\s*([\d.]+)',seg); act,dt2=fixact(a,dt)
            out.append(dict(raw=a,act=act,date=dt2,kind=kind,sec=s and s[1].strip('.'),bare=dt is None))
        if not ms and 'vote of the Student Body' in l:
            kind='added'
            for part in re.finditer(r'(As added|As amended|[Rr]epealed)?[^;]*?((?:January|February|March|April|May|June|July|August|September|October|November|December) \d+, \d{4})',l):
                if part[1]: kind={'As added':'added','As amended':'amended'}.get(part[1],'repealed')
                elif kind=='added': kind='amended'
                dt=datetime.datetime.strptime(part[2],'%B %d, %Y').date().isoformat()
                out.append(dict(raw='',act='REF.'+dt,date=dt,kind=kind,sec=None))
    return out
clean=lambda l:re.sub(r'[ \t\xa0]+',' ',l).strip()
def split(lines):
    ls=[clean(l) for l in lines if l.strip()]
    return '\n'.join(l for l in ls if not CR.match(l)),'\n'.join(l for l in ls if CR.match(l))
HD=re.compile(r'^\s*R\.\s?B\.\s*§\s*(\d+(?:\.\d+)?(?:-\d+(?:\.\d+)?)*)\s*(.*)$')
def newhead(l):   # since December 2026 headings read "ARTICLE 1 — NAME [§ 1-1]", with a list of articles ("ART. 1 — ...") under each title
    if re.match(r'\s*ART\. [\d.]+ — .*\[§',l): return None
    m=re.match(r'\s*(TITLE|ARTICLE|APPENDIX) ([\dA-Z.]+) — (.*?)\s*(?:\[§ ?([\d.-]+)\])?\s*$',l)
    if not m: return l
    n='Repealed' if m[3]=='REPEALED' and m[1]=='ARTICLE' else m[3]; h=f'{m[1]} {m[2]}. {n}'
    return h if m[1]=='APPENDIX' else f'R.B. § {m[4] or m[2]}\t\t{h}'
def parse_byl(path):
    L=conv(path).split('\n'); toc=[i for i,l in enumerate(L) if HD.match(l) and re.search(r'\t\d+\s*$',l)]
    U={}; cur=None
    for l in L[(toc[-1]+1 if toc else 0):]:
        l=newhead(l)
        if l is None: continue
        m=HD.match(l); ap=re.match(r'^\s*APPENDIX ([A-Z])\b(?!.*\t\d+\s*$)',l)
        if m and cur and re.fullmatch(r'\s*R\.B\. ?§ ?[\d.-]+\.\s*',l) and U[cur] and re.search(r'[a-z,]\s*$',U[cur][-1]):   # a citation that wrapped onto its own line, not a heading
            U[cur][-1]=U[cur][-1].rstrip()+' '+l.strip(); continue
        if m and len(m[2])<200:
            k=m[1]
            if k=='4-16-2' and k in U and 'Enrollment' in m[2]: k='4-16-3'   # the copy of February 2026 prints the number 4-16-2 twice; IUSG.25-26-7 calls this section 4-16-3
            while k in U: k+='_dup'
            U[k]=[l]; cur=k
        elif ap and 'app-'+ap[1] not in U: cur='app-'+ap[1]; U[cur]=[l]
        elif cur: U[cur].append(l)
    out={}
    for k,ls in U.items():
        if k.replace('_dup','').count('-')<2 and not k.startswith('app'): ls=[l for l in ls if not re.match(r'\s*(Sec|Art|Title)\.? ?[\d.]+\.?\s*\t',l)]
        b,c=split(ls); out['byl/'+k]=(b,c,events(ls))
    return out
def parse_con(path):
    U=collections.OrderedDict(); art='0'; cur='0'; U[cur]=[]; started=False
    for l in conv(path).split('\n'):
        a=re.match(r'^\s*ARTICLE ([IVX]+)\.?',l); s=re.match(r'^\s*Section (\d+)\.? ',l)
        if a: art=str({'I':1,'II':2,'III':3,'IV':4,'V':5,'VI':6,'VII':7}[a[1]]); cur=art; started=True
        elif s and started: cur=f'{art}-{int(s[1]):02d}'
        while cur in U and (a or s) and U[cur]: cur+='_dup'
        U.setdefault(cur,[]).append(l)
    out={}
    for k,ls in U.items():
        b,c=split(ls); out['con/'+k]=(b,c,events(ls))
    return out
def path(u):
    t,k=u.split('/')
    if t=='con': return 'constitution/preamble.md' if k=='0' else f"constitution/article-{k.split('-')[0].replace('_dup','')}/{'section-'+k.split('-')[1] if '-' in k else '_heading'}{'_dup' if k.endswith('_dup') and '-' not in k else ''}.md"
    if k.startswith('app-'): return f'bylaws/appendix-{k[4:].lower()}.md'
    p=k.replace('_dup','').split('-')
    if len(p)==1: return f'bylaws/title-{p[0]}/_title.md'
    if len(p)==2: return f"bylaws/title-{p[0]}/article-{p[1]}/_article{'_dup' if '_dup' in k else ''}.md"
    return f'bylaws/title-{p[0]}/article-{p[1]}/{k}.md'
def name(u):
    t,k=u.split('/'); 
    if t=='byl': return 'Appendix '+k[4:] if k.startswith('app') else 'R.B. § '+k.replace('_dup',' (second)')
    if k=='0': return 'Preamble'
    p=k.replace('_dup','').split('-'); r=['','I','II','III','IV','V','VI','VII'][int(p[0])]
    return f'Const. art. {r}'+(f', § {int(p[1])}' if len(p)>1 else '')+(' (until 2020)' if k=='2-03_dup' else '')
GAP='[TEXT NOT RECOVERED: the wording in force at this point is missing from the sources used so far.]'
def render(u,st):
    b=st['text'] if st['text'] is not None else name(u)+'\n\n'+GAP
    o='\n\n'.join(b.split('\n'))+'\n'
    if st.get('src'): o+='\n[Wording taken from the '+{'before':'text the next act amended','bill':'last version of the bill found, which is not the enrolled act','quoted':'full text quoted in a later resolution','composed':'the previous official copy, with the part this act rewrote put in'}.get(st['src'],'enrolled act')+', not from an official copy.]\n'
    if st['hist']: o+='\n---\n\nHistory\n\n'+'\n'.join('- '+h for h in st['hist'])+'\n'
    if st['credit']: o+='\nCredit as printed: '+' '.join(st['credit'].split('\n'))+'\n'
    return o
# ---------- bills
BR={'2024':AX+'2024_Term/Legislation__45333994','2024-25':AX+'2024-2025_Term/Legislation__454904ab','2025':AX+'2025_Term/Legislation__8f190a2e','2025-26':AX+'2025-2026_Term/Legislation__7b0f50a6','2026':SP+'2026-legislation','2026-27':'sources/sp-batch1/Congress (Public)/Congress (PR)/2026-2027 Term (Current)/Legislation'}
TS={'2024':'2024-04-01','2024-25':'2024-10-01','2025':'2025-04-01','2025-26':'2025-10-01','2026':'2026-04-01','2026-27':'2026-10-01'}
BN=re.compile(r'\b(C\.? ?B|C\.? ?J\.? ?Res|C\.? ?Con\.? ?Res|C\.? ?In\.? ?Res|C\.? ?Res|CEA)\.? *(\d{1,4})',re.I)
def kind(s): s=re.sub(r'[ .]','',s).upper(); return s if s in('CJRES','CCONRES','CINRES','CRES') else 'CB'
LBL={'ACT':'Act','CR':'Const. Res.','PR':'Proclamation','CB':'C.B.','CJRES':'C.J. Res.','CCONRES':'C. Con. Res.','CINRES':'C. In. Res.','CRES':'C. Res.'}
MON={m:i+1 for i,m in enumerate('JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split())}
def adates(text,term):
    s=iso(TS[term]); out=[]
    head=re.split(r'\n\s*(?:A BILL TO|A JOINT RESOLUTION|TABLE OF PROVISIONS|BE IT ENACTED)',text)[0]
    for l in head.split('\n')[:60]:
        m=re.match(r'\s*(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)[A-Z]*\.? *(\d{1,2})',l,re.I)
        if m:
            try: d=D(s.year,MON[m[1].upper()],int(m[2]))
            except ValueError: continue
            if d<s-datetime.timedelta(20): d=d.replace(year=s.year+1)
            out.append((d.isoformat(),clean(l)))
    return out
bills={}
for term,r in [*BR.items(),('2025','sources/sp-batch2/2025-legislation')]:   # the archive's zip of the 2025 Term is cut short; C.B. 1016 to 1022 come from SharePoint
    for d,_,fs in os.walk(r):
        for f in sorted(fs):
            if not f.endswith('.docx') or f.startswith('~$') or re.search(r'R(e)?p(or)?t\b.*(Steer|Cmte)|C(o?m?)mi?tt?e?e? ?R|Cmte|Letter| Report',f): continue
            m=BN.search(os.path.basename(d)) or BN.search(os.path.basename(os.path.dirname(d))) or BN.search(f)
            if not m: continue
            k=(term,kind(m[1]),int(m[2])); fp=os.path.join(d,f); t=conv(fp,True)
            t=re.sub(r'\n{3,}','\n\n','\n'.join(re.sub(r'[ \t\xa0]+',' ',l).strip() for l in t.split('\n'))).strip()+'\n'
            st='amendment' if 'mendment' in f else 'enrolled' if re.search(r'ENR|CEA|To Sign',f) else 'reported' if re.search('RPT|FLR',f) else 'introduced' if re.search(r'INTR?\b|INTR',f) else 'latest' if 'Active' in f or 'Agreed' in f else 'introduced'
            if any(x['file']==f and x['text']==t for x in bills.get(k,[])): continue
            bills.setdefault(k,[]).append(dict(stage=st,file=f,text=t,acts=adates(t,term),src=fp))
# 2019-21: the Recorder's Acts volumes, and the 2020-21 bill files (tools/acts_2020.py)
ACTS=json.load(open('data/acts-2019-21.json')); ACTS.update(json.load(open('data/acts-2021-22.json'))); assert ACTS['PR.19-20-4'][1:]==['To provide','{+WHEREAS+},']; ACTS['PR.19-20-4'][1:]=['To endorse resources for neurodiverse students on campus.','[The volume of acts leaves out the rest. The text survives as Bill 19-20-19.]'];   # the last seven acts of 2021-22 (tools/acts_2021.py)
B2=json.load(open('data/bills-2020-21.json')); APPR={}
MO={m:i for i,m in enumerate('January February March April May June July August September October November December'.split(),1)}
MON20={i:m for m,i in MO.items()}
def ldate(s,start=False):
    m=re.search(('^\\W*' if start else '')+r'(January|February|March|April|May|June|July|August|September|October|November|December) (\d{1,2}), (\d{4})',s); return D(int(m[3]),MO[m[1]],int(m[2])).isoformat() if m else None
SRC2={}; V20=json.load(open('data/votes-2019-20.json'))   # read by hand from the minutes of 2019-20
for a,ps in ACTS.items():
    t,n=a.split('.')[1].rsplit('-',1); m=re.search(r'\[(Fall|Spring|Summer) (EA|CEA|ECR|CECR) (\d+)\.',ps[0]); dt=ldate(ps[0]); how='approval date printed in the Acts volume'
    if not dt:
        q=re.search(r'Approved ([A-Z]\w+) (\d{4})',ps[0]); dt=D(int(q[2]),{'Spring':3,'Summer':7,'Fall':9}.get(q[1]) or MO[q[1]],1).isoformat() if q else None; how='only the month or season is printed; the 1st is a placeholder'
    if a=='IUSG.19-20-5': dt='2020-02-01'; how='printed "February 2021", after the term ended; read as February 2020'
    if a in('IUSG.19-20-8','IUSG.19-20-9'): dt={'8':'2020-03-01','9':'2020-04-27'}[a[-1]]; how='approval date left blank in the volume; '+('placed with the acts around it' if a[-1]=='8' else 'the bylaws credits print April 27, 2020')
    said=''
    if a in V20:
        d,v=V20[a]; said=f' Passed by Congress on {MON20[int(d[5:7])]} {int(d[8:])}, {d[:4]}, {v} (minutes).'
        if a!='IUSG.19-20-9': dt=d; how='the minutes of the meeting that passed it'
    APPR[a]=dt
    k=('20'+t,'ACT' if a[0]=='I' else 'PR',int(n)); LINK[a]=k
    ti=next((x for x in ps[1:4] if not x.startswith('Be it')),''); st=re.search(r'Act shall be known as the [“"]([^”"]+)',' '.join(ps[:5])) or re.search(r'(?:cited|known) as the [“"]([^”"]+)',' '.join(ps[:12]))
    bills[k]=[dict(stage='enrolled',file=f'Acts 20{t}, {a}',text='\n\n'.join(ps)+'\n',acts=[(dt,ps[0]+said)] if dt else [],src=None,title=st[1].strip(' .') if st else ti.strip(' .'),how=how)]
    if m and t<'21': SRC2[(m[1],'CR' if 'CR' in m[2] else 'CB',int(m[3]))]=k
for b in B2:
    k=SRC2.get((b['session'],b['kind'],b['num'])) if not b['failed'] else None
    if not k: k=('2020-21',b['session']+' '+b['kind'],b['num'])
    if b['stage']=='enrolled' and k in SRC2.values(): continue   # same text as the Acts volume
    ds=[ldate(l) for l in re.sub(r'\[-.*?-\]','',b['text']).split('Be it enacted')[0].split('\n') if ldate(l,True) and re.search('read|report|agreed|adopt|vote|pass|filed|refer|amend',l,re.I)] if b['stage']!='amendment' else [ldate(l) for l in b['text'].split('\n') if ldate(l) and re.search('AGREED|ADOPT|FAIL|VOTE|REJECT',l,re.I)]
    al=[l for l in b['text'].split('\n') if ldate(l)]; ds=[d for d in ds if d]
    bills.setdefault(k,[]).append(dict(stage=b['stage'],file=b['file'],text=b['text']+'\n',acts=[(d,al[-1]) for d in ds],src=b['src'],title=b['name'] if b['failed'] else None))
# 2021-24: bill PDFs from the SharePoint archive (tools/bills_pdf.py)
B4=json.load(open('data/bills-2021-24.json')); SOFT=set()
HDATE=re.compile(r'((?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, ?\d{4}),? ?((?:read|reported|amended|referred|adopted|passed|agreed|vetoed|ordered)[^.]{0,160}\.?)')
for b in B4:
    n=b['act'] and int(b['act'].rsplit('-',1)[1])
    k=('2021-22','ACT',n) if b['term']=='2021-22' and b['act'] else (b['term'],f"{b['session']} {b['kind']}" if b['session'] else b['kind'],b['num'])
    if (b['term'],b['num'],b['src'].startswith('sources/sp-archive/single'))==('2025',1016,True) and any(x['stage']=='enrolled' for x in bills.get(('2025','CB',1016),[])): continue
    if b['act']: LINK[b['act']]=k
    tx='\n'.join(b['paras'])+'\n'; hd=re.sub(r'\{\+|\+\}','',tx.split('Be it enacted')[0].replace('\n',' '))
    ds=[(ldate(m[1].replace(',',', ').replace('  ',' ')),m[0]) for m in HDATE.finditer(hd)]
    if b['date']: ds.append((b['date'],'Became law '+b['date']+' (date from the legislation index or the bylaws credits)'))
    bills.setdefault(k,[]).append(dict(stage=b['stage'],file=b['file'],text=tx,acts=[d for d in ds if d[0]],src=b['src'],title=b['title'],paras=b['paras']))
# C.B. 1010 of 2023: its signed PDF is a scan, the Word file has the text. No list gives its act number; its wording is that of R.B. § 5-2-3 as credited to IUSG.22-23-11
_p=g('sources/sp-archive/2023-24/*2023 Spring*/**/CEA 1010- Director*.docx'); bills.setdefault(('2023','CB',1010),[]).append(dict(stage='enrolled',file=os.path.basename(_p),text=conv(_p,True),acts=[('2023-07-14','Signed 2023-07-14 (date on the signed copy)')],src=_p,title='Director Maximum Increase')); LINK['IUSG.22-23-11']=('2023','CB',1010)
# C.B. 1003 of 2023, from the public folders: the enrolled print, unsigned. It is IUSG.20-23-3: acts 11 to 13 of that year are bills 1011 to 1013, every section it names credits that act, and three of the seven it rewrites (3-1-1, 3-1-4, 3-1-5) have its exact words; the other four differ by a few words, mostly commission(er) for manager
_O='sources/onedrive/2023-2024/Congress/*2023 Spring*/*Legislation/'
_p=g(_O+'*in Committee/*/*1003*/C.B. 1003 EC Overhaul Fix.docx'); bills.setdefault(('2023','CB',1003),[]).append(dict(stage='enrolled',file=os.path.basename(_p),text=conv(_p,True),acts=[('2023-10-13','Approved 2023-10-13 (date in the bylaws credits). This print is not signed.')],src=_p,title='Election Commission Overhaul of 2023')); LINK['IUSG.20-23-3']=('2023','CB',1003)
for _k,_f,_s,_d,_t in((('2023','CB',1009),'*in Committee/*/C.B. 1009/CB 1009.docx','introduced','2023-06-04','Homelessness advocacy'),(('2023','CB',1011),'*in Committee/*/CB 1011 INT.docx','reported',None,None),(('2023','CRES',7),'*in Committee/*/CRes 7 - Active*.docx','latest',None,'Appointment of Representatives'),(('2023','CRES',10),'*Floor*/CRES 10 RPT.docx','reported',None,None)):
    _p=g(_O+_f); bills.setdefault(_k,[]).append(dict(stage=_s,file=os.path.basename(_p),text=conv(_p,True),acts=[(_d,'Read first time '+_d)] if _d else [],src=_p,title=_t))
# 2008-10: the Recorder's compiled volumes of acts (enrolled text, retyped)
CODE09=None
for y,t0 in(('2008-2009','2008-09-01'),('2009-2010','2009-09-01')):
    vol=g(f'sources/aim/{y}/Acts*/*.docx'); term=y[:5]+y[-2:]; yy=y[2:5]+y[-2:]; TS[term]=t0
    L=conv(vol,True).split('\n'); H0=[i for i,l in enumerate(L) if re.fullmatch(rf'(IUSG|PR)\.{yy}-\d+\s*',l)]+[next((i for i,l in enumerate(L) if i>300 and 'NUMBER TABLE' in l),len(L))]
    for i,j in zip(H0,H0[1:]):
        m=re.match(r'(IUSG|PR)\.[\d-]+-(\d+)',L[i]); hd=L[i+1]; x=re.search(r'Approved (\w+ \d+, \d{4})',hd); k=(term,'ACT' if m[1]=='IUSG' else 'PR',int(m[2]))
        body=[l for l in L[i+1:j]]; cutn=[n for n,l in enumerate(body) if re.fullmatch(r'\s*(INDEX|_+|TABLES?)\s*',l)]
        body=body[:cutn[0]] if cutn else body; ti=next(l for l in body[1:] if l.strip()); ti=re.sub(r'^Resolution (?:to )?','',re.sub(r'\{\+|\+\}|\[-|-\]','',ti)).strip(' .'); ti=ti[0].upper()+ti[1:]
        d=ldate(x[1]) if x else None
        bills.setdefault(k,[]).append(dict(stage='enrolled',file=os.path.basename(vol),text='\n'.join(body)+'\n',acts=[(d,hd.strip('[] '))] if d else [],src=vol,title=ti))
        if m[1]=='IUSG':
            LINK[f'IUSG.{yy}-{m[2]}']=k
            if k==('2008-09','ACT',5): CODE09='\n'.join(clean(l) for l in body[next(n for n,l in enumerate(body) if 'ELECTIONS CODE' in l and 'IUSA' in l and l.isupper()):])
# single resolutions, and introduced prints read from scans (tools/papers.py)
PAP=json.load(open('data/papers.json')); LBL.update(RES='Congress Res.',CRES='C. Res.'); TS.update({'1991-92':'1991-09-01','1992-93':'1992-04-01','1993-94':'1993-04-01','1994-95':'1994-04-01','2013-14':'2013-04-01'})
IAR=json.load(open('data/ia.json')); TS.update({'2010-11':'2010-04-01','2014-15':'2014-04-01','2016-17':'2016-04-01'})   # tools/ia_read.py
PAP['papers']+=[dict(term=r['term'],kind='RES',num=r['num'],title=r['title'],date=r['date'],stage='enrolled',disposition=r['vote'],text=r['text'],src='Posted by IUSA on Scribd: '+r['url']) for r in json.load(open('data/scribd.json'))['papers']]   # tools/scribd_read.py
PAP['papers']+=[dict(term=r['term'],kind='RES',num=r['num'],title=r['title'],date=r['date'],stage='enrolled' if r['passed'] else 'introduced',disposition=r['vote'],text=r['text'],src='IUSA website, kept by the Internet Archive'+(', read by software from a scan' if r['scan'] else '')+': '+r['url']) for r in IAR['papers']]
LBL['IB']='Bill'; PAP['papers']+=[dict(term='2019-20',kind='IB',num=r['num'],title=r['title'],date=r['date'],stage=r['stage'],disposition=r['vote'],text=r['text'],src='Google Drive of Congress, kept by the Internet Archive: '+r['url']) for r in json.load(open('data/bills-2019-20.json'))]   # tools/gdrive_bills.py
RACT={}
for k,v in bills.items():
    if k[0]=='2008-09' and k[1]=='ACT' and (m:=re.search(r'C\.R\. (\d+)-(\d+)-(\d+)',v[0]['acts'][0][1] if v[0]['acts'] else '')): RACT[tuple(map(int,m.groups()))]=k
for r in PAP['papers']:
    k=(r['term'],r['kind'],r['num']); st=r['stage']; al=f"{'Considered' if r['kind'] in('RES','IB') else 'Read first time'} {r['date']}"+(f"; final disposition: {r['disposition']}" if r['disposition'] else '')
    if r['kind']=='RES' and r['term']=='2008-09': k2=RACT.get(tuple(map(int,r['num'].split('-')))); k,st=(k2,'latest') if k2 else (k,st)
    if r['stage']=='introduced' and any(x['stage']=='introduced' or x['text'].lstrip().startswith('Introduced Version') for x in bills.get(k,[])): continue   # the same print is already here from SharePoint
    bills.setdefault(k,[]).append(dict(stage=st,file=r['src'],text=r['text']+'\n',acts=[(r['date'],al)] if r['date'] else [],src=None,title=r['title'] and r['title'][0].upper()+r['title'][1:]))
LBL.update({'INRES':'In. Res.','CHONRES':'C. Hon. Res.','July CINRES':'C. In. Res. (July)','Enrolled CRES':'Enrolled Res.'})
_nz=lambda t:re.sub(r'\W','',re.sub(r'(Introduced|Reported) Version|DIGEST OF \w+','',t))
for r in json.load(open('data/binder-papers.json')):   # texts found only in meeting binders (tools/binder_papers.py)
    k=(r['term'],r['kind'],r['num']); tx='\n'.join(r['paras'])+'\n'
    if any(_nz(x['text'])==_nz(tx) for x in bills.get(k,[])): continue
    hd=re.sub(r'\{\+|\+\}','',re.split('Be it enacted|Resolved by',tx)[0].replace('\n',' ')); ds=[(ldate(m[1].replace(',',', ').replace('  ',' ')),m[0]) for m in HDATE.finditer(hd)]
    ds=[d for d in ds if d[0] and (not r['date'] or d[0]<=r['date'])]+([(r['date'],('Adopted ' if r['stage']=='enrolled' else 'Printed in the papers for the meeting of ')+r['date'])] if r['date'] else [])
    bills.setdefault(k,[]).append(dict(stage=r['stage'],file=r['file'],text=tx,acts=ds,src=r['src'],title=r['title'],paras=r['paras']))
for r in json.load(open('data/rule-papers.json')):   # resolutions on the Standing Rules, 2020 to 2022 (tools/rule_papers.py)
    k=(r['term'],{'FALLINRES':'Fall INRES','SPRINGINRES':'Spring INRES','SUMMERINRES':'Summer INRES'}.get(r['kind'],r['kind']),r['num']); bills.setdefault(k,[]).append(dict(stage=r['stage'],file=r['src'],text=r['text']+'\n',acts=[(r['date'],('Adopted ' if r['stage']=='enrolled' else '')+r['date'])],src=None,title=r['title']))
TS.update({'2021-22':'2021-10-04','2022-23':'2022-10-03','2023':'2023-04-10','2023-24':'2023-10-09'})
TS.update({'2019-20':'2019-09-01','2020-21':'2020-10-19'}); LBL.update({f'{s} {x}':f'{s} {l}' for s in('Fall','Spring','Summer') for x,l in(('CB','Bill'),('CR','Const. Res.'),('INRES','In. Res.'))})
RANK=['introduced','latest','reported','engrossed','amendment','veto message','enrolled']; B={}
for k,v in bills.items():
    v.sort(key=lambda x:(RANK.index(x['stage']),x['file'])); prev=min([TS[k[0]]]+[a for x in v for a,_ in x['acts']]); B[k]=dict(stages=[],title=next((x['title'] for x in reversed(v) if x.get('title')),None))
    for x in v:
        ds=[a for a,_ in x['acts']]; dt=None
        if ds: dt=ds[0] if x['stage']=='introduced' else max(ds)
        dated=bool(dt) and (k[0] in('2019-20','2020-21','2021-22','2022-23','2023','2023-24') and 'only the month or season' not in x.get('how','') or not (x['stage'] in('reported','amendment') and len(ds)<2))
        dt=max(dt or prev,prev); prev=dt
        B[k]['stages'].append(dict(x,date=dt,dated=dated,action=x['acts'][-1][1] if x['acts'] else None))
        fl=re.sub(r'\[-.*?-\]','',re.sub(r'\s+',' ',x['text'])).replace('{+','').replace('+}','')
        c=re.search(r'may be (?:cited|known) as[^“"]{0,20}[“"](?!IUSG\.)([^”"]{4,120})',fl)
        if c: B[k]['title']=c[1].strip(' .')
T24={1001:'The REFORM Act',1002:'Syllabus and Textbook Information Act',1003:'No-Confidence Act of 2024',1004:'IU Dining and Transportation Act of 2024',1005:'TurboVote Act of 2024',1006:'IMU Student Parking Validation Act',1007:"O'Neill-Wells Efficiency & Safety Act",1008:'Congressional Accountability & Transparency Act',1009:'Emergency Contraceptive Donation Act',1010:'Executive Reform Act of 2024',1011:'Fiscal Year 2024 IUSG Budget Act',1012:'Correction to CEA 1010 Act of 2024',1013:'Contract Policy Act',1014:'Dissolution of Board of Finance Act',1015:'The Office Act',1016:'CHANGE Act',1018:'Stipend Procedure Act'}
for n,t in T24.items():   # titles from the 2024 Legislation Index and folder names
    if ('2024','CB',n) in B: B[('2024','CB',n)]['title']=t
def bname(k):
    if k[1]=='ACT': return f'{k[0]} Acts, No. {k[2]}'
    return f'{LBL[k[1]]} {k[2]} ({k[0]})'
def bpath(k): x={'ACT':'Act','CR':'CR','PR':'Proclamation','CB':'CB','CJRES':'CJRes','CCONRES':'CConRes','RES':'Res','CRES':'CRes','IB':'Bill'}.get(k[1],k[1].replace(' ','-')); return f'bills/{k[0]}/{x}-{k[2]}'
def final(k):
    s=[x for x in B.get(k,{}).get('stages',[]) if x['stage'] not in('amendment','veto message')]; return s[-1] if s else None
def named(k):
    f=final(k)
    return set(re.findall(r'(?<![\d-])(\d+(?:\.\d+)?-\d+(?:\.\d+)?-\d+(?:\.\d+)?)(?![\d-])',re.sub('[‑–]','-',f['text']))) if f else set()
# ---------- wording recovered from the acts themselves (2019-21)
after=lambda p:clean(re.sub(r'\{\+|\+\}','',re.sub(r'\[-.*?-\]','',p,flags=re.S))).replace(' ,',',').replace(' .','.')
before=lambda p:clean(re.sub(r'\[-|-\]','',re.sub(r'\{\+.*?\+\}','',p,flags=re.S))).replace(' ,',',').replace(' .','.')
REC={}; PRE={}; OLD={}   # (unit,act)->wording after; (unit,act)->wording before; (act,section no.)->blocks for acts using the old numbering
SECH=re.compile(r'^SECTION (\d+)\.?')
def put(d,u,a,ls):
    t='\n'.join(l for l in ls if l and re.search(r'\w',l))
    if t: d[(u,a)]=name0(u)+'\n'+t
def name0(u): return 'R.B. § '+u[4:]
def cutat(p,i):   # split a marked paragraph, closing and reopening the {+ +} or [- -] it falls inside
    o=max((p.rfind(x,0,i),x,y) for x,y in(('{+','+}'),('[-','-]'))); q=p[:i]
    if o[0]>=0 and q.find(o[2],o[0])<0: return [q.rstrip()+o[2],o[1]+p[i:]]
    return [q.rstrip(),p[i:]]
HEADS=re.compile(r'(?<=\S)\s+(?=(?:\{\+|\[-)?(?:SECTION \d+\. ?(?:\[EFFECTIVE|[A-Z][a-z])|R\.B\. ?§ ?\d+-\d+(?:\.\d+)?-\d+(?:\.\d+)? (?:is (?:amended|added)|ARTICLE \d|[A-Z][\w’,-]* (?:[\w’,:-]+ ){0,14}?Sec\.)|R\.B\. ?§ ?\d+-\d+ ARTICLE \d|(?:TITLE [IVX]+|Subtitle [A-Z])—))')
ARTS=re.compile(r'(?<=[A-Z.,)])\s+(?=(?:\{\+)?Sec\. \d+(?:\.\d+)?\. )')
def tidy(ps):   # bills as printed -> one unit per paragraph; stops at the signature page
    out=[]
    for p in ps:
        p=re.sub(r'\s*- Page (?:\{\+)?\d+(?:\+\})? of (?:\{\+)?\d+(?:\+\})? -\s*',' ',p)
        p=re.sub(r'R\. B\. ','R.B. ',p); m=re.search(r'_{8,}[^a-z]{0,40}(?:FINAL|Speaker)|FINAL PASSAGE|^\s*Speaker of the Student Body Congress\s*$|_{12,}\s*Speaker|(?:\{\+)?Attest',p); end=bool(m) and len(out)>8
        if end: p=cutat(p,m.start())[0] if m.start() else ''
        p=re.sub(r'\s*(?:\{\+)?[_◯]{1,}(?:\+\})?\s*$','',p)
        if out and re.search(r'^\W*SECTION \d+\. R\.B\.[^\[]*, AS (?:ADDED|AMENDED) BY[^\[]*$',out[-1]): out[-1]+=' '+p; p=''
        while p:
            x=HEADS.search(p,3) or (ARTS.search(p) if re.match(r'\W*ARTICLE \d',p) else None)
            if not x: out.append(p); break
            a,p=cutat(p,x.end()); out.append(a)
        if end: break
    return out
def mine2(a,ps,pre):   # acts that name each section 'R.B. § x-y-z Heading' or 'R.B. § x-y-z is amended to read as follows:'
    cur=None; buf={}; seen=set()
    for p in ps:
        q=re.sub(r'\{\+|\+\}|\[-|-\]','',p).strip()
        s=re.match(r'SECTION \d+\.\s*\[[^\]]*\]\s*R\.B\. ?§ ?(\d+-\d+(?:\.\d+)?-\d+(?:\.\d+)?) .{0,80}(?:AS FOLLOWS|FOLLOWS):?(.*)$',q,re.S)
        if s and not re.search(r'REPEALED|R\.B\.',s[2]):   # one named section; a heading line may follow
            cur='byl/'+s[1]; i=re.search(r'FOLLOWS\W*?:?(?:\+\})?',p); buf[cur]=[cutat(p,i.end())[1]] if s[2].strip() else []; seen.add(cur); continue
        m=re.match(r'R\.B\. ?§ ?(\d+-\d+(?:\.\d+)?-\d+(?:\.\d+)?)(\s+(?:[A-Z]|is (?:amended|added)).*)',q,re.S)
        if re.match(r'SECTION \d|TITLE [IVX]+—|Subtitle [A-Z]—|R\.B\. ?§ ?\d+-\d+(\.\d+)? ',q): cur=None
        x=re.match(r'R\.B\. ?§ ?(\d+-\d+)\s+(ARTICLE \d+\. [A-Z ,&-]+[A-Z])(?= |$)',after(p))
        if x: put(REC,'byl/'+x[1],a,[x[2]])
        if not m:
            if cur: buf[cur].append(p)
            continue
        k=re.match(r' is (?:amended|added)(?: to the IUSG Bylaws)? to read as follows:',m[2]); cur='byl/'+m[1]; old=p.lstrip().startswith('[-')
        i=re.search(r'to read as follows:',p) if k else re.search(r'Sec\. ',p)
        if cur in buf and old and cur not in seen: cur=None; continue
        seen.discard(cur)
        buf[cur]=[cutat(p,i.end() if k else i.start())[1]] if i else []
    for u,ls in buf.items():
        A=[after(l) for l in ls]; Bf=[before(l) for l in ls]
        for X in(A,Bf):
            t=[x for x in X if x]
            if t and t[0][0]=='“':   # quoted provision: it ends at the closing quotation mark
                n=next((j for j,x in enumerate(X) if re.search(r'[.;:]?”[.;]?$',x) and x.count('”')>x.count('“')-(x==t[0])),None)
                if n is not None: del X[n+1:]
                t=[x for x in X if x]
            if t and t[0][0]=='“' and X[X.index(t[0])]: X[X.index(t[0])]=t[0][1:]; j=len(X)-1-X[::-1].index([x for x in X if x][-1]); X[j]=re.sub(r'”$','',X[j])
        put(REC,u,a,A)
        if any('[-' in l for l in ls): put(PRE,u,a,Bf)
def mine(a,ps,pre=True):
    cur=None; mode=None; art=None; buf=collections.OrderedDict(); old=None; n=0; rep={}; gone=None
    for p in ps[1:]:
        q=re.sub(r'\{\+|\+\}|\[-|-\]','',p); m=SECH.match(q)
        if m and q[:200].upper().count(' IS ')+q[:200].count('EFFECTIVE')+q[:60].count('SHORT TITLE')+q[:200].count('ADDED')>0:
            n=int(m[1]); cur=art=None; old=None; h=q.split(']',1)[0]
            c=re.search(r'R\.B\. ?(?:§ ?)?(\d+-\d+(?:\.\d+)?(?:-\d+(?:\.\d+)?)?)',h[:90])
            i=re.search(r'\]\s*:|FOLLOWS\s*:',p); tail=p[i.end():] if i and 'READ AS FOLLOWS' in q[:400] else ''
            if 'REPEALED' in h.split('[')[0]:
                if pre and c and c[1].count('-')==2: gone='byl/'+c[1]; rep[gone]=[p.split(']',1)[1] if ']' in p else '']
                else: gone=None
                continue
            gone=None
            if c and c[1].count('-')==2: cur='byl/'+c[1]; buf[cur]=[tail]; continue
            if c: art='byl/'+c[1]; p=tail; hart=True; q=re.sub(r'\{\+|\+\}|\[-|-\]','',p)
            elif 'IUSG BYLAWS ART' in h.upper() or 'BYLAWS' in h.upper(): old=(a,n); OLD.setdefault(old,[]).append(tail); continue
            else: continue
        if art:
            if hart and re.match(r'\s*ARTICLE \d',q): put(REC,art,a,[after(p)]); hart=False
            m=re.match(r'\s*Sec\. (\d+(?:\.\d+)?)\.',q)
            if m: cur=art+'-'+m[1]
            elif re.match(r'\s*ARTICLE \d',q): cur=None; continue
        if gone:
            if '[-' in p: rep[gone].append(p)
            continue
        if cur: buf.setdefault(cur,[]).append(p)
        elif old: OLD[old].append(p)
    for u,ls in rep.items(): put(PRE,u,a,[before(l) for l in ls])
    for u,ls in buf.items():
        put(REC,u,a,[after(l) for l in ls])
        if any('[-' in l for l in ls) if not pre else any('[-' in l or '{+' not in l for l in ls): put(PRE,u,a,[before(l) for l in ls])
for a,ps in ACTS.items():
    if a.startswith('IUSG.20-21-') and a not in('IUSG.20-21-5','IUSG.20-21-21','IUSG.20-21-27'): mine(a,ps)
for a,k in sorted(LINK.items()):
    if k in B and k[0] in('2021-22','2022-23','2023','2023-24','2024','2024-25','2025','2025-26','2026','2026-27'):
        f=final(k)
        if not f: continue
        if f['stage']!='enrolled': SOFT.add(a)
        ps=tidy(f.get('paras') or f['text'].split('\n'))
        if a=='IUSG.23-24-38' or k[0]>='2024': mine2(a,ps,k[0]<'2024')
        else: mine(a,['']+ps,pre=k[0]<'2024')
# Act 20-21-7 prints new Titles 1, 6 and 7 with TITLE / ARTICLE / Sec. headings
T7=None; A7=None; c7=None; b7={}
for p in ACTS['IUSG.20-21-7']:
    q=re.sub(r'\{\+|\+\}','',p)
    if SECH.match(q) and 'SECTION 4' in q: break
    m=re.match(r'TITLE (\d)\.',q); x=re.match(r'ARTICLE (\d+)\.',q); y=re.match(r'Sec\. (\d+)\.',q)
    if m: T7=m[1]; A7=c7=None
    elif x: A7=x[1]; c7=None
    elif y and T7 and A7 and 'Bylaws Art' not in q: c7=f'byl/{T7}-{A7}-{y[1]}'
    elif y: c7=None
    if c7: b7.setdefault(c7,[]).append(re.sub(r'\s*TITLE \d\. .*$','',q))
for u,ls in b7.items(): put(REC,u,'IUSG.20-21-7',ls)
def oldblocks(a,n):   # lettered Sections of an old-style Article
    out=[]; 
    for p in OLD.get((a,n),[]):
        q=after(p)
        if not q: continue
        if re.match(r'(Article [IVX]+\..*)?Section [A-Z]\.',q) or not out: out.append([])
        out[-1].append(q)
    return ['\n'.join(x) for x in out]
wset=lambda t:collections.Counter(re.findall(r'[a-z]{3,}',t.lower()))
def oldmatch(u,a,n,ref):
    best=(0,None)
    for b in oldblocks(a,n):
        x,y=wset(b),wset(ref); c=sum((x&y).values()); sc=2*c/max(1,sum(x.values())+sum(y.values()))
        if sc>best[0]: best=(sc,b)
    return best
# constitution: resolution 19-20-12 prints the whole document with struck and added text; 20-21-5 and 20-21-27 print the parts they change
RN={'I':1,'II':2,'III':3,'IV':4,'V':5,'VI':6,'VII':7}
CON20={}; CON19={}; CON21={}
def consplit(ps,f):
    out=collections.OrderedDict(); art=None; cur='0'
    for p in ps:
        q=f(p)
        m=re.match(r'^(?:ARTICLE|Article) ([IVX]+)\.?\s*(.*)$',q)
        if q=='Bylaws' and art==5: art=6; cur='6'; out[cur]=['ARTICLE VI. BYLAWS']; continue
        if m and len(q)<60: art=RN[m[1]]; cur=str(art); out[cur]=[q]; continue
        m=re.match(r'^Section (\d+)\s*:?\s*(.*)$',q)
        if m and art and art not in(6,7) and len(q)<90: cur=f'{art}-{int(m[1]):02d}'; out[cur]=[f'Section {int(m[1])}. {m[2]}'.strip()]; continue
        if q: out.setdefault(cur,[]).append(q)
    return out
i0=next(i for i,p in enumerate(ACTS['IUSG.19-20-12']) if p.startswith('We, the students'))
CB=consplit(ACTS['IUSG.19-20-12'][i0:],before); CA=consplit(ACTS['IUSG.19-20-12'][i0:],after)
def consplit2(p):   # the two archived copies: undo the PDF's line wrapping, then split as above
    o=[]; hd=False
    for l in subprocess.run(['pdftotext','-layout',p,'-'],capture_output=True,text=True).stdout.replace('\f','\n').split('\n'):
        c=len(l)-len(l.lstrip())>20 or bool(re.match(r'\s*Section \d+: ',l)); l=clean(l)
        if re.match(r'Section 6: .* Office Members$',l): o.append(l[:-8]); o.append('Members'); hd=False; continue   # heading and text share a line in the 2019 PDF
        if not l: hd=True; continue
        if c or hd or not o: o.append(l)
        else: o[-1]+=('' if re.search(r'[a-z]-$',o[-1]) else ' ')+l
        hd=c
    o=[y for x in o for y in re.split(r'(?<=[.;:]) (?=\([a-h]\) )|(?<=; or) (?=\([a-h]\) )',x)]; j=[]
    for x in o:   # a page break in mid-sentence
        if j and re.match(r'[a-z]',x) and not re.search(r'[.:]$',j[-1]): j[-1]+=' '+x
        else: j.append(x)
    i=next(i for i,x in enumerate(j) if x.startswith('We, the students')); return consplit(j[i:],lambda t:t)
CP02=g('sources/aim2/Constitutions/*/*.pdf'); CP19=g('sources/aim3/faf248fc/*.pdf')
# numbering in 2020 -> numbering since resolution 20-21-5 added three sections
MAP={'0':'0','1':'1','2-01':'2-01','2-02':'2-03','2-03':'2-04','2-04':'2-06','2-05':'2-07','2-06':'2-09','2-07':'2-10','3-01':'3-01','3-02':'3-02','3-03':'3-03','3-04':'3-04','3-05':'3-06','3-06':'3-07'}
MAP.update({f'{a}-{n:02d}':f'{a}-{n:02d}' for a in(4,5,6,7) for n in range(1,9)})
MAP.update({'6':'6','7':'7'}); MAPB=dict(MAP); MAPB.update({'2-02':'2-03','2-03':'2-03_dup','2-04':'2-04','2-05':'2-06','2-06':'2-07','2-07':'2-09','2-08':'2-10'})
CA['3-04']=[x.replace('Ambassadors liaisons','liaisons') for x in CA.get('3-04',[])]; CB['3-04']=[x.replace('Ambassadors liaisons','Ambassadors') for x in CB['3-04']]   # the act adds 'liaisons' without marking it; the 2019 copy has only 'Ambassadors'
CON20={'con/'+MAP[k]:'\n'.join(v) for k,v in CA.items() if MAP.get(k)}; CON19={'con/'+MAPB[k]:'\n'.join(v) for k,v in CB.items() if MAPB.get(k)}
ARCH=[('2002-02-21',{'con/'+MAPB[k]:'\n'.join(v) for k,v in consplit2(CP02).items() if MAPB.get(k)}),('2019-10-29',{'con/'+MAPB[k]:'\n'.join(v) for k,v in consplit2(CP19).items() if MAPB.get(k)})]
csq=lambda t:re.sub(r'[^a-z0-9]','',re.sub(r'\([a-h]\)','',(t or '').replace('IUSA','IUSG').replace('Student Association','Student Government').lower()))
def con5(f):
    out={}; cur=None; art=None
    for p in ACTS['IUSG.20-21-5']:
        q=re.sub(r'\{\+|\+\}|\[-|-\]','',p); m=SECH.match(q)
        if m:
            n=int(m[1]); cur=None; art={2:2,3:3,5:4}.get(n)
            if n==1: cur='con/0'; out[cur]=[f(p.split(']:',1)[1])]
            continue
        t=f(p); m=re.match(r'^Section (\d+) ?: ?(.*)$',t)
        if m and art: cur=f'con/{art}-{int(m[1]):02d}'; out[cur]=[f'Section {int(m[1])}. {m[2]}']; continue
        if re.match(r'^Section ',q) and art and len(q)<70: cur=None; continue
        if cur and t: out[cur].append(t)
    return {k:'\n'.join(v) for k,v in out.items()}
CON21=con5(after)
p27=ACTS['IUSG.20-21-27']; i27=next(i for i,p in enumerate(p27) if p.startswith('SECTION 2')); L8=[after(p27[i27].split('FOLLOWS:',1)[1])]+[after(p) for p in p27[i27+1:]]
CON8='Section 8. Legitimacy\n'+'\n'.join(x for x in L8[1:] if x)
LINK.update({'REF.2020-09-23':('2019-20','ACT',12),'REF.2021-01-22':('2020-21','ACT',5),'REF.2021-09-24':('2020-21','ACT',27)})
squash=lambda t:re.sub(r'[^a-z0-9]','',(t or '').lower())
def conwords(u):   # {act: wording}, only where the resolution changed the section
    w={}
    if u in CON20 and squash(CON20[u])!=squash(CON19.get(u)): w['REF.2020-09-23']=CON20[u]
    if u in CON21 and squash(CON21[u].split('\n',1)[-1])!=squash(CON20.get(u,'').split('\n',1)[-1]): w['REF.2021-01-22']=CON21[u]
    if u=='con/2-08': w['REF.2021-09-24']=CON8
    return w
# constitution 2022-23: C. Con. Res. 4 (Feb 2023) prints the Constitution then in force struck out; C. Con. Res. 2 was ratified on March 8, 2023
def b4(term,kind,num,stage=None): return [b for b in B4 if (b['term'],b['kind'],b['num'])==(term,kind,num) and (not stage or b['stage']==stage)]
Q22={}
for b in b4('2022-23','CCONRES',4):
    art=None
    for p in b['paras']:
        q=clean(re.sub(r'\[-|-\]','',p))
        m=re.match(r'SECTION \d+\. ARTICLE ([IVX]+) OF',q)
        if m: art=RN[m[1]]; continue
        m=re.match(r'Section (\d+)\. (.*)',q)
        if m and art and '[-' in p: Q22[f'con/{art}-{int(m[1]):02d}']=q
def shape(u,t,like):   # give the run-in heading its own line, as the official copies do
    h=like.split('\n',1)[0]; return h+'\n'+t[len(h):].strip() if squash(t).startswith(squash(h)) and t.startswith(h) else t
def con22(U):
    u='con/2-02'
    if u in U and u in Q22:
        b,c,ev=U[u]; REC[(u,'REF.2022-09-21')]=shape(u,Q22[u],b); QUOTED.add((u,'REF.2022-09-21'))
        if not any(e['act']=='REF.2022-09-21' for e in ev): ev.append(dict(raw='',act='REF.2022-09-21',date='2022-09-21',kind='amended',sec=None,bare=False,src='resolution')); ev.sort(key=lambda e:e['date'] or ''); used['REF.2022-09-21']+=1
        x=max(b4('2022-23','CCONRES',2),key=lambda b:'However, an organization' in ' '.join(b['paras']))['paras']; i=next(i for i,p in enumerate(x) if p.startswith('Section 2.')); j=next(j for j,p in enumerate(x) if p.startswith('SECTION 3'))
        REC[(u,'REF.2023-03-08')]=shape(u,'\n'.join(after(p) for p in x[i:j]),b); SOFT.add('REF.2023-03-08')
    if 'con/2-10' in U and 'con/2-10' in Q22: REC[('con/2-10','REF.2022-09-21')]=shape('con/2-10',Q22['con/2-10'],U['con/2-10'][0]); QUOTED.add(('con/2-10','REF.2022-09-21'))
QUOTED=set()
def addcon(U):
    for u,(b,c,ev) in U.items():
        for a,t in conwords(u).items():
            REC[(u,a)]=t
            if not any(e['act']==a for e in ev):
                ev.append(dict(raw='',act=a,date=a[4:],kind='amended' if (u in CON19 or a=='REF.2021-09-24') else 'added',sec=None,bare=False,src='resolution')); used[a]+=1
        ev.sort(key=lambda e:e['date'] or '')
def fixbyl(U):
    for u,(b,c,ev) in U.items():
        for e in ev:
            if u=='byl/4-16-3' and e['act']=='IUSG.24-25-13': used['IUSG.24-25-13@4-16-3']+=1; e['act']=None
            elif u=='byl/3-6-4' and e['act']=='IUSG.25-26-10' and e['sec']=='2': e['sec']='24'; used['IUSG.25-26-10@3-6-4']+=1
            elif u.startswith('byl/4-6-') and e['act']=='IUSG.20-21-24': e['act']='IUSG.20-21-20'; e['sec']='9'; used['IUSG.20-21-24@4-6']+=1
        ev[:]=[e for e in ev if e['act']]
# old Articles -> Revised Bylaws, following the table in IUSG.20-21-7
OLDART={('IUSG.20-21-1',2):'2-2',('IUSG.20-21-1',3):'2-5',('IUSG.20-21-3',2):'2-3',('IUSG.20-21-3',3):'2-4',('IUSG.20-21-6',4):'2-6'}
def word(u,e):   # wording right after this event, from the act itself -> (text, source)
    if (u,e['act']) in OLDNO: return REC[(u,e['act'])],'act, old numbering'
    if (u,e['act']) in SRCX: return REC[(u,e['act'])],SRCX[(u,e['act'])]
    if (u,e['act']) in REC: return REC[(u,e['act'])],'quoted' if (u,e['act']) in QUOTED else 'composed' if (u,e['act']) in COMPOSED else 'bill' if e['act'] in SOFT else 'act'
    if e['kind']=='repealed': return name0(u)+'\nRepealed','act'
    try: k=(e['act'],int(float(e['sec'])))
    except (TypeError,ValueError): return None,None
    if k in OLDART and u.startswith('byl/'+OLDART[k]+'-'):
        L='ABCDEFGHIJ'; n=u.rsplit('-',1)[1]
        if n.isdigit() and int(n)<=10:
            for b in oldblocks(*k):
                if re.search(r'^(Article [IVX]+\..*?)?Section '+L[int(n)-1]+r'\.',b): return name0(u)+'\n'+b,'act, old numbering'
    return None,None
def partial(u,a,let,copy):   # an act that rewrites one lettered subdivision: the official copy before it, with that subdivision replaced
    k=next((k for x,k in LINK.items() if x==a and k in B),None); f=k and final(k); base=next((U.get(u) for d,_,U in CBY if d==copy),None)
    if not f or not base or base[0] is None: return
    ps=f.get('paras') or f['text'].split('\n'); i=next((i for i,p in enumerate(ps) if re.search(r'R\.B\. ?§ ?'+re.escape(u[4:]+f'({let})')+' is amended to read',p)),None)
    if i is None: return
    new=[]
    for p in ps[i+1:]:
        new.append(after(p))
        if new[-1].endswith('”'): break
    new='\n'.join(new).strip().strip('“”'); new=new if new.startswith('(') else f'({let}) '+('“' if u=='byl/3-3-1' else '')+new
    L=base[0].split('\n'); s=next((j for j,l in enumerate(L) if re.match(r'(Sec\. [\d.]+\. )?\('+let+r'\)',l)),None)
    if s is None: return
    e=next((j for j in range(s+1,len(L)) if L[j].startswith('('+chr(ord(let)+1)+')') or L[j].startswith('(History')),len(L))
    REC[(u,a)]='\n'.join(L[:s]+[new]+L[e:]); COMPOSED.add((u,a))
COMPOSED=set()
def similar(a,b): x,y=wset(a),wset(b); return 2*sum((x&y).values())/max(1,sum(x.values())+sum(y.values()))
# ---------- act dates: most common printed date; separate only if 90+ days apart
CBY=[(d,l,parse_byl(p)) for d,l,p in BYL]; CCO=[(d,l,parse_con(p)) for d,l,p in CON]
for _,_,U in CBY: fixbyl(U)
# provisions the first copy prints without a credit, when a later copy credits an act from before that copy
for u,(b,c,ev) in CBY[0][2].items():
    if not ev:
        for _,_,U in CBY[1:]:
            E=[dict(e) for e in U.get(u,(0,0,[]))[2] if (e.get('date') or '9')<=CBY[0][0]]
            if E: ev.extend(E); break
# IUSG.24-10 moved Article 4-12 to 4-13; earlier acts print the old numbers
for (u,a),t in list(REC.items()):
    if u.startswith('byl/4-12-') and a in('IUSG.21-22-6','IUSG.21-22-13','IUSG.21-22-30'): v='byl/4-13-'+u[9:]; REC.setdefault((v,a),name0(v)+' (then numbered 4-12-'+u[9:]+')\n'+t.split('\n',1)[1])
for _,_,U in CCO: addcon(U); con22(U)
partial('byl/3-3-1','IUSG.25-26-4','c','2025-08-28'); partial('byl/3-6-2','IUSG.25-26-4','f','2025-08-28')
def recover():   # wording that no official copy prints, taken from other documents
    # C.B. 1003 of 2023, section 1: every reference to the election commission becomes one to the election manager. § 7-2-4 has one such reference, and no copy between this act and the next
    t=REC[('byl/7-2-4','IUSG.20-21-19')]; assert t.count('the election commission')==1; REC.setdefault(('byl/7-2-4','IUSG.20-23-3'),t.replace('the election commission','the election manager')); COMPOSED.add(('byl/7-2-4','IUSG.20-23-3'))
    for u,a in(('byl/1-3-6','IUSG.21-22-30'),('byl/2-1-5','IUSG.21-22-25'),('byl/2-1-6','IUSG.21-22-25'),('byl/2-1-8','IUSG.21-22-25')):   # the act prints no section headings; take them from the first copy
        h,t=CBY[0][2][u][0].split('\n')[0],REC[(u,a)].split('\n',1); assert h.startswith(name0(u)),h
        if t[0].strip()==name0(u): REC[(u,a)]=h+'\n'+t[1]
    a='IUSG.24-25-13'   # its new articles 14 to 16 are printed in the official copies as articles 15 to 17
    mv={u:re.sub(r'4-(1[456])-',lambda m:f'4-{int(m[1])+1}-',u) for (u,x) in REC if x==a and re.match(r'byl/4-1[456]-',u)}; new={mv[u]:REC.pop((u,a)) for u in mv}
    for u,t in new.items(): REC[(u,a)]=name0(u)+' (numbered § '+next(k for k,v in mv.items() if v==u)[4:]+' in the act)\n'+t.split('\n',1)[-1]
    C0=CBY[0][2]; sec=lambda b:b.split('\n')
    its=[after(p) for p in ACTS['IUSG.20-21-2']]   # Article VIII, Section A of the old Bylaws; items 1 and 7 became R.B. §§ 6-1-1 and 6-1-7
    for u,n in(('byl/6-1-1','1'),('byl/6-1-7','7')):
        t=next((x for x in its if re.match(n+r'\. (There shall|Recommendations)',x)),None)
        if t: REC[(u,'IUSG.20-21-2')]=name0(u)+' (printed as Bylaws Article VIII, Section A)\n'+t; QUOTED.add((u,'IUSG.20-21-2')); OLDNO.add((u,'IUSG.20-21-2'))
    P=next(x['paras'] for x in B4 if (x['term'],x['num'],x['stage'])==('2023-24',1038,'introduced')); i=next(i for i,p in enumerate(P) if '7-2-1 Violations Defined' in p); j=next(j for j,p in enumerate(P) if j>i and '7-2-2' in p)
    T=[before(p) for p in P[i:j]]; T[0]=T[0][T[0].index('Sec. 1.'):]; REC[('byl/7-2-1','IUSG.20-21-3')]='R.B. § 7-2-1 Violations Defined\n'+'\n'.join(T); QUOTED.add(('byl/7-2-1','IUSG.20-21-3'))
    f=final(LINK['IUSG.25-26-1'])['text'].split('\n'); i=next(i for i,p in enumerate(f) if 'amended to add the following' in p and '4-13-1' in p); j=next(j for j,p in enumerate(f) if j>i and '____' in p)
    REC[('byl/4-13-1','IUSG.25-26-1')]=next(U for d,_,U in CBY if d=='2025-08-28')['byl/4-13-1'][0]+'\n'+'\n'.join(after(p).strip('“”') for p in f[i+1:j] if p.strip()); COMPOSED.add(('byl/4-13-1','IUSG.25-26-1'))
OLDNO=set(); SRCX={}
for _,_,U in CBY:   # sections the official copy numbers twice
    for u,(b,c,ev) in U.items():
        if u.endswith('_dup'):
            for e in ev:
                t=REC.get((u[:-4],e['act']))
                if t and (u,e['act']) not in REC and similar(b,t)>.8: REC[(u,e['act'])]=t
QC=collections.defaultdict(list)
for _,_,U in CBY:
    for u,(b,c,ev) in U.items():
        if ev and (u,ev[-1]['act']) in REC and ev[-1]['kind']!='repealed': QC[ev[-1]['act']].append((round(similar(b,REC[(u,ev[-1]['act'])]),3),u))
cnt=collections.defaultdict(collections.Counter)
for _,_,U in CBY+CCO:
    for b,c,ev in U.values():
        for e in ev:
            if e['date']: cnt[e['act']][e['date']]+=1
def actdate(e):
    a=e['act']
    if cnt[a]:
        m=cnt[a].most_common(1)[0][0]
        if e['date'] and abs((iso(e['date'])-iso(m)).days)>=90: return e['date']
        return m
    f=final(LINK.get(a,())) if a in LINK else None
    return f['date'] if f else None
def aname(a):
    if a.startswith('REF.'): return 'Student body referendum of '+a[4:]
    if a.startswith('PL.'): t,n=a[3:].rsplit('-',1); return f'Pub. L. No. {t}-{int(n):02d}'
    return a
def textstat(a):
    if a in LINK or a.startswith('REF.'): return None
    t=a.split('.')[1].rsplit('-',1)[0]
    if t=='22-23': return 'Not extracted; the IU archive has a journal and image scans of some bills from this term'
    return 'No text found in the sources searched'
def atitle(a): return TITLES.get(a) or (B.get(LINK[a],{}).get('title') if a in LINK else None)
# ---------- timeline
T=[]   # (commitdate, prio, seq, authordate, subject, body, {path:content|None}, meta)
state={}; versions=collections.defaultdict(list); acts={}; stats=[]; checks=[]
def hl(e,d,conf='credited'): return f"{d} {e['kind']} by {aname(e['act'])}"+(f", sec. {e['sec']}" if e.get('sec') else '')+('' if conf=='credited' else ' (from the ratified resolution; missing from the printed history)' if conf=='resolution' else ' (inferred; not in the printed credit)')
def emit(cd,pr,ad,subj,body,files,meta=None): T.append((cd,pr,len(T),ad,subj,body,files,meta))
def actcommit(a,ad,cd,items,late,prio=1):
    files={}; L=collections.defaultdict(list)
    for u,e,txt,credit,conf,lost in items:
        src=None
        if e.get('src')=='resolution': conf='resolution'
        if txt is None and lost:
            txt,src=word(u,e)
            if txt is None and e.get('next') and (u,e['next']) in PRE: txt,src=PRE[(u,e['next'])],'before'
            credit=''
        st=state.setdefault(u,dict(text=None,hist=[],credit=''))
        st['hist'].append(hl(e,ad,conf)); 
        if txt is not None: st['text']=txt; st['credit']=credit; st['src']=src
        elif lost: st['text']=None; st['credit']=''; st['src']=None
        files[path(u)]=render(u,st); L[conf if st['text'] is not None else 'gap'].append(u)
        versions[u].append(dict(date=ad,rec=cd,act=a,kind=e['kind'],conf=conf,text=st['text'],src=src,**({'why':GONE.get(u) or 'The whole article was repealed.'} if e.get('gone') else {})))
        if e.get('gone'): st['gone']=1; files[path(u)]=None
    t=atitle(a); k=LINK.get(a); body=[]
    if k: body.append(f'Bill: {bname(k)}, see {bpath(k)}/')
    else: body.append('Bill text: '+textstat(a)+'.' if not a.startswith('REF.') else 'Ratified by vote of the student body.')
    if L['credited']: body.append('Credited in the official copy: '+', '.join(map(name,L['credited'])))
    if L['inferred']: body.append('Inferred (the bill names the section or renames an office throughout the Bylaws, but the printed credit does not say so): '+', '.join(map(name,L['inferred'])))
    if L['resolution']: body.append('Changed by the ratified resolution, but missing from the printed history notes: '+', '.join(map(name,L['resolution'])))
    if L['gap']: body.append('Changed by this act, resulting text not recovered: '+', '.join(map(name,L['gap'])))
    if late: body.append(f'Enacted {ad}; first seen in the official copy of {cd} or later.')
    emit(cd,prio,ad,aname(a)+(': '+t if t else ''),'\n\n'.join(body),files)
    x=acts.setdefault(a+'@'+ad,dict(id=a,name=aname(a),title=t,date=ad,bill=bpath(k) if k else None,text=textstat(a),units=[]))
    for c in L:
        x['units']+= [dict(u=u,c=c) for u in L[c]]
T0='2020-04-26'; INF=set(); NOTYET={'PL.26-7','REF.2020-09-23','REF.2021-01-22','REF.2021-09-24'}   # enacted, but effective Jan 1, 2027: cannot explain a change printed in 2026
LEAD=re.compile(r'^\s*(?:ARTICLE [\d.]+\.\s*(?=\S))?(?:Sec(?:tion)?\.? ?[\d.]+\.?(?=\s|\())?\s*(?:\([a-zA-Z0-9]{1,4}\)\s*)*')
def norm(s):   # letters and digits only. "Sec. 3." and "(a)" in front of a line are labels, which the Recorder rearranged in December 2026, when "subdivision" also became "subsection" throughout
    return re.sub(r'[^a-z0-9]','','\n'.join(LEAD.sub('',l) for l in s.split('\n')).lower()).replace('subdivision','subsection').replace('theindianauniversitystudentgovernment','iusg').replace('indianauniversitystudentgovernment','iusg')
# acts that rename an officer or office throughout the Bylaws: a change that is only that renaming is theirs
_T=lambda *p:[(re.compile(a,re.I),b) for a,b in p]
BLANKET={'IUSG.24-21':_T((r'treasurer(?: of iusg)?','secretary of the treasury'),(r'chief technology officer','secretary of technology'),(r'secretary\(s\)','secretaries'),(r'director\(s\)','secretaries'),(r'directors','secretaries'),(r'director','secretary'),(r'\b(secretary of the treasury)( of iusg)?',r'\1')),
 'IUSG.24-1':_T((r'(?:election )?manager','election director'),(r'(?:election )?director','election director')),
 'IUSG.24-25-13':_T((r'director','secretary'),(r'secretaries|secretary\(s\)|secretarys','secretary')),
 'PL.26-1':_T((r'secretary of (?:the )?treasury|treasurer','treasurer'),),
 'IUSG.25-3':_T((r'diversity, equity,? (?:and )?inclusion(?:,? and accessibility)?','access, belonging, and inclusion'))}
def blanket(ob,b,A,Bd):
    for a,R in BLANKET.items():
        d=actdate(dict(act=a,date=None)) or ''
        if not (iso(A)-datetime.timedelta(60)).isoformat()<=d<=Bd: continue
        def f(t):
            for x,y in R: t=x.sub(y,t)
            return norm(t)
        if f(ob)==f(b): return a
# why the Recorder's text can differ from the last copy without a new act: (kind, reason)
_DIR=_T((r'\b(?:secretar(?:y\(s\)|ies|ys|y’s|y)|directors?’s|directors|director\(s\)|director)(?: or (?:secretaries|directors))?','director'),(r'\bare\b','is'),(r'\bserve\b','serves'),(r'executives','executive'),(r'these appointments','this appointment'))
_TRE=_T((r'(?:student body )?(?:secretary|director) of (?:the )?treasury(?:’s)?|treasurer(?: of iusg)?','treasurer'))
_RPS=_T((r'residential programs and services(?: \(“rps”\))?|\brps\b','residence life'))
CONF=[('IUSG.25-1',r'byl/[45]-',_DIR,r'secretar',r'director','SEC. 15, which has the Recorder replace “secretary” with “director” in Titles 4 and 5'),
 ('PL.26-1',r'byl/',_TRE,r'treasury',r'treasurer','SEC. 1(b), which has the Recorder write “Treasurer” for “secretary of the treasury” everywhere'),
 ('PL.26-1',r'byl/[45]-',_TRE+_DIR,r'secretar',r'director|treasurer','SEC. 1(b), together with IUSG.25-1, SEC. 15: “Treasurer” for “secretary of the treasury” and “director” for the other secretaries'),
 ('PL.26-7',r'byl/',_RPS,r'residential programs|\brps\b',r'residence life','SEC. 4, which renames Residential Programs and Services')]
TYPO='Only a slip of typing, punctuation or lettering changed: '
SEEN={('byl/app-C','2025-04-03'):('conforming','Enacted by IUSG.24-25-7 (C.B. 1022), which became law on February 15, 2025. The printed credit does not name it.'),
('byl/4-9-7','2026-07-12'):('conforming','Conforming change by the Recorder under IUSG.25-26-7, SEC. 33(a), which replaces “department of records” with “department of congressional and secretarial affairs” everywhere.'),
('con/2-01','2025-04-07'):('conforming','Probably brought into line with art. II, § 2.5(c), which sets forty scholastic seats after October 1, 2024. No order for the change was found.'),
('byl/app-C','2024-10-15'):('clerical',TYPO+'two words are misspelled in this copy.'),('byl/4-8-3','2025-04-03'):('clerical',TYPO+'the subsections are relettered in order.'),
('byl/7-2-3','2026-07-12'):('clerical',TYPO+'“recused” is misprinted as “reused”, and a “the” is left out.'),('byl/2-3-2','2025-04-03'):('clerical',TYPO+'a “the” is left out.'),
('byl/2-4-2','2026-07-12'):('clerical',TYPO+'stray marks around the subsection letters.'),('byl/3-3-1','2026-07-12'):('clerical',TYPO+'quotation marks, and a repeated “p.m.” is removed.'),
('byl/3-6-4','2026-07-12'):('clerical',TYPO+'a stray letter is removed.'),('byl/3-3-4','2026-02-06'):('clerical',TYPO+'the credit line is punctuated differently.'),
('byl/6-4-1','2024-10-15'):('clerical',TYPO+'“2 year” becomes “2-year” and “make” becomes “makes”.'),('byl/6-4-1','2025-04-03'):('clerical',TYPO+'“f” becomes “of”.'),
('byl/7-3-9','2025-04-03'):('clerical',TYPO+'“impeachment” is misprinted as “emnt”.'),
('byl/4-1-3','2026-12-23'):('clerical',TYPO+'capitals, and an “and” is added to the list.'),('byl/4-1-5','2026-12-23'):('clerical',TYPO+'capitals, and “24 hours” becomes “twenty-four (24) hours”.'),
('byl/4-4-11','2026-12-23'):('clerical',TYPO+'“30” becomes “thirty (30)”.'),('byl/3-3-3','2026-12-23'):('clerical',TYPO+'capitals, and a stray “bio” is removed.'),
('byl/4-9-4','2026-12-23'):('clerical',TYPO+'capitals, and “R.B. §” is added to citations.'),('byl/6-2-3.1','2026-12-23'):('clerical',TYPO+'a repeated subsection letter is fixed, and the later ones follow.'),
('byl/4-9-4','2026-07-12'):('correction','Correction: the heading is now the one enacted in IUSG.25-26-7, SEC. 5, “Index of Congressional Orders”. SEC. 33(b) of that act tells the Recorder to put the public law number in place of “CEA 1003”; this copy prints “CEA 1003” again.'),
('byl/2-7-6','2026-12-16'):('clerical',TYPO+'capitals, and the “and” that the enacted text left out before “each of the officers” is supplied.'),
('byl/2-3-2.5','2026-12-16'):('clerical',TYPO+'capitals, and the name of the organization is shortened to IUSG.'),
('byl/4-2-2','2026-12-23'):('clerical',TYPO+'capitals and section labels.'),('byl/4-2-3','2026-12-23'):('clerical',TYPO+'capitals and section labels.'),
('byl/7-3-9','2026-07-12'):('clerical',TYPO+'spacing and labels.'),('byl/3-8-5','2026-07-12'):('clerical',TYPO+'spacing and labels.'),('byl/7-3-9','2026-12-23'):('clerical',TYPO+'“subdivision” becomes “subsection”, as it does throughout this copy.'),
('byl/3-7-5','2026-07-12'):('clerical',TYPO+'stray subsection letters and a repeated “of” are removed.'),
('byl/3-7-5','2026-12-23'):('clerical','Only a citation changed: “§ 3-5-7” becomes “§ 3-5-8”, the section on certifying elections. No act orders the correction.'),
('byl/3-9-5.1','2026-12-23'):('clerical','Only a citation changed: “§ 3-7-7” becomes “§ 3-7-7(b)”, the subsection on warnings. No act orders the correction.'),
('byl/3-7-1','2026-12-23'):('unexplained','“50%” becomes “fifty percent (0.50)”, and “the three-justice panel and the court” becomes “or the court”. IUSG.25-26-10, SEC. 25, enacted the earlier wording. No act or motion that changes it was found.'),
('byl/4-5-9','2026-12-23'):('unexplained','Capitals, and “chief of staff” becomes “Executive Chief(s) of Staff”. C. J. Res. 2 of 2026-27 uses that title, but no act that puts it in this section was found.'),
('byl/7-3-3','2024-10-15'):('unexplained','Probably a copying slip. The copy leaves out “complainant regarding conflicts of interest within the” and all of subsection (b), which sends complaints to the chair by email. Every version found of C.B. 1038 (IUSG.23-24-38) has both. No act or motion that removes them was found.'),
('con/0','2026-02-12'):('clerical','Only the line that says when the Constitution was last amended changed.'),
('con/7','2020-04-26'):('unexplained','The text printed in IUSG.19-20-12 differs from the copy of October 2019. No act or vote that made the change was found.'),
('con/4-06','2024-08-12'):('unexplained','“IUSG Congress” becomes “Student Body Congress”, the heading loses “from Office”, and the subsection letters are gone. The website’s copy of the Constitution as amended January 22, 2021 already says “Student Body Congress” here, so the name probably changed when that vote was written in. That copy still has “from Office” and the letters. No vote on these changes was found. The Constitution can be changed only by a vote of the students.'),
('con/5-01','2024-08-12'):('unexplained','“IUSG Congress” becomes “Student Body Congress”. The website’s copy of the Constitution as amended January 22, 2021 already says “Student Body Congress” here, so the name probably changed when that vote was written in. No vote on it was found. The Constitution can be changed only by a vote of the students.'),
('byl/6-2-0.1','2026-12-23'):('clerical',TYPO+'the citation follows the relettering of § 6-2-3.1.'),('byl/6-3-6.1','2026-12-23'):('clerical',TYPO+'the missing word “website” is supplied.')}
# sections that a copy no longer prints: repealed or renumbered by an act, or dropped for another reason
MOVED={'byl/4-12-1':('IUSG.24-10','2024-05-13','renumbered'),'byl/4-12-2':('IUSG.24-10','2024-05-13','renumbered')}   # SEC. 3: old Article 4-12 becomes 4-13
GONE={'byl/4-12-1':'IUSG.24-10, SEC. 3, renumbered this section 4-13-1.','byl/4-12-2':'IUSG.24-10, SEC. 3, renumbered this section 4-13-2.',
'byl/7-2-13':'This copy had printed § 7-3-13 (Rights of the Accused Party) a second time under the wrong number. The next copy prints it once.',
'byl/7-2-6_dup':'The earlier copy numbered two sections 7-2-6. The next copy numbers them in order, as C.B. 1038 (IUSG.23-24-38) does.',
'byl/7-3_dup':'IUSG.23-24-38, SEC. 2, renumbered this article 7-4. The earlier copy still had the old heading.',
'con/2-03_dup':'Only the placeholder “Repealed” was removed. The section was repealed in September 2020.',
'byl/2-3-9':'No repeal was found, so this may be a mistake in the official copy. IUSG.25-26-13 added the section, to take effect when C. Res. 18 was adopted. The minutes of February 16, 2026 show that Congress passed both that day.'}
SUSPECT={'byl/2-3-9'}
def explain(u,ob,b,d,ev):
    if not ob or not b: return None
    if (u,d) in SEEN: return SEEN[(u,d)]
    ho,bo=(ob.split('\n',1)+[''])[:2]; hn,bn=(b.split('\n',1)+[''])[:2]
    if re.match(r'byl/\d',u) and (norm(bo)==norm(bn) or u.count('-')==1 and max(len(bo),len(bn))<120): return 'heading','Only the heading changed. Under R.B. § 1-1-4(c) headings are not part of the statute and the Recorder may alter them.'
    for a,pat,R,x,y,t in CONF:
        def f(q):
            for z,w in R: q=z.sub(w,q)
            return norm(q)
        if re.match(pat,u) and (actdate(dict(act=a,date=None)) or '9')<=max(d,'2027-01-01' if d>='2026-12-23' else d) and re.search(x,bo,re.I) and re.search(y,bn,re.I) and f(bo)==f(bn): return 'conforming',f'Conforming change by the Recorder under {aname(a)}, {t}.'
    nt=re.search(r'\[Note: (This statute was ruled[^\]]*)\]',bn)
    if nt and norm(bn.replace(nt[0],''))==norm(bo): return 'annotation','The Recorder added a note: “'+nt[1]+'”'
    def spell(p,q):
        X,Y=toks('h\n'+p),toks('h\n'+q); op=[(X[i:j],Y[k:l]) for o,i,j,k,l in difflib.SequenceMatcher(None,X,Y,autojunk=False).get_opcodes() if o!='equal']
        return X,Y,op,bool(op) and all(len(p)==len(q) and all(len(m)>4 and difflib.SequenceMatcher(None,m,n).ratio()>=.8 for m,n in zip(p,q)) for p,q in op)
    for a,R in BLANKET.items():   # a renaming act, plus misspellings
        if not (iso(d)-datetime.timedelta(200)).isoformat()<=(actdate(dict(act=a,date=None)) or '')<=d: continue
        def g(q):
            for z,w in R: q=z.sub(w,q)
            return q
        if norm(g(bo))!=norm(bo) and spell(g(bo),g(bn))[3]: return 'conforming',f'The change of titles made throughout the Bylaws by {aname(a)}, plus misspellings.'
    X,Y,op,ok=spell(bo,bn)
    if ok: return 'spelling','Only the spelling or form of a word changed: '+', '.join(f'“{" ".join(p)}” to “{" ".join(q)}”' for p,q in op[:6])+'.'
    last=next((e['act'] for e in reversed(ev) if (u,e['act']) in REC),None)
    if last and last==ev[-1]['act']:
        Z=toks(REC[(u,last)]); dist=lambda V:sum(max(j-i,l-k) for o,i,j,k,l in difflib.SequenceMatcher(None,Z,V,autojunk=False).get_opcodes() if o!='equal')
        if dist(Y)<dist(X): return 'correction',f'Correction: the official copy now follows the wording enacted in {aname(last)} '+('exactly.' if not dist(Y) else 'more closely than before.')
def toks(t,labels=False):
    t=t.split('\n',1)[-1]
    if not labels: t=re.sub(r'\(?\b[a-zA-Z0-9]{1,3}\)','','\n'.join(LEAD.sub('',l) for l in t.split('\n'))); t=re.sub(r'\{?\+?CEA 1003,? ?-? ?\(?Amended\)?','',t,flags=re.I)
    return re.findall(r"[a-z0-9]+",re.sub(r'[’‘\']','',t.lower()).replace('subdivision','subsection'))
recover()
def run(CP,doc,label):
    base=CP[0]; g0=collections.defaultdict(list); rest=[]
    for u,(b,c,ev) in base[2].items():
        if not ev: rest.append(u); continue
        for i,e in enumerate(ev):
            last=i==len(ev)-1; e['next']=None if last else ev[i+1]['act']; g0[(actdate(e) or base[0],e['act'])].append((u,e,b if last else None,c if last else '', 'credited',True))
    if doc=='con':
        T1,A1=ARCH[0]; T2,A2=ARCH[1]; files={}
        for u,t in A1.items():
            state[u]=dict(text=t,hist=[],credit=''); files[path(u)]=render(u,state[u]); versions[u].append(dict(date=T1,rec=T1,act='2002',kind='existing',conf='uncredited',text=t))
        emit(T1,0,T1,'Constitution of 2002 (starting point)','Text of the archived copy "Constitution 2008-2009.pdf". The archive dates it 2002 and the file was made on February 21, 2002; the date of ratification is not printed, but a resolution of September 2003 (03-09-08) says that a new constitution was passed in the spring of 2002. Earlier constitutions are in the commits before this one. Sections are filed under the numbers they have carried since January 2021.',files)
        files={}
        for u,t in A2.items():
            old=A1.get(u); k='first seen' if old is None else 'renamed' if csq(old)==csq(t) else 'unexplained'
            if old==t: continue
            state[u]=dict(text=t,hist=[],credit=''); files[path(u)]=render(u,state[u]); versions[u].append(dict(date=T2,rec=T2,act='checkpoint',kind=k,conf='uncredited',text=t))
        emit(T2,0,T2,'Constitution as of October 2019','Text of the undated archived copy "Indiana University Student Government_Constution.pdf", made on October 29, 2019. IUSA had become IUSG, and Article VII had been added; the acts that did this have not been found. The copy that IUSA posted on Scribd in October 2010 still has the wording of 2002, so the changes came after that.',files)
        files={}
        for u,t in CON19.items():   # the text printed as existing law in IUSG.19-20-12
            if csq(A2.get(u))==csq(t): continue
            state[u]=dict(text=t,hist=[],credit=''); files[path(u)]=render(u,state[u]); versions[u].append(dict(date=T0,rec=T0,act='checkpoint',kind='unexplained',conf='uncredited',text=t))
        if files: emit(T0,0,T0,'Constitution as printed in April 2020','IUSG.19-20-12 prints the whole Constitution with its changes marked. Its unmarked text differs here from the copy of October 2019.',files)
        u='con/2-03_dup'; g0[('2020-09-23','REF.2020-09-23')].append((u,dict(act='REF.2020-09-23',date='2020-09-23',kind='repealed',sec=None,src=None,next=None),'Section 3. Constituencies\nRepealed','','credited',False)); rest=[]
    for (d,a),it in sorted(g0.items(),key=lambda x:x[0]):
        # a unit credited twice to one act on one day: keep the last
        seen={}; 
        for x in it: seen[x[0]]=x
        actcommit(a,d,min(d,base[0]),list(seen.values()),False)
    def checkpoint(cp,left,prev):
        d,l,U=cp; files={}; cl=[];sub=[];new=[];expl=[]
        for u in left:
            b,c,ev=U[u]; old=state.get(u); 
            (new if old is None else cl if old['text'] is not None and norm(old['text'])==norm(b) else sub).append(u)
            h=[] if old is None else old['hist']
            tchg=old is None or old['text']!=b; why=explain(u,old['text'],b,d,ev) if u in sub else None
            if why: expl.append((u,why[1]))
            if why and why[0]!='unexplained': sub.remove(u)
            state[u]=dict(text=b,hist=h,credit=c,src=None); files[path(u)]=render(u,state[u])
            if tchg: versions[u].append(dict(date=d,rec=d,act='checkpoint',kind=why[0] if why else 'clerical' if u in cl else 'unexplained' if u in sub else 'first seen',conf='uncredited',text=b,**({'why':why[1]} if why else {})))
        gone=[u for u in state if u.startswith(doc) and u not in U]
        for u in gone:
            versions[u].append(dict(date=d,rec=d,act='checkpoint',kind='no longer printed',conf='uncredited',text='',**({'why':GONE[u]} if u in GONE else {}))); del state[u]; files[path(u)]=None
        body=[f'Official copy: {l}.','After this commit the tree matches that copy.']
        if new and prev: body.append('First seen, no credit: '+', '.join(map(name,new)))
        if sub: body.append('Wording changed with no act identified: '+', '.join(map(name,sub)))
        if expl: body.append('Changed without a new act, for a known reason:\n'+'\n'.join(f'- {name(u)}: {t}' for u,t in expl))
        if cl: body.append(f'Punctuation, capitalisation or credit-line changes only: {len(cl)} provisions.')
        if gone: body.append('No longer printed: '+', '.join(map(name,gone)))
        emit(d,3,d,f'Checkpoint: {label} as of {d}','\n\n'.join(body),files,f'{doc}-{d}')
        bad=[u for u,(b,c,_) in U.items() if state[u]['text']!=b or state[u]['credit']!=c]+[u for u in state if u.startswith(doc) and u not in U]
        checks.append((label,d,len(U),len(bad))); stats.append(dict(doc=label,date=d,label=l,units=len(U),unexplained=[name(u) for u in sub],clerical=len(cl),explained=len(expl)))
    left=[u for u,(b,c,ev) in base[2].items() if u not in state or state[u]['text']!=b or state[u]['credit']!=c]
    checkpoint(base,left,None)
    for (A,_,O),cp in zip(CP,CP[1:]):
        Bd,l,U=cp; G=collections.defaultdict(list); left=[]
        for u,(b,c,ev) in U.items():
            ob,oc,oe=O.get(u,(None,'',[]))
            if b==ob and c==oc: continue
            have=collections.Counter(e['act'] for e in oe); new=[]
            for e in ev:
                if have[e['act']]: have[e['act']]-=1
                else: new.append(e)
            new=[e for e in new if (actdate(e) or Bd)>='2020' and not (oe and actdate(e) and actdate(e)<max([actdate(x) or '' for x in oe]) and b==ob)]
            seen_inf=[e for e in new if (u,e['act']) in INF]
            if seen_inf and (norm(b)==norm(ob or '') or len(new)>len(seen_inf)):
                new=[e for e in new if e not in seen_inf]   # already recorded by inference; the credit now confirms it
                state[u]['hist']=[h.replace(' (inferred; not in the printed credit)',' (inferred first; later confirmed by the printed credit)') if any(aname(e['act']) in h for e in seen_inf) else h for h in state[u]['hist']]
            sec=u.split('/')[1].replace('_dup','')
            if not new and b!=ob and norm(b)!=norm(ob or ''):
                cand=[a for a,k in LINK.items() if a not in NOTYET and final(k) and final(k)['stage'] in('enrolled','latest') and sec in named(k) and (iso(A)-datetime.timedelta(60)).isoformat()<=(actdate(dict(act=a,date=None)) or '')<=Bd and not any(e['act']==a for e in oe)]
                bl=doc=='byl' and ob and blanket(ob,b,A,Bd)
                if cand or bl:
                    a=bl or max(cand,key=lambda a:actdate(dict(act=a,date=None))); G[(actdate(dict(act=a,date=None)),a)].append((u,dict(act=a,kind='repealed' if re.search(r'Repealed',b[:90]) else 'amended',sec=None),b,c,'inferred',False)); INF.add((u,a)); continue
            if not new: left.append(u); continue
            new.sort(key=lambda e:actdate(e) or Bd)
            for i,e in enumerate(new):
                last=i==len(new)-1; G[(actdate(e) or Bd,e['act'])].append((u,e,b if last else None,c if last else '', 'credited',not last))
        for u in O:   # printed in the last copy but not in this one: find the act that repealed its article, or moved it
            if u in U or u.endswith('_dup') or not re.match(r'byl/\d+-\d+-',u): continue
            h='-'.join(u.split('-')[:2]); w=next((e for e in reversed(U.get(h,(0,0,[]))[2]) if e['kind']=='repealed' and A<=(actdate(e) or '')<=Bd),None); w=MOVED.get(u) or w and (w['act'],actdate(w),'repealed')
            if w: G[(w[1],w[0])].append((u,dict(act=w[0],kind=w[2],sec=None,gone=1),'','','inferred',False))
        for (d,a),it in sorted(G.items(),key=lambda x:(min(max(x[0][0],A),Bd),x[0])):
            seen={}
            for x in it: seen[x[0]]=x
            cd=min(max(d,A),Bd); actcommit(a,d,cd,list(seen.values()),d<A,4 if cd==A else 1)
            for u in list(state):
                if state[u].get('gone'): del state[u]
        left=[u for u,(b,c,ev) in U.items() if u not in state or state[u]['text']!=b or state[u]['credit']!=c]
        checkpoint(cp,left,A)
run(CCO,'con','Constitution'); run(CBY,'byl','Bylaws')
# 1973-2010: resolutions on the constitution, bylaws and election rules, from IU Digital Collections (tools/iudc_read.py), filed as bills
ARX=json.loads(open('viewer/archive.js').read()[9:-1])['text']; IUDC=json.load(open('data/iudc.json')); SCAN=lambda r:r.get('url') or 'https://digitalcollections.iu.edu/concern/archival_materials/'+r['id']
for r in IUDC:
    if not r['pages'] or not r['num'] or r['kind'] not in('constitution','bylaws','elections'): continue
    y=r['year'] or r['between'][0]; d=r['date'] or r.get('filed') or f'{y}-01-01'; how='Considered '+r['date'] if r['date'] else 'Filed '+r['filed'] if r.get('filed') else 'No date could be read; filed under the first day of the year'
    v=r['vote'] or 'not readable or not recorded'
    emit(d,2,d,r['title'][:150],f"{how}. Outcome: {v}.\n\nRead by software from the scan, with errors: {SCAN(r)}",{f"bills/{r['term'].replace(' ','-')}/{'' if r['num'][0] in 'SI' else 'Res-'}{re.sub(r'[^A-Za-z0-9]+','-',r['num']).strip('-')}/scan.md":f"# {r['title']}\n\n{how}. Outcome: {v}.\n\nScan: {SCAN(r)}. The text below was read by software and has errors.\n\n"+re.sub(r'\n+','\n\n',ARX[r['id']])+'\n'})
# constitutions and bylaws before the current ones, one file per section like the modern text (tools/old_law.py)
sys.path.insert(0,'tools'); import old_law
OLDED,OLDCODES=old_law.build(ARX); _u={r['id']:SCAN(r) for r in IUDC}; _have={'con':{},'byl':{}}
for e in OLDED: e.setdefault('url',_u.get(e['src']))
_w=lambda e:'Copy at the Internet Archive' if 'web.archive.org' in e['url'] else 'Scan'
def oldpath(e,k):
    p=k.replace('app-','').lower().split('-'); root='constitution' if e['doc']=='con' else 'bylaws'
    if k=='0': return root+'/preamble.md'
    if k.startswith('app-'): return f"{root}/appendix-{p[0]}/{'title' if p[0]=='a' else 'article'}-{p[1]}.md" if len(p)>1 else f'{root}/appendix-{p[0]}/_heading.md'
    w=('article','section') if e['doc']=='con' or e['key'] in('1977','2010','2014','2015','2016','2017','2020') else ('title','chapter','section') if e['key']=='2003' else ('section','part')
    return root+'/'+'/'.join(f'{w[i]}-{x}' for i,x in enumerate(p))+('/_heading.md' if len(p)<(3 if e['key']=='2003' else 2) else '.md')
for e in OLDED:
    F={oldpath(e,u['id'].split('/')[1]):f"# {u['h']}\n\n"+re.sub(r'\n+','\n\n',u['t'])+f"\n\n---\nFrom: {e['label']}. {_w(e)}: {e['url']}\n" for u in e['units']}
    emit(e['date'],3,e['date'],e['label'],f"{e['note']}\n\n{_w(e)}: {e['url']}",{**{p:None for p in _have[e['doc']] if p not in F},**F}); _have[e['doc']]=F
for doc,d,t in(('con','2002-02-21','The 1994 constitution ends'),('byl','2020-11-23','The bylaws of summer 2020 end')):
    emit(d,-1,d,t,'The current text starts here.' if doc=='con' else 'The acts of November and December 2020 replaced them title by title. The rebuilt text starts here.',{p:None for p in _have[doc]})
# standing rules snapshots
def pdft(p): return re.sub('[\u200b-\u200d\ufeff]','',re.sub('\u200c{2,}',' ',subprocess.run(['pdftotext','-layout',p,'-'],capture_output=True,text=True).stdout))
SR=[('2021-10-04','as adopted 10/4/21',g(SA+'2021-fall/Standing*.pdf')),('2022-05-02','as of 5/2/22',g(SA+'2022-spring/Standing*.pdf')),(None,'2022-23 Congress (filed with 2023-24)',g(SA+'2023-24/**/(v) Standing Rules*.docx')),('2020-12-15','Fall 2020',g('sources/aim/2020-2021/Fall*/Standing*.pdf')),('2021-05-03','as of 5/3/21',g('sources/aim/2020-2021/Spring_Session_2021___*/_c_*.pdf')),('2021-08-10','as amended 8/10/21',g(AX+'2020-2021/**/*Standing Rules*8-10-21*.pdf')),(None,'2024 Congress',g(AX+'2024_Term/**/*Standing Rules*.docx')),(None,'2024-25 Congress',g(AX+'2024-2025_Term/**/Standing Rules.docx')),(None,'2025 Congress',g(AX+'2025_Term/**/Standing Rules.docx')),(None,'2025-26 Congress',g(AX+'2025-2026_Term/**/Standing Rules.docx')),(None,'2026 Congress',SP+'governing/standing-rules-2026.docx')]
def copytext(t,pdf):
    if pdf: t=re.sub(r'\n[ \t]*\d{1,2}[ \t]*\n*(?=\f|$)','\n',re.sub(r'\f[ \t]*\d{1,2}[ \t]*(?=\n)','\f',t))   # page numbers
    t='\n'.join(x for x in (clean(y) for y in t.split('\n')) if x and not re.search(r' \d+$',x) or len(x)>90); 
    if pdf:   # undo the PDF's line wrapping
        o=[]
        for x in t.split('\n'):
            if o and not re.match(r'((PART|RULE) [IVX]+\.|\d+\. |[a-z]\. |[ivx]+\. |\(\w+\) |“|STANDING RULES)',x) and not re.match(r'(PART|RULE) [IVX]+\.',o[-1]): o[-1]+=' '+x
            else: o.append(x)
        t='\n'.join(o)
    return t
# two copies already have changes that are later than the date they print
REDATE={'2024 Congress':('2024-06-10','the copy says April 22, 2024, but it has the Rule XX of C.B. 1013, enrolled June 10, 2024'),'2025-26 Congress':('2025-10-20','the copy says October 13, 2025, but it has the changes that C. Res. 10 made on October 20')}
rules=[]
for d,l,p in SR:
    t=pdft(p) if p.endswith('.pdf') else conv(p); how='date on the document'
    if not d:
        m=re.search(r'(?:amended|adopted)[^\n]{0,30}?((?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, \d{4})',t[:3000],re.I)
        if m: d=datetime.datetime.strptime(m[1].title(),'%B %d, %Y').date().isoformat()
        else: d=re.search(r'modified[^>]*>(\d{4}-\d\d-\d\d)',zipfile.ZipFile(p).read('docProps/core.xml').decode())[1]; how='file save date'
    t=copytext(t,p.endswith('.pdf'))
    if l in REDATE: d,how=REDATE[l]
    rules.append(dict(label=l,date=d,how=how,text=t))
rules.sort(key=lambda r:r['date'])
for r in rules: r['doc']='Standing Rules'
# Election Code of 2009 and 2010 (the code was folded into the Bylaws later)
def pdfcode(p):
    o=[]
    for l in pdft(p).split('\n'):
        l=re.sub(r'\s+',' ',l).strip().replace('!USA','IUSA').replace('lUSA','IUSA')
        if not l or re.fullmatch(r'\d{1,2}',l): continue
        l=re.sub(r'^TITLE 111:','TITLE III:',l)
        if o and not re.match(r'(TITLE [IVX]+:|Section \d+:|\d{1,2}\. |\(?[a-z]\) |[a-z]\. |Preamble)',l) and not re.match(r'(TITLE [IVX]+|Section \d+):',o[-1]) and not(re.search(r'[.;:]$',o[-1]) and l[0].isupper() and len(o[-1])<95): o[-1]+=' '+l
        else: o.append(l)
    return '\n'.join(o)
CODES=OLDCODES+[dict(doc='Election Code',label='2009 code (IUSG.08-09-5)',date='2009-02-11',how='date the resolution was approved; the text includes the amendments Congress adopted',text=CODE09),
 dict(doc='Election Code',label='2010 code, "Adopted 2/2/10"',date='2010-02-02',how='date on the document; read from a scan, so some characters may be wrong',text=pdfcode(g('sources/aim2/Elections_2010/**/2010_Election_Code.pdf')))]+IAR['codes']
for r in rules: emit(r['date'],2,r['date'],f"Standing Rules: {r['label']}",f"Snapshot of the whole document. Date basis: {r['how']}.",{'standing-rules.md':r['text'].replace('\n','\n\n')+'\n'})
for r in CODES: emit(r['date'],2,r['date'],f"Election Code: {r['label']}",f"Snapshot of the whole code. Date basis: {r['how']}.",{'election-code.md':r['text'].replace('\n','\n\n')+'\n'})
import rules_build as RB
_t=pdft(g('sources/aim-extracted/2020-2021/Fall*/**/EIR 1 Final Version.pdf')); _t=copytext(_t[_t.index('STANDING RULES OF THE CONGRESS'):_t.index('FINAL PASSAGE')],True)
RULEV,RULEACTS,RULECOVER=RB.rules_versions([r for r in rules if r['date']>='2021-10'],B,bname,bpath)
import court_rules as CR
COURTV,COURTACTS,COURTCOVER,COURTOLD,_cc=CR.build(RB.X.roman)
for _c in _cc: emit(_c['date'],2,_c['date'],f"Judicial Standing Rules: copy of {_c['date']}",'Snapshot of the whole document.',{'judicial-standing-rules.md':'# Standing Rules of the Judiciary\n\n'+_c['text'].replace('\n','\n\n')+'\n'})
RULEOLD=RB.old_rules([r for r in rules if r['date']<'2021-10'],_t,B,bname,bpath); CODEOLD=RB.codes(CODES,B,bpath)
for e in CODEOLD[len(CODES):]: emit(e['date'],2,e['date'],f"Election Code: {e['label']}",e['note'],{'election-code.md':f"# {e['label']}\n\n"+'\n\n'.join(f"## {u['h']}\n\n"+u['t'].replace('\n','\n\n') for u in e['units'])+'\n'})
emit('2022-01-01',2,'2022-01-01','The Election Code ends','IUSG.21-22-4 repealed what was left of it. The election law is Title 3 of the Bylaws.',{'election-code.md':None})
# rulings that name the court's own rules
COURTCITES={'SBSC-2004-02':['jsr@2004/12','jsr@2004/15'],'SBSC-2011-02':['jsr@2011/3','jsr@2011/4','jsr@2011/5'],'SBSC-2015-04':['jsr@2011/3','jsr@2011/4','jsr@2011/10'],'SBSC-2018-11':['jsr@2011/10'],'SBSC-2021-02':['jsr@2011/10'],'SBSC-2021-04':['jsr@2011/2'],'SBSC-2021-05':['jsr@2011/2'],'SBSC-2026-01':['jsr/2-4'],'SBSC-2024-04':['jsr@2024/7-1','jsr@2024/4-1'],'SBSC-2025-01':['jsr@2024/7-1'],'SBSC-2002-01':['jsr@1997/6-604'],'SC-2001':['jsr@1997/2-202'],'SBSC-2008-05':['jsr@1997/6-601','jsr@1997/2-202']}
CODECITES={'SBSC-2009-01':('2009-02-11',[101,603,1005]),'SBSC-2010-01':('2010-02-02',[303]),'SBSC-2010-02':('2010-02-02',[101,108])}
# bills
bill2act={v:k for k,v in LINK.items() if not k.startswith('REF')}
for k,v in B.items():
    for s in v['stages']:
        nm=re.sub(r'[^\w.\-]+','_',re.sub(r'\.(docx|pdf)$','',s['file']))+'.md' if s['stage']=='amendment' else 'bill.md'
        a=bill2act.get(k); body=[f"Source file: {s['file']}",'Date: '+('from the bill\'s own action lines' if s['dated'] else 'not recorded for this version; placed after the previous step')]
        if s['action']: body.append('Last action shown: '+s['action'][:300])
        if a and s['stage']=='enrolled': body.append('Became '+aname(a))
        emit(s['date'],0,s['date'],f"{bname(k)} {s['stage']}"+(f": {v['title']}" if v['title'] else ''),'\n\n'.join(body),{f'{bpath(k)}/{nm}':s['text'].replace('\n','\n')})
# 2022-23: what the Congress journal records about every bill
JR=json.load(open('data/journal-2022-23.json')); JL={}
for x in JR['items']:
    x['title']=x['title'][0].upper()+x['title'][1:]; k=('2022-23',x['kind'],x['num']); x['name']=bname(k); x['has']=k in B
    if k in B: JL[k]=dict(outcome=x['outcome'],steps=x['steps'])
emit('2023-04-03',2,'2023-04-03','Record of the 2022-23 session, from the Congress journal',JR['source'],{'bills/2022-23/journal.md':'\n'.join(['# Bills and resolutions of the 2022-23 session','',JR['source']+'. C. Res. 10 in the index names Representative Begley, but the archived print of C. Res. 10 is about Representative Ivester.','']+[y for x in JR['items'] for y in [f"## {x['name']}: {x['title']}",'',f"{x['outcome']}."+('' if x['has'] else ' No text found.'),'']+[f'- {d}: {s}' for s,d in x['steps']]+['']])})
# court cases: one commit each, at the decision date (or the best estimate; see tools/cases.py)
IUCAT=json.load(open('data/iu-archive-catalogue.json'))
CENS='This copy has been censored: e-mail addresses, phone numbers and IP addresses were removed.'; NOTC='No contact details were found in these documents, so none were removed.'; REDA='Some documents were already redacted in the archived copy.'; EXH='Photos, recordings and other exhibits are not included, even if they were filed.'
LINKS=[('IUSG court records','https://iustudentgovernment.indiana.edu/supreme-court/decisions.html','IU login needed'),('IUSG archives','https://iustudentgovernment.indiana.edu/records/archives.html',''),('Records request, IU Bloomington students','https://iubsg-fireform.eas.iu.edu/online/form/index/records',''),('Records request, everyone else','https://vpgc.iu.edu/our-services/records-requests.html','')]
CASES=json.load(open('data/cases.json')); C0='2020-04-26'
BASIS=dict(stated='stated in the record',file='estimated from when the file was made; the decision has no date',after='the last date the decision mentions; it was decided then or later',year='only the year is known',month='only the month is known')
def conunit(a,n,d):   # sections were renumbered, so match the number printed at the time
    for u,vs in versions.items():
        if u.startswith(f'con/{a}-'):
            x=[v for v in vs if v['date']<=d]
            if x and not (x[-1]['text'] or '').endswith('Repealed') and re.match(rf'Section {n}\b',x[-1]['text'] or ''): return u
for c in CASES:
    y=len(c['decided'])==4; c['lawdate']=c.pop('law',None) or (c['decided']+'-06-30' if y else c['decided']+'-30' if len(c['decided'])==7 else c['decided']); c['bydate']=c['lawdate']>=C0; c['condate']=c['lawdate']>='2003'
    L=[]
    for x in c['cites']:
        k,_,r=x['ref'].partition('/'); u=None
        if k=='b' and c['bydate']:
            while r and f'byl/{r}' not in versions and '.' in r: r=r[:-1].rstrip('.') if r[-1]!='.' else r[:-1]
            u=f'byl/{r}' if f'byl/{r}' in versions else None
        elif k=='c' and c['condate']: u=conunit(*map(int,r.split('/')),c['lawdate'])
        if u and u not in [z['u'] for z in L]: L.append(dict(u=u,by=x['by']))
    c['cites']=sorted(L,key=lambda z:(z['by']!='court',z['u'][:3]!='con'))
    c['path']='cases/'+c['id'].replace('/','_')
    c['censored']=any(re.search(r'\[(e-mail|phone|address) removed\]',d['text']) for d in c['docs']); c['redacted']=any('(redacted)' in d['label'] for d in c['docs'])
    dc=list({d['url']:d['label'] for d in c['docs'] if d.get('url')}.items()); ids={m[1] for d in c['docs'] if (m:=re.search(r'aim2/.*?__([0-9a-f]{8})/',d['file']))}|({'b0dd2d93'} if c['id']=='SBSC-2022-01' else set())
    c['archive']=[dict(url='https://institutionalmemory.iu.edu/aim/items/'+i['id'],title=i['title']) for i in IUCAT if i['id'][:8] in ids]+[dict(url=u,title=t,dc=1) for u,t in dc]
    if c['id'] in CODECITES:
        d0,ns=CODECITES[c['id']]; ce=next(e for e in CODEOLD if e['date']==d0); T0c={u['id'].split('-')[-1]:u for u in ce['units']}; c['code']=[dict(u=T0c[str(n)]['id'],n=n,t=T0c[str(n)]['h'].split('. ',1)[1],l=ce['label']) for n in ns]
    head=[f"# {c['caption']}",'',f"- Docket: {c['id']}",f"- Decided by: {c['body']}"]+([f"- Filed: {c['filed']}"] if c['filed'] else [])+[f"- Date: {c['decided']} ({BASIS[c['basis']]})",f"- Outcome: {c['disposition']}",'',c['note'],'']
    if c['cites']: head+=['## Provisions cited','']+[f"- {name(z['u'])}"+('' if z['by']=='court' else ' (by the parties)') for z in c['cites']]+['']
    for r in COURTCITES.get(c['id'],[]):
        if r in COURTV: c['cites'].append(dict(u=r,by='court')); head+=[f"- {COURTV[r]['name']}",'']
        else: e,u=next((e,u) for e in COURTOLD for u in e['units'] if u['id']==r); c.setdefault('court_rules',[]).append(dict(u=u['id'],t=u['h'],l=e['label']))
    if c['news']: head+=['## News reports','']+[f"- Indiana Daily Student, {n['title']}: {n['url']}" for n in c['news']]+['']
    if c['docs']: head+=['## Documents','']
    head+=[f"- {d['label']}: {d['file']}"+(' (read by OCR; may contain misread characters)' if d['how']=='OCR' else '') for d in c['docs']]
    c['notice']=' '.join([CENS if c['censored'] else NOTC]+([REDA] if c['redacted'] else [])+[EXH])
    head+=['','## Censored information and originals','',c['notice'],'']+[f"- {'IU Digital Collections' if a.get('dc') else 'IU Institutional Memory'}, {a['title']}: {a['url']}" for a in c['archive']]+[f"- {t}{' ('+n+')' if n else ''}: {u}" for t,u,n in LINKS]
    F={f"{c['path']}/case.md":'\n'.join(head)+'\n'}
    for i,d in enumerate(c['docs'],1): F[f"{c['path']}/{i:02d}-{re.sub(r'[^a-z0-9]+','-',d['label'].lower()).strip('-')}.md"]=d['text'].replace('\n','\n\n')+'\n'
    when=c['lawdate']; emit(when,3,when,f"{c['id']}: {c['caption']}",f"{c['disposition']}\n\nDate: {BASIS[c['basis']]}.",F)
# ---------- write commits
T.sort(key=lambda x:(x[0],x[1],x[2])); out=[]; w=out.append
WHO='IUSG-history rebuild <rebuild@iusg-history.invalid>'; AU='IU Student Body Congress <congress@iusg-history.invalid>'; CT='IU Student Body Supreme Court <court@iusg-history.invalid>'
ts=lambda d:f'{int(datetime.datetime.fromisoformat(d+"T17:00:00+00:00").timestamp())} +0000'
dat=lambda s:b'data %d\n'%len(s.encode())+s.encode()+b'\n'
w(b'reset refs/heads/rebuild\n\n'); tags=[]; cur={}
for i,(cd,pr,_,ad,sub,body,files,tag) in enumerate(T,1):
    w(f'commit refs/heads/rebuild\nmark :{i}\nauthor {CT if any(p.startswith("cases/") for p in files) else AU} {ts(ad)}\ncommitter {WHO} {ts(cd)}\n'.encode()); w(dat(sub+'\n\n'+body+'\n'))
    if i>1: w(f'from :{i-1}\n'.encode())
    for p,c in files.items():
        if c is None: w(f'D {p}\n'.encode()); cur.pop(p,None)
        else: w(f'M 100644 inline {p}\n'.encode()+dat(c)); cur[p]=c
    w(b'\n')
    if tag: tags.append((tag,i))
for t,i in tags: w(f'reset refs/tags/{t}\nfrom :{i}\n\n'.encode())
if not os.path.isdir('.git'): subprocess.run(['git','init','-q','-b','main'],check=True)
subprocess.run(['git','fast-import','--quiet','--force'],input=b''.join(out),check=True)
# ---------- reports
# where an act's wording survives and it was the last change before an official copy, the two should agree
issues=collections.defaultdict(list)
def compare(u,a,b,where):
    if (u,a) not in REC: return
    x,y=toks(REC[(u,a)]),toks(re.sub(r'(?m)^Repealed$','',b)); hd=set(toks('x\n'+b.split('\n',1)[0]))
    sm=difflib.SequenceMatcher(None,x,y,autojunk=False); ds=[(' '.join(x[i:j]),' '.join(y[k:l])) for op,i,j,k,l in sm.get_opcodes() if op!='equal']
    ds=[(p,q) for p,q in ds if p.replace(' ','')!=q.replace(' ','')]
    n=sum(max(len(p.split()),len(q.split())) for p,q in ds)
    if not ds and toks(REC[(u,a)],True)!=toks(re.sub(r'(?m)^Repealed$','',b),True): issues[u].append(dict(kind='labels',act=aname(a),where=where))
    if ds: issues[u].append(dict(kind='differs',act=aname(a),n=n,where=where,diffs=ds[:12]))
for CP in (CCO,CBY):
    done=set()
    for d,_,U in CP:   # headings carry no credits and are not compared; the first copy that credits the act last is the one closest to it
        for u,(b,c,ev) in U.items():
            if ev and (u,ev[-1]['act']) not in done and ev[-1]['act'] not in SOFT and (u,ev[-1]['act']) not in COMPOSED: done.add((u,ev[-1]['act'])); compare(u,ev[-1]['act'],b,d)
CR0={(u,e['act']) for CP in(CCO,CBY) for _,_,U in CP for u,(b,c,ev) in U.items() for e in ev}
for (u,a) in REC:
    if a.startswith('IUSG') and (u,a) not in CR0 and a not in SOFT and not u.startswith('byl/4-12') and u.count('-')>1: issues[u].append(dict(kind='uncredited',act=aname(a),text=REC[(u,a)][:200],printed=u in CBY[0][2]))
gaps=[(u,[v for v in vs if v['text'] is None]) for u,vs in versions.items() if any(v['text'] is None for v in vs)]
seqs=collections.defaultdict(set)
for x in acts.values():
    m=re.match(r'IUSG\.(\d+-\d+)-(\d+)$',x['id'])
    if m and m[1]!='20-23': seqs[m[1]].add(int(m[2]))
# ---------- coverage: one status per provision and per act
cover={}
for u,vs in versions.items():
    miss=[f"Wording missing after {aname(v['act'])}, {v['date']}" for v in vs if v['text'] is None]; err=[]; note=[]
    for v in vs:
        if v['kind']=='unexplained': err.append(f"Wording changed by the official copy of {v['date']}, with no act identified")
        if v.get('src')=='holed': err.append(f"One subsection missing after {aname(v['act'])}, {v['date']}; the rest is known")
        if v['conf']=='resolution': err.append(f"Official history note omits the change of {v['date']}")
    if u in SUSPECT: err.append(GONE[u])
    for x in issues.get(u,[]):
        if x['kind']=='differs': err.append(f"Official text differs from the wording enacted in {x['act']}: "+'; '.join(f'“{p or "(nothing)"}” became “{q or "(nothing)"}”' for p,q in x['diffs'][:4]))
        elif x['kind']=='labels': note.append(f"Same words as {x['act']}, but lettered or numbered differently")
        else: err.append(f"{x['act']} enacted this section, but the official copy does not credit it")
    if re.match(r'byl/4-6-[1-7]$',u): err.append('Official copy credits the wrong act (20-21-24 instead of 20-21-20)')
    cover[u]=dict(s='missing' if miss else 'error' if err else 'complete',miss=miss,err=err,note=note)
actcov=collections.defaultdict(dict); byact={}
for k,v in B.items():
    if k in bill2act: byact[bill2act[k]]=k
num=lambda a:re.match(r'(?:IUSG|PL)\.(.*)-(\d+)$',a) or re.match(r'IUSG\.(\d\d)-(\d+)$',a)
for a in sorted(set(byact)|{x['id'] for x in acts.values() if not x['id'].startswith('REF')}):
    if a.startswith('PR.'): continue
    m=num(a); t=('Pub. L. ' if a[0]=='P' else '')+m[1]; k=byact.get(a); st={s['stage'] for s in B[k]['stages']} if k else set()
    dd=[x['date']+'' for x in acts.values() if x['id']==a]
    actcov[t][int(m[2])]=dict(id=a,name=aname(a),title=atitle(a),bill=bpath(k) if k else None,date=dd[0] if dd else None,s='missing' if not k or not final(k) else 'complete' if final(k)['stage']=='enrolled' and st&{'introduced','reported','engrossed'} else 'final' if final(k)['stage']=='enrolled' else 'error')
# the Recorder's 2025-26 table numbers public laws in order of enactment, while the bylaws cite most of those acts by bill number
TAB={i:t for i,t in {2:'C.B. 1005',3:'C.B. 1007',6:'C.B. 1010',8:'C.J. Res. 6',11:'C.J. Res. 7',12:'C.J. Res. 8'}.items()}
# in these terms an act carries its bill's number, so a skipped number is a bill that changed nothing in the official copies, not a lost act
FOLLOW={'20-23':'2023','23-24':'2023-24','24':'2024','25-26':'2025-26'}; holes=collections.defaultdict(dict)
for t,x in actcov.items():
    for i in range(1,max(x)+1):
        if i in x: continue
        if t=='25-26':
            q=re.match(r'C\.B\. (\d+)',TAB.get(i,'')); k=('2025-26','CB',int(q[1])) if q else None
            holes[t][i]=dict(bill=bpath(k) if k in B else None,note=f'The Recorder’s table gives number {i} to {TAB[i]}.'+(f' The bylaws cite that act as IUSG.25-26-{k[2]-1000}.' if k and f'IUSG.25-26-{k[2]-1000}' in byact else ' No provision credits it.') if i in TAB else 'The Recorder’s table skips this number.'); continue
        k=(FOLLOW.get(t),'CB',1000+i); ti=TITLES.get(f'IUSG.{t}-{i}')
        if k in B: f=final(k); holes[t][i]=dict(bill=bpath(k),note=f"{bname(k)}{', '+B[k]['title'] if B[k]['title'] else ''}: "+('passed, but no provision credits it' if f and f['stage']=='enrolled' else 'no provision credits it, and no enrolled text was found'))
        elif ti: holes[t][i]=dict(bill=None,note=ti+': known by title only, no text found')
# what is still missing, and why
MIN=json.load(open('data/minutes.json')); assert not [n['bill'] for n in MIN if 'bills/'+n['bill'] not in {bpath(k) for k in B}],[n['bill'] for n in MIN if 'bills/'+n['bill'] not in {bpath(k) for k in B}]
WHY={
'byl/3-2':'Only the heading of an article that was repealed in 2022.','byl/7-2-1':'The credit names IUSG.20-21-19, but that act prints no § 7-2-1.'}
missing=[dict(kind='act',name=x['name'],title=x['title'],id=(x['id']+'@'+x['date']) if x['date'] else None,what='No text found',why=WHY.get(x['id'],'')) for t in actcov.values() for x in t.values() if x['s']=='missing']
missing+=[dict(kind='act',name=x['name'],title=x['title'],id=(x['id']+'@'+x['date']) if x['date'] else None,what='Only a version from before enrolment',why=next((n['text'] for n in MIN if x['bill'] and 'bills/'+n['bill']==x['bill']),'The last version found is shown in its place.')) for t in actcov.values() for x in t.values() if x['s']=='error']
missing+=[dict(kind='section',name=name(u),title='',id=u,what='; '.join(c['miss'] or [e for e in c['err'] if e.startswith('One subsection')]),why=WHY.get(u,'')) for u,c in cover.items() if c['miss'] or any(e.startswith('One subsection') for e in c['err'])]
# records by session
OLD=json.load(open('data/iudc.json'))
def arch(a,b):
    L=[r for r in OLD if a<=(r['year'] or (r.get('between') or [0])[0])<=b]; m=sum(r['kind']=='minutes' for r in L); g=[r for r in L if r['kind'] in('constitution','bylaws','elections')]
    return f"IU Digital Collections lists {sum(r['num'] is not None for r in L)} resolutions and {m} sets of minutes. {len(g)} of the resolutions concern the constitution, bylaws or elections code; the text of {sum(r['pages']>0 for r in g)} of them has been read. They are in the Bills and Acts tab."
_a='IU archive'; NOTES=[('1991-92',_a+': one file of agendas, minutes and resolutions covers 1992 to 1995. IU Digital Collections has many more resolutions for these years; they are in the Bills and Acts tab.'),('1992-93','Same file.'),('1993-94','Same file.'),('1994-95','Same file.'),
('1973 to 1991','',arch(1973,1991)),('1995 to 2002','',arch(1995,2002)+' Almost nothing is listed for 2001 and 2002.'),('2003 to 2007','',arch(2003,2007)),
('2008-09',_a+': the Recorder’s volume of acts, and resolutions.'),('2009-10',_a+': the Recorder’s volume of acts.'),
('2010 to 2019',None,'No collection of legislative records was found, apart from the resolutions listed below. “Outcome only” counts measures that the Indiana Daily Student reported and whose text is lost. Bylaws of 2010, 2014, 2015, 2016 and 2017, election codes of 2010 and 2014 to 2016 and a constitution copy from October 2019 survive. The old IUSA website linked to its other records on file-sharing sites: the 2016-17 minutes in a Google Drive folder, and on Box the minutes and resolutions of February 2013 (among them 2-13-08 and 2-13-09) and the election files of 2013 and 2014. When we tried in December 2026 none of those links worked, and the Internet Archive has no copies.'),('2010-11','Resolutions 1, 2 and 8 of 2010, which IUSA posted on Scribd. The other texts are missing. Outcomes are from the Indiana Daily Student.'),('2011-12','No texts found. Outcomes are from the Indiana Daily Student.'),('2013-14','One resolution, found elsewhere in the IU archive. Outcomes are from the Indiana Daily Student.'),('2014-15','Resolutions 1 to 28 of 2014, except numbers 4 and 25, from the old IUSA website at the Internet Archive. All are signed by the president. Outcomes from October 2014 on are from the Indiana Daily Student.'),('2015-16','No texts found. Outcomes are from the Indiana Daily Student.'),('2016-17','Resolutions 19 and 31 to 40, from the old IUSA website at the Internet Archive. Outcomes are from the Indiana Daily Student.'),
('2019-20',_a+': the volume of acts. Google Drive of Congress, kept by the Internet Archive: bills the volume leaves out, most of them appointments. By the minutes, bills 20 to 23 (appointments) and 74 (the treasurer) also passed, but their texts were not found. The agendas also list appointments (55, 57 and 60) and a call for a partial tuition refund (59), with no text or vote.'),('2020-21',_a+': the volume of acts and the bill files.'),('2021-22','SharePoint: fall and spring bills. IUSG website: the Recorder’s volume of acts, with the seven acts of summer 2022. The minutes and slides also survive.'),
('2022-23','SharePoint and '+_a+': the journal lists every measure, but many texts are missing.'),('2023','SharePoint: spring to fall 2023, incomplete.'),('2023-24','SharePoint.'),('2024',_a+'.'),('2024-25',_a+' and SharePoint.'),
('2025',_a+' and SharePoint. The archive’s own file is damaged, so C.B. 1016 to 1022 come from SharePoint.'),('2025-26',_a+'.'),('2026','SharePoint.'),('2026-27','SharePoint, as of December 23, 2026. The session is still under way.')]
def tkey(x): return next((t for t,a in(('1991-92','1992-04-01'),('1992-93','1993-04-01'),('1993-94','1994-04-01')) if x<a),'1994-95')
NEWSM=json.load(open('data/news-measures.json'))   # tools/news_measures.py
kn=collections.Counter(tkey(x['date']) for x in PAP['known']); kn.update(x['term'] for x in NEWSM); kn['2022-23']+=sum(not x['has'] for x in JR['items'])
sessions=[]
for t,*n in NOTES:
    L=[final(k) for k in B if k[0]==t]; e=sum(bool(f) and f['stage']=='enrolled' for f in L); sessions.append(dict(term=t,enrolled=e,draft=len(L)-e,known=kn[t],note=n[-1],none=len(n)>1 and n[0] is None,listed=len(n)>1 and n[0]==''))
sessions.sort(key=lambda x:x['term'][:4])
assert {k[0] for k in B}<={x['term'] for x in sessions},{k[0] for k in B}-{x['term'] for x in sessions}
# docket numbers that must have existed, because a later one was used
casegaps={}
for pre in sorted({re.sub(r'-[\d/]+$','',c['id']) for c in CASES if not c['id'].startswith('SC-')}):
    have={int(n) for c in CASES if re.sub(r'-[\d/]+$','',c['id'])==pre for n in c['id'].rsplit('-',1)[1].split('/')}
    casegaps[pre]=[n for n in range(1,max(have)+1) if n not in have]
HJ0=open('viewer/data.js','w'); HJ0.write('window.H='); HJ0.close()
NOMIN=[('April 2009 to January 2010','None found, apart from the older sets in IU Digital Collections.'),('April 2010 to September 2019',f'None found. The Indiana Daily Student reported measures from {len({x["date"] for x in json.load(open("data/news-measures.json"))})} meetings between October 2010 and January 2017. The agenda of November 30, 2010 also survives.'),('March 30, April 6, 20 and 27, May 4 and 9, and June 29, 2020','No minutes found, but the agendas survive. They are in the list of minutes. On May 9 Congress elected an interim president.'),('Other dates from March 9 to May 4, and August 24 to October 2020','None found.'),('Fall 2020','Agendas, committee reports and the action log of each bill survive. The minutes do not.'),
('May 2023','Only May 22 was found.'),('July to early October 2023','None found, so there is no record of the vote on the election law IUSG.20-23-3 (C.B. 1003).'),
('2024','January 22, March 18, July 22 and September 30.'),('2026','July 13, August 24, September 14 and December 7.')]
json.dump(dict(fin=json.load(open('data/finances.json')),an=json.load(open('data/analysis.json')),eo=json.load(open('data/executive-orders.json')),ep=json.load(open('data/proclamations.json')),nomin=NOMIN,old=OLDED+RULEOLD+CODEOLD+COURTOLD,holes=holes,missing=missing,sessions=sessions,known=PAP['known'],newsm=NEWSM,votes=json.load(open('data/student-votes.json')),journal=[dict(name=x['name'],title=x['title'],outcome=x['outcome']) for x in JR['items'] if not x['has']],acts=sorted([*acts.values(),*RULEACTS,*COURTACTS],key=lambda a:a['date']),versions={**{u:dict(name=name(u),v=v) for u,v in versions.items()},**RULEV,**COURTV},bills=[dict(id=bpath(k),name=bname(k),term=k[0],title=v['title'],act=(aname(bill2act[k]) if k in bill2act else None),log=JL.get(k),notes=[n for n in MIN if 'bills/'+n['bill']==bpath(k)],stages=[{a:s[a] for a in('stage','file','date','dated','action','text')} for s in v['stages']]) for k,v in sorted(B.items(),key=lambda x:(x[0][0],x[0][1],x[0][2]))],checkpoints=stats,cover={**cover,**RULECOVER,**COURTCOVER},actcov=actcov,cases=CASES,links=LINKS,casegaps=casegaps,anomalies=[dict(cite=k,count=used.get(k,0),note=v) for k,v in ANOM.items()],seqs={k:sorted(v) for k,v in seqs.items()}),HJ:=open('viewer/data.js','a'),ensure_ascii=False,separators=(',',':')); HJ.write(';\n'); HJ.close()
if '-q' in sys.argv:
    for a,v in sorted(QC.items()): v=sorted(set(v)); print('  mined',a,'soft' if a in SOFT else '',len(v),'mean',round(sum(x for x,_ in v)/len(v),3),'lowest',v[:3])
print('standing rules',len(RULEV),'clauses,',len(RULEACTS),'measures, versions',dict(collections.Counter(v['kind'] for x in RULEV.values() for v in x['v'])),'| codes',[(e['key'],len(e['units'])) for e in CODEOLD])
print('cases',len(CASES),'with cited provisions',sum(bool(c['cites']) for c in CASES),'links',sum(len(c['cites']) for c in CASES),'gaps',sum(map(len,casegaps.values())))
print('commits',len(T),'| acts',len(acts),'| bills',len(B),'| bill versions',sum(len(v['stages']) for v in B.values()))
for c in checks: print('  verify %s %s: %d provisions, %d mismatches'%c)
gi=subprocess.run(['git','ls-tree','-r','-z','--name-only','rebuild'],capture_output=True).stdout.decode().split('\0')[:-1]
print('  tree files',len(gi),'expected',len(cur),'match',set(gi)==set(cur))
print('units with unrecovered wording',len(gaps),'| never recovered acts',sum(1 for x in acts.values() if not x['bill'] and not x['id'].startswith('REF')))
conf=collections.Counter(y['c'] for x in acts.values() for y in x['units']); print(dict(conf)); print('unexplained',[(s['doc'][:3],s['date'],len(s['unexplained']),s['clerical']) for s in stats])

print('coverage',{t:dict(collections.Counter(c['s'] for u,c in cover.items() if u.startswith(t))) for t in('con','byl')},'acts',dict(collections.Counter(x['s'] for t in actcov.values() for x in t.values())))

# ---------- COVERAGE.md
o=['# Coverage','','Written by `tools/rebuild.py`. The viewer\'s Coverage tab shows the same thing in colour, with links.','']
for t,n in(('con','Constitution'),('byl','Bylaws')):
    c={u:x for u,x in cover.items() if u.startswith(t)}; q=collections.Counter(x['s'] for x in c.values())
    o+=[f'## {n}','',f"{q['complete']} complete, {q['error']} with errors, {q['missing']} with wording missing, of {len(c)}.",'']
    for s,h in(('missing','Wording missing'),('error','Has errors')):
        o+=[f'### {h}','']+[f"- {name(u)}: "+'; '.join(x['miss']+x['err']) for u,x in c.items() if x['s']==s]+['']
o+=['## Acts','']
for t,x in actcov.items():
    hole=[str(i) for i in range(1,max(x)+1) if i not in x and i not in holes[t]]
    o+=[f'### {t}','']+[f"- {'; '.join(y['name']+(' ('+y['title']+')' if y['title'] else '') for y in x.values() if y['s']==s)}: {h}" for s,h in(('complete','earlier versions and enrolled text'),('final','enrolled text only'),('error','no enrolled text, earlier version only'),('missing','**no bill text found**')) if any(y['s']==s for y in x.values())]+([f"- Numbers never cited and not found: {', '.join(hole)}"] if hole else [])+['']
o+=['## Still missing','']+[f"- {x['name']}{' ('+x['title']+')' if x['title'] else ''}: {x['what']}. {x['why']}".rstrip() for x in missing]+['']
o+=['## Records by session','','| Session | Final text | Draft only | Outcome only | Where from |','|---|---|---|---|---|']+[f"| {x['term']} | {x['enrolled'] or ''} | {x['draft'] or ''} | {x['known'] or ''} | {x['note']} |" for x in sessions]+['']
o+=['## Court cases','',f"{len(CASES)} cases, {sum(len(c['docs']) for c in CASES)} documents.",'']+[f"- {c['id']}, {c['caption']}: final ruling not in the files" for c in CASES if c['status']=='missing']+[f"- {c['id']}, {c['caption']}: opinion not found; known from {'other records' if c['docs'] else 'news reports'}" for c in CASES if c['status']=='mention']
o+=[f"- Decisions with no printed date: {sum(c['basis']!='stated' for c in CASES)} of {len(CASES)}; the date used is explained in each case file",f"- Docket numbers skipped, nothing found: {', '.join(f'{p}-{n:02d}' for p,g in casegaps.items() for n in g)}",'- No cases on file for 2005-06, 2006-07, 2011-12, 2013-14 and 2015-16','']
o+=['## 2022-23 measures with no text','','From the Congress journal; every measure of that session is listed in `bills/2022-23/journal.md`.','']+[f"- {x['name']}, {x['title']}: {x['outcome']}" for x in JR['items'] if not x['has']]+['']
o+=['## 2010-17 measures known only from the Indiana Daily Student','','Their texts have not been found. The titles are ours; the paper did not always give a number or a count.','']+[f"- {x['date']}, {x['num']+', ' if x['num'] else ''}{x['title']}: {x['outcome']} ({x['news'][0]})" for x in NEWSM]+['']
o+=['## 1992-95 resolutions known only from agendas and minutes','',"Pages refer to the archive's 1992-1995 PDF. Its undated minutes (pages 111-148) continue the meeting of February 2, 1995: page 96 breaks off in mid-sentence and page 111 carries it on.",'']+[f"- {x['num']}, {x['title']} ({x['date']}): {x['outcome']}; page {x['page']}" for x in PAP['known']]+['']
FI=json.load(open('data/finances.json'))['years']; FH={y['fy'] for y in FI}; FA=[f'{a}-'+('2000' if a==1999 else str(a+1)[2:]) for a in range(1981,2027)]
o+=['## Budgets','','- Lines found: '+', '.join(y['fy'] for y in FI if 'part' not in y and not any(l[1]=='unk' for l in y['lines'])),'- An account missing: '+', '.join(y['fy'] for y in FI if 'part' in y and not any(l[1]=='unk' for l in y['lines'])),'- Some or all lines missing: '+', '.join(y['fy'] for y in FI if any(l[1]=='unk' for l in y['lines'])),'- Not found: '+', '.join(f for f in FA if f not in FH),'']
SV=json.load(open('data/student-votes.json')); assert {'REF.'+x['date'] for x in SV}=={a for a in acts if a.startswith('REF')} or {'REF.'+x['date'] for x in SV}=={x['id'] for x in acts.values() if x['id'].startswith('REF')}
o+=['## Student votes on the constitution since 2020','','All passed.','','| Date | On | Count |','|---|---|---|']+[f"| {x['date']} | {x['what']} | {x['result'] or 'Count not found'} |" for x in SV]+['']
o+=['## Meetings without minutes','','The minutes explain changes made on the floor. For these times none were found, or only some.','','| When | What is known |','|---|---|']+[f'| {a} | {b} |' for a,b in NOMIN]+['']
o+=['## Problems in the sources','','- IU archive, 2025-2026 Term `Legislation.zip` and 2025 Term `2025Legislation.zip` are cut short. Their checksums match the archive\'s own, so the stored copies are damaged.','- The Spring 2021 `Legislation.zip` is intact but holds earlier versions of only one bill (CB 1015).','- 2022-23 bills: mostly only the last print before passage survives, not the enrolled act. The separately filed copies in the IU archive are scans of introduced versions.','- The IU archive has no collection for 2021-22 or 2023-24. Those bills come from the IUSG SharePoint archive, whose Summer 2022 folder holds only an index and minutes, so acts 21-22-24 to 21-22-30 have titles and dates but no text.','- The August 8, 2026 bylaws copy contains 1,132 words of tracked deletions never accepted. They are treated as deleted.','- IU Digital Collections (C234, 1953-2010) holds scans of older constitutions, bylaws amendments and resolutions, including the 1994 constitution (94-2-11). They are in the same tabs as the modern records.','','## Errors corrected or worked around','']+[f"- `{k.replace('@',' on ')}`: {v}" for k,v in ANOM.items()]
open('COVERAGE.md','w').write('\n'.join(o)+'\n')
if '-low' in sys.argv:
    for a,v in QC.items():
        for s,u in sorted(set(v)):
            if s<.8 and a>'IUSG.24': 
                off=next(U[u][0] for _,_,U in CBY if u in U and U[u][2] and U[u][2][-1]['act']==a); print('\n##',s,u,a,'\n  ACT:',REC[(u,a)][:330].replace('\n',' / '),'\n  OFF:',off[:330].replace('\n',' / '))
