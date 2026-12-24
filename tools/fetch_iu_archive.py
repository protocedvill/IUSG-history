#!/usr/bin/env python3
"""Fetch IUSG items from IU Institutional Memory that are not yet in the catalogue (gently: 3 connections, with backoff).
Usage: fetch_iu_archive.py [MAX_MB per file, default 60]. Updates data/iu-archive-catalogue.json; files go to sources/aim2/."""
import json,time,os,re,sys,hashlib,urllib.request as r,concurrent.futures as cf
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); A='https://institutionalmemory.iu.edu/aimrest/api'; ROOT='e3b473bb-5e68-42ae-a15a-65cb9626ddf0'; MAX=float(sys.argv[1]) if len(sys.argv)>1 else 60
def raw(u):
    for i in range(6):
        try: return r.urlopen(r.Request(u if u.startswith('http') else A+u,headers={'User-Agent':'Mozilla/5.0'}),timeout=60).read()
        except Exception as e: err=e; time.sleep(2*(i+1))
    raise err
g=lambda u:json.loads(raw(u)); cols=[]
def walk(c,name):
    cols.extend((x['uuid'],(name+' / '+x['name']).strip(' /')) for x in g(f'/core/communities/{c}/collections?size=100').get('_embedded',{}).get('collections',[]))
    for s in g(f'/core/communities/{c}/subcommunities?size=100').get('_embedded',{}).get('subcommunities',[]): walk(s['uuid'],s['name'])
walk(ROOT,''); cat=json.load(open('data/iu-archive-catalogue.json')); have={i['id'] for i in cat}
def items(c):
    j=g(f"/discover/search/objects?scope={c[0]}&dsoType=item&size=100")['_embedded']['searchResult']; o=[]
    for x in j['_embedded']['objects']:
        i=x['_embedded']['indexableObject']; m=i['metadata']; v=lambda k:(m.get(k) or [{}])[0].get('value')
        if i['uuid'] not in have: o.append(dict(id=i['uuid'],col=c[1],title=i['name'],date=v('dc.date.issued'),desc=v('dc.description') or v('dc.description.abstract'),files=[]))
    return o
safe=lambda s:re.sub(r'[^\w.\-]+','_',s)
def fetch(i):
    for b in g(f"/core/items/{i['id']}/bundles")['_embedded']['bundles']:
        if b['name']!='ORIGINAL': continue
        for f in g(b['_links']['bitstreams']['href']+'?size=200')['_embedded']['bitstreams']:
            e=dict(id=f['uuid'],name=f['name'],size=f['sizeBytes'],md5=f['checkSum']['value']); i['files'].append(e)
            p=f"sources/aim2/{safe(i['col'])}/{safe(i['title'])[:60]}__{i['id'][:8]}/{safe(f['name'])}"
            if e['size']>MAX*1e6 or re.search(r'\.(mp4|m4a|mov|mp3)$',f['name'],re.I): e['skipped']=True; continue
            if not os.path.exists(p):
                d=raw(f"/core/bitstreams/{f['uuid']}/content"); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(d)
            e['ok']=hashlib.md5(open(p,'rb').read()).hexdigest()==e['md5']; e['path']=p
    return i
with cf.ThreadPoolExecutor(3) as x: N=[i for l in x.map(items,cols) for i in l]; print(len(N),'new items',flush=True); N=list(x.map(fetch,N))
json.dump(cat+N,open('data/iu-archive-catalogue.json','w'),indent=1,ensure_ascii=False)
for i in N: print(i['col'],'|',i['date'],'|',i['title'][:70],'|',[(f['name'][:50],f"{f['size']/1e6:.1f}MB",'skipped' if f.get('skipped') else 'ok' if f['ok'] else 'BAD MD5') for f in i['files']])
