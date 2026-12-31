"""python cabin.py IN/Body.json OUT/Body.json : lower the sill cover under the mirrors, clean cargo area"""
import json,sys,numpy as np
from collections import Counter
j=json.load(open(sys.argv[1]));mt=[a[0] for a in j['materials']]
K=list(j['triangles']);M=np.array([mt[j['triangles'][k][0]] for k in K]);T=np.array([j['triangles'][k][1] for k in K],float);N=np.array([j['normals'][k] for k in K],float);U=[j['triangles'][k][2] for k in K]
# 1. sill cover quads: lower everything but the edge that meets the window seal
g=(M=='Tex_ACVIP_BLACK')&(abs(T[:,:,1]).min(1)>74.5)&(abs(T[:,:,1]).max(1)<89)&(T[:,:,2].min(1)>62)&(T[:,:,2].max(1)<70.6)&((T[:,:,0].max(1)-T[:,:,0].min(1))>9)
q=T[g];mv=abs(q[:,:,1])>77.6;q[:,:,2]-=np.where(mv,6,0);q[:,:,1]-=np.where(mv,np.sign(q[:,:,1])*1.5,0);q[:,:,2]-=np.where(~mv&(q[:,:,0]>5),2.5,0);T[g]=q;print('sill cover faces lowered',g.sum())
# 2. cargo shreds
CX=-146.
cab=np.isin(M,['Tex_ACVIP_PLAST','Tex_ACVIP_SEAT','Tex_ACVIP_CARPET'])&(T[:,:,0].min(1)<-95)
ids=np.where(cab)[0];v,i=np.unique(T[ids].reshape(-1,3).round(1),axis=0,return_inverse=True);i=i.reshape(-1,3);p=list(range(len(v)))
def f(a):
    while p[a]!=a:p[a]=p[p[a]];a=p[a]
    return a
for a,b,c in i:p[f(a)]=f(b);p[f(b)]=f(c)
r=np.array([f(a) for a in i[:,0]]);kill=np.zeros(len(K),bool);cut=np.zeros(len(K),bool);pit=None
for c in set(r):
    k=ids[r==c];lo,hi=T[k].reshape(-1,3).min(0),T[k].reshape(-1,3).max(0)
    if hi[0]<-149:
        if len(k)>100:pit=k
        kill[k]=1;print('removed torn piece',len(k),lo.round(),hi.round())
    elif lo[0]<CX and lo[2]>60:cut[k]=1;print('trimmed at the rear',len(k),lo.round(),hi.round())
new=[];swatch=U[pit[0]][0]
def add(P,n=None,mat='Tex_ACVIP_PLAST',uv=None):
    P=np.array(P,float);fn=-np.cross(P[1]-P[0],P[2]-P[0]);l=np.linalg.norm(fn)
    if l<1e-6:return
    new.append((mat,P,uv or [list(swatch)]*3,np.array(n) if n is not None else np.array([fn/l]*3)))
seg=[]
for k in np.where(cut)[0]:
    P=T[k];s=P[:,0]<CX
    if not s.any():continue
    kill[k]=1
    if s.all():continue
    poly=[];uu=np.array(U[k],float)
    for a in range(3):
        b=(a+1)%3
        if not s[a]:poly.append((P[a],uu[a],N[k][a]))
        if s[a]!=s[b]:
            t=(CX-P[a,0])/(P[b,0]-P[a,0]);poly.append((P[a]+t*(P[b]-P[a]),uu[a]+t*(uu[b]-uu[a]),N[k][a]+t*(N[k][b]-N[k][a])))
    on=[x[0] for x in poly if abs(x[0][0]-CX)<1e-6]
    if len(on)==2:seg.append((on[0],on[1],M[k]))
    for a in range(1,len(poly)-1):
        w=[poly[0],poly[a],poly[a+1]];add([x[0] for x in w],[x[2] for x in w],M[k],[x[1].tolist() for x in w])
def hull(Q):
    Q=sorted(set(map(tuple,Q.round(3))));h=[]
    for R in(Q,Q[::-1]):
        l=[]
        for p_ in R:
            while len(l)>1 and (l[-1][0]-l[-2][0])*(p_[1]-l[-2][1])-(l[-1][1]-l[-2][1])*(p_[0]-l[-2][0])<=0:l.pop()
            l.append(p_)
        h+=l[:-1]
    return h
for sd in(-1,1):   # one flat end plate per rail, facing back
    S=[x for x in seg if x[0][1]*sd>0]
    if S:
        h=hull(np.array([y[1:] for x in S for y in x[:2]]));print('rail end plate',sd,len(h),'points')
        for a in range(1,len(h)-1):
            P=np.array([[CX,*h[0]],[CX,*h[a]],[CX,*h[a+1]]])
            if -np.cross(P[1]-P[0],P[2]-P[0])[0]>0:P=P[[1,0,2]]
            add(P)
# 3. closed liner from the glass edge down
edge=np.array([[-194.6,0,81],[-192.3,12.3,80.7],[-185.1,24.9,80.1],[-174.7,35.6,79.7],[-161.7,44.6,79],[-145.4,54.1,79],[-128.9,61.9,79.2]])
c=np.array([-140.,0,0]);mid=lambda A,n=3:np.array([A[a]+(A[a+1]-A[a])*t/n for a in range(len(A)-1) for t in range(n)]+[A[-1]])
E_=mid(edge);out=E_-c;out[:,2]=0;out/=np.linalg.norm(out,axis=1)[:,None]
R0=E_+out*1.2+[0,0,-.9]                                   # just under the glass edge
deep=np.ones(len(E_));R1=E_-out*(1+3*deep)[:,None];R1[:,2]=np.where(E_[:,0]<=-150,51,65.8)   # stay above every kit's wheel well
R2=R1.copy();R2[:,0]=np.minimum(R1[:,0]+0,-150);R2[:,1]=0;R2[:,0]=np.maximum(R2[:,0],-190)
def quad(a,b,c_,d,want):
    for P in([a,b,c_],[a,c_,d]):
        P=np.array(P)
        if -np.cross(P[1]-P[0],P[2]-P[0])@want<0:P=P[[0,2,1]]
        add(P)
for sd in(1,-1):
    s=np.array([1,sd,1])
    for a in range(len(E_)-1):
        w=-(out[a]+out[a+1])*s+[0,0,.2];quad(R0[a]*s,R0[a+1]*s,R1[a+1]*s,R1[a]*s,w)
        for i in(-1,-2):   # round wall: shade it as one curve
            m_,P_,u_,n_=new[i];o_=P_-c*s;o_[:,2]=0;o_=-o_/np.linalg.norm(o_,axis=1)[:,None]+[0,0,.1];new[i]=(m_,P_,u_,o_/np.linalg.norm(o_,axis=1)[:,None])
        if E_[a][0]<=-150 and E_[a+1][0]<=-150:quad(R1[a]*s,R1[a+1]*s,np.array([-150,R1[a+1][1],51])*s,np.array([-150,R1[a][1],51])*s,np.array([0,0,1.]))
        else:quad(R1[a]*s,R1[a+1]*s,(R1[a+1]-[0,10,0])*s,(R1[a]-[0,10,0])*s,np.array([0,0,1.]))
    quad(np.array([-104,58,73.])*s,np.array([-104,67,73.])*s,np.array([-132,64,73.])*s,np.array([-132,58,73.])*s,np.array([0,0,1.]))
o={**j,'triangles':{},'normals':{}};n=0
for k in np.where(~kill)[0]:
    o['triangles'][K[k]]=[j['triangles'][K[k]][0],T[k].tolist(),U[k]];o['normals'][K[k]]=N[k].tolist()
nid=max(int(k) for k in K)+1
for m,P,u,nn in new:o['triangles'][str(nid)]=[mt.index(m),P.tolist(),u];o['normals'][str(nid)]=nn.tolist();nid+=1
json.dump(o,open(sys.argv[2],'w'));print('Body',len(K),'->',len(o['triangles']),'added',len(new))
