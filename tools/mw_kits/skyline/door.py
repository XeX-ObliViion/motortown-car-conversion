"""door.py IN.json OUT.json : one clean door gap on the stock body.
The door-frame panels hidden behind the skin poked through it (a second broken line) -> kept at least .6 cm under it;
the hairline split at the bottom of the gap is closed; the flattened normals on the rear edge are rebuilt from the faces."""
import sys;sys.path.insert(0,'.');sys.path.insert(0,'door')
from lib import *
from comp import comps
from poke2 import hmap
IN,OUT=sys.argv[1:3];j=json.load(open(IN));s,T,U,N,p=raw(IN.split('/')[-1][:-5],IN.rsplit('/',1)[0]+'/')
W=np.array([(i,k,8-i-k) for i in range(9) for k in range(9-i)])/8
FLAT=np.array([.21,.96])
for sd in(-1,1):
    I=np.where((s=='Body_01')&((T[:,:,1]*sd).min(1)>60))[0];L=comps(T[I]);C=[I[L==l] for l in set(L)]
    big=max(C,key=lambda c:len(c) if np.ptp(T[c][:,:,0])>200 else 0)                 # wings, quarters, sills
    side=[c for c in C if 60<np.ptp(T[c][:,:,0])<200 and np.ptp(T[c][:,:,2])>50]
    door=min(side,key=len);jamb=max(side,key=len);print('side',sd,'skin',len(big),'door',len(door),'frame',len(jamb))
    X=T[np.r_[big,door]]*[1,sd,1]
    # 1 weld the two halves of the gap
    def edge(c):
        E=Counter();
        for t in T[c]:
            k=[tuple(q.round(3)) for q in t]
            for a,b in((0,1),(1,2),(2,0)):E[frozenset((k[a],k[b]))]+=1
        return np.array(sorted({v for e,n in E.items() if n==1 for v in e}))
    a,b=edge(door),edge(big);d=np.linalg.norm(a[:,None]-b[None],axis=2);mp={};n=0;far=[]
    for i in range(len(a)):
        k=d[i].argmin()
        if d[i,k]<.45 and d[:,k].argmin()==i:m=(a[i]+b[k])/2;mp[tuple(a[i])]=m;mp[tuple(b[k])]=m;n+=1
        else:far.append((a[i].round(1).tolist(),d[i,k].round(2)))
    # one side's door is already joined to the wing by a few edges: close the split inside that piece too
    b=np.array([e for e in b if tuple(e) not in mp and e[0]>55 and e[2]<74.5]);d=np.linalg.norm(b[:,None]-b[None],axis=2)+99*np.eye(len(b));w=0
    for i in range(len(b)):
        k=d[i].argmin()
        if i<k and d[i,k]<.25 and d[k].argmin()==i:m=(b[i]+b[k])/2;mp[tuple(b[i])]=m;mp[tuple(b[k])]=m;w+=1
    print('  closed inside the skin',w,[x.round(1).tolist() for x in b if tuple(x) in mp][:4])
    for i in np.r_[big,door]:
        for v in range(3):
            m=mp.get(tuple(T[i,v].round(3)))
            if m is not None:T[i,v]=m
    print('  gap points closed',n,'of',len(a),'open',far[:12])
    # 2 frame panels stay behind the skin
    X=T[np.r_[big,door]]*[1,sd,1];J=T[jamb]*[1,sd,1];q=J.reshape(-1,3);h=hmap(X,q)
    ok=h>60;print('  frame out of the skin before %.2f'%(q[ok,1]-h[ok]).max(),'points over .6 line',((q[:,1]>h-.6)&ok).sum())
    q[:,1]=np.where(ok,np.minimum(q[:,1],h-.6),q[:,1]);J=q.reshape(-1,3,3)
    for it in range(30):
        g=(W@J).reshape(-1,3);e=(g[:,1]-hmap(X,g)).reshape(len(J),-1);e[e>50]=-9;w=e.max(1);bad=np.where(w>-.3)[0]
        if not len(bad):break
        need=defaultdict(float)
        for i in bad:
            for v in range(3):k=tuple(J[i,v].round(3));need[k]=max(need[k],w[i]+.35)
        for i in range(len(J)):
            for v in range(3):J[i,v,1]-=need.get(tuple(J[i,v].round(3)),0)
    print('  rounds',it,'still close',len(bad));T[jamb]=J*[1,sd,1]
    # 3 rebuild flattened normals, door and skin separately so the gap bottom stays crisp
    for c in(big,door):
        t=T[c];f=-np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);u=f/(np.linalg.norm(f,axis=1)[:,None]+1e-9);V=defaultdict(list)
        for r in range(len(c)):
            for v in range(3):V[tuple(t[r,v].round(3))].append(r)
        n=0
        for r,i in enumerate(c):
            for v in range(3):
                if abs(N[i,v]*[1,sd,1]-[.21,.96,N[i,v,2]]).max()<.012 and -80<T[i,v,0]<-40:
                    Q=[k for k in V[tuple(t[r,v].round(3))] if u[k]@u[r]>.75];m=f[Q].sum(0);N[i,v]=m/np.linalg.norm(m);n+=1
        print('  normals rebuilt',n)
for r,k in enumerate(j['triangles']):j['triangles'][k][1]=T[r].tolist();j['normals'][k]=N[r].tolist()
json.dump(j,open(OUT,'w'))
