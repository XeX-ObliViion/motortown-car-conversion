"""kit5.py OUT [KIT05]: the kit side = the stock faces moved to the kit's own points (same texture coordinates), nothing missing.
Points the old build only lifted 0.6 cm off the stock body go back onto it, so the panel ends exactly on the body."""
import sys,json
from lib import *
OUT=sys.argv[1];KIT=sys.argv[2] if len(sys.argv)>2 else 'KIT05'
SL=('Body_01','Tex_SKYLINE_BADGING','Tex_SKYLINE_MISC')
bs,B,BU,BN,bp=raw('Body');src={p:raw(f'Aero_{p}_{KIT}') for p in('SideSkirt','FrontBumper','RearBumper')}
H=defaultdict(list)
for nm,(s,T,U,N,_) in src.items():
    for a,t,u,n in zip(s,T,U,N):
        if a in SL:
            for p,w,q in zip(t,u,n):H[tuple(np.round(w,3)+0.)].append((p,w,nm,q))
def look(p,w,n):
    r=None
    for dx in(-.001,0,.001):
        for dy in(-.001,0,.001):
            for q,x,nm,m in H.get(tuple(np.round(w+[dx,dy],3)+0.),()):
                if abs(x-w).max()<3e-4 and abs(q[0]-p[0])<3 and q[1]*p[1]>=-1:
                    d=np.linalg.norm(q-p)
                    if d<13:
                        c=d+2*(1-n@m)+(.3 if nm!='SideSkirt' else 0)   # nearest point, same facing
                        if r is None or c<r[0]:r=(c,q,m,d)
    return r
m=np.isin(bs,SL)&(abs(B[:,:,1]).max(1)>60)&(B[:,:,2].max(1)<95);I=np.where(m)[0]
Q=B[I].copy();M=BN[I].copy();D=np.zeros((len(I),3))
for i,k in enumerate(I):
    for c in range(3):
        r=look(B[k,c],BU[k,c],BN[k,c])
        if r and r[3]>.66:D[i,c]=r[3];Q[i,c]=r[1];M[i,c]=r[2]
mv=D.max(1)>0
s,T,U,N,sp=src['SideSkirt']
ck=lambda t:t.mean(0)
def same(A,C,tol):
    """for each triangle of A: is there a triangle in C with the same corners (any order)"""
    o=np.full(len(A),-1);cc=C.mean(1)
    for i,a in enumerate(A):
        for j in np.where((abs(cc-a.mean(0))<tol).all(1))[0]:
            if all(np.linalg.norm(C[j]-p,axis=1).min()<tol for p in a):o[i]=j;break
    return o
hit=same(T,Q[mv],.75);back=same(Q[mv],T,.75)
flat=same(T,B[I],.75)>=0
rest=(hit<0)&~flat
print('moved faces',mv.sum(),'| already in kit',(back>=0).sum(),'| restored',(back<0).sum(),'| kit faces matched',(hit>=0).sum(),'only lifted copies of stock',((hit<0)&flat).sum(),'no stock twin',rest.sum())
c=T[rest].mean(1)
if len(c):print('  no twin at x',np.percentile(c[:,0],[0,25,50,75,100]).round(),'z',c[:,2].min().round(),c[:,2].max().round(),Counter(s[rest]))
P=np.concatenate([Q[mv],T[rest]]);UU=np.concatenate([BU[I][mv],U[rest]]);NN=np.concatenate([M[mv],N[rest]]);S=np.concatenate([bs[I][mv],s[rest]])
# where the panel lies exactly on the stock body it would flicker: keep it at least .08 cm outside
from poke2 import hmap
W=np.array([(i,j,6-i-j) for i in range(7) for j in range(7-i)])/6
for sd in(-1,1):
    X=B[bs=='Body_01']*[1,sd,1];X=X[X[:,:,1].max(1)>45]
    for it in range(12):
        Y=P*[1,sd,1];f=np.where((S=='Body_01')&(Y[:,:,1].min(1)>60)&((NN[:,:,1]*sd).min(1)>.5))[0];q=(W@Y[f]).reshape(-1,3);d=(q[:,1]-hmap(X,q)).reshape(len(f),-1)
        bad=(d>-1.)&(d<.06);need=defaultdict(float)
        for r,i in enumerate(f):
            if bad[r].any():
                j=np.where(bad[r])[0]
                for k in j:
                    for v in range(3):
                        if W[k,v]>.3:key=tuple(P[i,v].round(3));need[key]=max(need[key],.08-d[r,k])
        if not need:break
        for i in range(len(P)):
            for v in range(3):
                a=need.get(tuple(P[i,v].round(3)))
                if a:P[i,v,1]+=sd*a
    print('lift',sd,'rounds',it,'left',len(need))
# 4 mm notch the old build left in the arch lip groove, both sides
for sd in(-1,1):
    Y=P[S=='Body_01'].reshape(-1,3);u_=UU[S=='Body_01'].reshape(-1,2);n_=NN[S=='Body_01'].reshape(-1,3);G=[]
    for x,z in((-97.18,20.9),(-94.6,20.93),(-94.56,20.27),(-97.18,20.51)):
        m=np.where((abs(Y[:,0]-x)<.03)&(abs(Y[:,2]-z)<.03)&(Y[:,1]*sd>90))[0];G.append(m[0])
    A=[(G[0],G[1],G[2]),(G[0],G[2],G[3])];t_=np.array([Y[list(a)] for a in A]);w_=np.cross(t_[:,1]-t_[:,0],t_[:,2]-t_[:,0])
    if (-w_[0,1])*sd<0:A=[a[::-1] for a in A]
    ix=np.array(A);P=np.concatenate([P,Y[ix]]);UU=np.concatenate([UU,u_[ix]]);NN=np.concatenate([NN,n_[ix]]);S=np.concatenate([S,['Body_01']*2])
# the GT wing badge: the whole stock badge laid on the kit's skin (the old build kept one scrap of it)
from poke2 import hmap
gt=lambda s,U:(s=='Tex_SKYLINE_BADGING')&(U[:,:,0].max(1)<.2)&(U[:,:,1].min(1)>.37)&(U[:,:,1].max(1)<.6)
k=~gt(S,UU);P,UU,NN,S=P[k],UU[k],NN[k],S[k]
for sd in(-1,1):
    g=np.where(gt(bs,BU)&(B[:,0,1]*sd>0))[0];X=P[S=='Body_01']*[1,sd,1];t=B[g].copy();h=hmap(X,t.reshape(-1,3)).reshape(-1,3)
    print('badge',sd,len(g),'stock y',abs(t[:,:,1]).max().round(2),'kit skin',h.min().round(2),h.max().round(2))
    if h.min()>60:t[:,:,1]=sd*(np.maximum(h,abs(t[:,:,1]))+.12);P=np.concatenate([P,t]);UU=np.concatenate([UU,BU[g]]);NN=np.concatenate([NN,BN[g]]);S=np.concatenate([S,bs[g]])
a=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)>1e-3;P,UU,NN,S=P[a],UU[a],NN[a],S[a]
nm=sorted(set(S));path={**bp,**sp}
json.dump({'materials':[[n,path[n]] for n in nm],'triangles':{str(i):[nm.index(x),p.tolist(),u.tolist()] for i,(x,p,u) in enumerate(zip(S,P,UU))},'normals':{str(i):n.tolist() for i,n in enumerate(NN)}},open(f'{OUT}/Aero_SideSkirt_{KIT}.json','w'));print('faces',len(T),'->',len(P))
