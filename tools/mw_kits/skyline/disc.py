"""brake discs off the Body and onto the wheel meshes, so they follow suspension, steering and spin (calipers stay on the Body)"""
import json,numpy as np
from lib import *
S=.6466;s,T,U,N,p=raw('Body','v3/');J=json.load(open('v3/Body.json'));ids=list(J['triangles']);assert len(ids)==len(s)
c=T.mean(1);hub={'f':(132.5,17),'r':(-133.3,19)};gone=np.zeros(len(s),bool);src={}
for k,(hx,_) in hub.items():
    for sd in(-1,1):
        m=(s=='Tex_MWG_ROTOR1')&(abs(c[:,0]-hx)<17.5)&((T[:,:,1]*sd).min(1)>71.1);src[k,sd]=np.where(m)[0];gone|=m
        t=T[m].reshape(-1,3);print(k,sd,m.sum(),'centre',((t.min(0)+t.max(0))/2).round(2),'size',(t.max(0)-t.min(0)).round(2))
assert len({len(v) for v in src.values()})==1 and len(src['f',1])>0
for i in np.where(gone)[0]:del J['triangles'][ids[i]];del J['normals'][ids[i]]
json.dump(J,open('v4/Body.json','w'));print('body',len(ids),'->',len(J['triangles']))
for name,sd in(('MW_SKYLINE_L',-1),('MW_SKYLINE_R',1)):
    W=json.load(open(f'v2w/{name}.json'));i=src['f',sd];t=T[i];cx=(t[:,:,0].min()+t[:,:,0].max())/2;cz=(t[:,:,2].min()+t[:,:,2].max())/2
    W['materials'].append(['Tex_MWG_ROTOR1',p['Tex_MWG_ROTOR1']]);mi=len(W['materials'])-1;k0=max(map(int,W['triangles']))+1
    for q,j in enumerate(i):
        W['triangles'][str(k0+q)]=[mi,((T[j]-[cx,75*sd,cz])/S).tolist(),U[j].tolist()];W['normals'][str(k0+q)]=N[j].tolist()
    a=np.array([v[1] for v in W['triangles'].values() if v[0]!=mi]);d=np.array([v[1] for v in W['triangles'].values() if v[0]==mi])
    r=lambda q:np.hypot(q[...,0],q[...,2]);print(name,len(W['triangles']),'disc r',r(d).max().round(1),'y',d[...,1].min().round(1),d[...,1].max().round(1),'barrel r 34.3')
    json.dump(W,open(f'v4/{name}.json','w'))
o={'materials':[['Body_01',''],['Bottom','']],'triangles':{}};k=0
for n,sd in(('MW_SKYLINE_L',-1),('MW_SKYLINE_R',1)):
    a,t_,u_,_,_=raw(n,'v4/')
    for x,z in((132.5,17),(-137.3,15)):          # rear drawn 4 cm back and down, as it rests in game
        for q,t,u in zip(a,t_,u_):o['triangles'][str(k)]=[int(q!='Wheel_01'),(t*S+[x,75*sd,z]).tolist(),u.tolist()];k+=1
json.dump(o,open('v4/_wheels.json','w'))
