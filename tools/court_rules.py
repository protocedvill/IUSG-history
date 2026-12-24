#!/usr/bin/env python3
"""The standing rules of the courts. Run it to read the copies in sources/court into data/court-rules.json;
tools/rebuild.py then imports build() to turn them into dated versions for the viewer."""
import re,json,sys,subprocess,zipfile,xml.etree.ElementTree as ET
D='sources/court/'; W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
COPIES=[('2025-06-17',D+'Archived/Archived/2025-26/Standing Rules/Judicial Standing Rules 25-26.pdf'),('2026-02-16',D+'Archived/Archived/2025-26/Standing Rules/Judicial Standing Rules 25-26.docx'),('2026-12-07',D+'2026-27/2026-27/Standing Rules/Judicial Standing Rules 26-27 Working Copy.docx')]
OLD=[D+'Archived/Archived/2024-25/Standing Rules/Standing Rules of the Court.pdf',D+'Archived/Archived/2024-25/Standing Rules/Standing Rules for Public Hearing.pdf']
sq=lambda t:re.sub(r'\s+',' ',t).strip()
def docx(p):
    o=[]; n={}
    for x in ET.fromstring(zipfile.ZipFile(p).read('word/document.xml')).iter(W+'p'):
        t=sq(''.join({'t':e.text or '','tab':' ','br':' '}.get(e.tag[len(W):],'') for e in x.iter())); pr=x.find(W+'pPr')
        if not t: continue
        st=pr.find(W+'pStyle') if pr is not None else None; st=st.get(W+'val') if st is not None else ''; q=pr.find(W+'numPr/'+W+'numId') if pr is not None else None
        if st.startswith('TOC') or st=='CoverTitle': continue
        lv=pr.find(W+'numPr/'+W+'ilvl') if pr is not None else None
        if q is not None and q.get(W+'val')!='0' and (lv is None or lv.get(W+'val') in('0','1')) and 'Appendix' not in st and 'Sub' not in st and not re.match(r'(\(\d+\)|\d+\.|[a-z]\)|\([a-z]\)|RULE|APPENDIX|one-inch|no smaller than 12pt|signed by the impeached|include a list|includes a response|does not introduce)',t): k=q.get(W+'val'); n[k]=n.get(k,0)+1; t=f'({n[k]}) '+t   # numbers Word adds by itself
        o.append(t)
    return o[o.index('CONTENTS')+1:] if 'CONTENTS' in o else o
START=re.compile(r'(RULE [IVX]+\.|APPENDIX [A-E]\.|\d{1,2}\. +[A-Z]|\([a-z]\) |\(\d+\) |[a-z]\) |Rule \d+:|Standing Rules for|The Justices of the|In cases falling)')
def pdf(p):
    t=subprocess.run(['pdftotext','-layout',p,'-'],capture_output=True,text=True).stdout; t=t[t.index('RULE I. COMMITMENTS',t.index('RULE I. COMMITMENTS')+9):]; o=[]
    for l in t.split('\n'):
        l=sq(l)
        if not l or re.fullmatch(r'\d+',l) or l=='STANDING RULES OF THE JUDICIARY': continue
        if o and not START.match(l) and not re.match(r'(RULE|APPENDIX) ',o[-1]) and not(re.search(r'(;|; and|:)$',o[-1]) and re.match(r'(one-inch|no smaller|include|accessible|signed by|does not)',l)): o[-1]+=('' if o[-1].endswith('-') and l[0].islower() and not o[-1].endswith(' -') else ' ')+l
        else: o.append(l)
    return [re.sub(r'\bforty-eight',"forty-eight",x) for x in o]
def old():
    def clean(p):
        t=subprocess.run(['pdftotext','-layout',p,'-'],capture_output=True,text=True).stdout; o=[]; F=[]; fn=False
        for l in re.sub(r'\f','\n',t).split('\n'):
            l=sq(l); m=re.match(r'([1-6]) (?=(?:appellant|appellee|writ|abstract|request for relief|Parties are):?)',l)
            if m: F.append(l); continue
            if l=='1' or l.startswith('All dates and times stated'): F+=['1 '+l] if len(l)>1 else []; continue
            if l: o.append(l)
        return o,F
    a,F=clean(OLD[0]); b,G=clean(OLD[1]); U=[]
    a='\n'.join(a); a=a[a.index('The Justices of'):]
    for x,y in(('APPEAL1','APPEAL'),('Appellant(s)2','Appellant(s)'),('Appellee(s)3','Appellee(s)'),('certiorari4','certiorari'),('abstract5','abstract'),('relief6','relief')): assert x in a,x; a=a.replace(x,y)
    top=0; sub=0; cap=lambda h:h.capitalize() if h.isupper() else h.rstrip(':')
    U.append(['0','Opening text',''])
    for l in a.split('\n'):
        if l.isupper() and len(l)>8: top+=1; sub=0; U.append([str(top),cap(l),'']); continue
        if re.fullmatch(r'(Before|After) Acceptance of an Appeal|Public Hearing|Releasing a Decision|Parties Allowed to Appeal|Grounds for (Appeal|Injunctive Relief)|Statutes of Limitation for Appeals|Form of (Appeals|Reply Brief|Amicus Curiae Brief)|Timeline for Filing|Filing a (Request for Injunctive Relief|Reply Brief) to the Court',l): sub+=1; U.append([f'{top}-{sub}',l,'']); continue
        n=re.match(r'(\d+\) |[a-z]\) |Technical Requirements|Substantive Requirements|It is the responsibility|This section|The Supreme Court may)',l); u=U[-1]; hy=u[2].endswith('-') and l[0].islower()
        u[2]+=('' if not u[2] or hy else '\n' if n or re.search(r'Requirements:?$',u[2]) else ' ')+l
    b=[x for x in b if not x.isupper()]; top+=1; t=''
    for l in b: l=l.replace('justices.1 ','justices. '); t+=('\n' if re.match(r'\d+\. ',l) else ' ' if t else '')+l
    U.append([str(top),'Standing Rules for Public Hearing',t]); U.append([str(top+1),'Footnotes','\n'.join(sorted(set(F)))+'\n'+'Public hearing: '+G[0][2:]])
    return [(k,h,t) for k,h,t in U]
def code97():
    "The Court's code of 1997, from the text of the scanned resolution that put it into the bylaws."
    s=open('viewer/archive.js').read(); t=json.loads(s[s.index('=')+1:].rstrip().rstrip(';'))['text']['x346dp48r']; t=t[t.index('Section 1: Purpose'):]
    for a,b in(('[USA','IUSA'),('the USA Constitution','the IUSA Constitution'),('branches of USA','branches of IUSA'),('twothirds','two-thirds'),('twenty-fours hours','twenty-four hours'),('Tile VIII.','Title VIII:'),('Title [V.','Title IX:'),('Title VII.','Title VII:'),('Ifa letter','If a letter'),('to & the best','to the best'),('An j ad-hoc','An ad-hoc'),('of c any other','of any other'),('(not ge to','(not to'),('by the c gi petitioner','by the petitioner'),('members c shall','members shall'),('necessary to provide additional information regarding the petition. .','necessary to provide additional information regarding the petition.'),('at all times..','at all times.'),('statement..','statement.'),('updated regularly; on','updated regularly, on'),('attend three\né meetings','attend three meetings'),('Ethics)\nCc current','Ethics) current'),('If the é Court','If the Court'),('from\nCc the Court','from the Court')):
        assert a in t,a; t=t.replace(a,b)
    t=re.sub(r'(?m)^(?:[©éCcOoQqGgige]{1,2}|OQ) +(?=[A-Z0-9])','',t); U=[['0','Purpose, scope and effective date','']]; T=0; n={}
    for l in t.split('\n'):
        l=sq(l); m=re.match(r'Title ([IVX]+): (.*)',l); s=re.match(r'Section (\d{3,4}): ([^.]+)\. ?(.*)',l)
        if not l: continue
        if m: T+=1; U.append([str(T),f'Title {m[1]}. {m[2]}','']); continue
        if s: k=f'{T}-{s[1]}'; n[k]=n.get(k,0)+1; U.append([k+('.'+str(n[k]) if n[k]>1 else ''),f'§ {s[1]}. {s[2]}',s[3]]); continue
        u=U[-1]; u[2]+=('\n' if u[2] and re.match(r'(\d+\.|[a-d]\.|Section \d:) ',l) else ' ' if u[2] else '')+l
    assert T==12,T
    return U
WB='sources/wayback-court/'   # the Court's old website, from the Internet Archive
H04='Requests for judicial review|Form of the request|Properly filed requests|Notice of a request|Telling the justices|Vote on accepting a request|Rejected requests|Accepted requests|Hearing on injunctive relief|Grounds for injunctive relief|Decision on injunctive relief|Reply briefs|Amicus curiae briefs|Scheduling the hearing|The public hearing|Deliberation|Writing the opinions|Approval of the opinions|Publishing the decision|Binding effect and enforcement|Limits of these rules|Approval and amendment'.split('|')
def web():
    "The Court's procedures of 2004, 2010 and 2011."
    def rd(f,st,drop):
        o=[]
        for l in subprocess.run(['pdftotext','-layout',WB+f,'-'],capture_output=True,text=True).stdout.replace('\f','\n').split('\n'):
            l=sq(l)
            if not l or re.fullmatch(drop,l): continue
            if o and not re.match(st,l) and not re.match(r'(RULE \d|[A-Z ]+$)',o[-1]): o[-1]=(o[-1][:-1] if o[-1].endswith('-') and l[0].islower() else o[-1]+' ')+l
            else: o.append(l)
        return o
    def cut(L,h,seq=False):   # seq: "I." is also a letter inside Rule XV, so the numerals must run in order
        U=[]; R=['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV','XV','XVI','XVII','XVIII','XIX','XX','XXI','XXII','-']
        for l in L:
            m=re.match(h,l)
            if m and(not seq or m[1]==R[len(U)]): U.append([m,[]]); l=l[m.end():].strip()
            if l: U[-1][1].append(l)
        return U
    a=cut(rd('20040831083718-filingandhearingrules.pdf',r'([XVI]+\. |[A-L]\. |\d\. |[a-d]\) |Order of Chief)',r'The Student Body Supreme Court of Indiana University|Procedures for all.*'),r'([XVI]+)\. ',True); assert len(a)==22,len(a)
    y04=[[str(i+1),f'{m[1]}. {H04[i]}','\n'.join(t)] for i,(m,t) in enumerate(a)]
    st=r'(\([a-c]\) |\(\d\) |\d\. |[A-Z ]{12,}$)'; j=cut(rd('20100310201655-SBSCInjunctiveReliefProcedures1.pdf',st,r'The Student Body Supreme.*|Universal Procedures.*'),r'(INJUNCTIVE RELIEF|FORMAT OF BRIEFS)$'); hd=r'(\d\.\)? )'
    y10=[[str(i+1),m[1].capitalize(),'\n'.join(t)] for i,(m,t) in enumerate(j)]+[['3','Standing Rules for Public Hearings','\n'.join(rd('20100310201726-StandingRulesforPublicHearings.pdf',hd,'Standing Rules for Public Hearings'))]]
    u=cut(rd('20110310211529-Universal_Procedures_for_Public_Hearing.pdf',r'(RULE \d: |\([a-e]\) |\(\d\) |\d\. |[A-Z ]{12,}$|In addition, a copy|If the Petitioner desires)',r'Indiana University Student Body Supreme Court|Universal Procedures for Public Hearing'),r'RULE (\d): ([A-Z’\' ]+)$'); assert len(u)==9,[m[0] for m,_ in u]
    y11=[[m[1],f'Rule {m[1]}. {m[2].capitalize()}','\n'.join(t)] for m,t in u]+[['10','Standing Rules for Public Hearing','\n'.join(rd('20110310211527-Standing_Rules_for_Public_Hearing.pdf',hd,r'THE STUDENT BODY SUPREME.*|STANDING RULES FOR.*'))]]
    return {'2004':y04,'2010':y10,'2011':y11}
if __name__=='__main__':
    json.dump(dict(web=web(),copies=[dict(date=d,file=p,text='\n'.join(docx(p) if p.endswith('docx') else pdf(p))) for d,p in COPIES],old=old(),code97=code97()),open('data/court-rules.json','w'),ensure_ascii=False,indent=1); sys.exit()
bare=lambda t:re.sub(r'\W+','',t).lower()
def split(t):
    """[(key, text)]: '3' = the heading of the third rule, '3-1' = its section 1, 'app-B' = an appendix. The printed numbers of the rules skip VII and repeat VIII, so they are counted here."""
    o=[]; r=0; app=False
    for l in t.split('\n'):
        m=re.match(r'RULE [IVX]+\. (.*)',l); a=re.match(r'APPENDIX ([A-E])\.',l); s=re.match(r'(\d+)\. +[A-Z]{3}',l)
        if m: r=15 if m[1].startswith('FINAL') else r+1; o.append([str(r),l]); continue
        if a: app=True; o.append(['app-'+a[1],l]); continue
        if s and not app: o.append([f'{r}-{s[1]}',re.sub(r'^(\d+)\. +([^a-z]+?)\s?\. ?(?=[(A-Z])',r'\1. \2.\n',l,count=1)]); continue
        o[-1][1]+='\n'+l
    return dict(o)
_w={}
for _l in open(WB+'want.txt') if __import__('os').path.exists(WB+'want.txt') else []:
    if '|' in _l: _t,_u=_l.strip().split('|',1); _w[_t+'-'+_u.split('/')[-1]]=f'https://web.archive.org/web/{_t}/{_u}'
LINKS={k:[[t,_w[f]] for t,f in L] for k,L in {'2004':[('Procedures','20040831083718-filingandhearingrules.pdf')],'2010':[('Injunctive relief','20100310201655-SBSCInjunctiveReliefProcedures1.pdf'),('Public hearings','20100310201726-StandingRulesforPublicHearings.pdf')],'2011':[('Universal Procedures','20110310211529-Universal_Procedures_for_Public_Hearing.pdf'),('Public hearing','20110310211527-Standing_Rules_for_Public_Hearing.pdf')]}.items()}
ACTS=[('JR.25','2025-06-17','Judicial Standing Rules of June 17, 2025','2025 rules','The date printed on the rules. The copy was made on November 18, 2025.'),
 ('JR.26a','2026-02-16','Revision of February 2026','Feb. 2026','Known from a Word copy last saved on February 16, 2026. It still says “As amended June 17, 2025”, but its wording is newer.'),
 ('JR.26b','2026-11-06','Revision before November 6, 2026','Fall 2026','No copy has been found. The ruling in Siddiqi v. Cavinder quotes a section that is not in the copy of February 2026.'),
 ('JR.26c','2026-12-07','Amendment of December 7, 2026','Dec. 2026','The date printed on the rules. At least one earlier revision that fall has not been found, so some of these changes may be older than December 7.')]
PICS={'app-A':'(A template and the certificate of the fall 2024 election, printed as pictures.)','app-D':'(The page is blank in the copy.)','app-E':'(A photograph of a spinning wheel with colored fields.)'}
def build(roman):
    J=json.load(open('data/court-rules.json')); V={}; U={}; P={}
    for (aid,d,*_),c in zip([ACTS[0],ACTS[1],ACTS[3]],J['copies']):
        N=split(c['text'])
        if d<'2026-12': assert 'CONDUCT JUDGES' in N['3-3'] and 'CLERK' in N['3-4']; N={{'3-3':'3-3.2','3-4':'3-3'}.get(k,k):t for k,t in N.items()}
        for k in N:
            if k in PICS and '\n' not in N[k]: N[k]+='\n'+PICS[k]
        for k in [*N,*[k for k in P if k not in N]]:
            new=N.get(k,''); was=P.get(k)
            if was is not None and bare(was)==bare(new): N[k]=P[k]; continue
            if k=='2-4' and d=='2026-12-07': V[k]=[dict(date='2026-11-06',rec='2026-11-06',act='JR.26b',kind='added',conf='gap',text=None,src=None)]; U['JR.26b']=[k]
            if not new and was=='' : continue
            head=lambda t:bare(re.sub(r'^(RULE [IVX]+|\d+)\.','',t))
            kind='added' if was is None and k!='2-4' else 'repealed' if not new else 'renumbered' if was and (k=='15' or head(was)==head(new)) else 'correction' if k=='6-6' else 'amended'
            v=dict(date=d,rec=d,act=aid,kind=kind,conf='credited',text=new,src=None)
            if not new: v['why']='Left out of this version.'
            V.setdefault(k,[]).append(v); U.setdefault(aid,[]).append(k)
        P={**{k:'' for k in P},**N}
    def name(k):
        if k.startswith('app'): return 'Jud. Rules, Appendix '+k[4]
        r,_,s=k.partition('-'); return f'Jud. Rule {roman(int(r))}'+(f', § {s.split(".")[0]}'+(' (former)' if '.' in s else '') if s else '')
    vers={'jsr/'+k:dict(name=name(k),v=v) for k,v in V.items()}
    cover={u:dict(s='complete',miss=[],err=[],note=[]) for u in vers}; cover['jsr/2-4'].update(s='missing',miss=['Wording missing after a revision of fall 2026. The ruling in Siddiqi v. Cavinder (November 6, 2026) names this section and an “Advising Justice”; the version of December 7, 2026 says “Judicial Advocate”'])
    acts=[dict(id=i,name=n,short=s,title='',date=d,bill=None,text=t,court=1,units=[dict(u='jsr/'+k,c='gap' if i=='JR.26b' else 'credited') for k in U[i]]) for i,d,n,s,t in ACTS]
    old=dict(doc='jsr',key='2024',label='Court rules of 2024-25',date='2024-11-22',src=None,until='2025-06-17',by=[],note='Two documents: the Standing Rules of the Court and the Standing Rules for Public Hearing. They carry no date; the files were made on November 22, 2024.',units=[dict(id='jsr@2024/'+k,h=h,t=t,prev=None) for k,h,t in J['old']])
    e97=dict(doc='jsr',key='1997',label='Supreme Court code of 1997',date='1997-09-22',src='x346dp48r',url='http://purl.dlib.indiana.edu/iudl/archives/VAB9446-02825',scan=True,until=None,by=[dict(n='Congress Resolution 97-11-2',id='arc-x346dp48r')],note='Adopted by the Court on September 22, 1997. Resolution 97-11-2, on the agenda of November 6, 1997, was to place it in the bylaws as Appendix F. Its line for the vote is blank and no minutes of that meeting were found, but rulings of 2001, 2002 and 2008 cite Appendix F. The original numbers two sections 403 and two sections 605.',units=[dict(id='jsr@1997/'+k,h=h,t=t,prev=None) for k,h,t in J['code97']])
    e97['end']='It was last cited in 2008. When the Court stopped using it is not known.'
    def ed(k,label,date,note,end,links,prev={}): return dict(doc='jsr',key=k,label=label,date=date,src=None,until=None,by=[],note=note,end=end,links=links,units=[dict(id=f'jsr@{k}/{n}',h=h,t=t,prev=prev.get(n)) for n,h,t in J['web'][k]])
    W=[ed('2004','Filing and hearing procedures of 2004','2004-03-03','“Procedures for all Supreme Court Filings and Hearings”, an order of Chief Justice Brian Clifford. The document has no date; its file was made on March 3, 2004. The headings are ours. The code of 1997 was still cited after this.','The Court used other procedures by February 2011.',LINKS['2004']),
     ed('2010','Hearing procedures of 2010','2010-03-03','Two documents: the Universal Procedures for Injunctive Relief and the Standing Rules for Public Hearings, posted for the hearing of March 3, 2010.','The Court posted new procedures in February 2011.',LINKS['2010']),
     ed('2011','Hearing procedures of 2011','2011-02-26','Two documents: the Universal Procedures for Public Hearing and the Standing Rules for Public Hearing. They have no date; the files were made on February 26, 2011, the day before the Kelty hearing.','Rulings of 2015 and 2021 cite procedures of the same name. The rule quoted in 2021 has slightly different words, so they were revised in between. The next copy found is from 2024.',LINKS['2011'],{'8':'jsr@2010/1','10':'jsr@2010/3'})]
    next(u for u in old['units'] if u['h']=='Standing Rules for Public Hearing')['prev']='jsr@2011/10'
    return vers,acts,cover,[e97,*W,old],J['copies']
