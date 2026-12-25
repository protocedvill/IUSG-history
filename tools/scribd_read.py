#!/usr/bin/env python3
"""Papers of 2008 to 2011 that IUSA posted on Scribd (scribd.com/user/23549208/iustudents), read in a browser on December 24, 2026.
sources/scribd/*.txt -> data/scribd.json (one edition of the bylaws, minutes, resolutions). Only papers missing from the other archives were read. With -v it prints an outline."""
import json,re,os,sys,glob
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P={os.path.basename(f).split('-')[0]:f for f in glob.glob('sources/scribd/*.txt')}
def url(i): return 'https://www.scribd.com/document/'+i
ROM=dict(I=1,V=5,X=10)
def rn(s): return sum(-ROM[a] if ROM.get(b,0)>ROM[a] else ROM[a] for a,b in zip(s,s[1:]+' '))
def raw(i): return [re.sub(r'\s+',' ',l).strip() for l in open(P[i]).read().replace('\na) Health and Safety shall','\na)\nHealth and Safety shall').split('\n')]
HEAD=re.compile(r'(Article|ARTICLE) [IVX]+[.:] |Section ([A-L]\. |\d{1,4}: )|TITLE [IVX]+: |BYLAWS APPENDIX|THE IUSA |ADOPTED |Preamble:|\d{1,2}\. [A-Z][^.;]{2,60}$')
MARK=re.compile(r'(?:[a-z]|[ivx]{1,4}|\d{1,2})[.)]$')
def paras(L):
    """a list marker stands on a line of its own, and wrapped lines run to about 115 characters"""
    o=[]; mark=None; last=''
    for l in L:
        if not l: continue
        if MARK.match(l): mark=l; continue
        if mark: o.append(mark+' '+l); mark=None
        elif not o or HEAD.match(l) or HEAD.match(last) and not last.startswith(('Preamble',)) and not re.match(r'[.a-z]',l) or re.search(r'[.:;”)]$',last) and len(last)<88 and not l[0].islower(): o.append(l)
        else: o[-1]+=('' if l[0] in '.,' else ('' if re.search(r'[a-z]-$',o[-1]) else ' '))+l
        last=l
    return o
def bylaws(i):
    L=raw(i); L=paras(L[next(n for n,l in enumerate(L) if l=='Article I. Student Body Congress'):]); U=[]; app=None; seen=set()
    for l in L:
        a=re.match(r'(?:Article|ARTICLE) ([IVX]+)[.:] (.*)$',l); s=re.match(r'Section ([A-L])\. (.*)$',l); t=re.match(r'TITLE ([IVX]+): (.*)$',l); p=re.match(r'BYLAWS APPENDIX ([AB])$',l)
        if p: app=p[1]; U.append([f'app-{app}',f'Appendix {app}. '+{'A':'The IUSA Election Code','B':'The IUSA Funding Board'}[app],[]])
        elif l.startswith('THE IUSA ') and app and not U[-1][2]: pass
        elif a and not app:
            n=rn(a[1]); k=n+1 if n in seen else n; seen.add(n); U.append([str(k),f'Article {n}'+(' (the second with this number)' if k!=n else '')+f'. {a[2]}',[]])
        elif a: U.append([f'app-{app}-{rn(a[1])}',f'Article {rn(a[1])}. {a[2]}',[]])
        elif t: U.append([f'app-{app}-{rn(t[1])}',f'Title {rn(t[1])}. {t[2]}',[]])
        elif s and not app: U.append([f"{U[-1][0].split('-')[0]}-{s[1]}",f'Section {s[1]}. {s[2]}',[]])
        else: U[-1][2].append(l)
    return U
def minutes(i):
    o=[]; mark=None; last=''
    for l in raw(i):
        if not l: continue
        if re.match(r'(?:[a-z]|[ivxIVX]{1,5}|\d{1,2})\.$',l): mark=l; continue
        if mark: o.append(mark+' '+l); mark=None
        elif o and (l[0].islower() and len(o[-1])>60 or len(last)>(83 if i=='30214450' else 75) and not re.match(r'(Resolution|Question|Attendance|[-*]|[A-Z][\w ]{2,40} ?[-–—:])',l)): o[-1]+=' '+l
        else: o.append(l)
        last=l
    return '\n'.join(o)
def paper(i,budget=False):
    o=[]
    for l in raw(i):
        if not l or re.fullmatch(r'\d{1,2}',l): continue
        table=budget and any(x=='Office Budget' for x in o)
        if o and not table and not re.match(r'(WHEREAS|THERE?FORE|RESOLUTION TO|Resolution to|Sponsor|Co-?[Ss]ponsor|Filed|CONGRESS|\[|Mr\.|Ms\.|Office Budget)',l) and not(o[-1].endswith(':') and 'THER' not in o[-1]): o[-1]+=('' if l[0] in ',.' else ' ')+l
        else: o.append(l)
    return '\n'.join(o)
def main():
    E=dict(key='2010',label='Bylaws of April 2010',date='2010-04-13',url=url('30189245'),units=bylaws('30189245'),note='Adopted unanimously by Resolution 10-11-02, which says the bylaws had last been updated in 2006. No copy of the 2006 text has been found. Two articles in a row are numbered 17.')
    M=[dict(date=d,url=url(i),text=minutes(i)) for i,d in(('30525299','2009-03-10'),('30525300','2009-03-24'),('30526248','2010-02-02'),('30526249','2010-02-16'),('30526251','2010-03-02'),('30526253','2010-03-30'),('30214450','2010-04-13'))]
    R=[dict(id=i,term=t,num=n,title=h,date=d,vote=v,url=url(i),text=paper(i,i=='38804701')) for i,t,n,h,d,v in(
      ('30144648','2010-11','10-11-01','Appoint Associate Justices of the Student Body Supreme Court','2010-04-13','Passed unanimously'),
      ('30145171','2010-11','10-11-02','Amend the IUSA Bylaws','2010-04-13','Passed unanimously'),
      ('38804701','2010-11','10-11-08','Amend the 2010-2011 Operating Budget','2010-09-21','31-1'))]
    assert len(E['units'])>80 and len({u[0] for u in E['units']})==len(E['units'])
    json.dump(dict(editions=[E],minutes=M,papers=R),open('data/scribd.json','w'),ensure_ascii=False,indent=0)
    if '-v' in sys.argv:
        for k,h,t in E['units']: print(k,'|',h[:80],'|',len(' '.join(t).split()),'|',len(t),'|',(t[0][:60] if t else ''))
        for x in M: print('##',x['date'],len(x['text'].split()),x['text'][-260:].replace('\n',' / '))
        for r in R: print('##',r['num'],r['text'][-330:].replace('\n',' / '))
if __name__=='__main__': main()
