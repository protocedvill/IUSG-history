"""Executive orders and proclamations of the Student Body President, from the Executive Register on the IUSG website
(sources/iusg-site, downloaded December 24, 2026) -> data/executive-orders.json and data/proclamations.json.
The signed PDF is the text; seven orders of April 2025 and 78-10 are scans, read with tesseract and corrected against the page images (FIX).
Needs PyMuPDF, poppler and tesseract:  <venv>/bin/python -I tools/executive_register.py"""
import sys,os,re,json,glob,html,subprocess,tempfile,difflib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import binder_papers as B
S='sources/iusg-site/'; W='https://iustudentgovernment.indiana.edu/'
TN,GO='Cooper Tinsley','Zachary Goldberg'
# number, date, title, [(later number, what it did)], page on the site
EO=[('77-01','2024-08-18','Executive Register',[('78-01','amended'),('78-11','amended')]),('77-02','2024-08-18','Marketing guidelines',[('77-15','amended')]),('77-03','2024-08-18','First-Year Internship Program opened to transfer students',[('78-01','codify')]),
('77-04','2024-08-18','Multicultural Advisory Council',[]),('77-05','2024-08-18','Political Engagement Council',[]),('77-06','2024-08-18','University Policy Council',[]),('77-07','2024-09-26','Funds for registered student organizations',[('77-09','amended'),('77-10','amended'),('78-01','repealed')]),
('77-08','2024-10-10','State and federal legislative priorities',[('78-09','amended')]),('77-09','2024-11-07','Higher funding cap for student organizations',[('78-01','repealed')]),('77-10','2024-12-16','Flexible funding cap for student organizations',[('78-01','repealed')]),
('77-11','2025-01-12','EmpowerED Scholarship Program',[('78-01','codify')]),('77-12','2025-01-12','Calculator Loaner Program',[('78-01','codify')]),('77-13','2025-03-10','The Informed Student newsletter',[('78-01','codify')]),('77-14','2025-03-10','Student Body President Emeritus',[]),
('77-15','2025-03-10','Marketing guidelines, amended',[]),('77-16','2025-03-19','Internal IUSG awards',[]),('77-17','2025-04-06','Hiring and termination of executive branch members',[('78-10','amended')]),('77-18','2025-04-14','IUSG 2030 Strategic Plan',[('78-01','amended')]),
('78-01','2025-04-21','Repeals and amendments to earlier orders',[('78-11','amended')]),('78-02','2025-04-21','Greek Life Committee',[]),('78-03','2025-04-21','Sustainability Committee',[]),('78-04','2025-04-21','Event Planning Committee',[]),('78-05','2025-04-21','Shared Governance Committee',[]),
('78-06','2025-04-21','IUSG Hotline',[]),('78-07','2025-04-21','Anti-discrimination agreement for executive members',[]),('78-08','2025-06-19','Mental Health Committee',[]),('78-09','2025-10-07','Amendments to Executive Order 77-08',[]),('78-10','2025-11-07','Amendments to Executive Order 77-17',[]),('78-11','2026-04-15','Amendments to Executive Orders 77-01 and 78-01',[])]
EP=[('77-01','2024-07-12','Founding Day of the Indiana University Student Government'),('77-02','2025-03-14','Kyle S. Seibert, Student Body President Emeritus'),('77-03','2025-03-14','Aaliyah Raji, Student Body President Emeritus'),('77-04','2025-04-13','Financial emergency in response to the student visa crisis'),('78-01','2026-01-20','Recognizing Indiana Football')]
SCAN={'78-01','78-02','78-03','78-04','78-05','78-06','78-07','78-10'}
FIX=[(r'(?m)^38\. (?=The Committee shall comprise)','3. '),(r'(?m)^8\. (?=The Committee shall comprise|All executive members)','3. '),(r'\(80\)','(30)'),(r'shal\]','shall'),(r'shali\b','shall'),('7©','7(c)'),('Newsletter’\\)','Newsletter”)'),(r'twenty- four','twenty-four'),(r'up- to-date','up-to-date'),(r'77- 01','77-01'),(r'(?m)^10\.All','10. All'),('WHEREAS RB','WHEREAS, RB'),(r'TESTOMYWHEREOEF','TESTOMY WHEREOF'),('"','”')]
NEW=r'(?=\d{1,2}\. |[a-z]\. |[ivx]{1,4}\. |WHEREAS|NOW, THEREFORE|TO ALL WHOM|IN TEST|Zachary Goldberg, Student)'
def page(f):
    t=open(S+f,errors='replace').read(); m=re.split(r'IU Student Government social media',t[t.find('<main'):])[0]
    m=re.sub(r'<(script|style|nav).*?</\1>','',m,flags=re.S); m=re.sub(r'</(p|li|h\d|div|ol|ul)>|<br\s*/?>','\n',m)
    return [x for x in(re.sub(r'\s+',' ',l).strip() for l in html.unescape(re.sub(r'<[^>]+>','',m)).split('\n')) if x and not x.startswith('<div')]
def pdf(n,ep=False):
    g=[p for p in glob.glob(S+'pdf/*') if re.search(r'/ep-'+n if ep else r'/eo-?'+n+'|/(eo)?'+n.replace('-','')+r'\.',p)]; assert len(g)==1,(n,g); return g[0]
def scan(p):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['pdftoppm','-r','200','-gray','-png',p,d+'/p'],check=True); t=''
        for f in sorted(glob.glob(d+'/p*.png')): t+=subprocess.run(['tesseract',f,'-','--psm','6'],capture_output=True,text=True).stdout+'\n'
    return t
def scanned(n,title,date):
    t=scan(pdf(n)); a=t.index('TO ALL WHOM'); b=re.search(r'IN TESTOMY',t).start(); L=[]
    for l in t[a:b].split('\n'):
        l=re.sub(r'^[|!:;}y]\s+|^\s+|\s+[|i1t:]$|[|]$','',l).strip()
        if len(re.sub(r'[^A-Za-z0-9]','',l))<3 and not re.fullmatch(r'3\(b\)\.',l) or l.startswith('a a a'): continue
        L.append(l)
    x='\n'.join(L)
    for p,r in FIX: x=re.sub(p,r,x)
    if n=='78-10': x=x.replace('Some of the Executive Orders are deemed to be unnecessary or\nWHEREAS prevent','WHEREAS, Some of the Executive Orders are deemed to be unnecessary or\nprevent'); x=x[:x.index('NOW, THEREFORE')].rstrip()   # that sentence is hidden text in the PDF; it is not visible on the signed page
    x=re.sub(r'\n(?!'+NEW[3:-1]+')',' ',x); x=re.sub(r'(?<=[a-z]) (?=IN TESTOMY)','\n',x).replace('officals.','officals.')
    x=re.sub(r'(?<=First)- (?=Year)|(?<=twenty)- (?=four)|(?<=up)- (?=to-date)',lambda m:'-',x).replace('77- 01','77-01').replace('(”Exec','(“Exec')
    d=int(date[8:]); end=f"IN TESTOMY WHEREOF, I, Zachary Goldberg, have hereunto set my hand and caused to be affixed the Great Seal of the Indiana University Student Government on this {d}{'st' if d==21 else 'th'} day of {'April' if date[5:7]=='04' else 'November'}, 2025.\nZachary Goldberg, Student Body President"
    return f"EXECUTIVE ORDER\nNO. {n}\nFOR: {title}\n"+x.strip()+'\n'+end
def typed(p):
    _,t,_=B.read(os.path.dirname(p),os.path.basename(p),1,len(B.pymupdf.open(p))); x=re.sub(r'\{\+|\+\}|\[-|-\]','','\n'.join(t)); x=re.sub(r'\n?_{8,}\s*','\n',x)
    x=re.sub(r'\n(?!Section \d|\([a-z0-9]{1,3}\) |\d+\. |[a-z]\. |By the authority|BY THE STUDENT|A PROCLAMATION|Recognizing|Whereas|Now, Therefore|To commemorate|I further assign|Additionally, the rec|To mitigate|In Witness|Cooper Tinsley|IN TEST|NOW, THEREFORE|WHEREAS|TO ALL|FOR:|NO\. |EXECUTIVE ORDER|Executive Order on)',' ',x)
    x=re.sub(r' (?=(?:WHEREAS,|NOW, THEREFORE|TO ALL WHOM|IN TESTI?O?M|In Witness Whereof|By the authority vested|Cooper Tinsley Student Body))','\n',x)
    x=re.sub(r'(?<=[.;:”]) (?=\([a-z]\) )','\n',x); x=re.sub(r' th (this \d+) day',r' \1th day',x); x=re.sub(r'\bE[OP] 7\d-\d+\n','',x); x=re.sub(r'(?m)^E[OP] 7\d-\d+ *$\n?| +$','',x); x=re.sub(r'(?<=[a-z])- (?!and |or |to )(?=[a-z])','-',x)
    x=re.sub(r' (?=(?:BY THE STUDENT BODY PRESIDENT|A PROCLAMATION(?= Recogn)|Recognizing the |Whereas, |Now, Therefore|Section \d+\. [A-Z]|\(\d\) (?=[A-Z])))','\n',x); return re.sub(r' {2,}',' ',x).strip()
w=lambda t:re.findall(r'[a-z0-9]+',t.lower())
def diffs(a,b):
    a,b=w(a),w(b); return [(' '.join(a[i:j]),' '.join(b[k:l])) for q,i,j,k,l in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if q!='equal' and ''.join(a[i:j])!=''.join(b[k:l])]
if __name__=='__main__':
    old={}
    for e in json.load(open('data/executive-orders-binders.json')): old[e['num'] or {'University Policy Council':'77-06','Political Engagement Council':'77-05','Multicultural Advisory Council':'77-04'}.get(e['title'],'77-03')]=e
    out=[]
    for n,date,title,later in EO:
        g=page(f'executive_executive-register_eo-{n}.html'); i=g.index('View PDF Version'); p=pdf(n)
        x=scanned(n,re.sub('Е','E',g[i-2]).replace('ЕРC','EPC'),date) if n in SCAN else typed(p); web='\n'.join(g[i+1:])
        o=old.get(n); bin=None
        print(n,'web:',[d for d in diffs(x,web) if len(d[0]+d[1])<200][:9],'| binder:',diffs(x,o['text'])[:6] if o else None)
        if o: bin=dict(file=o['file'],pages=o['pages'],url=o['url'],text=o['text'] if n in('77-04','77-09') else None)
        out.append(dict(num=n,date=date,title=title,pres=TN if n<'78' else GO,later=later,text=x,scan=n in SCAN,file=os.path.basename(p),url=W+f'executive/executive-register/eo-{n}.html',pdf=W+'media/executive-orders/'+os.path.basename(p),binder=bin))
    for e in out: e['amends']=[x['num'] for x in out for k,h in x['later'] if k==e['num'] and h!='codify']
    json.dump(out,open('data/executive-orders.json','w'),ensure_ascii=False,indent=1); pr=[]
    for n,date,title in EP:
        if n=='78-01': g=page('executive_executive-register_proc-78-01.html'); x='\n'.join(g[g.index('Recognizing Indiana Football'):]); u=W+'executive/executive-register/proc-78-01.html'; f='web page'
        else: p=pdf(n,True); x=typed(p); f=os.path.basename(p); u=W+'media/executive-proc/'+f
        pr.append(dict(num=n,date=date,title=title,pres=TN if n<'78' else GO,text=x,file=f,url=u))
    json.dump(pr,open('data/proclamations.json','w'),ensure_ascii=False,indent=1); print(len(out),'orders',len(pr),'proclamations')
