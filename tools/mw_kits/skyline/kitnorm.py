"""kitnorm.py KIT.json BODY.json OUT.json : kit side panel, flattened rear-door normals rebuilt; its edges take the body's own normal where they lie on it"""
import sys
from lib import *
K,B,O=sys.argv[1:4];j=json.load(open(K));s,T,U,N,p=raw(K.split('/')[-1][:-5],K.rsplit('/',1)[0]+'/');bs,BT,_,BN,_=raw(B.split('/')[-1][:-5],B.rsplit('/',1)[0]+'/')
m=s=='Body_01';f=-np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);u=f/(np.linalg.norm(f,axis=1)[:,None]+1e-9);V=defaultdict(list);E=Counter();key=lambda q:tuple(q.round(2))
for i in np.where(m)[0]:
    k=[key(q) for q in T[i]]
    for v in range(3):V[k[v]].append(i);E[frozenset((k[v],k[(v+1)%3]))]+=1
edge={v for e,n in E.items() if n==1 for v in e}
bm=(bs=='Body_01')&(abs(BT[:,:,1]).min(1)>70);q=BT[bm].reshape(-1,3);qn=BN[bm].reshape(-1,3);fn=np.repeat((lambda c:c/(np.linalg.norm(c,axis=1)[:,None]+1e-9))(-np.cross(BT[bm][:,1]-BT[bm][:,0],BT[bm][:,2]-BT[bm][:,0])),3,0)
a=b=0
for i in np.where(m)[0]:
    for v in range(3):
        x=T[i,v]
        if not -80<x[0]<-40:continue
        if abs(abs(N[i,v,:2]*[1,1])-[.21,.96]).max()<.012:
            c=f[[r for r in V[key(x)] if u[r]@u[i]>.75]].sum(0);N[i,v]=c/np.linalg.norm(c);a+=1
        if key(x) in edge:
            d=np.linalg.norm(q-x,axis=1);d[fn@u[i]<.8]=9;k=d.argmin()
            if d[k]<.3:N[i,v]=qn[k];b+=1
print('rebuilt',a,'edge corners matched to the body',b)
for r,k in enumerate(j['triangles']):j['normals'][k]=N[r].tolist()
json.dump(j,open(O,'w'))
