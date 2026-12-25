#!/usr/bin/env python3
"""Reports and public statements of IUSA and IUSG -> data/reports.json. tools/modern_minutes.py puts them in viewer/archive.js.
Dates are the ones printed on the papers; where a paper has only a year or a month, the note says so."""
import html,json,os,re,subprocess,sys,zipfile
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,'tools')
from iudc_hide import hide
from cases import flow
IA={x['name']:f"https://web.archive.org/web/{x['ts']}/{x['url']}" for x in json.load(open('sources/ia/list.json'))}; SITE={x['file'].split('/')[-1]:x['urls'][0].replace('id_/','/') for x in json.load(open('sources/gdrive/jobs-site.json'))}
I='sources/ia/files/'; U='sources/iustug/files/'; W='the Internet Archive (old website of student government)'
R=[('voice-2008','VOICE Report 2007–08','2008','2007-08',I+'voice-report-2007-2008.pdf','Vision of the Ideal College Environment: a survey of students and what they asked the university to change.'),
('voice-2013','VOICE Report 2013','2013','2012-13',I+'voice-report-2013.pdf','The second VOICE report.'),
('voice-2019','VOICE Report 2018–19','2019','2018-19',U+'doc__The-2018---2019-VOICE-Report.pdf','The third VOICE report we have.'),
('progress-2013','Progress Report: March 2013','2013-03','2012-13','sources/hosts/pages/b80688fffff7.html','What the 2012–13 administration said it had done.'),
('election-2016','Initial Election Commission Report on the 2016 Election','2016-10-01','2016-17',I+'Initial-Election-Commission-Report-on-2016-and-2017-Election.pdf','What went wrong in 2016 and the changes the Commission proposed for 2017. It asked for public comment before a final report, which has not been found.'),
('misconduct-2019','Recommendations on Sexual Misconduct Policies, 2018–19','2019-02','2018-19',U+'doc__Sexual.Misconduct.Report.2019.pdf','By a working group of students that included IUSG.'),
('mold-2019','Statement on Mold in Residence Halls','2019-05-01','2018-19','data/ocr-reports/mold-2019.txt','Read from a scan by software. The date comes from the name of the file.'),
('hate-2019','Statement on Hate','2019-08-07','2019-20',U+'doc__Hate.8.7.19.pdf','The date comes from the name of the file.'),
('bigotry-2019','Statement on Bigotry','2019-09-30','2019-20',U+'doc__Bigotry.9.30.19.pdf',''),
('scooter-2019','Scooter Policy Recommendation Report','2019-09-30','2019-20',U+'doc__IUSG-Scooter-Policy-Report.pdf','Delivered to the Board of Trustees.'),
('sustainability','Sustainability Survey Report','','2019-20',U+'doc__Sustainability-Survey-Report.pdf','No date is printed on it. We placed it in 2019–20 because its author held office that year.'),
('police-2020','Statement on Police Brutality and Solidarity with the Black Community','2020-06-01','2019-20',U+'doc__IUSG-Statement-on-Police-Brutality-and-Solidarity-with-the-Black-Community.pdf',''),
('booker-2020','Press Release on the Attacks at Lake Monroe and in Downtown Bloomington','2020-07-07','2019-20',U+'IUSG_Release_070720.pdf__IUSG_Release_070720.pdf',''),
('eoy-2020','End of Year Report 2019–20','2020','2019-20',U+'doc__2019_2020_EOY_Report.pdf','The heading calls it the 71st.'),
('midyear-2021','Midyear Report 2020–21','2021-02-10','2020-21',U+'executive-branch__IUSG-Midyear-Report.pdf','By the executive branch.'),
('elevate-2021','Midyear Report 2021–22','2021','2021-22',U+'executive-branch__Elevate-Midyear-Report.pdf','By the Elevate administration.'),
('midyear-2022','Midyear Report 2022–23','2022','2022-23','data/ocr-reports/thrive-2022.txt','By the Thrive administration. Read from images by software, so some words are wrong.')]
# ---- papers from the old website that came in December 2026 (tools/ia_queue.py). The seventh value is the group on the Minutes tab.
N='sources/iustug2/files/'; OL='wp-content__uploads__2010__06__'; SC=' Read from a scan by software, with errors.'; KY=N+'media__pdf-know-your-rights__iusg-know-your-rights-'
R+=[('ehrlich-1987','Report to the President of Indiana University 1987–88','1987-08-03','1987-88',N+OL+'Report-to-the-President-of-Indiana-University-1987-1988-1987.pdf','What the new student administration told the university president about its plans for the year.'+SC),
('advising-1995','Final Report on Academic Advising','1995-04','1994-95',N+OL+'Final-Report-on-Academic-Advising-1995.pdf','By the Academic Affairs department of IUSA.'+SC),
('faculty-1997','Faculty–Student Communication Report 1996–97','1997','1996-97',N+OL+'Faculty-Student-Communication-Report-1997.pdf','By the Academic Affairs department of IUSA.'+SC),
('transport-1999','Universal Transportation: A Student Proposal','1999','1998-99',N+OL+'Universal-Transportation-Proposal-1999.pdf','The plan to let every student ride both bus systems. Congress endorsed it in resolution 98-11-1. The year comes from the name of the file.'+SC),
('clocks-2000','Proposal for External Clocks on Campus','2000','2000-01',N+OL+'External-Clocks-on-Campus-2000.pdf','The year comes from the name of the file.'+SC),
('download-2006','Proposal for a Media Download Service','2006-07-17','2006-07',N+OL+'Media-Download-Service-Proposal-2006.pdf','Asked the university to offer students a legal music and film service.'+SC),
('taxholiday-2008','Letter and Legislation for a Sales Tax Holiday','2008','2007-08',N+'uploads__2010__07__Letter-to-Gain-Support-for-Sales-Tax-Holiday-in-Indiana-Circa-2008.pdf','Sent to other student body presidents in Indiana. No date is printed on it; the file’s name says about 2008.'),
('executives-2010','Student Body Executives, 1948 to 2010','2010-05-14','2010-11',N+OL+'Past-Student-Body-Executives.pdf','A list of presidents, vice presidents and treasurers that IUSA kept, with the names of their tickets from 1986 on. Some spellings are IUSA’s.'),
('saferide-2012','VOICE Report 2013: Rationale for SafeRide','2012-11','2012-13',N+'wp-content__uploads__2012__11__2013-VOICE-Report-Rationale-for-SafeRide.docx','The month comes from the website’s folder.'),
('lifeline-2012','Lifeline How-To Brief','2012-11','2012-13',N+'wp-content__uploads__2012__11__Lifeline-How-To-Brief.docx','The month comes from the website’s folder.'),
('eoy-2025','End of Year Report 2024–25','2025-04','2024-25',N+'media__pdf-photos__fuse-fullyear-report.pdf','By the FUSE administration, April 2024 to April 2025.'),
('plan-2030','2030 Strategic Plan','2025','2024-25',N+'2030-strat-plan__indiana-university-student-government-2030-strategic-plan.pdf','Goals for 2025 to 2030. It was on the website by May 2025.'),
('money-2022-06','Monthly Financial Report: June 2022','2022-06','2022',N+'images_and_pdfs__Financial-Reports-PDF-Test__IUSG_June_Financial_Report.pdf','By the treasurer.'),
('money-2022-fall','Fiscal Period Report: Fall 2022','2022-12-31','2022-23',N+'images_and_pdfs__IUSG_Financial_Period_Report_Fall_2022.pdf','By the treasurer. The date is the end of the period it covers.'),
('finance-board-2022','Annual Report of the Board of Finance 2022','2023-02','2022-23',N+'images_and_pdfs__IUSG_Board_of_Finance_Annual_Report_2022-2023.pdf','What the board paid for between August 2022 and February 2023.'),
('budget-2025','Budget Sheet 2025–26','2025','2025-26',N+'media__fy26-budget.pdf','The budget after the changes that Congress made on September 29, 2025.')]
R+=[(i,t,d,y,N+f,n,'elections') for i,t,d,y,f,n in [
('el-2025s-cand','Candidates, Spring 2025','2025-02','2024-25','election__candidate-list.pdf',''),
('el-2025s','Preliminary Results, Spring 2025','2025-03-06','2024-25','election__spring-2025-preliminary-election-results.pdf','The page shows the winners in green, which is lost here.'),
('el-2025s-cong','Certificate of the Congress Election, Spring 2025','2025-04-02','2024-25','election__spring-2025-congressional-certification.pdf','The page prints the winners in bold, which is lost here.'),
('el-2025s-exec','Certificate of the Executive Election, Spring 2025','2025-04-17','2025','election__utf-8spring-executive-2025-certification.pdf','The page prints the winners in bold, which is lost here.'),
('el-2025f','Preliminary Results, Fall 2025','2025-09-30','2025','election__fall-2025-preliminary-election-results-final-signed.pdf','It includes the votes on two changes to the constitution. The page shows the winners in green, which is lost here.'),
('el-2025f-cert','Certificate of Election, Fall 2025','2025-10-03','2025-26','election__fall-2025-election-certification-ed.pdf','The date is the one the certificate gives for the election. It includes the votes on two changes to the constitution.'),
('el-2026f-cand','Candidates, Fall 2026','2026-09-15','2026','media__fa26-candidate-list_1200-update.pdf','As updated at noon that day.')]]
R+=[('kyr-'+i,'Know Your Rights: '+t,d,'2024-25',KY+f+'.pdf',n,'guides') for i,t,d,f,n in [('vote','Voting','2024-09','september-2024',''),('disc','Discrimination','2024-10','october-2024',''),('intl','International Students','2025-01','january-2024','The file’s name says January 2024, but the page says 2024–2025.'),('house','Housing','2025-02','february-2025',''),('money','Financial Rights','2025','financial-rights','No month is printed on it.')]]
R+=[('kyr-speech','Freedom of Expression Guide 2024–25','2024','2024-25',N+'media__pdf-know-your-rights__iusg-freedom-of-expression-guide-2024-2025.pdf','','guides')]
R+=[('ten-'+i,t,d,y,N+'executive__abts-legislation__'+f+'.pdf',n,'bigten') for i,t,d,y,f,n in [('daca','Permanent Protections for DACA Students','2025-03-02','2024-25','support-daca-students','Sponsored by IU.'),('research','Continue Research and Academic Freedom','2025-03-02','2024-25','continue-innovation-research','Co-sponsored by IU.'),('ed','Support the Mission of the Department of Education','2025-03-02','2024-25','pledge-support-to-ed-mission','Co-sponsored by IU.'),('deia','DEIA in Research','2025-03-02','2024-25','support-deia-in-research','Co-sponsored by IU.'),('plan','A Strategic Planning Committee for the Association','2025-04-13','2025','s-04-13-25a_-strategic-plan','Sponsored by IU.')]]
NL=[('2024-05','about__pdf-informed-student__iusg-informed-student-may-2024','1'),('2024-06','about__pdf-informed-student__iusg-informed-student-june-2024','2'),('2024-08','about__pdf-informed-student__iusg-informed-student-august-2024','4'),('2024-09','about__pdf-informed-student__iusg-informed-student-september-2024','5'),('2024-10','about__pdf-informed-student__iusg-informed-student-october-2024','6'),('2024-11','about__pdf-informed-student__iusg-informed-student-november-2024','7'),('2024-12','about__pdf-informed-student__iusg-informed-student-december-2024','8'),('2025-01','about__pdf-informed-student__january-2025-iusg-the-informed-student','9'),('2025-02','about__pdf-informed-student__iusg-informed-student-february-2025','10'),('2025-03','about__pdf-informed-student__march-2025-iusg-the-informed-student','11'),('2025-09','media__september-2025-iusg-the-informed-student','12'),('2025-10','media__october-2025-iusg-the-informed-student','13'),('2025-11','media__pdf-informed-student__online-november-2025-iusg-the-informed-student','13 again'),('2025-12','media__pdf-informed-student__online-december-2025-iusg-the-informed-student','15'),('2026-01','media__pdf-informed-student__online-january-2026-iusg-the-informed-student','16')]
MN='January February March April May June July August September October November December'.split()
R+=[('news-'+d,f'The Informed Student, {MN[int(d[5:])-1]} {d[:4]}',d,('2024' if d<'2024-10' else '2024-25' if d<'2025-04' else '2025' if d<'2025-10' else '2025-26'),N+f+'.pdf',f'Newsletter of student government, printed as No. {n}.'+(' No. 3, for July 2024, has not been found: the file with that name is a copy of the September issue.' if d=='2024-08' else ' The page says January 2024 by mistake.' if d=='2025-01' else ''),'news') for d,f,n in NL]
_Q={}
for l in open('sources/queue/inbox.jsonl'): j=json.loads(l); _Q[j['dest'].split('/')[-1]]=j['urls'][0]
for l in open('sources/iustug2/get.log'):
    m=re.match(r'OK \d+ (\S+) (https://\S+)',l)
    if m: _Q[m[1]]=m[2]
NEW={k:v.replace('id_/','/',1) for k,v in _Q.items()}
def text(p):
    if p.endswith('.txt'): t=open(p).read()
    elif p.endswith('.docx'): t=html.unescape(re.sub('<[^>]+>','',re.sub(r'</w:p>|<w:br/>','\n',re.sub(r'<w:tab/>',' ',zipfile.ZipFile(p).read('word/document.xml').decode()))))
    elif p.endswith('.html'):
        t=re.sub(r'(?s)<(script|style).*?</\1>','',open(p,errors='replace').read()); t=html.unescape(re.sub('<[^>]+>','',re.sub(r'(?i)<(/p|br|/h\d|/li|/div)[^>]*>','\n',t))); a=t.index('Below is a working list'); t=t[a:t.index('Senior Staff Meeting 3/18/13',a)]
    else: t=subprocess.run(['pdftotext','-layout',p,'-'],capture_output=True,text=True).stdout
    return hide(flow(re.sub(r'\.{5,}|(?: \.){4,}|…{2,}',' … ',t)),True)
if __name__=='__main__':
    O=[]
    for i,t,d,term,p,n,*g in R:
        x=text(p); b=os.path.basename(p)
        if len(x.split())<60: print('no text, left out:',i); continue
        url=IA.get(b) or SITE.get(b) or NEW.get(b) or {'b80688fffff7.html':'https://web.archive.org/web/20130904154003/http://iusa.indiana.edu/executive-report-march-2013/','mold-2019.txt':SITE.get('doc__Mold.5.1.19.pdf')}.get(b)
        O.append(dict(id='rp-'+i,title=t,date=d,term=term,note=n,text=x,url=url,cat=g[0] if g else 'reports',where=W if url else 'the IUSG SharePoint'))
    json.dump(O,open('data/reports.json','w'),ensure_ascii=False,indent=0)
    for r in O: print(r['id'],r['date'],len(r['text'].split()),'words',r['url'] and r['url'][:60])
