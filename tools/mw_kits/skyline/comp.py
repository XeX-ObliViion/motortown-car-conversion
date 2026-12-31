import sys;sys.path.insert(0,'.')
from lib import *
def comps(T,R=3):
    par={}
    def f(a):
        while par.setdefault(a,a)!=a:par[a]=par[par[a]];a=par[a]
        return a
    K=[[tuple(p) for p in t.round(R)] for t in T]
    # joined by whole edges: panels touching at one corner stay separate
    for i,t in enumerate(K):
        for a,b in((0,1),(1,2),(2,0)):par[f(frozenset((t[a],t[b])))]=f(i)
    return np.array([f(i) if isinstance(f(i),int) else hash(f(i)) for i in range(len(K))])
if __name__=='__main__':
  for d,n in(('door/','b0'),('v2/','Aero_SideSkirt_KIT05')):
    s,T,U,N,p=raw(n,d);print(n,sorted(set(s)))
    I=np.where((s=='Body_01')&(abs(T[:,:,1]).min(1)>60))[0];L=comps(T[I])
    for l in sorted(set(L),key=lambda l:I[L==l].min()):
        q=T[I[L==l]].reshape(-1,3);lo,hi=q.min(0).round(1),q.max(0).round(1)
        if hi[0]>-80 and lo[0]<90 and lo[1]>0:print('  first',I[L==l].min(),'last',I[L==l].max(),'n',(L==l).sum(),lo,hi)
