#!/usr/bin/env python3
"""Text of a Google Doc from its saved page (DOCS_modelChunk), with the numbers of numbered lists put back.
usage: gdoc_text.py page.html  -> text on standard output"""
import re,json,sys
def text(path):
    s=open(path,encoding='utf-8',errors='replace').read(); D=json.JSONDecoder(); C=[]
    for m in re.finditer(r'DOCS_modelChunk\s*=\s*(?=[\[{])',s):
        try: o,_=D.raw_decode(s[m.end():])
        except ValueError: continue
        C+=o if isinstance(o,list) else o.get('chunk',[])
    t=''.join(c['s'] for c in C if c.get('ty') in('is','iss') and 's' in c); L={}; E={}
    for c in C:
        if c.get('ty')=='as' and c.get('st')=='list':
            for i in range(c['si'],c['ei']+1): L[i]=(c['sm'].get('ls_id'),c['sm'].get('ls_nest') or 0)
        if c.get('ty')=='ae' and c.get('et')=='list':
            for k,v in ((c.get('epm') or {}).get('le_nb') or {}).items():
                n=re.match(r'nl_(\d)$',k)
                if n: E[(c['id'],int(n[1]))]=(v.get('b_gt'),v.get('b_gf'),v.get('b_gs'))
    o=[]; N={}; p=0
    for l in t.split('\n'):
        e=p+len(l)+1; k=L.get(e)
        if k and k[0] and l.strip():
            i,n=k; N[k]=N.get(k,0)+1
            for q in list(N):
                if q[0]==i and q[1]>n: del N[q]
            gt,gf,gs=E.get(k,(None,None,None)); v=N[k]; rom=''
            x=v
            for a,b in((10,'x'),(9,'ix'),(5,'v'),(4,'iv'),(1,'i')):
                while x>=a: rom+=b; x-=a
            a=chr(96+(v-1)%26+1); g={9:str(v),10:str(v),13:a,12:a.upper(),15:rom,14:rom.upper()}.get(gt)
            o.append((' '*2*n)+(f'{g} {l.strip()}' if g and not gs else '● '+l.strip()))
        else: o.append(l)
        p=e
    return re.sub('[\ue900-\ue9ff\x00-\x08\x0c-\x1f]','','\n'.join(o)),E   # marks for page breaks, links and comments
if __name__=='__main__':
    t,E=text(sys.argv[1])
    if '-v' in sys.argv: print(sorted({v[:3] for v in E.values()},key=str)[:20])
    print(t)
