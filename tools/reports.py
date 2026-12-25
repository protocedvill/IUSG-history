#!/usr/bin/env python3
"""Reports and public statements of IUSA and IUSG -> data/reports.json. tools/modern_minutes.py puts them in viewer/archive.js.
Dates are the ones printed on the papers; where a paper has only a year or a month, the note says so."""
import html,json,os,re,subprocess,sys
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
def text(p):
    if p.endswith('.txt'): t=open(p).read()
    elif p.endswith('.html'):
        t=re.sub(r'(?s)<(script|style).*?</\1>','',open(p,errors='replace').read()); t=html.unescape(re.sub('<[^>]+>','',re.sub(r'(?i)<(/p|br|/h\d|/li|/div)[^>]*>','\n',t))); a=t.index('Below is a working list'); t=t[a:t.index('Senior Staff Meeting 3/18/13',a)]
    else: t=subprocess.run(['pdftotext','-layout',p,'-'],capture_output=True,text=True).stdout
    return hide(flow(re.sub(r'\.{5,}|(?: \.){4,}|…{2,}',' … ',t)),True)
if __name__=='__main__':
    O=[]
    for i,t,d,term,p,n in R:
        x=text(p); b=os.path.basename(p)
        if len(x.split())<60: print('no text, left out:',i); continue
        url=IA.get(b) or SITE.get(b) or {'b80688fffff7.html':'https://web.archive.org/web/20130904154003/http://iusa.indiana.edu/executive-report-march-2013/','mold-2019.txt':SITE.get('doc__Mold.5.1.19.pdf')}.get(b)
        O.append(dict(id='rp-'+i,title=t,date=d,term=term,note=n,text=x,url=url,where=W if url else 'the IUSG SharePoint'))
    json.dump(O,open('data/reports.json','w'),ensure_ascii=False,indent=0)
    for r in O: print(r['id'],r['date'],len(r['text'].split()),'words',r['url'] and r['url'][:60])
