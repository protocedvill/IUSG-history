#!/usr/bin/env python3
"""Resolutions of 2020 to 2022 that changed the Standing Rules, read from their PDFs into data/rule-papers.json.
Later ones are Word files that tools/rebuild.py already reads. Run again only when sources/ changes."""
import sys,os,re,glob,json,subprocess
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,'tools')
from bills_pdf import read
F='sources/aim-extracted/2020-2021/Fall_Session_2020___*/Legislation/Legislation/(a) Passed/(d) Internal Resolutions/Rules/'
U='sources/aim-extracted/2020-2021/Summer_Session_2021___*/Summer_Session_2021_/(c) Summer Session (2021)/(b) Legislation/(a) Passed/Internal Resolutions/'
A='sources/sp-archive/2021-fall/(b) Legislation/(a) Enacted/Rules/'; P='sources/sp-archive/2022-spring/(b) Legislation/(a) Enacted/Rules/'
def one(p):
    L=glob.glob(re.sub(r'\[|\]',lambda m:'['+m[0]+']',p)); assert L,p
    return L[0]
# (term, kind, number, session label, title, [(stage, date, path)])
X=[('2020-21','FALLINRES',1,'Adopting the Standing Rules',[('engrossed','2020-10-24',F+'EIR 1*/Prior Versions/(1)*.pdf'),('amendment','2020-10-26',F+'EIR 1*/Prior Versions/EIR 1 Amdt 1.pdf'),('amendment','2020-10-26',F+'EIR 1*/Prior Versions/EIR 1 Amdt 2.pdf'),('enrolled','2020-10-26',F+'EIR 1*/EIR 1 Final Version.pdf')]),
 ('2020-21','FALLINRES',7,'Legislative Procedure',[('introduced','2020-11-09',F+'EIR 7*/Prior Versions/(1)*.pdf'),('reported','2020-11-11',F+'EIR 7*/Prior Versions/(2)*.pdf'),('engrossed','2020-11-13',F+'EIR 7*/Prior Versions/(3)*.pdf'),('enrolled','2020-11-16',F+'EIR 7*/EIR 7 Final Version.pdf')]),
 ('2020-21','FALLINRES',28,'Oversight Committee',[('introduced','2020-11-30',F+'EIR 28*/Prior Versions/(1)*.pdf'),('reported','2020-12-02',F+'EIR 28*/Prior Versions/(2)*.pdf'),('engrossed','2020-12-04',F+'EIR 28*/Prior Versions/(3)*.pdf'),('enrolled','2020-12-07',F+'EIR 28*/EIR 28 Final Version.pdf')]),
 ('2020-21','FALLINRES',29,'Rules Amendments',[('introduced','2020-11-30',F+'EIR 29*/Prior Versions/(1)*.pdf'),('engrossed','2020-12-12',F+'EIR 29*/Prior Versions/(2)*.pdf'),('enrolled','2020-12-14',F+'EIR 29*/EIR 29 Final Version.pdf')]),
 ('2020-21','SUMMERINRES',2,'Meetings',[('enrolled','2021-08-10',U+'CEIR 2 - Meetings/CEIR 2.pdf')])]
X+=[('2021-22','FALLINRES',n,t,[('enrolled','2021-10-04',A+f'CEIR {n} - */CEIR {n} - Final Print.pdf')]) for n,t in((1,'Rules: Order of Business and Officers'),(2,'Rules: Voting, Motions and Debate'),(3,'Rules: Committees'),(4,'Rules: Legislative Process'),(5,'Select Committees'))]
X+=[('2021-22','SPRINGINRES',n,t,v+[('enrolled',None,P+f'CEIR {n} - */CEIR {n} - Final Print.pdf')]) for n,t,v in((2,'Health Committee',[]),(3,'Select Committees',[]),(6,'Unfiled Internal Resolutions',[('reported',None,P+'CEIR 6 - */Prior Versions/1)*.pdf')]),(11,'Multicultural Engagement Committee Dissolution',[]))]
O='sources/onedrive/2021-2022/(a) Fall Session (2021)/(b) Legislation/(a) Enacted/Rules/'   # from the public folders the IUSG website links to
X+=[('2021-22','FALLINRES',12,'Business of November 29, 2021',[('reported','2021-11-29',O+'CEIR 12 - */Prior Versions/C. In. Res. 12*.pdf'),('enrolled','2021-11-29',O+'CEIR 12 - */CEIR 12 - Final Print.pdf')]),('2021-22','FALLINRES',13,'Business of December 6, 2021, and the meeting room',[('reported','2021-12-06',O+'CEIR 13 - */Prior Versions/1)*.pdf'),('enrolled','2021-12-06',O+'CEIR 13 - */CEIR 13 - Final Print.pdf')])]
o=[]
for term,kind,num,title,V in X:
    for st,d,p in V:
        p=one(p); _,t,n=read(p); t='\n'.join(t)
        t=re.sub(r'[ \u00a0]+',' ',re.sub('[\u200b-\u200f\ufeff]','',t))
        if 'EIR 29' in p: t=re.sub(r'\\','y',t)   # the letter y was lost in this file's font
        if not d and st=='enrolled': m=re.search(r'Date of Adoption: (\d+)/(\d+)/22',t); d=f'2022-{int(m[1]):02}-{int(m[2]):02}'
        d=d or '2022-02-07'
        o.append(dict(term=term,kind=kind,num=num,title=title,stage=st,date=d,src=os.path.basename(p),text=t)); print(kind,num,st,d,len(t),'struck',n)
# the two rules resolutions of 2022-23 survive only in the Congress journal, printed in full
j=subprocess.run(['pdftotext','-raw',one('sources/aim/2022-2023_Term/*603974c2/*.pdf'),'-'],capture_output=True,text=True).stdout
OCR=[(r'\bof(the|confidentiality|money|its|open|executive|hampering|all)\b',r'of \1'),('or(judicial)',r'or \1'),('if(the)',r'if \1'),('ofRule','of Rule'),('ofIndiana','of Indiana'),('tenns','terms'),('pennission','permission'),('pennit','permit'),('v\\.rritten','written'),('Fallowing','Following'),('tJ1e','the'),('W1der','under'),('injW1ction','injunction'),('1isk','risk'),('appoinnnent','appointment'),(' lo be ',' to be '),('Avacancy','A vacancy'),('aMember','a Member'),('Cterk','Clerk'),(r'XV\(!\)','XV(1)'),(r'(?m)^(?:SECTION|Section) l\b',lambda m:m[0][:-1]+'1'),(r'Section l\b','Section 1'),('l3','13'),(r'(?m)^["“]?[Il]\. ','1. '),(r'\(I\)','(1)'),(r"'[·']|·'|[\"]",'"'),("'\"\"",'"'),(r"''",'"'),(r'"\(t\)','"(f)')]
def grab(a,b,after=None):
    i=j.index(a,j.index(after) if after else 0); t=j[i:j.index(b,i)+len(b)]
    t=re.sub(r'JOURNAL OF THE \w+ STUDENT BODY CONGRESS','',t); t=re.sub(r'(?m)^\d{1,2}\n','',t)
    for x,y in OCR: t=re.sub(x,y,t)
    out=[]
    for l in t.split('\n'):
        l=l.strip()
        if not l: continue
        if out and not re.match(r'"?(SECTION \d|RULE|\(\w\) |\d{1,2}\. (?=[A-Z])|[A-C]\. |By |In )',l): out[-1]+=' '+l
        else: out.append(l)
    return '\n'.join(out)
a=grab('SECTION l. The Standing Rules of','in lieu thereof.".',) if 0 else grab('SECTION l. The Standing Rules of','for any single fiscal year.".')
a=re.sub(r'(?s)SECTION 6\. Rule VI,.*?(?=SECTION 7\.)','',a); assert 'SECTION 7' in a and 'SECTION 6.' not in a
b=grab('"SECTION 11. Rule XI','typos.".'); note='Printed in the journal of the 2022-23 Congress and read from it by software, so a few characters may be wrong. '
o.append(dict(term='2022-23',kind='CRES',num=4,title='Standing Rules of the 2022-2023 Congress',stage='enrolled',date='2022-10-03',src='Journal of the 2022-2023 Student Body Congress, pp. 3-6',text=note+'As amended on the floor: section 6 was struck, and sections 11 to 15 were added.\nC. Res. 4\nResolved by the Student Body Congress of Indiana University:\n'+a+'\n'+b))
o.append(dict(term='2022-23',kind='CRES',num=12,title='Executive session',stage='enrolled',date='2022-11-07',src='Journal of the 2022-2023 Student Body Congress, pp. 12-13',text=note+'Adopted without amendment, 32-4-1.\nC. Res. 12\nResolved by the Student Body Congress of Indiana University:\n'+grab('SECTION l. The following rule is','from Congress and from any officer\nposition.')))
json.dump(o,open('data/rule-papers.json','w'),ensure_ascii=False,indent=0)
