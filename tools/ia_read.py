#!/usr/bin/env python3
"""Bylaws, election codes and resolutions of 2014 to 2017 from the old IUSA website, as kept by the Internet Archive.
sources/ia (list.json, files/, text/ from pdftotext, ocr/ from tesseract) -> data/ia.json. Run by hand; with -v it prints an outline."""
import json,re,os,sys,subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import gdoc_text
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); I='sources/ia/'
URL={x['name'].lower():f"https://web.archive.org/web/{x['ts']}/{x['url'].replace(' ','%20')}" for x in json.load(open(I+'list.json'))}
ROM=dict(I=1,V=5,X=10)
def rn(s): return sum(-ROM[a] if ROM.get(b,0)>ROM[a] else ROM[a] for a,b in zip(s,s[1:]+' '))
HEAD=re.compile(r'(?:Article|ARTICLE) [IVX]+\. |Section [A-M]\. |APPENDIX [A-C]\b|Appendix [A-C]\b|TITLE [IVX]+: |Title [IVX]+: |Section \d{3,4}: ')
def clean(t):
    t=re.sub(r'-?[\u00ad•]+[‐-]|\u00ad‐|-[\u00ad\u2022]\u2010','-',t.replace('\u200b','').replace('\ufeff','').replace('\f','\n')); t=re.sub(r'(?<=\w)-(?:-|\W?‐|\W{1,3}-)(?=\w)|-\W?‐','-',t)
    t=re.sub(r'(?<=[.:;]) (?=[a-k] ?\t)','\n',t)   # two items on one line of the Word file
    return [re.sub(r'^(?i:bylaws )(?=APPENDIX [A-C]\b)','',re.sub(r'\s+',' ',l).strip()) for l in t.split('\n')]
def lines(L):
    """undo the line wrapping: one line for each heading, item or paragraph"""
    o=[]; last=''; gap=False
    for l in L:
        if not l or re.fullmatch(r'\d{1,3}|[\W_]+',l): gap=True; continue
        for l in re.split(r' (?=Section \d{3,4}: [A-Z])',l) if re.match(r'(TITLE|Title) [IVX]+: ',l) else [l]:
            m=re.match(r'(\d{1,2}|[a-z]|[ivx]{2,4})[.)]? (?=[A-Z“"(])',l); p=o[-1] if o else ''
            item=bool(m) and (not m[1].isalpha() or len(m[1])>1 or (m[1]=='a' and re.search(r'[:.;]$',p) is not None) or (m[1]!='a' and ord(m[1])==ord(last or 'z')+1) or m[1]=='i')
            if item and m[1].isalpha() and len(m[1])==1: last=m[1]
            short=len(p)<70 and not re.search(r'[.,;:]$',p) and re.match(r'\d{1,2} [A-Z]',p) and l[:1].isupper()
            if not o or HEAD.match(l) or item or l.startswith('● ') or HEAD.match(p) and not(len(p)<120 and l[0].islower()) or short or gap and re.search(r'[.:;]$',p) and l[0].isupper(): o.append(l)
            else: o[-1]+=('' if re.search(r'[a-z]-$',p) and l[0].islower() else ' ')+l
            gap=False
    return o
GD='https://web.archive.org/web/20200530002935/https://docs.google.com/document/d/1_KqZKhTr5nCj-JXH22WZqo8rUHuBh0Rgad3PTUTyTCM/preview?usp=embed_googleplus'
def paras(L):
    """a Google Doc: every line is a paragraph, except where a long one was broken by hand"""
    o=[]
    for l in L:
        if not l: continue
        if o and len(o[-1])>90 and not re.search(r'[.:;)”]$',o[-1]) and not HEAD.match(l): o[-1]+=' '+l
        else: o.append(l)
    return o
S20='sources/iustug2/files/about__IUSG-Bylaws-Appendix-as-of-Aug.-17_-2020.pdf'
def body(f):
    if f==S20:   # the bylaws alone: the rest of the file is the election code of August 17, 2020
        t=subprocess.run(['pdftotext','-layout',f,'-'],capture_output=True,text=True).stdout; return t[:t.index('THE PROCEDURAL ELECTION CODE OF THE IUSG ELECTION')]
    if f=='bylaws-2017.html': return gdoc_text.text('sources/gdrive/docs/'+f)[0].replace('\x0b','\n')
    return open(f'{I}text/{f}.txt',newline='\n').read().replace('\r',' ')   # one PDF has a carriage return between words
def bylaws(f):
    L=[re.sub(r'^Section ([A-M]): ',r'Section \1. ',l) for l in clean(body(f))]; s=[i for i,l in enumerate(L) if re.match(r'Article I\. Congressional Meetings$',l)][-1]; L=(paras if f.endswith('.html') else lines)(L[s:]); U=[]; app=None; _=0
    for l in L:
        a=re.match(r'Article ([IVX]+)\. ?(.*)$',l); c=re.match(r'(?:APPENDIX|Appendix) ([A-C])\b[.:]? ?(.*)$',l); t=re.match(r'(?i:title) ([IVX]+): ?(.*)$',l); s=re.match(r'Section ([A-M])\. ?(.*)$',l)
        if c and c[1]!=app: app=c[1]; U.append([f'app-{app}',f'Appendix {app}. {c[2].strip()}'.rstrip('. '),[]])
        elif U and U[-1][0]==f'app-{app}' and not U[-1][2] and l.isupper(): U[-1][1]+=('' if U[-1][1][-1]==' ' else '. ' if U[-1][1]==f'Appendix {app}' else ' ')+re.sub(r' ?PROPOSED( [\d/]+)?$','',l).title().replace('Iusa','IUSA')
        elif re.fullmatch(r'(PROPOSED |REVISED )?[\d/]{6,10}|CODE OUTLINE',l): pass
        elif a and not app: U.append([str(rn(a[1])),f'Article {rn(a[1])}. {a[2]}'.rstrip('. '),[]])
        elif t and app:
            k=f'app-{app}-{rn(t[1])}'; U[:]=[u for u in U if u[0]!=k]; U.append([k,f'Title {rn(t[1])}. {t[2]}'.rstrip('. '),[]])   # the second time a title comes up, the outline at the front is dropped
        elif s and not app: k=f"{U[-1][0].split('-')[0]}-{s[1]}"; k+='2'*(k in[u[0] for u in U]); U.append([k,f'Section {s[1]}. {s[2]}'.rstrip('. '),[]])
        elif U: U[-1][2].append(l)
    for u in U:   # headings that the PDF breaks over two lines, and the name of an appendix
        if u[2] and re.fullmatch('Entities|Conduct|Appointments|THE IUSA ELECTION CODE',u[2][0]): u[1]+='. The IUSA Election Code' if u[2][0].isupper() else ' '+u[2][0]; u[2]=u[2][1:]
        if u[0]=='10' and u[2] and u[2][0].startswith('Appointments The '): u[1]+=' Appointments'; u[2][0]=u[2][0][13:]
        if u[0]=='app-A' and u[2] and u[2][0].startswith('THE IUSA ELECTION CODE '): u[1]+='. The IUSA Election Code'; u[2][0]=u[2][0][23:]
        if u[0][:4]=='app-': u[1]=re.sub(r' ?REVISED [\d/]+$','',u[1],flags=re.I); q=u[1].split('. ',1); u[1]='. '.join([q[0],q[1].title().replace('Iusa','IUSA')]) if len(q)>1 and q[1].isupper() else u[1]
        u[1]=re.sub(r'(?<=[\w,] )(And|Of|The)(?= )',lambda m:m[0].lower(),u[1])
    return [(k,h,t) for k,h,t in U]
def code(L):
    o=[]; seen={}
    for l in L:
        t=re.match(r'(?i:title) ([IVX]+): ?(.*)$',l); s=re.match(r'Section (\d{3,4}): ?(.*)$',l)
        if t: o.append(f"Title {t[1]}: {t[2].strip(' .')}")
        elif s:
            h,q,r=s[2].partition('. ') if '. ' in s[2] and len(s[2])>95 else (s[2],'',''); o.append(f"Section {s[1]}: {h.strip(' .')}"); o+=[r] if r else []
        else: o.append(l)
    n=max(i for i,l in enumerate(o) if l.startswith('Title I: ')); return o[n:]
def main():
    B='IUSA website, kept by the Internet Archive'
    E=[dict(key='2014',label='Bylaws posted in April 2014',date='2014-04-04',file='IUSA-bylaws-Apr-4-2014.docx',note='The date is in the file’s name. The heading still says “Proposed 1/12/2013”. We hold no vote on this text.'),
       dict(key='2015',label='Bylaws of August 2015',date='2015-08-20',file='iusabylaws-2015.pdf',note='The heading says “Proposed 8/20/15”. It was on the official site by December 2015. We hold no vote on the whole text, but it has the changes that resolutions 14-15-12 (office hours) and 14-15-13 (three sponsors) made in fall 2014.'),
       dict(key='2016',label='Bylaws of April 2016',date='2016-04-12',file='iusabylaws-2016.pdf',note='The heading says “Proposed 4/12/16”. It was on the official site by December 2016. We hold no vote on this text.')]
    E.append(dict(key='2017',label='Bylaws of early 2017',date='2017-02-28',file='bylaws-2017.html',note='The heading says “Revised 1/17/2017”, but the copy already has the changes that Congress made on February 21 and 28, 2017, to vetoes (16-17-39) and to how justices are chosen (16-17-40). The second differs from the resolution on file, which leaves the makeup of the committee more open. The campaign rules had moved to a separate Procedural Election Code, which is not in it.'))
    E.append(dict(key='2020',label='Bylaws of summer 2020',date='2020-04-27',file=S20,note='The first page says “Last amended April 27, 2020, restyled June 30, 2020”. The website posted it together with the election code of August 17, 2020. These are the last bylaws in the old form, before the acts of November and December 2020 reorganized them. Some section letters are out of order in the original.'))
    for e in E: e['units']=bylaws(e['file']); e['url']='https://web.archive.org/web/20240616025218/https://iustudentgovernment.indiana.edu/about/IUSG-Bylaws-Appendix-as-of-Aug.-17,-2020.pdf' if e['file']==S20 else URL.get(e['file'].lower()) or GD; e['src']=B
    C=[]
    t=clean(body('IUSA-bylaws-Apr-4-2014.docx')); a=next(i for i,l in enumerate(t) if re.match('APPENDIX A',l)); b=next(i for i,l in enumerate(t) if i>a and re.match(r'APPENDIX B',l))
    for key,date,label,L,f,how in(('2014','2014-04-04','Election Code posted in April 2014',t[a:b],'IUSA-bylaws-Apr-4-2014.docx','Appendix A of the bylaws posted in April 2014; the date is in the file’s name'),
      ('2015','2015-03-10','Election Code of the 2015 election',clean(body('election-bylaws-2015.pdf')),'election-bylaws-2015.pdf','the date the file was made; its heading still says “Proposed 1/12/2013”'),
      ('2016','2015-12-01','Election Code of the 2016 election',clean(body('election-bylaws-2016.pdf')),'election-bylaws-2016.pdf','the heading says “Proposed 12/01/2015”')):
        C.append(dict(key=key,date=date,label=label,how=how,url=URL[f.lower()],text='\n'.join([label]+code(lines(L)))))
    R=[]; mon={m:i+1 for i,m in enumerate('January February March April May June July August September October November December'.split())}
    day=lambda s:(lambda m:f'{int(m[3])%100+2000}-{int(m[1]):02d}-{int(m[2]):02d}' if m and int(m[1])<13 else (lambda w:f'{w[3]}-{mon[w[1]]:02d}-{int(w[2]):02d}' if w and w[1] in mon else (lambda e:f'{e[3]}-{int(e[2]):02d}-{int(e[1]):02d}' if e else None)(re.search(r'(\d\d)/(\d\d)/(\d{4})',s)))(re.search(r'([A-Z][a-z]+) (\d{1,2})\W{0,3} ?(20\d\d)',s)))(re.search(r'(\d{1,2})/(\d{1,2})/(\d{2,4})',s))
    for f in sorted(os.listdir(I+'files'),key=str.lower):
        m=re.search(r'(1[46]-1[57])-(\d\d)\b',f)
        if not m or not f.lower().startswith('congressional'): continue
        scan=m[1]=='14-15'; t=open(I+('ocr/'+f[:-4]+'.txt' if scan else 'text/'+f+'.txt')).read(); L=[l for l in clean(t)]
        s=next((i for i,l in enumerate(L) if re.search(r"(?i)(president.?s approval|student body president( date)?$|^_{4,})",l)),len(L)); 
        while scan and s and len(re.findall(r'[A-Za-z]{4,}',L[s-1]))<3 and L[s-1][-1:] not in '.”': s-=1   # what the reader made of the signatures
        o=[]
        for l in L[:s]:
            if not l or re.fullmatch(r'[\W_\d]{1,4}',l): continue
            new=re.match(r'(?i)(whereas|therefore|let it|be it|further|sponsor|co-?sponsor|filed|considered|passed by|yes:|section \d|resolution to|resolution supp|respectfully|article [IVX]|executive veto|7\. |\*)',l)
            if o and not new and not re.match(r'CONGRESS\w* RES\w+ NO\S* \S+$',o[-1],re.I): o[-1]+=' '+l
            else: o.append(l)
        if scan: o[-1]=re.sub(r'(?<=[.”“]) [^.”“]{1,30}$','',o[-1])   # what is left of the signature
        x=re.sub(r'\s+',' ',' '.join(o)); c=re.search(r'(?i)considered(?: on)?\W*(.{0,45})',x); fd=re.search(r'(?i)filed(?: on)?\W*(.{0,30})',x)
        T=re.sub(r'(?i)^.*?14-15-\d\d-|^.*?16-17-\d\d-?|\.pdf$','',f).replace('-',' ').strip(); R.append(dict(term='20'+m[1],num=m[1]+'-'+m[2],date=day(c[1]) if c else None,filed=day(fd[1]) if fd else None,title=T,text='\n'.join(o),scan=scan,url=URL[f.lower()]))
    # read by eye: titles as printed (the file names shorten them) and outcomes that are written on the paper. Blank forms say nothing about the outcome.
    TT={'14-15-03':'Appoint Ifeoma O’Gonuwe (numbered 14-15-04 on the page)','14-15-11':'Support the Designation of Gender-Neutral Restrooms on Single-Gender Floors','14-15-12':'Reform the Bylaws Relating to Office Hours','14-15-13':'Reform the Bylaws on How Resolutions Reach the Floor','14-15-23':'Support the Fossil Fuel Divestment and Carbon Neutrality Resolution','14-15-26':'Support the Expansion of Student Self-Defense Training','14-15-28':'Support the Use of Recycled Paper for Printers','14-15-21':'Make Double-Sided Printing the Default Setting','16-17-19':'Support the Creation of a Consolidated Language Resource Center for International Students','16-17-31':'Publish Congressional Legislation on the IUSA Website','16-17-32':'Live Stream and Archive All General Assembly Meetings','16-17-33':'Place Response Posters in the Locations EVROPA Posters Were Found','16-17-34':'Add an Early Voting Location to the Bloomington Campus','16-17-35':'Remove and Add New Congress Members','16-17-36':'Update the Election Code, First Past the Post','16-17-37':'Update the Election Code, Straight Ticket Voting','16-17-38':'Appoint Election Commissioners','16-17-39':'Update the IUSA Bylaws (Executive Veto)','16-17-40':'Update the IUSA Bylaws (Supreme Court Selection)'}
    DD={'16-17-19':'33-0','16-17-36':'26-3-4','16-17-38':'Passed September 26, 2016; unanimously overturned February 21, 2017','14-15-21':'Passed unanimously','14-15-23':'6-0 in the Education Committee'}
    low=lambda s:re.sub(r'\b(To|A|An|The|Of|On|For|And|As|From|In|More|Default)\b',lambda m:m[0].lower() if m[0] not in('More','Default') else m[0],re.sub(r"[A-Za-z']+",lambda m:m[0].capitalize(),s))
    for r in R:
        t=TT.get(r['num']) or low(re.sub(r'(?i)^resolution to ','',r['title'])); r['title']=re.sub(r'\bIusa\b','IUSA',re.sub(r'\bIu\b','IU',re.sub(r'\bId\b','ID',t))); r['title']=r['title'][0].upper()+r['title'][1:]; v=DD.get(r['num'])
        if r['num'][:5]=='14-15': v=(v+'; s' if v else 'S')+'igned by the Student Body President on November 21, 2014'+('' if v else '; the vote is not written on it'); r['passed']=True   # all 26 scans carry the signature
        else:
            r['passed']=r['num'] not in('16-17-35',)
            if not v and r['passed']: v='Passed; the paper has PASS in bold'
            if r['num']=='16-17-37': v+=', with 2 abstentions'
        r['vote']=v
        if r['num']=='16-17-38': r['date']='2016-09-26'
    json.dump(dict(editions=E,codes=C,papers=R),open('data/ia.json','w'),ensure_ascii=False,indent=0); assert all(len(e['units'])>(40 if e['key']=='2020' else 60) for e in E) and len(R)==37
    if '-v' in sys.argv:
        for e in E:
            print('=====',e['label'],len(e['units']))
            for k,h,t in e['units']: print('  ',k,'|',h[:70],'|',len(' '.join(t).split()),'|',len(t))
        for c in C: print('=====',c['label'],len(c['text'].split()),'words',len(re.findall(r'(?m)^Section \d+:',c['text'])),'sections')
        for r in R: print(r['num'],r['filed'],r['date'],r['vote'],'|',r['title'],'|',len(r['text'].split()))
if __name__=='__main__': main()
