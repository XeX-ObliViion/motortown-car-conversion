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
# rear brakes: the front disc and caliper at the rear hub (car's own axle, x -133.3, wheel mount height 19)
b=((s=='Tex_MWG_ROTOR1')|(s=='Tex_SKYLINE_MISC'))&(T[:,:,0].min(1)>115)&(T[:,:,0].max(1)<151)&(abs(T[:,:,1]).min(1)>71.1)&(abs(T[:,:,1]).max(1)<80.1)&(T[:,:,2].max(1)<36);print('brake faces',Counter(map(str,s[b])))
# disc skin: one complete outward face each (the two-sided copies had gaps)
ri=np.where(b&(s=='Tex_MWG_ROTOR1'))[0];seen=set();drop=[]
for i in ri:
    k=frozenset(tuple(q) for q in T[i].round(2))
    if k in seen:drop.append(i)
    seen.add(k)
b[drop]=False;s2=np.ones(len(s),bool);s2[drop]=False;s,T,U,N,b=s[s2],T[s2],U[s2],N[s2],b[s2]
ri=np.where(b&(s=='Tex_MWG_ROTOR1'))[0];nn=-np.cross(T[ri,1]-T[ri,0],T[ri,2]-T[ri,0]);nn/=np.linalg.norm(nn,axis=1,keepdims=True);m0=T[ri].mean(1)
# before turning, the good side is the one that will face out afterwards: caps toward the car's middle, cone walls away from the axle
want=np.where(abs(nn[:,1])>.7,-np.sign(m0[:,1])*nn[:,1],nn[:,0]*(m0[:,0]-132.5)+nn[:,2]*(m0[:,2]-17));fl=ri[want<0]
T[fl]=T[fl][:,::-1];U[fl]=U[fl][:,::-1];N[fl]=-N[fl][:,::-1];print('disc faces',len(ri),'turned',len(fl))
# the assembly was mounted with its inner side out (open caliper box, hat behind the disc): turn it round, hub cap 79.5 (spokes start at 80.5)
def turn(X):
    X=X.copy();y=X[:,:,1];X[:,:,1]=np.sign(y)*(150.7-abs(y));return X[:,::-1]
bt=turn(T[b]);bn=(N[b]*[1,-1,1])[:,::-1];bu=U[b][:,::-1];bs_=s[b]
rot=bs_=='Tex_MWG_ROTOR1'                                  # disc had both windings: one outward skin plus its rim is enough, keep all
keep=~b;s=np.concatenate([s[keep],bs_,bs_]);T=np.concatenate([T[keep],bt,bt+[-133.3-132.5,0,2]]);U=np.concatenate([U[keep],bu,bu]);N=np.concatenate([N[keep],bn,bn])
fn=-np.cross(bt[:,1]-bt[:,0],bt[:,2]-bt[:,0]);cal=~rot&(abs(fn[:,1])>.9*np.linalg.norm(fn,axis=1));assert (fn[cal,1]*bt[cal].mean(1)[:,1]>0).all() and ((fn*bn.mean(1)).sum(1)>=-1e-6).all()
print('brakes y',abs(bt[rot][:,:,1]).min().round(1),abs(bt[rot][:,:,1]).max().round(1),'caliper',abs(bt[~rot][:,:,1]).min().round(1),abs(bt[~rot][:,:,1]).max().round(1))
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
