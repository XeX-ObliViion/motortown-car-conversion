"""wheel.py: the R34 rim barrel. Tyre lining and rim barrel shared one surface (black sawtooth inside the rim): both out, one clean barrel in."""
import json
from lib import *
for n,sd in(('MW_SKYLINE_L',-1),('MW_SKYLINE_R',1)):
    s,T,U,N,p=raw(n);f=-np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);f/=np.maximum(np.linalg.norm(f,axis=1,keepdims=True),1e-9);c=T.mean(1);r=np.hypot(c[:,0],c[:,2]);rad=(f[:,0]*c[:,0]+f[:,2]*c[:,2])/r;R=np.hypot(T[:,:,0],T[:,:,2])
    b=(R.max(1)<35)&(R.min(1)>31.5)&(rad<-.6)&(np.ptp(T[:,:,1],1)>6)
    y0,y1=sd*15.2,-sd*16.3;Q=34.3;K=48;a=np.arange(K+1)*2*np.pi/K;P=lambda i,y:[Q*np.cos(a[i]),y,Q*np.sin(a[i])];nn=lambda i:[-np.cos(a[i]),0.,-np.sin(a[i])]
    t=[];m=[]
    for i in range(K):
        for tri in(((i,y0),(i+1,y0),(i+1,y1)),((i,y0),(i+1,y1),(i,y1))):
            q=np.array([P(*v) for v in tri]);w=[nn(v[0]) for v in tri];g=-np.cross(q[1]-q[0],q[2]-q[0])
            if g@np.array(w).mean(0)<0:q=q[::-1];w=w[::-1]
            t.append(q);m.append(w)
    uv=U[b&(s=='Wheel_01')].reshape(-1,2).mean(0);k=~b
    S=np.concatenate([s[k],['Wheel_01']*len(t)]);T2=np.concatenate([T[k],t]);U2=np.concatenate([U[k],np.tile(uv,(len(t),3,1))]);N2=np.concatenate([N[k],m]);nm=sorted(set(S))
    json.dump({'materials':[[x,p[x]] for x in nm],'triangles':{str(i):[nm.index(x),q.tolist(),u.tolist()] for i,(x,q,u) in enumerate(zip(S,T2,U2))},'normals':{str(i):w.tolist() for i,w in enumerate(N2)}},open(f'v2w/{n}.json','w'));print(n,'removed',b.sum(),dict(Counter(map(str,s[b]))),'added',len(t),'total',len(S))
