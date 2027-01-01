"""python seeblack.py DIR KIT eye target : grid of rays, groups of first front-facing surface per slot; reports cabin slots and misses, with boxes"""
import sys,json,numpy as np
from collections import defaultdict
D,k=sys.argv[1:3];eye,tg=[np.array([float(v) for v in x.split(',')]) for x in sys.argv[3:5]];half=float(sys.argv[5]);S=[];
for n in['Body','Aero_Bonnet_KIT00','Aero_RearWing_STOCK','Aero_FrontBumper_'+k,'Aero_RearBumper_'+k]:
    j=json.load(open(f'{D}/{n}.json'))
    for i,t in j['triangles'].items():S.append((n,i,j['materials'][t[0]][0],t[1]))
T=np.array([s[3] for s in S]);f=(tg-eye)/np.linalg.norm(tg-eye);r=np.cross(f,[0,0,1]);r/=np.linalg.norm(r);up=np.cross(r,f)
nn=-np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);ok=((T[:,0]-eye)*nn).sum(1)<0;I=np.where(ok)[0];T=T[ok]
a=T[:,0];e1=T[:,1]-a;e2=T[:,2]-a;s=eye-a;rr=np.cross(s,e1);L=np.linalg.norm(tg-eye);o=defaultdict(list)
for x in np.linspace(-half,half,56):
    for y in np.linspace(-half,half,56):
        d=f*L+r*x+up*y;d/=np.linalg.norm(d);h=np.cross(d,e2);q=(e1*h).sum(1);q=np.where(abs(q)<1e-9,1e-9,q);u=(s*h).sum(1)/q;v=(rr@d)/q;w=(e2*rr).sum(1)/q;g=(u>=0)&(v>=0)&(u+v<=1)&(w>1)
        if g.any():
            m=np.where(g)[0][w[g].argmin()];z=S[I[m]];o[z[0][:17],z[2]].append((eye+d*w[m],z[1]))
for key,v in sorted(o.items(),key=lambda x:-len(x[1])):
    p=np.array([a for a,_ in v]);print(key,len(v),p.min(0).round(1),p.max(0).round(1),sorted({i for _,i in v})[:6] if 'AC997' in key[1] else '')
