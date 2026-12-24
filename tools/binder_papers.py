#!/usr/bin/env python3
"""Bills, resolutions and executive orders that were found only inside meeting binders and agendas
-> data/binder-papers.json and data/executive-orders-binders.json.  Needs PyMuPDF: <venv>/bin/python -I tools/binder_papers.py
Run again only when sources/ changes. Every page range below was checked by eye."""
import sys,os,re,json,glob
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/tools'); os.chdir(R)
import bills_pdf as P, pymupdf
os.chdir(R)
A='sources/aim-extracted/'; SP='sources/sp-archive/'; L23=SP+'2023-24/(Congress G) 2023 Spring Congress Archives/(b) Legislation/(f) Enacted/Congressional Procedure/'
def f(root,name):
    L=[os.path.join(d,x) for d,_,fs in os.walk(root) for x in fs if x==name]; assert len(L)>=1,(root,name); return sorted(L)[0]
B22='IUSG GA 2-27 Binder.pdf'; r22=SP+'2022-23'; r23=SP+'2023-24'; r24=A+'2024_Term'; r25=A+'2024-2025_Term'
# term, kind, number, stage, date, title, folder, file, first page, last page
X=[('2022-23','CB',1031,'introduced','2023-02-27','Balanced budget',r22,B22,8,9),('2022-23','CB',1032,'introduced','2023-02-27','Attendance policy',r22,B22,10,11),('2022-23','CB',1033,'introduced','2023-02-27','Meal plan options',r22,B22,12,18),
 ('2022-23','CB',1034,'introduced','2023-02-27','Hate crimes on campus',r22,B22,19,21),('2022-23','CB',1018,'reported','2023-02-22','Sexual misconduct policy',r22,B22,23,28),('2022-23','CB',1026,'reported','2023-02-22','Federal holidays',r22,B22,29,31),
 ('2023-24','CB',1047,'introduced','2024-02-26','Syllabus and Textbook Information Act',r23,'Feb 26 Binder.pdf',20,24),('2023-24','CB',1048,'introduced','2024-03-04','Laptop Loaner Program support',r23,'March 4 Binder.pdf',10,11),('2023-24','CB',1049,'introduced','2024-03-04','Hazing prevention',r23,'March 4 Binder.pdf',12,16),('2023-24','CB',1049,'reported','2024-03-18','Hazing prevention',r23,'March 18 Binder.pdf',14,18),
 ('2023-24','CHONRES',4,'introduced','2024-03-04','Ceasefire in Gaza and release of captives',r23,'March 4 Binder.pdf',52,55),('2023-24','CINRES',3,'reported','2024-02-12','Removal of members',r23,'Feb 12 Binder.pdf',19,20),
 ('2024','CB',1017,'introduced','2024-07-01',None,r24,'July 1 Binder.pdf',13,14),('2024','CRES',8,'introduced','2024-07-01','Vacancy appointment',r24,'July 1 Binder.pdf',15,17),('2024','July CINRES',3,'introduced','2024-07-01','Voting on university policy',r24,'July 1 Binder.pdf',18,20),('2024','CINRES',3,'introduced','2024-05-06','Appointment of a Representative',r24,'May 6th Binder.pdf',15,16),('2024','CRES',7,'introduced','2024-06-17','Vacancy appointment',r24,'June 17 Binder.pdf',39,40),
 ('2024','CR',1,'introduced','2024-07-15','Representation in the Congress',r24,'July 15 Agenda (2).pdf',11,14),('2024','CR',2,'introduced','2024-07-29','One-term limit for President and Vice President',r24,'July 29 Agenda.pdf',25,26),('2024-25','CB',1099,'introduced','2025-02-03','Eagles Soar to Victory Act of 2025',r25,'February 3, 2025 Binder.pdf',43,44)]
X+=[('2023','CRES',n,'enrolled',d,t,L23,x,1,2) for n,d,t,x in((1,'2023-04-03','Notice that a quorum has assembled','CRes 1 - Final Print.pdf'),(2,'2023-04-03','Election of officers','CRes 2 - Final Print.pdf'),(3,'2023-04-03','Notice of the election of officers','CRes 3 - Final Print.pdf'),(5,'2023-04-24','Vacancy appointment','C Res 5 - Vacancy Fill.pdf'),(9,None,'Vacancy appointments','CER 9 - Final Print.pdf'),(10,'2023-07-27','Vacancy appointments','CER 10 - Final Print Signed.pdf'))]
X+=[('2023','Enrolled CRES',4,'enrolled',None,'Removal of a member',L23,'CER 4 - Final Print.pdf',1,2),('2023','CINRES',1,'introduced','2023-04-23','Removal of members',L23,'C In Res 1 Absent Removal pdf.pdf',1,2)]
X+=[('2023-24','CB',n,s,d,None,r23,x,a,b) for n,s,d,x,a,b in((1018,'reported','2024-02-05','Feb 5 Binder.pdf',40,42),(1020,'reported','2024-02-05','Feb 5 Binder.pdf',44,46),(1021,'reported','2024-03-18','March 18 Binder.pdf',20,22),(1025,'reported','2024-03-04','March 4 Binder.pdf',34,36),(1026,'reported','2024-02-26','Feb 26 Binder.pdf',32,34),(1028,'reported','2024-02-19','Feb 19 Binder.pdf',54,55),(1029,'reported','2024-02-19','Feb 19 Binder.pdf',63,66),
 (1035,'reported','2024-03-04','March 4 Binder.pdf',38,41),(1036,'reported','2024-02-19','Feb 19 Binder.pdf',58,60),(1040,'reported','2024-03-04','March 4 Binder.pdf',43,44),(1041,'introduced','2024-02-19','Feb 19 Binder.pdf',34,38),(1041,'reported','2024-02-26','Feb 26 Binder.pdf',36,40),(1042,'reported','2024-02-26','Feb 26 Binder.pdf',42,45),(1044,'reported','2024-03-04','March 4 Binder.pdf',46,50))]
X+=[('2024','CB',1004,'introduced','2024-07-15',None,r24,'July 15 Agenda (2).pdf',25,27),('2024','CB',1026,'introduced','2024-09-23',None,r24,'September 23 Binder.pdf',18,21),('2024','CRES',5,'introduced','2024-06-17',None,r24,'June 17 Binder.pdf',33,34),('2024','CRES',6,'introduced','2024-06-17',None,r24,'June 17 Binder.pdf',36,37),('2024-25','CRES',5,'reported','2024-10-21',None,r25,'October 21, 2024 Agenda.pdf',22,23),('2026','CB',1007,'latest','2026-07-13',None,'sources/sp-batch3','7-13-2026.pdf',103,106)]
# versions of 2023 bills in the public folders the IUSG website links to
O23='sources/onedrive/2023-2024/Congress/(Congress G) 2023 Spring Congress Archives/(b) Legislation'
X+=[('2023',k,n,s,None,t,O23,x,1,99) for k,n,s,t,x in(('CB',1003,'introduced',None,'C.B.1003.01.INTR.pdf'),('CB',1004,'introduced','ECCSA','CB.1004.INTR.01.pdf'),('CCONRES',2,'introduced','Size of Congress','CCRes 2 - INTD.pdf'),('CB',1001,'introduced',None,'C.B.1001.01.INTR.pdf'),('CB',1001,'reported',None,'Reported C.B. 1001.pdf'),('CB',1005,'reported',None,'Reported C.B. 1005 .pdf'),('CB',1008,'reported',None,'Reported C.B. 1008.pdf'),('CB',1010,'introduced',None,'C.B. 1010 - Director Maximum Increase.pdf'),('CHONRES',2,'introduced','Honoring a dean','H Res 2.pdf'),('INRES',1,'introduced','Pride Month','In Res 1 - Pride Month.pdf'))]
TN,GO='Cooper Tinsley','Zachary Goldberg'; AUG=(r24,'August 26 Agenda.pdf')
# number, how sure the number is, date, title, president, amends, folder, file, pages
E=[(None,'four','2024-08-18','University Policy Council',TN,[],*AUG,8,10),(None,'four','2024-08-18','Political Engagement Council',TN,[],*AUG,11,12),(None,'four','2024-08-18','Multicultural Advisory Council',TN,[],*AUG,13,15),(None,'four','2024-08-18','First-Year Internship Program opened to transfer students',TN,[],*AUG,16,17),
 ('77-01','later','2024-08-18','Executive Register',TN,[],*AUG,21,23),('77-02','later','2024-08-18','Marketing guidelines',TN,[],*AUG,18,20),('77-07','later','2024-09-26','Funds for registered student organizations',TN,[],'sources/court','Exhibit 2 - September 30th Binder.pdf',9,11),
 ('77-09','minutes','2024-11-07','Higher funding cap for student organizations',TN,['77-07'],r25,'November 11, 2024 Binder.pdf',15,15),('77-10','minutes','2024-12-16','Flexible funding cap for student organizations',TN,['77-07'],r25,'December 23, 2024 Binder.pdf',9,9),
 ('77-11','minutes','2025-01-12','EmpowerED Scholarship Program',TN,[],r25,'January 13, 2025 Binder.pdf',33,35),('77-12','minutes','2025-01-12','Calculator Loaner Program',TN,[],r25,'January 13, 2025 Binder.pdf',36,37),('77-13','minutes','2025-03-10','The Informed Student newsletter',TN,[],r25,'March 24, 2025 Binder.pdf',191,192),
 ('77-14','minutes','2025-03-10','Student Body President Emeritus',TN,[],r25,'March 24, 2025 Binder.pdf',193,194),('77-15','minutes','2025-03-10','Marketing guidelines, amended',TN,['77-02'],r25,'March 24, 2025 Binder.pdf',195,196),('77-16','printed','2025-03-19','Internal IUSG awards',TN,[],r25,'March 24, 2025 Binder.pdf',197,198),
 ('77-17','printed','2025-04-06','Hiring and termination of executive branch members',TN,[],A+'2025_Term','April 14, 2025 Binder.pdf',28,31),('78-08','printed','2025-06-19','Mental Health Committee',GO,[],A+'2025_Term','June 30, 2025 Binder.pdf',17,18),('78-09','printed','2025-10-07','Amendments to Executive Order 77-08',GO,['77-08'],A+'2025-2026_Term','October 13, 2025 Binder.pdf',29,29),('78-11','printed','2026-04-15','Amendments to Executive Orders 77-01 and 78-01',GO,['77-01','78-01'],'sources/sp-batch3','4-20-2026 Binder.pdf',15,16)]
def read(folder,name,a,b):
    p=f(folder,name); d=pymupdf.open(p); d.select(range(a-1,min(b,len(d)))); L=P.lines(d)
    return p,[re.sub(r' +([,;.])',r'\1',P.unnumber(x)) for x in P.paras(L)],sum(c=='-' for _,_,m in L for c in m)
CAT={i['id'][:8]:i['id'] for i in json.load(open('data/iu-archive-catalogue.json'))}
def link(p): m=re.search(r'_+([0-9a-f]{8})/',p); return 'https://institutionalmemory.iu.edu/aim/items/'+CAT[m[1]] if m and m[1] in CAT else None
if __name__=='__main__':
    out=[]
    for term,kind,num,st,date,title,fo,na,a,b in X:
        p,t,n=read(fo,na,a,b); assert sum(map(len,t))>200,(term,kind,num)
        x=' '.join(t); assert str(num) in x or num in(1007,1099) or kind=='CR',(term,kind,num)
        out.append(dict(term=term,kind=kind,num=num,stage=st,date=date,title=title,file=na if fo in(L23,O23) else f'{na}, pages {a}-{b}',src=p,struck=n,paras=t))
    json.dump(out,open('data/binder-papers.json','w'),ensure_ascii=False,indent=0)
    eo=[]
    for num,how,date,title,pres,am,fo,na,a,b in E:
        p,t,_=read(fo,na,a,b); x=re.sub(r'\{\+|\+\}|\[-|-\]','','\n'.join(t)); x=re.sub(r'\n?_{8,}\s*','\n',x)
        x=re.sub(r'\n(?!Section \d|\([a-z0-9]{1,3}\) |\d+\. |[a-z]\. |By the authority|Cooper Tinsley|IN TEST|NOW, THEREFORE|WHEREAS|TO ALL|FOR:|NO\. |EXECUTIVE ORDER|Executive Order on)',' ',x); x=re.sub(r' (?=(?:WHEREAS,|NOW, THEREFORE|TO ALL WHOM|IN TESTI?O?M|By the authority vested|Cooper Tinsley Student Body))','\n',x)
        x=re.sub(r'(?<=[.;:”]) (?=\([a-z]\) )','\n',x); x=re.sub(r' th (this \d+) day',r' \1th day',x); x=re.sub(r'(?m)^EO 7\d-\d+$\n?| +$','',x); x=re.sub(r' {2,}',' ',x).strip()
        eo.append(dict(num=num,how=how,date=date,title=title,pres=pres,amends=am,text=x,file=na,pages=[a,b],url=link(p)))
    json.dump(eo,open('data/executive-orders-binders.json','w'),ensure_ascii=False,indent=1); print(len(out),'bill texts',len(eo),'orders')
