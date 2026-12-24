"""Read the seven acts of summer 2022 from the Recorder's volume "Acts 2021-2022" (Word), which the IUSG website links to in its public 2021-2022 record folder.
The earlier acts of the term are already held as signed prints. Bold = added, struck = removed, as the volume's printing code says. -> data/acts-2021-22.json
Usage: python3 -I tools/acts_2021.py"""
import sys,os,re,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import docx_text
if __name__=='__main__':
    docx_text.BOLD=True; t=docx_text.conv('sources/onedrive/2021-2022/1) Acts 2021-2022.docx',True)
    L=[re.sub(r'[ \t\xa0\u202f]+',' ',l).strip() for l in t.split('\n')]; plain=lambda l:re.sub(r'\{\+|\+\}|\[-|-\]','',l).strip()
    out={}; cur=None
    for i,l in enumerate(L):
        p=plain(l); m=re.fullmatch(r'IUSG\.21-22-(\d+)',p); nx=next((plain(x) for x in L[i+1:] if plain(x)),'')
        if m and nx.startswith('['): cur=out.setdefault(p,[]) if 24<=int(m[1])<=30 else None; continue
        if re.match(r'PR\.21-22-1$|PROCLAMATIONS OF INDIANA|_{5,}',p): cur=None
        if cur is not None and p: cur.append(p if len(cur)<4 or re.match(r'SECTION \d+\. SHORT TITLE',p) else l)
    assert len(out)==7,sorted(out)
    json.dump(out,open('data/acts-2021-22.json','w'),ensure_ascii=False,indent=1); print({a:(len(p),p[0],p[-1][:80]) for a,p in out.items()})
