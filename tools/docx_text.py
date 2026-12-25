import zipfile,sys,re
import xml.etree.ElementTree as ET
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
BOLD=False   # set True to read bold as added text (the 2019-20 Acts volume)
def run(r):
    pr=r.find(W+'rPr'); t=''
    for c in r:
        if c.tag in(W+'t',W+'delText'): t+=c.text or ''
        elif c.tag==W+'tab': t+='\t'
        elif c.tag in(W+'br',W+'cr'): t+='\n'
    on=lambda k: pr is not None and pr.find(W+k) is not None and pr.find(W+k).get(W+'val') not in('0','false','none')
    return t,(on('strike') or on('dstrike')),on('u') or (BOLD and on('b'))
def para(p,marks):
    o=''
    def walk(e,mode):
        nonlocal o
        for c in e:
            if c.tag==W+'r':
                t,s,u=run(c)
                if not t: continue
                if marks:
                    if mode=='del' or s: t='[-'+t+'-]'
                    elif mode=='ins' or u: t='{+'+t+'+}'
                elif mode=='del': continue
                o+=t
            elif c.tag==W+'ins': walk(c,'ins')
            elif c.tag==W+'del': walk(c,'del')
            elif c.tag in(W+'hyperlink',W+'smartTag',W+'sdt',W+'sdtContent',W+'fldSimple'): walk(c,mode)
    walk(p,None); return o.replace('-][-','').replace('+}{+','')
def conv(path,marks=False,styles=False):
    Z=zipfile.ZipFile(path); r=ET.fromstring(Z.read(next(n for n in Z.namelist() if re.fullmatch(r'word/document\d?\.xml',n)))); L=[]
    for p in r.iter(W+'p'):
        s=p.find(f'{W}pPr/{W}pStyle'); s=s.get(W+'val') if s is not None else ''
        t=para(p,marks).rstrip()
        L.append((f'<{s}> ' if styles else '')+t)
    return '\n'.join(L)
if __name__=='__main__': print(conv(sys.argv[1],'m' in sys.argv[2:],'s' in sys.argv[2:]))
