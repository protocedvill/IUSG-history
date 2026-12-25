#!/usr/bin/env python3
"""A download queue for the Internet Archive. One file at a time, so that the Archive is not flooded.
  ia_queue.py add LIST.json     add files: [{"dest":"dir/name.pdf","urls":[...],"prio":1}], dest is under sources/
  ia_queue.py run               work through the queue; stop it at any time, a new run carries on, also inside a half-loaded file
  ia_queue.py status [-v]       what is done, waiting and not found
  ia_queue.py retry             put the failed files back
Adding is safe while it runs. Everything it keeps is in sources/queue."""
import fcntl,json,os,subprocess,sys,time
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); Q='sources/queue/'; os.makedirs(Q,exist_ok=True); IN,ST,LOG=Q+'inbox.jsonl',Q+'state.json',Q+'log.txt'
GAP=5; TRIES=5
def state(): return json.load(open(ST)) if os.path.exists(ST) else {}
def save(s): json.dump(s,open(ST+'.tmp','w'),ensure_ascii=False,indent=0); os.replace(ST+'.tmp',ST)
def log(*a):
    l=time.strftime('%F %T ')+' '.join(map(str,a)); open(LOG,'a').write(l+'\n'); print(l,flush=True)
def jobs():   # later lines win, so a file can be given a new priority
    J={}
    if os.path.exists(IN):
        for l in open(IN):
            if l.endswith('\n') and l.strip(): j=json.loads(l); J[j['dest']]=j
    return J
def add(f):
    old=jobs(); n=0
    with open(IN,'a') as o:
        for j in json.load(open(f)):
            d=os.path.normpath(j['dest']); assert not d.startswith(('/','..')) and all(u.startswith('https://web.archive.org/') for u in j['urls']),j
            if d in old or os.path.exists('sources/'+d): continue
            old[d]=1; o.write(json.dumps(dict(dest=d,urls=j['urls'],prio=j.get('prio',5)),ensure_ascii=False)+'\n'); n+=1
    print(n,'added')
def fetch(j):   # 'done', 'none' (the Archive has no copy), or 'wait' (refused or broken off)
    t='sources/'+j['dest']; p=t+'.part'; os.makedirs(os.path.dirname(t),exist_ok=True); res='none'
    for u in j['urls']:
        r=subprocess.run(['curl','-sL','-f','--connect-timeout','30','-m','900','--speed-limit','500','--speed-time','60','-C','-','-o',p,'-w','%{http_code}',u],capture_output=True,text=True); c=r.stdout.strip()[-3:]
        if r.returncode==33 or c=='416':   # cannot go on from here: start this file again
            if os.path.exists(p): os.remove(p)
            return 'wait',f'restart {c}'
        if r.returncode==0:
            h=open(p,'rb').read(400).lower()
            if not t.endswith(('.html','.htm')) and (b'<html' in h or b'<!doctype' in h): os.remove(p); time.sleep(GAP); continue   # a viewer page, not the file
            os.replace(p,t); return 'done',os.path.getsize(t)
        if c not in('404','403','410','400'): return 'wait',f'{c} curl {r.returncode}'
        if os.path.exists(p): os.remove(p)
        time.sleep(GAP)
    return res,''
def run():
    k=open(Q+'lock','w')
    try: fcntl.flock(k,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except OSError: sys.exit('already running')
    s=state(); bad=0; log('start')
    while True:
        J=[j for d,j in jobs().items() if s.get(d,{}).get('st') not in('done','none','failed')]
        if not J: break
        j=min(J,key=lambda j:(s.get(j['dest'],{}).get('n',0),j['prio'])); d=j['dest']; e=s.setdefault(d,dict(n=0))
        if os.path.exists('sources/'+d): e['st']='done'; save(s); continue
        a=os.path.getsize(f'sources/{d}.part') if os.path.exists(f'sources/{d}.part') else 0; st,x=fetch(j)
        b=os.path.getsize(f'sources/{d}.part') if os.path.exists(f'sources/{d}.part') else 0
        if st=='wait':
            if b<=a: e['n']+=1; bad+=1   # a try that got further does not count
            else: bad=0
            st='failed' if e['n']>=TRIES else 'wait'
        else: bad=0
        e.update(st=st,t=time.strftime('%F %T')); save(s); log(st,x,d)
        time.sleep(GAP if not bad else min(600,30*2**(bad-1)))   # when refused, wait longer each time
    c=[v.get('st') for v in s.values()]; log('finished:',*(f'{c.count(k)} {k}' for k in('done','none','failed')))
def status(v):
    J=jobs(); s=state(); G={}
    for d,j in J.items(): G.setdefault('done' if os.path.exists('sources/'+d) else s.get(d,{}).get('st') or 'wait',[]).append(d)
    try: k=open(Q+'lock','a'); fcntl.flock(k,fcntl.LOCK_EX|fcntl.LOCK_NB); r='not running'
    except OSError: r='running'
    print(r+':',', '.join(f'{len(G.get(k,[]))} {t}' for k,t in(('done','done'),('wait','waiting'),('none','not in the Archive'),('failed','failed'))))
    if v:
        for k in('wait','failed','none'):
            for d in G.get(k,[]): print(' ',k,d)
if __name__=='__main__':
    c=sys.argv[1] if len(sys.argv)>1 else 'status'
    if c=='add': add(sys.argv[2])
    elif c=='run': run()
    elif c=='retry': s=state(); s={d:e for d,e in s.items() if e.get('st')!='failed'}; save(s); print('failed files are back in the queue')
    else: status('-v' in sys.argv)
