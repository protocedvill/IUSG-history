#!/usr/bin/env python3
"""Single resolutions and scans from IU Institutional Memory -> data/papers.json (run by hand when sources change).
1992-95 papers, 2008-09 resolutions, Congress Resolution 13-14-12, and the 2022-23 introduced prints.
Scan text comes from the archive's own OCR (1992-95) or tesseract (2022-23), so some characters may be wrong."""
import re,json,glob,subprocess,os,datetime,sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OCR=sys.argv[1] if len(sys.argv)>1 else None   # folder with tesseract output of the 2022-23 scans; without it the entries already stored are kept
P9=glob.glob('sources/aim/1992*/*/*.pdf')[0]
def pages(p,a=1,b=999): return subprocess.run(['pdftotext','-layout','-f',str(a),'-l',str(b),p,'-'],capture_output=True,text=True).stdout.replace('\f','\n')
def unnum(t):   # drop the printed line numbers, join wrapped lines, keep table rows apart
    out=[]; gap=True
    for l in t.split('\n'):
        l=l.rstrip(); m=re.match(r"^\s{0,6}[\dqlo~_•'’\".,`}*-]{1,4}(?:\s{2,}|$)(.*)$",l) if len(l)>3 or l.strip().isdigit() else None
        s=(m[1] if m else l).strip()
        if not s or re.fullmatch(r"[\W_\d]{1,4}",s): gap=True; continue
        row=bool(re.search(r'\S\s{4,}\S',s)) and not re.match(r'WHEREAS|THEREFORE',s); s=re.sub(r'\s+',' ',s)
        if out and not gap and not row and not out[-1][1] and not re.match(r'(WHEREAS|THEREFORE|RESOLUTION|\d+\. |[a-z]\. )',s): out[-1][0]+=' '+s
        else: out.append([s,row])
        gap=False
    return '\n'.join(x for x,_ in out)
def res(term,num,title,date,disp,text,src,how,law=None): return dict(term=term,kind='RES',num=num,title=title,date=date,stage='enrolled',disposition=disp,text=text,src=src,how=how,cr=law)
R=[]; AR='1992-1995 papers, IU Institutional Memory'
for term,num,a,b,title,date,disp in(
 ('1991-92','92-3-5',97,98,'Establish Procedures and Guidelines for Credit Card Monies','1992-03-24','Unanimous'),
 ('1992-93','92-6-3',99,100,'Appoint Summer Ad-Hoc Committee for the Formation of a IUSA Scholarship Fund','1992-06-25','17-0-0'),
 ('1992-93','92-8-3',101,102,'Create the Governing Structure of the Jimmy Ross Award & Parker-Powell Student Activism Program','1992-08-06','16-0-1'),
 ('1993-94','93-6-17',103,106,"Approve IUSA's 1993-1994 Comprehensive Budget",'1993-06-30','20-0-1'),
 ('1994-95','94-6-7',107,110,'Approve the Assisted Interorganizational Development (AID) 1994-1995 Fiscal Year Budget','1994-06-30','15-2-1'),
 ('1994-95','94-6-13',83,84,"Approve IUSA's 1994-1995 Comprehensive Budget",'1994-06-30','18-3-0'),
 ('1994-95','95-2-5',77,79,'Reestablish Procedures and Guidelines for Credit Card Revenues','1995-02-02','Senate 18-0-2')):
    R.append(res(term,num,title,date,disp,unnum(pages(P9,a,b)),f'{AR}, pages {a}-{b}','read from a scan; some characters may be wrong'))
R.insert(-1,dict(res('1994-95','95-2-5',None,'1995-02-02','Senate 18-0-2',unnum(pages(P9,80,82)),f'{AR}, pages 80-82','an earlier print; read from a scan'),stage='latest'))
f=glob.glob('sources/aim3/2e099f72/*.pdf')[0]
R.append(res('2013-14','13-14-12','Institute ROTC Priority Registration','2013-12-04','Majority approval October 2, 2013; reconsidered and approved December 4, 2013',unnum(pages(f)),'Bloomington Faculty Council circular B24-2014','text of the PDF'))
for f in sorted(glob.glob('sources/aim2/Resolutions/*/*.pdf')):
    t=pages(f); h=re.sub(r'\s+',' ',t[:1500]); n=re.search(r'NO\. ?(\d\d)-(\d+)-(\d+)',h); d=re.search(r'[Cc]onsidered on\s*:?\s*(\d+)/(\d+)/(\d+)',h)
    x=os.path.basename(f); fn=[int(i) for i in re.findall(r'\d+',x)[:3]]; num='%02d-%d-%d'%tuple(fn); date=None
    if not n or [int(n[i]) for i in(1,2,3)]!=fn: print('number printed in the resolution differs from the file name:',x,n and n[0])
    if d: date=datetime.date(2000+int(d[3])%100,int(d[1]),int(d[2])).isoformat()
    else:
        m=re.search(r'[Cc]onsidered on\s*:?\s*(\w+?)\.? (\d+), (\d{4})',h)
        if m: date=datetime.datetime.strptime(f'{m[1][:3]} {m[2]} {m[3]}','%b %d %Y').date().isoformat()
    q=re.search(r'disposition of:?\s*(.*?)\.? (?=RESOLUTION|\d? ?RESOLUTION)',h); T=re.search(r'\bRESOLUTION ((?:TO|IN) .*?)(?= \d? ?(?:WHEREAS|Whereas))',h)
    title=json.load(open('data/iu-archive-catalogue.json')); title=next(i['title'] for i in title if i['id'][:8]==re.search(r'__([0-9a-f]{8})/',f)[1]); title=re.sub(r'^Resolution:?\s*(To )?','',title)
    R.append(res('2008-09',num,title,date,q[1].strip(' _') if q and re.search(r'\w',q[1].strip(' _')) else None,unnum(t),x,'text of the PDF'))
# 2022-23 introduced prints (scans)
old=[r for r in json.load(open('data/papers.json'))['papers'] if r['term']=='2022-23'] if os.path.exists('data/papers.json') else []
if OCR:
    old=[]
    for f in sorted(glob.glob(OCR+'/*.all')):
        m=re.match(r'\d+_(CB|C_Con_Res|C_Res)_(\d+)',os.path.basename(f)); t=open(f).read(); k={'CB':'CB','C_Con_Res':'CCONRES','C_Res':'CRES'}[m[1]]
        d=re.search(r'((?:October|November|December) \d+, ?2022),? read',re.sub(r'\s+',' ',t)); d=datetime.datetime.strptime(d[1].replace(', ',',').replace(',',', '),'%B %d, %Y').date().isoformat() if d else None
        out=[]
        for l in t.split('\n'):
            l=re.sub(r'\s+',' ',l).strip()
            if not l or re.search(r'2022 C[B ].*INT|^[\W\d]{1,3}$|^[A-Z]{2,4}( [A-Z0-9]{2,5}){0,3}$',l) and not re.search('BILL|ACT',l): continue
            if out and not re.match(r'(SECTION|Sec\.|\(\w+\)|R\.B\.|Citations|Synopsis|Fiscal|Effective|DIGEST|CONGRESS|A BILL|Be it|Regular|WHEREAS|Whereas|Be It|Resolved|A RESOLUTION|(October|November|December) \d)',l) and not re.search(r'(Version|No\. \d+|BILL|RESOLUTION)$',out[-1]): out[-1]+=' '+l
            else: out.append(l)
        old.append(dict(term='2022-23',kind=k,num=int(m[2]),title=None,date=d,stage='introduced',disposition=None,text='\n'.join(out),src=os.path.basename(f)[:-4]+' (scan)',how='read by OCR; some characters may be wrong',cr=None))
R+=old
# resolutions known only from agendas and minutes: number, title, meeting, outcome, page of the PDF
K=[('92-2-9','Provide for the Election of the IUSA Treasurer','1992-03-24','Passed 21-2-1',11),('92-3-1','Request the Fee Control Commission to Review the Flat Fee Tuition Program','1992-03-24','Passed 21-0-1',12),
 ('92-3-2','Support the Implementation of Automated Course Exchange (ACE) and the ACE Student Advisory Panel','1992-03-24','Passed 21-0-1',8),('92-3-6','Amend the IUSA Bylaws concerning the Appointment of the Finance Committee','1992-03-24','Failed 12-4-3 (not a majority of the whole Senate)',16),
 ('92-3-7','Oppose the Southern Indiana Highway','1992-03-24','Vote 12-2-4; the minutes do not say whether it passed',24),('92-3-10',"Inclusion of “Sexual Orientation” in IU's Equal Opportunity Policy",'1992-03-24','Vote 22-0-1',1),
 ('92-3-13','Fund Herald Times Advertising','1992-03-24','Passed 20-0-2',10),('92-3-14','Create Line Items and Transfer Funds in Advocacy Budget','1992-03-24','Passed 15-0-6',15),('92-3-15','Set Executive Stipends for 1992-1993','1992-03-24','Passed 18-0-5',9),
 ('92-5-3','Join the United States Student Association','1992-06-25','Passed 16-0-1',35),('92-6-4','Create an Environmentally Conscious Office','1992-06-25','Passed 15-0-3',38),('92-6-5',"Approve IUSA's 1992-1993 Comprehensive Budget",'1992-06-25','Passed unanimously',40),
 ('92-8-1','Fund Disorientation Manual','1992-08-06','On the agenda; outcome unknown',43),('92-8-2','Approve the 1992-1993 Retreat Budget','1992-08-06','On the agenda; outcome unknown',43),('92-8-5','Endorse Cultural Diversity Initiatives','1992-08-06','On the agenda; outcome unknown',43),
 ('92-8-6','Endorse Environmental and Social Initiatives','1992-08-06','On the agenda; outcome unknown',43),('92-8-7',"I.U. Vote '92",'1992-08-06','On the agenda; outcome unknown',43),
 ('93-7-6','Guidelines for expenditure of the credit card revenues','1993-07','Passed by the Senate, according to 95-2-5; exact date unknown',77),
 ('94-6-6','Approve the 1994-1995 Administration Budget','1994-06-30','Passed 17-1-1',54),('94-6-8','Approve the Faculty Course Evaluation 1994-1995 Budget','1994-06-30','Passed 12-5-1',58),("94-6-9","Approve the Women's Wheels 1994-1995 Budget",'1994-06-30','Passed 16-1-1',59),
 ('94-6-10','Approve the Student Body Congress Budget for 1994-1995','1994-06-30','Passed 16-1-1',60),('94-6-11','Approve the IUSA Office Budget for 1994-1995','1994-06-30','Passed 12-5-2',61),('94-6-12','Approve the 1994-1995 Supreme Court Budget','1994-06-30','Passed 20-0-0',69),
 ('94-6-15','Endorse Academic and Graduate Initiatives','1994-06-30','Passed 4-0-0 (Assembly bill)',47),('94-6-16','Approve Environmental and Social Initiatives','1994-06-30','Passed 18-1-2',50),
 ('95-2-1','Amend the Bylaws (Sergeant at Arms)','1995-02-02','Failed in committee; motion to override the committee failed',131),('95-2-2','Amend the IUSA Constitution (appointment of off-campus senators)','1995-02-02','Passed the Senate by acclamation; sent to the Assembly, then a referendum if two-thirds agreed. Later outcome unknown',134),
 ('95-2-3','Address the Need for an Ashton Cafeteria','1995-02-02','Passed 20-1-0',120),('95-2-4','Amend the Bylaws Regarding Congressional Meeting Proxies','1995-02-02','Passed the Senate 17-0-2',135),('95-2-6','Amend the Bylaws to Add a Senate Ethics Committee','1995-02-02','Tabled in committee',127),
 ('95-2-7','Create the Media Resources Department','1995-02-02','Passed 20-0-0',140),('95-2-8','Approve the Elections Coordinator','1995-02-02','Passed 15-0-3',142),('95-2-9','Approve Cultural Diversity Initiatives','1995-02-02','Voted on item by item',90),('95-2-10','Approve Environmental and Social Initiatives','1995-02-02','Passed 18-1-2',89)]
json.dump(dict(papers=R,known=[dict(zip(('num','title','date','outcome','page'),k)) for k in K]),open('data/papers.json','w'),indent=1,ensure_ascii=False)
for r in R: print(r['term'],r['kind'],r['num'],r['stage'],r['date'],'|',r['disposition'],'|',(r['title'] or '')[:60],'|',len(r['text'].split()))
