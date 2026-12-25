#!/usr/bin/env python3
"""Bills of 2019-20 that the Recorder's volume of acts leaves out -> data/bills-2019-20.json.
They come from the "Passed Legislation" folder of the Google Drive of Congress, kept by the Internet Archive. Most appoint or confirm people.
The volume gives other papers of that folder new numbers as Acts or Proclamations, so only the missing ones are listed here. Votes are read by hand from the minutes."""
import html,json,os,re,subprocess,sys,zipfile
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,'tools')
from iudc_hide import hide
A='Appoint a Member of Congress'; AA='Appoint Members of Congress'; R='Remove a Member of Congress for Absences'; C='Confirm '; J=C+'an Associate Justice'
B={8:(R,'2019-11-11','18-0-1'),10:(R,'2019-11-11','18-0-1'),11:(A,'2019-11-18','unanimously'),12:(A,'2019-11-18','unanimously'),
13:(A,'2019-11-11','unanimously'),14:(A,'2019-11-11','unanimously'),15:(A,'2019-11-11','unanimously'),
24:(C+'a Co-Director of Government Relations','2020-01-27','13-0-0'),25:(C+'the Director of Academic Affairs','2020-01-27','11-1-1'),26:(C+'a Co-Director of Health and Wellbeing','2020-01-27','12-0-1'),
27:(J,'2020-02-03','15-0-1'),28:(J,'2020-01-27','13-0-0'),29:('Appoint the Student Body Treasurer','2020-01-27','13-0-0'),31:(A,'2020-01-27','13-0-0'),32:(A,'2020-01-27','13-0-0'),33:(A,'2020-01-27','13-0-0'),
36:(AA,'2020-02-03','16-0-0 for each member'),39:(AA,'2020-02-10','24-0-2'),40:(AA,'2020-02-17','22-0-0'),44:(AA,'2020-02-24','unanimously'),45:(AA,'2020-03-02','unanimously'),
50:(A,'2020-03-30',None),63:(A,'2020-06-08','14-0-2'),69:(AA,'2020-06-29',None),72:(A,'2020-07-20','13-0-1'),73:(AA,'2020-07-27','12-0-2'),
75:(C+'the Chief Technology Officer','2020-07-27','15-0-3'),76:(C+'a Liaison to the Student Transportation Board','2020-07-27','15-0-3'),80:(C+'the Executive Director of Student Life','2020-08-10','16-1-2'),
82:(C+'Executive Officers','2020-08-17','13-1-9'),84:('Provide for a University Petition Site','2020-08-17','13-0-5'),87:('Allocate Seats for the 2020-21 Congress','2020-08-17','SPLIT')}
SPLIT='seat allocation passed 8-6-4; the change of the constitution to 32 seats failed 9-7-7, short of two-thirds'
def text(p):
    if p.endswith('.docx'):
        x=re.sub(r'<w:(?:tab|br)[^>]*/>',' ',zipfile.ZipFile(p).read('word/document.xml').decode()); L=[html.unescape(re.sub('<[^>]+>','',q)) for q in x.split('</w:p>')]
    else: L=subprocess.run(['pdftotext','-layout',p,'-'],capture_output=True,text=True).stdout.replace('\f','\n').split('\n')
    L=[re.sub(r'\s+',' ',re.sub('[\u200b\ufeff]','',l)).strip() for l in L]; return hide(re.sub(r'\n{3,}','\n\n','\n'.join(L)).strip(),True)
if __name__=='__main__':
    D=json.load(open('sources/gdrive/jobs-drive.json')); O=[]
    for n,(t,d,v) in B.items():
        j=next(j for j in D if re.search(rf'Passed_Legislation__(?:Bill|IUSG)_19-20-{n:02d}\.(?:docx|pdf)$',j.get('file') or '') and os.path.exists('sources/'+j['file']))
        x=text('sources/'+j['file']); assert f'19-20-{n:02d}' in x and len(x)>400,n
        O.append(dict(num=f'19-20-{n:02d}',title=t,date=d,vote=SPLIT if v=='SPLIT' else 'passed '+v if v and v[0].isdigit() else 'passed '+v if v else 'filed as passed; no minutes of that meeting were found',text=x,url=next(u for u in j['urls'] if 'web.archive.org' in u)))
    for r in O: r['stage']='enrolled'
    for n,t,d,f in(('19-20-19','Endorse Resources for Neurodiverse Students','2019-12-03','Bill_19-20-19.docx'),('IORC-0005','Reform the Bylaws','2019-10-23','IUSG_IORC_0005')):   # from the folder of pending bills
        j=next(j for j in D if 'Docket_Legislation__'+f in (j.get('file') or '') and os.path.exists('sources/'+j['file'])); O.append(dict(num=n,title=t,date=d,vote='no vote found'+('; the volume of acts has it as Proclamation 4, with the text left out' if n=='19-20-19' else ''),text=text('sources/'+j['file']),url=next(u for u in j['urls'] if 'web.archive.org' in u),stage='introduced'))
    json.dump(O,open('data/bills-2019-20.json','w'),ensure_ascii=False,indent=0); print(len(O),'bills')
