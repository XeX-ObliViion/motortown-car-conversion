"""Black cubes around the PD5U windows: the seal ribbon overlaps the glass by 1 cm, but the shell clamp left part of that
overlap in the glass surface instead of behind it. Overlap points go to one depth behind the glass -> v3/Body.json.
Needs w/lab_all.npy from lab.py."""
import sys;sys.argv=['x'];import build;from build import *
DEPTH=.6
I,T,U,N,S=L('v2/Body.json');lab=np.load('w/lab_all.npy');W=T[[s[0]=='Window' for s in S]];wn=fn(W)
E=defaultdict(list)
for t,n in zip(W,wn):
    for a in range(3):
        k=[tuple(np.round(t[b]/.05).astype(int)) for b in(a,a-1)];E[tuple(sorted(k))].append((t[a],t[a-1],n,t.mean(0)))
B=[v[0] for v in E.values() if len(v)==1];a=np.array([b[0] for b in B]);ab=np.array([b[1] for b in B])-a;bn=np.array([b[2] for b in B]);bc=np.array([b[3] for b in B]);L2=(ab**2).sum(1)
ou=np.cross(ab,bn);ou/=np.linalg.norm(ou,axis=1)[:,None];ou*=-np.sign(((bc-a)*ou).sum(1))[:,None]   # in-plane, away from the glass
def rel(p):
    """nearest glass border edge, cm outside it, cm in front of the glass (negative = behind)"""
    c=a+np.clip(((p-a)*ab).sum(1)/L2,0,1)[:,None]*ab;k=np.linalg.norm(c-p,axis=1).argmin();d=p-c[k];return k,d@ou[k],d@bn[k]
if __name__=='__main__':
    g=np.where(lab=='glass')[0];memo={};T2=T.copy()
    for i in g:
        for c in range(3):
            q=tuple(np.round(T[i,c],3))
            if q not in memo:
                k,o,h=rel(T[i,c]);memo[q]=T[i,c]-(h+DEPTH)*bn[k] if o<0 and h>-DEPTH else T[i,c]
            T2[i,c]=memo[q]
    w=np.random.default_rng(0).dirichlet((1,1,1),12)
    def front(X):   # the last 3 mm may slope through the glass plane on its way under the hatch frame
        r=[rel(p)[1:] for i in g[::2] for p in w@X[i]];return int(sum(o<-.35 and h>-.1 for o,h in r)),len(r)
    print('points moved',sum(np.abs(np.array(k)-v).max()>.002 for k,v in memo.items()),'max cm',np.abs(T2-T).max().round(2),'seal samples in or in front of the glass: before',front(T),'after',front(T2))
    assert (np.abs(T2-T).max((1,2))>0).nonzero()[0].size<=len(g) and front(T2)[0]==0
    build.OUT=Path('v3');build.OUT.mkdir(exist_ok=True);build.write('Body',T2,U,N,S)
