import numpy as np
def norm_of(P):return -np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])
def fn(P):
    n=norm_of(P);return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
def dist(q,T,B=250):
    a,b,c=T[:,0],T[:,1],T[:,2];ab,ac,bc=b-a,c-a,c-b;d00=(ab*ab).sum(-1);d01=(ab*ac).sum(-1);d11=(ac*ac).sum(-1);D=np.maximum(d00*d11-d01**2,1e-12);o=np.empty(len(q));w=np.empty(len(q),int);lo,hi=T.min(1)-.5,T.max(1)+.5
    for s in range(0,len(q),B):
        z=q[s:s+B];g=np.where(((lo<=z.max(0))&(hi>=z.min(0))).all(1))[0]
        if not len(g):o[s:s+B]=99;w[s:s+B]=0;continue
        x=z[:,None];ap=x-a[g];d1=(ab[g]*ap).sum(-1);d2=(ac[g]*ap).sum(-1);v=(d11[g]*d1-d01[g]*d2)/D[g];u=(d00[g]*d2-d01[g]*d1)/D[g]
        def seg(p,e):t=np.clip(((x-p)*e).sum(-1)/np.maximum((e*e).sum(-1),1e-12),0,1);return np.linalg.norm(x-p-t[...,None]*e,axis=-1)
        pl=np.linalg.norm(ap-v[...,None]*ab[g]-u[...,None]*ac[g],axis=-1);d=np.where((v>=0)&(u>=0)&(u+v<=1),pl,np.minimum(np.minimum(seg(a[g],ab[g]),seg(a[g],ac[g])),seg(b[g],bc[g])));i=d.argmin(1);o[s:s+B]=d[np.arange(len(i)),i];w[s:s+B]=g[i]
    return o,w
