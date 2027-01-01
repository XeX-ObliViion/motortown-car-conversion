"""python match.py GEOMETRY.BIN part-regex : exact vertex share per shipped kit part against every shell in the file (after the voted offset)"""
import json,re,sys,os,numpy as np,mwgeo
class cKDTree:
    def __init__(s,X):s.X=X[np.argsort(X[:,0])]
    def query(s,q):
        o=np.empty(len(q))
        for i,p in enumerate(q):
            a,b=np.searchsorted(s.X[:,0],[p[0]-.06,p[0]+.06]);o[i]=np.linalg.norm(s.X[a:b]-p,axis=1).min() if b>a else 9
        return o,None
F,W=sys.argv[1:3];b=open(F,'rb').read();print(len(b),'JDLZ blocks',b.count(b'JDLZ'))
P=mwgeo.load(F,'.') if not b.count(b'JDLZ') else {}
n_=sorted({re.sub('_[A-E]$','',n) for n in P if 'DECAL' not in n and 'DAMAGE' not in n});print(len(P),n_[:70])
S={}
for n in sorted(P):
    if not re.search(W,n):continue
    L,i,v=P[n];X=v[:,:3]*[100,-100,100];S[n]=cKDTree(X);print(n,sum(f[23] for _,f in L)//3,X.min(0).round(1),X.max(0).round(1),[m for m,_ in L][:24])
for p in('FrontBumper','RearBumper','SideSkirt'):
    for k in range(6):
        f=f'raw/Aero_{p}_KIT0{k}.json'
        if not os.path.exists(f):continue
        q=np.array([t[1] for t in json.load(open(f))['triangles'].values()]).reshape(-1,3);q=q[::max(1,len(q)//400)];r=[]
        for n,K in S.items():
            m,o=max((np.mean(K.query(q-[o,0,0])[0]<.05),o) for o in(0,.1,.2,.3));r.append((round(float(m),2),o,n.split('_',1)[1]))
        print(p,k,sorted(r,reverse=True)[:3])
