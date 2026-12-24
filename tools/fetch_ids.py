#!/usr/bin/env python3
"""Pages of the Indiana Daily Student (IU Digital Collections, 1867 to March 1990) that contain given words.
  fetch_ids.py HITS.json 'WORDS' DATE...    HITS.json maps issue id -> date
Each issue's published text search names the pages; only those pages are fetched (sources/ids/DATE/NNN.jpg|txt).
One request to the library every 10 seconds, as its robots.txt asks. Item pages are not used."""
import sys,os,re,json,time,subprocess,urllib.request,urllib.parse as u,concurrent.futures as cf
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def get(x):
    with urllib.request.urlopen(urllib.request.Request(x,headers={'User-Agent':'Mozilla/5.0'}),timeout=60) as r: return r.read()
def ocr(p): subprocess.run(['tesseract',p,p[:-4],'--psm','3'],capture_output=True,env={**os.environ,'OMP_THREAD_LIMIT':'1'})
H={d:i for i,d in json.load(open(sys.argv[1])).items()}; last=0
with cf.ThreadPoolExecutor(4) as x:
    for d in sys.argv[3:]:
        D='sources/ids/'+d
        if d not in H: print(d,'no such issue in the list'); continue
        try:
            time.sleep(max(0,last+10-time.time())); last=time.time()
            r=json.loads(get(f'https://digitalcollections.iu.edu/catalog/{H[d]}/iiif_search?'+u.urlencode({'q':sys.argv[2]})))
            c={}
            for a in r.get('resources',[]):
                k=re.search(r'canvas/([a-z0-9]+)',a['on'])[1]; c[k]=c.get(k,0)+1
            os.makedirs(D,exist_ok=True); print(d,H[d],c,flush=True)
            for k in sorted(c,key=c.get,reverse=True)[:3]:
                p=f'{D}/{k}.jpg'
                if os.path.exists(p): continue
                b=get('https://iiif.uits.iu.edu/iiif/2/'+u.quote(f's3://dcs/dc-prod/{k[:2]}/{k[2:4]}/{k[4:6]}/{k[6:8]}/{k}-original_file.ptif',safe=':')+'/full/3400,/0/default.jpg')
                assert b[:2]==b'\xff\xd8'; open(p,'wb').write(b); x.submit(ocr,p); time.sleep(1)
        except Exception as e: print(d,'FAILED',type(e).__name__,str(e)[:120],flush=True)
