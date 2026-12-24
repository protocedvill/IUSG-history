#!/usr/bin/env python3
"""IUSA records in IU Digital Collections (C234): item list, page scans and their text.
  fetch_iudc.py list            read the saved list pages (sources/iudc/list) -> data/iudc-catalogue.json
  fetch_iudc.py get ID...       download the scans of these items and read them with tesseract
Uses the library's published IIIF interface and keeps to the 10 seconds between requests its robots.txt asks for.
Item pages sit behind a human check and are not used."""
import sys,os,re,json,html,time,subprocess,urllib.request,concurrent.futures as cf
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D='sources/iudc'; B='https://digitalcollections.iu.edu'
last={}
def get(u,wait):
    h=u.split('/')[2]; time.sleep(max(0,last.get(h,0)+wait-time.time()))
    try:
        with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=60) as r: return r.read()
    finally: last[h]=time.time()
def ocr(p):
    if not os.path.exists(p[:-4]+'.txt'): subprocess.run(['tesseract',p,p[:-4],'--psm','4'],capture_output=True,env={**os.environ,'OMP_THREAD_LIMIT':'1'})
if sys.argv[1]=='list':
    out={}
    for f in sorted(os.listdir(D+'/list')):
        s=open(f'{D}/list/{f}').read()
        for i,t in re.findall(r'<a[^>]*href="/concern/[a-z_]+/([a-z0-9]+)[^"]*"[^>]*>\s*([^<]*?)\s*<',s):
            if t: out[i]=html.unescape(t)
    json.dump([dict(id=k,title=v) for k,v in out.items()],open('data/iudc-catalogue.json','w'),indent=0,ensure_ascii=False); print(len(out),'items')
else:
    with cf.ThreadPoolExecutor(4) as x:
        for i in sys.argv[2:]:
            d=f'{D}/items/{i}'; os.makedirs(d,exist_ok=True); m=d+'/manifest.json'
            try:
                if not os.path.exists(m):
                    b=get(f'{B}/concern/archival_materials/{i}/manifest',10); json.loads(b); open(m,'wb').write(b)
                C=json.load(open(m))['sequences'][0]['canvases']
                for n,c in enumerate(C,1):
                    p=f'{d}/{n:03d}.jpg'
                    if not os.path.exists(p):
                        b=get(c['images'][0]['resource']['service']['@id']+'/full/2000,/0/default.jpg',1); assert b[:2]==b'\xff\xd8'; open(p,'wb').write(b)
                    x.submit(ocr,p)
                print(i,len(C),'pages',flush=True)
            except Exception as e: print(i,'FAILED',type(e).__name__,str(e)[:100],flush=True)
