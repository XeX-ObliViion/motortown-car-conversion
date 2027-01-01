"""tyre outline vs inside of the paint, per kit: how far out can the outer face go"""
import json,re,numpy as np
from mwgeo import *
L,i,v=load(P0)['TT_KIT00_FRONT_TIRE_A'];q=v[:,:3]*100;r=np.hypot(q[:,0],q[:,2])
prof=[(a,round(float(q[abs(r-a)<1.2][:,1].max()),1)) for a in range(17,34) if (abs(r-a)<1.2).any()];print('outer |y| (part frame) by radius',prof)
yo=q[:,1].max();rim=[(a,yo-b) for a,b in prof]   # radius, how far behind the outer face
def skin(k):
    R=np.random.default_rng(0);P=[]
    for p in('FrontBumper','RearBumper'):
        j=json.load(open(f'v8/Aero_{p}_KIT0{k}.json'))
        for t in j['triangles'].values():
            if j['materials'][t[0]][0] in('Body','Bottom'):
                a=np.array(t[1]);
                if abs(a[:,0]).max()<165 and abs(a[:,0]).min()>70 and a[:,1].min()>62 and a[:,2].max()>30:P.append(R.dirichlet([1,1,1],400)@a)
    return np.concatenate(P)
for k in range(5):
    P=skin(k)
    for ax,n in((116.5,'front'),(-116.5,'rear')):
        o=[]
        for hub in(24,26,28,30,32):
            d=np.hypot(P[:,0]-ax,P[:,2]-hub);lim=99;at=None
            for a,back in rim:
                g=P[(abs(d-a)<.7)]
                if len(g):
                    m=g[:,1].min()+back
                    if m<lim:lim=m;at=a
            o.append('hub z%d: %.1f (r%s)'%(hub,lim,at))
        print('KIT0%d'%k,n,'outer face limit',*o)
