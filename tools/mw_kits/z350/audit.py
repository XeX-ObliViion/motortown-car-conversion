"""independent of Dotty's scripts"""
import json,os,numpy as np
from collections import Counter
D=os.path.expanduser('~/mt-work/z350_kits_0101/build2/v1/')
def rd(p):
    j=json.load(open(p));t=j['triangles'];return [j['materials'][x[0]][0] for x in t.values()],np.array([x[1] for x in t.values()]),j
k=lambda t:tuple(sorted(map(tuple,np.round(t,2).tolist())))
ar=lambda P:np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1).sum()/2
for i in range(6):
    d=json.load(open(f'snap_z1/shells/KIT0{i}.json'));T=np.array(d['tri']);a,F,jf=rd(f'{D}Aero_FrontBumper_KIT0{i}.json');b,R,jr=rd(f'{D}Aero_RearBumper_KIT0{i}.json')
    A={s:(ar(T[np.array(d['slot'])==s]),ar(np.concatenate([F[np.array(a)==s],R[np.array(b)==s]]))) for s in set(d['slot'])}
    print(i,'max slot area diff %.5f'%max(abs(x-y) for x,y in A.values()),'front x',F[...,0].min(),'rear x',R[...,0].max(),{m:p.split('.')[-1] for m,p in jf['materials']+jr['materials'] if 'Signal' in m},sorted({p for m,p in jf['materials']}-{p for f in ('Body','Aero_FrontBumper_KIT00','Aero_FrontBumper_KIT01','Aero_FrontBumper_KIT03') for _,p in json.load(open(f'raw/{f}.json'))['materials']}) if i in(0,) else '')
n,P,_=rd(D+'Body.json');o,Q,_=rd('raw/Body.json');c0=Counter(o);c1=Counter(n);print({s:(c0[s],c1[s]) for s in c0|c1 if c0[s]!=c1[s]})
K0={k(t) for t in json.load(open('snap_z1/shells/KIT00.json'))['tri']} if 0 else {k(np.array(t)) for t in json.load(open('snap_z1/shells/KIT00.json'))['tri']}
left=[i for i,(s,t) in enumerate(zip(n,P)) if s[:9]!='Tex_ACZ33' and k(t) in K0];print('stock shell faces still in Body',len(left))
