import numpy as np
X0,X1,Z0,Z1,G=-226,236,4,142,.5
def hmap(T,side=-1,ids=False):
    """outermost |y| per (x,z) cell seen from the side"""
    W,H=int((X1-X0)/G),int((Z1-Z0)/G);o=np.full((H,W),np.nan);I=np.full((H,W),-1)
    for n,t in enumerate(T):
        y=t[:,1]*side
        if y.max()<30:continue
        u=(t[:,0]-X0)/G;v=(t[:,2]-Z0)/G;a,b=int(max(0,np.ceil(u.min()-.5))),int(min(W-1,np.floor(u.max()-.5)));c,d=int(max(0,np.ceil(v.min()-.5))),int(min(H-1,np.floor(v.max()-.5)))
        if b<a or d<c:continue
        q=(u[1]-u[0])*(v[2]-v[0])-(u[2]-u[0])*(v[1]-v[0])
        if abs(q)<1e-9:continue
        uu,vv=np.meshgrid(np.arange(a,b+1)+.5,np.arange(c,d+1)+.5)
        s=((uu-u[0])*(v[2]-v[0])-(u[2]-u[0])*(vv-v[0]))/q;r=((u[1]-u[0])*(vv-v[0])-(uu-u[0])*(v[1]-v[0]))/q;k=(s>=-1e-6)&(r>=-1e-6)&(s+r<=1+1e-6)
        yy=y[0]+s*(y[1]-y[0])+r*(y[2]-y[0]);R=o[c:d+1,a:b+1];k&=~(yy<=R);R[k]=yy[k];I[c:d+1,a:b+1][k]=n
    return (o,I) if ids else o
