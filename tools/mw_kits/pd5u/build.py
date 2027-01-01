"""PD5U from the approved C6 kits: Body loses the faces the C6 pass took out; stock halves get them back unchanged; Kits 1-4 = C6 parts with the police slots"""
import json,numpy as np;from collections import Counter,defaultdict;from pathlib import Path
C6=Path('../c6_0101');OUT=Path('b1');OUT.mkdir(exist_ok=True);CUT=-10.
def L(p,np_=None):
    j=json.load(open(p));N=j.get('normals') or json.load(open(np_));I=list(j['triangles']);M=[tuple(m) for m in j['materials']]
    return I,np.array([j['triangles'][i][1] for i in I],float),np.array([j['triangles'][i][2] for i in I],float),np.array([N[i] for i in I],float),[M[j['triangles'][i][0]] for i in I]
fn=lambda T:(lambda n:n/np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-12))(-np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]))
def H(T):
    h=defaultdict(list)
    for i,c in enumerate(np.round(T.mean(1)*5).astype(int)):h[tuple(c)].append(i)
    return h
def same(A,B):
    """index in B of the same face (same corners within .03, same facing) or -1"""
    h=H(B);fa,fb=fn(A),fn(B);ca=np.round(A.mean(1)*5).astype(int);o=np.full(len(A),-1)
    for i,c in enumerate(ca):
        for d in np.ndindex(3,3,3):
            for k in h.get((c[0]+d[0]-1,c[1]+d[1]-1,c[2]+d[2]-1),()):
                if fa[i]@fb[k]>.9 and np.linalg.norm(A[i][:,None]-B[k][None],axis=2).min(1).max()<.03:o[i]=k
    return o
def write(n,T,U,N,S):
    m=sorted(set(S));x={s:i for i,s in enumerate(m)};f=fn(T);n_=N/np.maximum(np.linalg.norm(N,axis=2)[...,None],1e-9);assert np.isfinite(T).all() and np.isfinite(U).all() and np.isfinite(n_).all()
    json.dump({'materials':m,'triangles':{str(i):[x[s],t,u] for i,(s,t,u) in enumerate(zip(S,T.tolist(),U.tolist()))},'normals':{str(i):v for i,v in enumerate(n_.tolist())}},open(OUT/(n+'.json'),'w'));print(n,len(T),dict(Counter(s[0] for s in S)))
def cut(T,U,N,S,front):
    o=([],[],[],[])
    for t,u,n,s in zip(T,U,N,S):
        d=(t[:,0]-CUT)*(1 if front else -1)
        if (d>=0).all():ps=[(t,u,n)]
        elif (d<=0).all():continue
        else:
            v=np.hstack([t,u,n]);P=[]
            for a in range(3):
                b=(a+1)%3
                if d[a]>=0:P.append(v[a])
                if (d[a]>0)!=(d[b]>0) and d[a]!=0 and d[b]!=0:P.append(v[a]+(v[b]-v[a])*d[a]/(d[a]-d[b]))
            ps=[]
            for q in range(1,len(P)-1):
                w=np.array([P[0],P[q],P[q+1]])
                if np.linalg.norm(np.cross(w[1,:3]-w[0,:3],w[2,:3]-w[0,:3]))>1e-6:ps.append((w[:,:3],w[:,3:5],w[:,5:]))
        for p in ps:
            for a,b in zip(o,(*p,s)):a.append(b)
    return np.array(o[0]),np.array(o[1]),np.array(o[2]),o[3]
if __name__=='__main__':
    I,T,U,N,S=L('raw/Body.json');cr=L(C6/'raw/Body.json');cf=L(C6/'in/Body.new.json',C6/'in/Body.new_norm.json')
    gone=same(cr[1],cf[1])<0;ext=np.array([s[0] in('Body_01','Bottom','Tex_CORVETTE_MISC','Tex_CORVETTE_BADGING','Window') for s in cr[4]]);g=np.where(gone&ext)[0]
    print('C6 pass took out of Body',Counter(cr[4][i][0] for i in np.where(gone)[0]))
    m=same(T,cr[1][g]);mv=m>=0;print('PD5U faces to move',Counter((S[i][0],cr[4][g[m[i]]][0]) for i in np.where(mv)[0]))
    left=~mv&np.array([s[0]=='Tex_COPSPORT_BLACK' for s in S]);print('black faces staying',left.sum(),'bbox',T[left].reshape(-1,3).min(0).round(),T[left].reshape(-1,3).max(0).round())
    w=np.where(~mv)[0];write('Body',T[w],U[w],N[w],[S[i] for i in w])
    w=np.where(mv)[0];mt=(T[w],U[w],N[w],[S[i] for i in w])
    for a,fr in(('Front',1),('Rear',0)):
        n=f'Aero_{a}Bumper_KIT00';r=L(f'raw/{n}.json');c=cut(*mt,fr);write(n,*[np.concatenate([x,y]) for x,y in zip(r[1:4],c[:3])],list(r[4])+list(c[3]))
    P={s[0]:s for f in Path('raw').glob('Aero*.json') for s in map(tuple,json.load(open(f))['materials'])};P.update({s[0]:s for s in S if 'TailLight' not in s[0] or s[0]=='TailLight'})
    SL=lambda s:P[{'Body_01':'Tex_COPSPORT_BLACK','Tex_ACC6_PDARK':'Bottom'}.get(s,s)]
    for k in range(1,5):
        for a in('FrontBumper','RearBumper','SideSkirt'):
            n=f'Aero_{a}_KIT0{k}';r=L(C6/f'in/{n}.new.json',C6/f'in/{n}.new_norm.json');write(n,r[1],r[2],r[3],[SL(s[0]) for s in r[4]])
