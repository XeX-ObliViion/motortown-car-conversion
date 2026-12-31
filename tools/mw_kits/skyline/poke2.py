"""faces that are not paint and stick out through the side paint: poke2.py BODY SKIRT|- KIT"""
import sys
from lib import *
def L(p):d,n=p.rsplit('/',1);return raw(n,d+'/')
def hmap(T,q):
    A,B,C=T[:,0],T[:,1],T[:,2];D=(B[:,0]-A[:,0])*(C[:,2]-A[:,2])-(B[:,2]-A[:,2])*(C[:,0]-A[:,0]);D=np.where(abs(D)<1e-6,np.nan,D);o=np.empty(len(q))
    for i in range(0,len(q),300):
        x=q[i:i+300,0][:,None];z=q[i:i+300,2][:,None];u=((x-A[:,0])*(C[:,2]-A[:,2])-(z-A[:,2])*(C[:,0]-A[:,0]))/D;v=((B[:,0]-A[:,0])*(z-A[:,2])-(B[:,2]-A[:,2])*(x-A[:,0]))/D
        g=(u>=-1e-4)&(v>=-1e-4)&(u+v<=1.0001);y=A[:,1]+u*(B[:,1]-A[:,1])+v*(C[:,1]-A[:,1]);o[i:i+300]=np.where(g,y,-1e9).max(1)
    return o
if __name__=='__main__':
    P=[L(a) for a in sys.argv[1:]];s=np.concatenate([p[0] for p in P]);T=np.concatenate([p[1] for p in P]);w=np.concatenate([[a]*len(p[0]) for a,p in zip(sys.argv[1:],P)])
    for sd in(-1,1):
        X=T*[1,sd,1];pt=X[(s=='Body_01')&(X[:,:,1].max(1)>45)];n=-np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0])*[1,1,1]*sd
        g=np.where((s!='Body_01')&~np.isin(s,['Window','Glass'])&(X[:,:,1].max(1)>60)&(X[:,:,2].max(1)<76)&(X[:,:,2].min(1)>5))[0]
        c=X[g].mean(1);d=c[:,1]-hmap(pt,c);h=(d>-.02)&(d<20);R=g[h];print('side',sd,'non-paint faces outside the paint',h.sum())
        seen=Counter()
        for i,e in sorted(zip(R,d[h]),key=lambda r:X[r[0]].mean(0)[0]):
            k=(w[i],s[i],round(X[i].mean(0)[0]/6),round(X[i].mean(0)[2]/6));seen[k]+=1
            if seen[k]==1:print('  ',w[i].split('/')[-1][:24],s[i],X[i].mean(0).round(1),'out %.2f'%e,'size',np.ptp(X[i],0).round(1),'faces out' if n[i][1]>0 else 'faces in')
        print(sum(seen.values()))
