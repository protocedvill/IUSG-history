#!/usr/bin/env python3
"""Independent check: words in each tagged tree vs LibreOffice's own text export of the official copy."""
import subprocess,re,collections,os,sys,tempfile,hashlib,concurrent.futures as cf
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); ns={}
src=open('tools/rebuild.py').read(); a=src.index('BYL=['); b=src.index('TITLES='); import glob
exec("AX='sources/aim-extracted/'; SP='sources/sharepoint/'; IMP='sources/sp-archive/2023-24/(Congress H) Important Documents/'\ng=lambda p:(sorted(glob.glob(p,recursive=True)) or [None])[0]\n"+src[a:b],globals())
W=lambda s:collections.Counter(re.findall(r'[a-z0-9]+',s.lower()))
def deleted(p):   # words struck by Word's tracked changes: LibreOffice prints them, the rebuild leaves them out
    import zipfile,xml.etree.ElementTree as ET; w='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
    return W('\n'.join(''.join(x.text or '' for x in q.iter(w+'delText')) for q in ET.fromstring(zipfile.ZipFile(p).read('word/document.xml')).iter(w+'p')))
def one(x):
    doc,d,p=x
    # LibreOffice's export is kept by checksum of the official copy, so unchanged copies are not converted again
    c=f"sources/.cache/{hashlib.md5(open(p,'rb').read()).hexdigest()}.txt"
    if not os.path.exists(c):
        os.makedirs('sources/.cache',exist_ok=True)
        with tempfile.TemporaryDirectory() as t:
            subprocess.run(['soffice',f'-env:UserInstallation=file://{t}/prof','--headless','--convert-to','txt:Text (encoded):UTF8','--outdir',t,p],capture_output=True,timeout=100)
            o=[f for f in os.listdir(t) if f.endswith('.txt')]; x=open(os.path.join(t,o[0]),encoding='utf-8-sig').read()
        open(c+f'.{d}.tmp','w').write(x); os.replace(c+f'.{d}.tmp',c)
    L=open(c).read().split('\n')
    if doc=='byl':
        toc=[i for i,l in enumerate(L) if re.match(r'\s*R\.\s?B\.\s*§',l) and re.search(r'\t\d+\s*$',l)]; L=L[toc[-1]+1:]
        L=[l for l in L if not re.match(r'\s*(Sec|Art|Title)\.? ?[\d.]+\.?\s*\t',l)]
    root='bylaws' if doc=='byl' else 'constitution'
    fs=subprocess.run(['git','ls-tree','-r','--name-only',f'{doc}-{d}',root],capture_output=True,text=True).stdout.split('\n')[:-1]
    T=[]
    raw=subprocess.run(['git','cat-file','--batch'],input=''.join(f'{doc}-{d}:{f}\n' for f in fs).encode(),capture_output=True).stdout; i=0
    for f in fs:
        e=raw.index(b'\n',i); n=int(raw[i:e].split()[2]); c=raw[e+1:e+1+n].decode(); i=e+n+2
        body=c.split('\n---\n')[0]; m=re.search(r'\nCredit as printed: (.*)\n$',c,re.S); body=body.split('\nCredit as printed: ')[0]
        T.append('\n'.join(l for l in body.split('\n') if not re.match(r'\s*(Sec|Art|Title)\.? ?[\d.]+\.?\s*\t',l))+(' '+m[1] if m else ''))
    A,Bb=W('\n'.join(L)),W('\n'.join(T)); dl=deleted(p); A=A-dl; return doc,d,sum(A.values()),sum(Bb.values()),(A-Bb).most_common(12),(Bb-A).most_common(12),sum((A-Bb).values()),sum((Bb-A).values()),sum('NOT RECOVERED' in t for t in T),sum(dl.values())
if __name__=='__main__':
    J=[('byl',d,p) for d,_,p in BYL]+[('con',d,p) for d,_,p in CON]
    with cf.ThreadPoolExecutor(6) as x:
        for r in x.map(one,J): print(f'{r[0]} {r[1]}: official {r[2]} words, git {r[3]}; missing {r[6]} {r[4] if r[6] else ""} extra {r[7]} {r[5] if r[7] else ""}; gaps {r[8]}'+(f'; {r[9]} words struck by tracked changes left out' if r[9] else ''))
