"""lamps.py OUT: lamps, wing repeaters and rear brakes of the MW R34 (writes changed meshes as OUT/<name>.json)"""
import sys,json
from lib import *
O=sys.argv[1];BR='/Game/Cars/Models/MW_SKYLINE/MI_Lamp_Signal_%s_R.MI_Lamp_Signal_%s_R'
def save(n,s,T,U,N,p):
    nm=sorted(set(s));json.dump({'materials':[[a,p[a]] for a in nm],'triangles':{str(i):[nm.index(a),t.tolist(),u.tolist()] for i,(a,t,u) in enumerate(zip(s,T,U))},'normals':{str(i):q.tolist() for i,q in enumerate(N)}},open(f'{O}/{n}.json','w'));print(n,len(s),dict(Counter(map(str,s[np.isin(s,LS)]))))
LS=('TailLight','ReverseLight','LeftSignalLight','RightSignalLight')
side=lambda y:np.where(y<0,'LeftSignalLight','RightSignalLight')
def load(n):
    s,T,U,N,p=raw(n);return s.astype('U40'),T.copy(),U.copy(),N.copy(),dict(p)
# body: inner rounds red, only the yellow centre is the turn signal
s,T,U,N,p=load('Body');c=T.mean(1);sig=np.isin(s,LS[2:]);rear=sig&(c[:,0]<-200)
r=np.hypot(U[:,:,0]-.2337,(U[:,:,1]-.3008)/2.07).max(1);ring=rear&(r>=.09);s[ring]='TailLight';print('ring',ring.sum(),'centre',(rear&~ring).sum())
# wing repeaters: the whole little lamp (half of it was plain trim), drawn with the amber part of the lamp texture
rep=(abs(c[:,0]-85)<5)&(abs(c[:,2]-52.4)<2.6)&(abs(c[:,1])>83)&(sig|(s=='Tex_SKYLINE_MISC'));assert rep.sum()==16,rep.sum()
s[rep]=side(c[rep,1]);u=U[rep];U[rep]=np.stack([.19+(u[...,0]-.357)/.119*.09,.21+u[...,1]/.188*.18],2)
# cabin trim that stuck out through the side glass and the rear window corners: tuck it .3 under
from poke2 import hmap
cab=np.array([a.startswith('Tex_ACR34') for a in s]);gl=s=='Window';fn=-np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-9);c=T.mean(1);C=T[cab].reshape(-1,3).copy()
for sd in(-1,1):
    X=T*[1,sd,1];g=X[gl&(X[:,:,1].min(1)>25)&(abs(fn[:,1])>.3)];q=C*[1,sd,1];ok=np.where((q[:,2]>84)&(q[:,1]>30))[0];d=q[ok,1]-hmap(g,q[ok]);k=(d>-.25)&(d<4);C[ok[k],1]-=sd*(d[k]+.3);print('side glass',sd,k.sum())
Z=lambda X:X[...,[0,2,1]]
g=T[(gl|(s=='Bottom')|(s=='Body_01'))&(c[:,0]<-90)&(fn[:,2]>.15)&(c[:,2]>70)];ok=np.where((C[:,0]<-95)&(C[:,2]>70))[0];d=C[ok,2]-hmap(Z(g),Z(C[ok]));k=(d>-1.1)&(d<4);C[ok[k],2]-=d[k]+1.2;print('rear window',k.sum())
T[cab]=C.reshape(-1,3,3)
# dark door-gap strip that bulged through the paint at the top of the front door seam
D=T.reshape(-1,3);sl=np.repeat(s,3)
for sd in(-1,1):
    X=T*[1,sd,1];g=X[(s=='Body_01')&(X[:,:,1].max(1)>45)];q=D*[1,sd,1];ok=np.where((sl=='Bottom')&(q[:,0]>54)&(q[:,0]<68)&(q[:,2]>66)&(q[:,2]<76)&(q[:,1]>70))[0];d=q[ok,1]-hmap(g,q[ok]);k=(d>-.4)&(d<3);D[ok[k],1]-=sd*(d[k]+.5);print('door seam',sd,k.sum())
T=D.reshape(-1,3,3)
save('Body',s,T,U,N,p)
for k in range(6):
    n=f'Aero_FrontBumper_KIT0{k}'
    s,T,U,N,p=load(n);c=T.mean(1);sig=np.isin(s,LS[2:]);t=s=='TailLight'
    lens=sig&(U[:,:,0].min(1)>.5)&(np.ptp(U[:,:,0],1)>.1)&(abs(c[:,1])>50)
    grille=sig&~lens;s[grille]='Tex_SKYLINE_MISC';p.setdefault('Tex_SKYLINE_MISC','/Game/Cars/Models/MW_SKYLINE/MI_SKYLINE_MISC.MI_SKYLINE_MISC')
    if t.any():
        assert not lens.any();s[t]=side(c[t,1])
        for a,q in(('LeftSignalLight','L'),('RightSignalLight','R')):p[a]=BR%(q,q)
    if grille.any() or t.any():print(k,'lens',lens.sum(),'grille faces',grille.sum(),'lamp faces',t.sum());save(n,s,T,U,N,p)
# kit 5 rear bumper: clear caps over the yellow centres = the same turn signals
s,T,U,N,p=load('Aero_RearBumper_KIT05');c=T.mean(1);t=(s=='TailLight');assert t.sum()==144 and (abs(c[t,1])>41).all();s[t]=side(c[t,1])
for a,q in(('LeftSignalLight','L'),('RightSignalLight','R')):p[a]=BR%(q,q)
save('Aero_RearBumper_KIT05',s,T,U,N,p)
