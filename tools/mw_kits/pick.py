import json,numpy as np
def load(fs):
    T,M,N,F=[],[],[],[]
    for f in fs:
        j=json.load(open(f+'.json'));n=j.get('normals') or {}
        for k,v in j['triangles'].items():T.append(v[1]);M.append(j['materials'][v[0]][0]);N.append(n.get(k,[[0,0,0]]*3));F.append(f[-14:])
    return np.array(T,float),M,np.array(N,float),F
def ray(S,eye,t,fov,px,py,W=1100,H=760):
    T,M,N,F=S;eye=np.array(eye,float);f=np.array(t,float)-eye;f/=np.linalg.norm(f);rt=np.cross(f,[0,0,1.]);rt/=np.linalg.norm(rt);up=np.cross(rt,f);fl=W/2/np.tan(np.radians(fov/2));d=f-rt*(px-W/2)/fl+up*(H/2-py)/fl;d/=np.linalg.norm(d)
    a=T[:,0];e0=T[:,1]-a;e1=T[:,2]-a;h=np.cross(d,e1);D=(e0*h).sum(1);D1=np.where(abs(D)<1e-9,1e-9,D);s=eye-a;u=(s*h).sum(1)/D1;q=np.cross(s,e0);v=(q@d)/D1;r=(e1*q).sum(1)/D1
    k=np.where((u>=0)&(v>=0)&(u+v<=1)&(r>0)&(D<0))[0];k=k[np.argsort(r[k])][:3]
    return [(F[i],M[i],r[i].round(2),(eye+d*r[i]).round(1).tolist(),((1-u[i]-v[i])*N[i,0]+u[i]*N[i,1]+v[i]*N[i,2]).round(2).tolist()) for i in k]
