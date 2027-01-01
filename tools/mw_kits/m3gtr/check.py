import json,numpy as np,os,glob
from collections import Counter
V='../m3_kits_0101/build1/v1/';paths=json.load(open('snap_m1/slots.json'))
def rd(f):
    j=json.load(open(f));m=j['materials'];T=j['triangles'];I=list(T);assert set(I)==set(j['normals'])
    return I,np.array([m[T[i][0]][0] for i in I]),np.array([T[i][1] for i in I],float),np.array([T[i][2] for i in I],float),np.array([j['normals'][i] for i in I],float),m,j
print('files',len(glob.glob(V+'*.json')))
ar=lambda t:np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2
# body: every kept face identical to the installed one
a=json.load(open('raw/Body.json'));b=json.load(open(V+'Body.json'));A=a['triangles'];B=b['triangles'];ch=Counter();bad=0
for i,t in B.items():
    o=A[i];p=a['materials'][o[0]];q=b['materials'][t[0]]
    if t[1:]!=o[1:] or b['normals'][i]!=a['normals'][i]:bad+=1
    if p!=q:ch[(p[0],q[0],q[1])]+=1
gone=[i for i in A if i not in B];print('body kept',len(B),'altered',bad,'slot changes',dict(ch),'removed',Counter(a['materials'][A[i][0]][0] for i in gone))
# removed faces must be covered by KIT00: bounds only
g=np.array([A[i][1] for i in gone]);print('removed bounds',g.min((0,1)).round(1),g.max((0,1)).round(1))
for k in range(7):
    s=json.load(open(f'snap_m1/shells/KIT0{k}.json'));t=np.array(s['tri']);S=np.array(s['slot']);fn=lambda t:-np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    out=[]
    F=rd(V+f'Aero_FrontBumper_KIT0{k}.json');R=rd(V+f'Aero_RearBumper_KIT0{k}.json')
    for X in(F,R)+((rd(V+f'Aero_SideSkirt_KIT0{k}.json'),) if k else ()):
        assert all(paths[m[0]]==m[1] for m in X[5]),X[5]
        assert np.isfinite(X[2]).all() and abs(np.linalg.norm(X[4],axis=-1)-1).max()<.001
    err=0
    for q in set(S):
        d=sum(ar(X[2][X[1]==q]).sum() for X in(F,R))-ar(t[S==q]).sum();err=max(err,abs(d))
    # integral of normals and of position*area per slot: independent of how faces were cut
    m=lambda t:(fn(t).sum(0)/2,(t.mean(1)*ar(t)[:,None]).sum(0))
    M=[max(np.abs(x+y-z).max() for x,y,z in zip(m(F[2][F[1]==q]),m(R[2][R[1]==q]),m(t[S==q]))) for q in set(S)]
    # whole uncut faces present exactly with uv
    key=lambda X,U,s:Counter((c,*np.hstack((x,u)).round(4).ravel()+0.) for x,u,c in zip(X,U,s))
    un=(t[:,:,0].min(1)>=-10)|(t[:,:,0].max(1)<=-10);miss=key(t[un],np.array(s['uv'])[un],S[un])-(key(F[2],F[3],F[1])+key(R[2],R[3],R[1]))
    # left/right asymmetry of the source shell, paint only
    p=t[S=='Body_01'];c=p.mean(1);H=Counter((int(round(x/2)),int(round(abs(y)/2)),int(round(z/2)),y>0) for x,y,z in c);w=ar(p)
    print(k,'front',F[2][:,:,0].min().round(3),len(F[0]),'rear',R[2][:,:,0].max().round(3),len(R[0]),'area err %.1e'%err,'moment err %.1e'%max(M),'uncut faces missing',sum(miss.values()),'paint L/R',int(w[c[:,1]<0].sum()),int(w[c[:,1]>0].sum()))
for f in glob.glob(V+'Aero_Fender*'):
    X=rd(f);assert len(X[0])==1 and ar(X[2])[0]<.006
print('fenders ok')
