#!/usr/bin/env python3
"""Puts the Standing Rules and the Election Code into the viewer's form. Imported by tools/rebuild.py.
rules_versions(...) gives the clauses since October 2021 as dated versions, with one act record for each resolution.
old_rules(...) and codes(...) give the whole copies before that as editions, like the old constitutions (tools/old_law.py)."""
import re,json,rules as X
from old_law import join
PAPERS=json.load(open('data/rule-papers.json'))
KIND={'FALLINRES':'Fall INRES','SPRINGINRES':'Spring INRES','SUMMERINRES':'Summer INRES','CRES':'CRES'}
paper=lambda t,k,n:next(x for x in PAPERS if (x['term'],x['kind'],x['num'],x['stage'])==(t,k,n,'enrolled'))
NOFIND='No resolution or recorded motion with these words was found.'
def measures(B,bname,bpath):
    M=[]
    def add(id,k,short=None,date=None,**kw):
        s=B[k]['stages'][-1]; M.append(X.Measure(id,short or bname(k).split(' (')[0],bname(k),B[k]['title'],date or s['date'],bpath(k),s['text'],**kw))
    for n in(1,2,3,4,5): add(f'RR.21F{n}',('2021-22','Fall INRES',n),f'In. Res. {n}')
    add('RR.21F13',('2021-22','Fall INRES',13),'In. Res. 13',extra=[(2,6)])
    add('RR.22S6',('2021-22','Spring INRES',6),'In. Res. 6',extra=[(15,4)])
    add('RR.22-4',('2022-23','CRES',4),extra=[(11,3)],every=[('proclamations',''),('proclamation','')]); add('RR.22-12',('2022-23','CRES',12))
    M.append(X.Measure('RR.23-floor','Floor amendment','Floor amendment of April 3, 2023','Repeal of Rule XXI, section 6','2023-04-03',None,'Rule XXI Section 6 of the Standing Rules of the Student Body Congress is repealed',note='Offered by Mr. Wojciechowski during general discussion and agreed to 21-0-1. Known from the minutes. The minutes of April 3 call it section 5; those of April 10 repeat the entry and call it section 6, which is the section that is gone from the next copy.'))
    add('RR.24-4',('2024','CRES',4),full=True); add('RR.24-B13',('2024','CB',1013),extra=[(20,1),(20,2),(20,3),(20,4)],whole=20)
    add('RR.2425-4',('2024-25','CRES',4),every=[('Press Secretary','Congressional Press Secretary'),('Government Oversight and Reform','Oversight and Finance'),('Oversight and Reform','Oversight and Finance'),('2023-2024','2024-2025'),('2023-24','2024-25')])
    for n in(20,22,23,26,29): add(f'RR.2425-{n}',('2024-25','CRES',n))
    add('RR.2425-25',('2024-25','CRES',25),whole=20)
    add('RR.25-18',('2025','CRES',18)); add('RR.25-20',('2025','CRES',20))
    add('RR.2526-4',('2025-26','CRES',4),every=[('author','sponsor'),('coauthor','cosponsor'),('coauthors','cosponsors'),('authors','sponsors')])
    add('RR.2526-10',('2025-26','CRES',10)); add('RR.2526-18',('2025-26','CRES',18)); add('RR.26-12',('2026','CRES',12),full=True)
    return sorted(M,key=lambda m:m.date)
def rules_versions(copies,B,bname,bpath):
    """copies: the Standing Rules of October 2021 and later, as dicts with date and text"""
    M=measures(B,bname,bpath); V,U=X.history([(r['date'],r['text']) for r in copies],M,lambda d,p:NOFIND)
    # Rule XXI, section 6 came and went between two copies: its text is in the resolution
    t=paper('2022-23','CRES',12)['text']; i=t.index('6. CONSIDERATION OF CERTAIN MATTERS.'); x=t[i:t.index('\n7. PENALTIES',i)]; u='21-6.2'; assert u not in V
    V[u]=[dict(date='2022-11-07',rec='2022-11-07',act='RR.22-12',kind='added',conf='inferred',text=x.replace('MATTERS. ','MATTERS.\n',1),src=None),dict(date='2023-04-03',rec='2023-04-03',act='RR.23-floor',kind='repealed',conf='inferred',text='',src=None,why='Repealed by a floor amendment.')]
    U.setdefault('RR.22-12',[]).append(u); U.setdefault('RR.23-floor',[]).append(u)
    # C. Res. 4 of 2023 is lost, but a copy of the rules from just before it survives in the scan of the 2022-23 journal (pp. 62-76)
    M.append(X.Measure('RR.23-4','C. Res. 4 (2023)','C. Res. 4 (2023), Standing Rules of the 2023 Congress','Adopting the Standing Rules with amendments','2023-04-03',None,'',note='The first rules resolution of the 2023 Congress. Its text was not found. The minutes of April 3, 2023 say it adopted the rules of the last session with amendments, and that an amendment by Rep. Conarty was agreed to 25-0-1. What it changed is known by comparing the rules printed in the 2022-23 journal with the next copy.'))
    M.append(X.Measure('RR.2425-floor','Floor amendment','Floor amendment of November 18, 2024','Measures reported unfavorably','2024-11-18',None,'',note='Moved by Rep. Cavinder; Rep. Miller’s substitute was agreed to by voice vote. Known from the minutes, which describe the amendment but do not print it. The change in Rule XIV, clause 4 matches the description.'))
    M.append(X.Measure('RR.22M1','Summer In. Res. 1','Summer In. Res. 1 (2021-22)','Summer 2022 Committees','2022-05-23',None,'',note='Offered by Rep. Chism and adopted by voice vote on May 23, 2022, by two thirds of all members. Its text was not found. The minutes give its title, “Providing for the standing committees of Congress at the 2022 summer session”, and send nominations to the four new committees at the same meeting.'))
    def credit(u,d,act,date):
        v=next(v for v in V[u] if v['date']==d and v['kind']=='unexplained'); v.update(date=date,rec=date,act=act,kind='amended',conf='inferred'); v.pop('why',None); U.setdefault(act,[]).append(u)
    for u in('2-7','4-4','7-1','7-4','9-1'): credit(u,'2023-04-09','RR.23-4','2023-04-03')
    credit('14-4','2025-03-31','RR.2425-floor','2024-11-18')
    # Rule IX, clause 1: the resolution of October 2022 split Finance off a layout that is itself not in any copy; both wordings follow from the journal's copy
    def sub(t,*R):
        for a,b in R: assert t.count(a)==1,(t.count(a),a); t=t.replace(a,b)
        return t
    new=next(v for v in V['9-1'] if v['act']=='RR.23-4')['text']; FIN=['Appropriation of money, including but not limited to the annual budget.','IUSG financial accounts, accounting, records, revenues, and expenses.','Rescission or redirection of appropriations.','The department of the treasury.','The IU Committee for Fee Review.']; REL='to which shall be referred all measures and nominations relating to:'
    RIGHTS=['Academic instruction.','Academic tuition and fees.','Classroom facilities and computing resources.','Faculty-student or administrator-student relations.','University administration generally.','Conservation and environmental responsibility.','Student activism in relation to climate change.','The department of environmental affairs.','University climate change adaptation.','University facilities and capital planning generally.','Campus safety.','Student conduct and rights.','Government and city relations generally.','Other measures not under the jurisdiction of any other committee.']; num=lambda L,k=1:'\n'.join(f'{n}. {x}' for n,x in enumerate(L,k))
    i=new.index('1. Academic instruction.'); j=new.index('\n(b) Each standing'); mid=sub(new[:i]+num(RIGHTS)+new[j:],('\n8. Faculty-student or administrator-student relations.',''),('\n'+num(FIN,12),''),('(3) COMMITTEE ON OVERSIGHT & FINANCE','(2) COMMITTEE ON FINANCE, '+REL+'\n'+num(FIN)+'\n(3) COMMITTEE ON OVERSIGHT AND REFORM'),('STUDENT LIFE to which','STUDENT LIFE, to which'))
    pre=sub(mid,('(2) COMMITTEE ON FINANCE, '+REL+'\n'+num(FIN)+'\n(3)','(2)'),('11. Proposed contracts.','11. Proposed contracts.\n'+num(FIN,12)),('(4) COMMITTEE ON STUDENT LIFE','(3) COMMITTEE ON STUDENT LIFE'),('(5) COMMITTEE ON STUDENT RIGHTS','(4) COMMITTEE ON STUDENT RIGHTS'))
    k=next(n for n,v in enumerate(V['9-1']) if v['act']=='RR.22-4'); V['9-1'][k]['text']=mid
    V['9-1'].insert(k,dict(date='2022-05-23',rec='2022-05-23',act='RR.22M1',kind='amended',conf='inferred',text=pre,src=None,why='The text of this resolution was not found. This wording is worked out backwards from C. Res. 4 (2022-23), which names its paragraphs and items.')); U.setdefault('RR.22M1',[]).append('9-1')
    def name(u):
        if u=='app-A': return 'Appendix A'
        r,_,c=u.partition('-'); return 'Rule '+X.roman(int(r))+(f', cl. {c.split(".")[0]}'+(' (former)' if '.' in c else '') if c else '')
    vers={'rul/'+u:dict(name=name(u),v=v) for u,v in V.items()}; acts=[]
    for m in M:
        if m.id in U: acts.append(dict(id=m.id,name=m.name,short=m.short,title=m.title,date=m.date,bill=m.bill,text=m.note or '',rule=1,units=[dict(u='rul/'+u,c='inferred') for u in dict.fromkeys(U[m.id])]))
    cover={}
    for u,x in vers.items():
        err=[(f"Wording changed by the copy of {v['date']}")+', with no resolution identified' for v in x['v'] if v['kind'] in('unexplained','no longer printed') and (v.get('why') or '').startswith(NOFIND)]; cover[u]=dict(s='error' if err else 'complete',miss=[],err=err,note=[])
    return vers,acts,cover
def edition(doc,key,label,date,U,**k):
    return dict(doc=doc,key=key,label=label,date=date,src=None,units=[dict(id=f'{doc}@{key}/{a}',h=h,t=t.strip(),prev=None) for a,h,t in U],**k)
def marks(u,by):
    if by: u['by']=[dict(n=n,id=i) for n,i in by]
def old_rules(copies,first,B,bname,bpath):
    """the rules of the 2020-21 Congress: as adopted (first), and the three copies found"""
    k=lambda s,n:('2020-21',s+' INRES',n); one=lambda s,n:(f'{s} In. Res. {n}',bpath(k(s,n)))
    def ms(s,ns,extra={}):
        o=[]
        for n in ns:
            x=B[k(s,n)]['stages'][-1]; m=X.Measure(n,None,None,None,x['date'],None,x['text']); m.refs=set(extra.get(n,()))
            for p,q,r in re.findall(r'(?i)PART ([IVX]+),(?: SECTION\s+([A-F]),)? (?:RULE|SECTION) (\d+)',re.sub(r'\s+',' ',x['text'])): m.refs.add(f'{X.rn(p)}-{(q or "").upper()}{r}')
            m.rules=set(); o.append(m)
        return o
    c=copies; S='https://iustudentgovernment.indiana.edu/records/archives.html'
    E=[edition('rul','2020a','Rules as adopted on October 26, 2020','2020-10-26',X.parts(first),by=[dict(n=one('Fall',1)[0],id=one('Fall',1)[1])],until='2020-12-14',note='The first Standing Rules of the 2020-21 Congress, as printed in the resolution that adopted them.'),
     edition('rul','2020b','Rules as amended to December 15, 2020','2020-12-15',X.parts(c[0]['text']),by=[dict(n=a,id=b) for a,b in(one('Fall',7),one('Fall',28),one('Fall',29))],until='2021-04-19',note='The copy filed with the fall session of 2020. Congress adopted three amendments to the rules that session.'),
     edition('rul','2021a','Rules as amended to April 19, 2021','2021-04-19',X.parts(c[1]['text']),by=[],until='2021-08-10',note='The spring session of 2021 changed the rules five times: C. In. Res. 1 (January 25), 5 (February 8), 10 (March 1), 20 and 23 (April 19). The texts of these resolutions have not been found, so the changes cannot be divided among them.'),
     edition('rul','2021b','Rules as amended to August 10, 2021','2021-08-10',X.parts(c[2]['text']),by=[dict(n=one('Summer',2)[0],id=one('Summer',2)[1])],until='2021-10-04',note='The last rules in Parts. The next Congress wrote new ones, in Rules, on October 4, 2021.')]
    for p,e,M in zip([None]+E,E,(None,ms('Fall',(7,28,29)),[],ms('Summer',(2,)))):
        if not p: continue
        join(p,e); P={q['id']:q for q in p['units']}
        for u in e['units']:
            q=P.get(u['prev']); key=u['id'].split('/')[1]
            if q and X.bare(q['t'])==X.bare(u['t']): continue
            J=X.attribute(key,q['t'] if q else '',u['t'],M); own={z[3] for z in J if z[0] and z[3]}
            marks(u,[one('Summer' if e['key']=='2021b' else 'Fall',m.id) for m in sorted(own,key=lambda m:m.id)])
    return E
def pec(t):
    """the Procedural Election Code printed in IUSG.19-20-5: (before, after)"""
    t=t[t.index('TITLE I: Executor',t.index('TITLE I: Executor')+20):]
    was=re.sub(r'\[-|-\]','',re.sub(r'\{\+.*?\+\}','',t,flags=re.S)); now=re.sub(r'\{\+|\+\}','',re.sub(r'\[-.*?-\]','',t,flags=re.S)); o=[]
    for x in(was,now):
        L=[]
        for l in x.split('\n'):
            l=re.sub(r'\s+',' ',l).strip(); m=re.match(r'Section ?\(?(\d{3})\)? ?:? ?(.*)$',l)
            if not l: continue
            if m:
                h,r=m[2],''; q=re.match(r'(.{8,80}?)\. (?=[A-Z])(.*)$',h)
                if q: h,r=q[1],q[2]
                elif len(h)>130: h,r=h[:h.index(' Each ')],h[h.index(' Each ')+1:]
                L.append(f'Section {m[1]}: {h}'); L+=[r] if r else []
            else: L.append(l)
        o.append('\n'.join(['The Procedural Election Code']+L))
    return o
def codes(C,B,bpath):
    """every election code found, 1990 to 2021. C: the copies up to 2010, from tools/rebuild.py"""
    A5,A9,A20=(B[('2019-20','ACT',n)]['stages'][-1]['text'] for n in(5,9,20)); was,now=pec(A5); act=lambda t,n:dict(n=f'Act {t[2:]}-{n}',id=bpath((t,'ACT',n)))
    plain=re.sub(r'\{\+|\+\}','',A9); apr=now
    for n in(212,109):
        x=plain[plain.index(f'Section {n} of the'):]; new=x[x.index('To the following:')+17:].strip().split('\n')[0]; apr=re.sub(rf'(?m)(^Section {n}: .*\n)[^\n]+',lambda m:m[1]+new,apr); assert new in apr
    y=re.sub(r'\{\+|\+\}','',A20); two=lambda s:next(l for l in y[y.index(s):].split('\n')[1:] if l.strip()).strip(); aug=apr
    for n,s in((202,'Section 202: Filing'),(502,'Section 502: Improper')): aug=re.sub(rf'(?s)(\nSection {n}: .*?)(?=\nSection {n+1}:)',lambda m:m[1]+'\n'+two(s),aug)
    aug=aug.replace('\nSection 503: ','\nSection 503: Improper Use of Phone Numbers\n'+two('Section (503)')+'\nSection 503: ',1)
    U=X.code(aug); left=[(re.sub(r'^4','2',k) if k[0]=='4' else re.sub(r'^2','1',k),h,t) for k,h,t in U if k.split('-')[0] in('2','4')]
    ren=lambda s,a,b:re.sub(rf'(?<=\b){a}(?=\d\d\b)',b,s); left=[(ren(k,'2','1') if k[0]=='1' else ren(k,'4','2'),re.sub('^Title II','Title I',h) if h.startswith('Title II.') else re.sub('^Title IV','Title II',h) if h.startswith('Title IV.') else h.replace('§ 2','§ 1',1) if k[0]=='1' else h.replace('§ 4','§ 2',1),t) for k,h,t in left]
    K={'1990-02-20':('1990','arc-g732dv43k','Resolution 90-2-9'),'1991-02-19':('1991','arc-2f75rw422','Resolution 91-2-3'),'1992-02-25':('1992','arc-fq978g002','Resolution 92-2-12'),'1993-02-04':('1993a','arc-gh93hj37d','Resolution 93-1-6'),'1993-12-09':('1993b','arc-7m01c5198','Resolution 93-10-2'),'1998-10-15':('1998','arc-mp48sz91q','Resolution 98-10-3'),'1999-10-14':('1999','arc-qn59qp90q','Resolution 99-10-8'),'2009-02-11':('2009',bpath(('2008-09','ACT',5)),'Act 08-09-5'),'2010-02-02':('2010',None,None),'2014-04-04':('2014',None,None),'2015-03-10':('2015',None,None),'2015-12-01':('2016',None,None)}
    E=[]
    for c in C:
        k,i,n=K[c['date']]; E.append(edition('cod',k,{'2009':'Election Code of 2009','2010':'Election Code of 2010'}.get(k,c['label']),c['date'],X.code(c['text'],k=='2010'),by=[dict(n=n,id=i)] if i else [],note=c['how'][0].upper()+c['how'][1:]+'.',scan=k not in('2009','2014','2015','2016'),**(dict(links=[[c['label'],c['url']]]) if c.get('url') else {})))
    E+=[edition('cod','2019','Procedural Election Code of February 2019','2019-02-05',X.code(was),by=[],note='The date is printed on the code. This wording comes from the act that amended it in 2020, which shows the old text as well as the new. No copy from between December 2015 and 2019 has been found, so it is not known when this code replaced the one of the 2016 election.'),
     edition('cod','2020a','Procedural Election Code as amended in February 2020','2020-02-17',X.code(now),by=[act('2019-20',5)],note='The act prints the whole code. Congress passed it 22-0-0 on February 17, 2020.'),
     edition('cod','2020b','Procedural Election Code as amended in spring 2020','2020-04-27',X.code(apr),by=[act('2019-20',9)],note='Put together from the code of February 2020 and the act that amended sections 109 and 212. Congress passed the act on March 2, 2020. The date shown is the one that the bylaws credits print, April 27, 2020. A copy from the old IUSG website, dated February 17, 2020, has the same text apart from a few words.'),
     edition('cod','2020c','Procedural Election Code as amended in August 2020','2020-08-17',U,by=[act('2019-20',20)],note='Put together from the earlier text and the act that amended it. The act adds a second section 503 and does not renumber the old one.'),
     edition('cod','2021','Unincorporated Election Provisions','2021-02-23',left,by=[act('2020-21',10),act('2020-21',11)],note='What was left after the Election Reform Act of 2021 moved the rest into Title 3 of the Bylaws: the old Titles II and IV, renumbered. Put together from the code of August 2020 and the acts. It became an appendix of the Bylaws, and IUSG.21-22-4 repealed it on January 1, 2022.')]
    for a,b in zip(E,E[1:]+[None]): a['until']=b['date'] if b else '2022-01-01'
    
    for e in E:
        if e['key'] in('2010','2016'): e['until']=None
        if e['key']=='2016': e['end']='By January 17, 2017 it had been split in two. The rules on the Election Commission stayed in Appendix A of the Bylaws, and the rules on candidates and campaigns moved to a separate Procedural Election Code. The oldest copy of that code is from February 2019. A resolution of February 14, 2017 (16-17-36) let voters choose only one executive ticket.'
    SEC={303:'09-10-19',402:'09-10-20',501:'09-10-21',510:'09-10-22',511:'09-10-22',512:'09-10-23',513:'09-10-24',603:'09-10-25',**{n:'09-10-26' for n in(102,106,201,403,502,508,604,701,702)}}
    ARC={'09-10-19':'p2677d86p','09-10-20':'ms35tv79p','09-10-21':'k643bm81g','09-10-22':'rn301k82j','09-10-23':'1r66jm76t','09-10-24':'7m01c507g','09-10-25':'8049gq53q','09-10-26':'8k71p3168'}
    for p,e in zip([None]+E,E):
        join(p,e); P={x['id']:x for x in p['units']} if p else {}
        for u in e['units']:
            x=P.get(u['prev']); m=re.search(r'§ (\d+)',u['h'])
            if e['key']=='2010' and m and int(m[1]) in SEC: n=SEC[int(m[1])]; marks(u,[('Resolution '+n,'arc-'+ARC[n])])
            elif not(x and X.bare(x['t'])==X.bare(u['t'])): marks(u,[(b['n'],b['id']) for b in e['by']])
    return E
