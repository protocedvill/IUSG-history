#!/usr/bin/env python3
"""Draw the two painted bridges and the buildings around them, seen from an angle.
Reads data/eagleson-osm.json (ways from OpenStreetMap, © OpenStreetMap contributors, ODbL)
and writes viewer/img/bridges/map-wide.svg and map-tall.svg."""
import json,math,os,re
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W=json.load(open(R+'/data/eagleson-osm.json'))
LA,LO=39.1705,-86.5158; KX=111320*math.cos(math.radians(LA)); KY=110990
xy=lambda p:((p[1]-LO)*KX,(p[0]-LA)*KY)
BR={'1054013618':'south','75499437':'north'}
NAME={'Marcellus Neal and Frances Marshall Black Culture Center':'Neal-Marshall Center','Herman B Wells Library':'Wells Library','IU Student Health Center':'Health Center','Wright Quadrangle':'Wright Quad','Musical Arts Center':'Musical Arts Center','Student Recreational Sports Center':'Recreational Sports Center','Global and International Studies Building':'Global and International Studies','Read Hall':'Read Hall','IU Auditorium':'IU Auditorium','Teter Quadrangle':'Teter Quad'}
def draw(out,rot,k,x0,x1,y0,y1,fs,labels,scale):
    c,s=math.cos(math.radians(rot)),math.sin(math.radians(rot))
    def P(p,h=0):
        x,y=p; return ((c*x+s*y)*scale,-(-s*x+c*y)*k*scale-h*scale*.8)
    inside=lambda q:x0<=q[0]<=x1 and y0<=q[1]<=y1
    f=lambda pts:' '.join(f'{x:.1f},{y:.1f}' for x,y in pts)
    g=[];L=[];B=[];mark={}
    order={'footway':0,'path':0,'steps':0,'cycleway':0,'service':1}
    ways=[(i,t,[xy(p) for p in q]) for i,t,q in W if len(q)>1]
    for i,t,q in ways:
        if t.get('waterway') and 'tunnel' not in t: g.append((0,f'<polyline class="w" points="{f(map(P,q))}"/>'))
        if t.get('railway')=='rail': g.append((3,f'<polyline class="r" points="{f(map(P,q))}"/><polyline class="r2" points="{f(map(P,q))}"/>'))
        h=t.get('highway')
        if h and t.get('tunnel')!='building_passage' and h not in('steps','corridor'):
            n='e' if 'Eagleson' in t.get('name','') else 'f' if order.get(h)==0 else 's' if h=='service' else 'h'
            g.append(({'f':1,'s':1.5,'h':2,'e':4}[n],f'<polyline class="{n}" points="{f(map(P,q))}"/>'))
        if t.get('building') and len(q)>3:
            hm=re.match(r"([\d.]+)'",t.get('height','')); H=float(hm[1])*.3048 if hm else 3.7*float(t.get('building:levels') or 3)
            if t['building'] in('garage','shed','house','roof'): H=min(H,6)
            H=min(H,46); cx=(sum(a for a,_ in q)/len(q),sum(b for _,b in q)/len(q)); B.append((P(cx)[1],q,H,t.get('name'),cx))
    for i,n in BR.items():
        q=[xy(p) for p in next(w[2] for w in W if w[0]==i)]; a,b=q[0],q[-1]; d=math.dist(a,b); u=((b[0]-a[0])/d,(b[1]-a[1])/d); e=max(d,34)/2; m=((a[0]+b[0])/2,(a[1]+b[1])/2); mark[n]=m
        for side in(-1,1):
            o=(m[0]-u[1]*9*side,m[1]+u[0]*9*side); z=[(o[0]-u[0]*e,o[1]-u[1]*e),(o[0]+u[0]*e,o[1]+u[1]*e)]
            B.append((P(o)[1]+(.5 if side<0 else 0),z,5,'*',o))
    body=[x for _,x in sorted(g,key=lambda z:z[0])]
    for _,q,H,n,_c in sorted(B,key=lambda z:z[0]):
        if not inside(P(_c)): continue
        if n=='*': body.append(f'<polygon class="b" points="{f([P(q[0]),P(q[1]),P(q[1],H),P(q[0],H)])}"/>'); continue
        if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(q,q[1:]))<0: q=q[::-1]
        ws=[]
        for a,b in zip(q,q[1:]):
            nx,ny=b[1]-a[1],-(b[0]-a[0]); d=math.hypot(nx,ny) or 1
            if (-s*nx+c*ny)<0: ws.append((P(((a[0]+b[0])/2,(a[1]+b[1])/2))[1],f'<polygon class="{"a1" if (c*nx+s*ny)/d>0 else "a2"}" points="{f([P(a),P(b),P(b,H),P(a,H)])}"/>'))
        cls='t n' if n in labels else 't'
        body+= [x for _,x in sorted(ws)]+[f'<polygon class="{cls}" points="{f([P(p,H) for p in q])}"/>']
    for n,(dx,dy,an) in labels.items():
        z=next(b for b in B if b[3]==n); X,Y=P(z[4],z[2]); L.append(f'<line class="k" x1="{X:.0f}" y1="{Y:.0f}" x2="{X+dx:.0f}" y2="{Y+dy:.0f}"/><text x="{X+dx+(6 if an=="start" else -6 if an=="end" else 0):.0f}" y="{Y+dy-(6 if an=="middle" else -fs*.35):.0f}" text-anchor="{an}">{NAME[n]}</text>')
    for n,(dx,dy,an,t1,t2) in SIGN[out].items():
        X,Y=P(mark[n],5); w=6 if an=='start' else -6 if an=='end' else 0; dy-=6*(an=='middle')
        L.append(f'<line class="kb" x1="{X:.0f}" y1="{Y:.0f}" x2="{X+dx:.0f}" y2="{Y+dy+(fs*1.5 if an=='middle' else 0):.0f}"/><circle class="kc" cx="{X:.0f}" cy="{Y:.0f}" r="{fs*.28:.1f}"/><text class="bt" x="{X+dx+w:.0f}" y="{Y+dy:.0f}" text-anchor="{an}">{t1}</text><text class="bs" x="{X+dx+w:.0f}" y="{Y+dy+fs*1.15:.0f}" text-anchor="{an}">{t2}</text>')
    nx,ny=x1-fs*2.2,y1-fs*2.4; v=(s*1,-c*k); d=math.hypot(*v); v=(v[0]/d*fs*1.6,v[1]/d*fs*1.6)
    L.append(f'<g class="no"><line x1="{nx-v[0]*.5:.0f}" y1="{ny-v[1]*.5:.0f}" x2="{nx+v[0]*.5:.0f}" y2="{ny+v[1]*.5:.0f}"/><text x="{nx+v[0]:.0f}" y="{ny+v[1]+fs*.35:.0f}" text-anchor="middle">N</text></g>')
    css=f'''.g{{fill:#eef0e6}}.w{{stroke:#9cc3d6;stroke-width:4}}.f{{stroke:#fff;stroke-width:1.6}}.s{{stroke:#fff;stroke-width:5}}.h{{stroke:#fff;stroke-width:11}}.e{{stroke:#d8b9a6;stroke-width:15}}.r{{stroke:#8b857c;stroke-width:4}}.r2{{stroke:#eef0e6;stroke-width:2;stroke-dasharray:5 5}}polyline{{fill:none;stroke-linejoin:round;stroke-linecap:round}}polygon{{stroke-width:.7;stroke-linejoin:round}}.t{{fill:#f8f5ef;stroke:#bdb5a8}}.t.n{{fill:#fffdf8}}.a1{{fill:#cfc6b8;stroke:#bdb5a8}}.a2{{fill:#e2dbcf;stroke:#bdb5a8}}.b{{fill:#8c1515;stroke:#5e0d0d}}text{{font:{fs}px system-ui,sans-serif;fill:#22201d;stroke:#eef0e6;stroke-width:{fs*.26:.1f};paint-order:stroke;stroke-linejoin:round}}.bt{{font-weight:700;font-size:{fs*1.12:.1f}px;fill:#8c1515}}.k{{stroke:#6b665f;stroke-width:1.2}}.kb{{stroke:#8c1515;stroke-width:2}}.kc{{fill:#8c1515}}.no line{{stroke:#22201d;stroke-width:2}}
@media(prefers-color-scheme:dark){{.g{{fill:#22251f}}.w{{stroke:#3d6478}}.f{{stroke:#383a33}}.s,.h{{stroke:#41433b}}.e{{stroke:#6d4c40}}.r{{stroke:#8b857c}}.r2{{stroke:#22251f}}.t{{fill:#5a554d;stroke:#2b2926}}.t.n{{fill:#6d675d}}.a1{{fill:#35322d;stroke:#2b2926}}.a2{{fill:#443f39;stroke:#2b2926}}.b{{fill:#f0938a;stroke:#7a2b24}}text{{fill:#ebe7e1;stroke:#22251f}}.bt{{fill:#f0938a}}.k{{stroke:#a49d94}}.kb{{stroke:#f0938a}}.kc{{fill:#f0938a}}.no line{{stroke:#ebe7e1}}}}'''
    w,h=x1-x0,y1-y0
    open(f'{R}/viewer/img/bridges/{out}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {w} {h}" width="{w}" height="{h}"><style>{css}</style><rect class="g" x="{x0}" y="{y0}" width="{w}" height="{h}"/>{"".join(body)}{"".join(L)}</svg>\n')
    print(out,os.path.getsize(f'{R}/viewer/img/bridges/{out}.svg'),{n:tuple(round(v) for v in P(m)) for n,m in mark.items()})
N1,N2=list(NAME)[0],'Herman B Wells Library'
SIGN={'map-wide':{'south':(-40,125,'start','Bridge by Neal-Marshall','over the Campus River'),'north':(-20,-62,'middle','Bridge by Law Lane','over the railroad')},
      'map-tall':{'south':(35,75,'start','Bridge by Neal-Marshall','over the Campus River'),'north':(-45,-70,'end','Bridge by Law Lane','over the railroad')}}
if __name__=='__main__':
    os.makedirs(R+'/viewer/img/bridges',exist_ok=True)
    draw('map-wide',62,.62,-560,560,-330,300,19,{N1:(-85,-55,'middle'),N2:(0,-70,'middle'),'IU Student Health Center':(50,45,'start'),'Wright Quadrangle':(20,75,'start')},1.25)
    draw('map-tall',12,.8,-270,270,-440,440,21,{N1:(-18,-52,'middle'),N2:(-20,-50,'middle'),'Wright Quadrangle':(5,85,'middle'),'IU Student Health Center':(55,50,'middle')},1.0)
