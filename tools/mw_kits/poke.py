"""python poke.py base|fix : where stock paint shows in front of the kit's own shell from outside (KIT01). Side rays along y."""
import sys,numpy as np
D=sys.argv[1] if len(sys.argv)>1 else 'base'
from pick import load
A=load(['raw/Body']+[f'{D}/Aero_{n}_KIT01' for n in('FrontBumper','SideSkirt','RearBumper')]);B=load(['K/shell_KIT01'])
X,Z=np.meshgrid(np.arange(-170,170,.5),np.arange(-6,72,.5));sh=X.shape
def depth(S,s):
    T,M,_,F=S;Y=np.full(sh,-99.);I=np.full(sh,-1)
    n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,1]*-1
    for i in np.where((n*s>0)&(T[:,:,1].mean(1)*s>45))[0]:
        t=T[i];x0,x1=np.searchsorted(X[0],[t[:,0].min(),t[:,0].max()]);z0,z1=np.searchsorted(Z[:,0],[t[:,2].min(),t[:,2].max()])
        if x1<=x0 or z1<=z0:continue
        a,u,v=t[0],t[1]-t[0],t[2]-t[0];D=u[0]*v[2]-u[2]*v[0]
        if abs(D)<1e-9:continue
        x=X[z0:z1,x0:x1]-a[0];z=Z[z0:z1,x0:x1]-a[2];p=(x*v[2]-z*v[0])/D;q=(u[0]*z-u[2]*x)/D;y=(a[1]+p*u[1]+q*v[1])*s
        k=(p>=0)&(q>=0)&(p+q<=1)&(y>Y[z0:z1,x0:x1]);Y[z0:z1,x0:x1][k]=y[k];I[z0:z1,x0:x1][k]=i
    return Y,I
tot=0
for s,nm in((-1,'left'),(1,'right')):
    a,ia=depth(A,s);b,ib=depth(B,s);d=a-b;ok=(a>-90)&(b>-90);src=np.array([f.startswith('raw/Body') for f in A[3]])[ia]
    ok&=~(((X<-92)|(X>88))&(Z<56));bad=ok&(d>.3)      # wheel openings left out
    print(nm,'cells',ok.sum(),'new surface >0.3 cm outside the original:',bad.sum(),'max',d[ok].max().round(2),'of them stock:',(bad&src).sum(),'| >0.3 inside:',(ok&(d<-.3)).sum())
    for x0 in range(-170,170,20):
        for z0 in range(-6,72,13):
            k=bad&(X>=x0)&(X<x0+20)&(Z>=z0)&(Z<z0+13)
            if k.sum()>8:print('   x',x0,x0+20,'z',z0,z0+13,'cells',k.sum(),'max',d[k].max().round(2),'stock',(k&src).sum())
