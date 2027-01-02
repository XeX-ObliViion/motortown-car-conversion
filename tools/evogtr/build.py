"""Evo GTR body, second version: the UNTOUCHED Evo VIII panels; only the front quarters are pushed out (flat faces between two creases),
the rear flares are own panels standing proud of door, quarter and bumper. Exact normals (inverse transpose of the push-out). -> v2/meshes.npz"""
import numpy as np
from collections import defaultdict
from pathlib import Path
from hmap import *
from pts import samp,fill,un
R=Path('..');L=np.load(R/'lead2l/meshes.npz',allow_pickle=False);O=np.load('orig.npz');LS=[str(s) for s in L['slots']];OS=[str(s) for s in O['slots']]
ss=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
unit=lambda v:v/np.maximum(1e-12,np.linalg.norm(v,axis=-1,keepdims=True))
fnorm=lambda t:unit(-np.cross(t[:,1,:3]-t[:,0,:3],t[:,2,:3]-t[:,0,:3]))
out=defaultdict(list)
def put(part,slot,t,tag):
    t=np.asarray(t,float).reshape(-1,3,8)
    k=np.linalg.norm(np.cross(t[:,1,:3]-t[:,0,:3],t[:,2,:3]-t[:,0,:3]),axis=1)>1e-6
    if k.any():out[part].append((slot,t[k],tag))
def lead(part,src=None,keep=None):
    m=np.ones(len(L[part+'_source']),bool) if src is None else np.isin(L[part+'_source'],src);t=np.concatenate([L[part+'_pos'],L[part+'_normal'],L[part+'_uv']],2)[m].astype(float);s=L[part+'_slot'][m][:,0].astype(int);g=L[part+'_source'][m]
    if keep is not None:k=keep(t);t,s,g=t[k],s[k],g[k]
    return t,s,g
def putlead(part,*a,fn=None):
    t,s,g=lead(part,*a)
    if fn:t=fn(t)
    for i in set(s):
        for q in set(g[s==i]):put(part,LS[i],t[(s==i)&(g==q)],q)
def orig(k):return np.concatenate([O[k+'_pos'],O[k+'_normal'],O[k+'_uv']],2).astype(float)
# ---------- mesh tools: edge rules depend on the edge only, so neighbours stay joined
def refine(t,h,reg,n=7):
    for _ in range(n):
        p=t[...,:3];e=np.stack([p[:,0]-p[:,1],p[:,1]-p[:,2],p[:,2]-p[:,0]],1);l=np.linalg.norm(e,axis=2);mid=np.stack([p[:,0]+p[:,1],p[:,1]+p[:,2],p[:,2]+p[:,0]],1)/2
        s=(l>h)&reg(mid.reshape(-1,3)).reshape(-1,3);c=s.sum(1)
        if not c.any():break
        o=[t[c==0]]
        for r in range(3):       # rotate so that the split edge is 0-1
            k=(c==1)&s[:,r];a,b,d=(t[k][:,(r+i)%3] for i in range(3));m=(a+b)/2;o+=[np.stack([a,m,d],1),np.stack([m,b,d],1)]
            k=(c==2)&~s[:,(r+2)%3];a,b,d=(t[k][:,(r+i)%3] for i in range(3));m,w=(a+b)/2,(b+d)/2;o+=[np.stack([m,b,w],1),np.stack([a,m,w],1),np.stack([a,w,d],1)]
        k=c==3;a,b,d=(t[k][:,i] for i in range(3));m,w,q=(a+b)/2,(b+d)/2,(d+a)/2;o+=[np.stack([a,m,q],1),np.stack([m,b,w],1),np.stack([q,w,d],1),np.stack([m,w,q],1)];t=np.concatenate(o)
    return t
def split(t,f,near=None):
    """cut along f=0; returns (f>0 side, f<0 side)"""
    v=f(t.reshape(-1,8)).reshape(-1,3);v=np.where(abs(v)<1e-4,0,v);P=[t[(v>=0).all(1)&(v>0).any(1)]];N=[t[(v<=0).all(1)]];k=(v>0).any(1)&(v<0).any(1);t,v=t[k],v[k]
    def cross(a,b,va,vb):
        lo,hi=a.copy(),b.copy();sa=np.sign(va)
        for _ in range(18):
            m=(lo+hi)/2;s=np.sign(f(m));c=(s==sa)[:,None];lo=np.where(c,m,lo);hi=np.where(c,hi,m)
        return (lo+hi)/2
    for r in range(3):
        a,b,c=(t[:,(r+i)%3] for i in range(3));va,vb,vc=(v[:,(r+i)%3] for i in range(3))
        k=(va!=0)&(np.sign(va)!=np.sign(vb))&(np.sign(va)!=np.sign(vc))&(vb*vc>0)
        if k.any():
            A,B_,C,x=a[k],b[k],c[k],va[k];m=cross(A,B_,x,vb[k]);w=cross(A,C,x,vc[k]);one=np.stack([A,m,w],1);two=np.concatenate([np.stack([m,B_,C],1),np.stack([m,C,w],1)]);dd=np.r_[x,x]
            P+=[one[x>0],two[dd<0]];N+=[one[x<0],two[dd>0]]
        k=(va==0)&(vb*vc<0)
        if k.any():
            A,B_,C=a[k],b[k],c[k];m=cross(B_,C,vb[k],vc[k]);q1,q2=np.stack([A,B_,m],1),np.stack([A,m,C],1);x=vb[k];P+=[q1[x>0],q2[x<0]];N+=[q1[x<0],q2[x>0]]
    return np.concatenate(P),np.concatenate(N)
def poly(pp,ax):
    """signed distance-like function, >0 inside a (not necessarily convex) polygon"""
    pp=np.array(pp,float);a=pp;b=np.roll(pp,-1,0)
    def f(v):
        q=v[:,ax];d=np.full(len(q),1e9);ins=np.zeros(len(q),bool)
        for p,r in zip(a,b):
            e=r-p;w=q-p;h=np.clip((w@e)/(e@e),0,1);d=np.minimum(d,np.linalg.norm(w-h[:,None]*e,axis=1));c=((p[1]<=q[:,1])!=(r[1]<=q[:,1]));x=p[0]+(q[:,1]-p[1])*e[0]/(e[1] if e[1] else 1e-12);ins^=c&(q[:,0]<x)
        return np.where(ins,d,-d)
    return f
def rnd(pp,r,n=5):
    """round the corners of a polygon"""
    pp=np.array(pp,float);o=[]
    for a,b,c in zip(np.roll(pp,1,0),pp,np.roll(pp,-1,0)):
        u,w=unit(a-b),unit(c-b);k=min(r,np.linalg.norm(a-b)*.48,np.linalg.norm(c-b)*.48);p,q=b+u*k,b+w*k;o+=[(1-s)**2*p+2*s*(1-s)*b+s*s*q for s in np.linspace(0,1,n)]
    return np.array(o)
def dens(pp,h=1.):
    pp=np.array(pp,float);o=[]
    for a,b in zip(pp,np.roll(pp,-1,0)):n=max(1,int(np.ceil(np.linalg.norm(b-a)/h)));o+=[a+(b-a)*i/n for i in range(n)]
    return np.array(o)
def uvplane(t,ax=(0,2),s=12.):t[...,6:8]=t[...,list(ax)]/s;return t
def quads(a,b,outward,loop=True,uv=12.):
    """strip between two point rows, facing outward(centre)"""
    a,b=np.array(a,float),np.array(b,float)
    if loop:a,b=np.vstack([a,a[:1]]),np.vstack([b,b[:1]])
    t=np.concatenate([np.stack([a[:-1],a[1:],b[1:]],1),np.stack([a[:-1],b[1:],b[:-1]],1)]);t=np.concatenate([t,np.zeros((len(t),3,5))],2);n=fnorm(t);w=outward(t[...,:3].mean(1));k=(n*w).sum(1)<0;t[k]=t[k][:,::-1];n[k]*=-1;t[...,3:6]=n[:,None];i=np.argsort(abs(n).mean(0))[:2];return uvplane(t,sorted(i),uv)
# ---------- curves, all in side view (x,z), from the photos
G_=np.array([(20.,93.9),(24,92.9)])
DGAP=np.array([(24,92.9),(33.6,94.3),(46.8,100.8),(58.8,108.4),(70.7,114.6),(73.7,116.3),(90,120.3)])      # rear door gap: z, -x
LINE=np.array([(-74.2,25.8),(-77.8,32.9),(-87.1,48.5),(-95.6,63.2),(-97.6,65.2),(-102.2,66.9),(-114.9,70.1),(-128.2,71.4),(-142.1,71.7),(-156.8,71.3),(-172.6,70.3),(-191.2,69.2)])
REAR=np.array([(-191.2,69.2),(-190.4,66),(-190.8,55),(-191.2,45),(-192.6,36.3),(-195.6,29.4),(-195.9,25.6)])
BOT=np.array([(-195.9,25.6),(-181.4,24.4),(-163.2,22.4)])
VR=[(-148.6,63.2),(-190.1,66.2),(-190.5,54.9),(-164.6,51.5)];VF=[(112.,65.2),(86.4,65.6),(85.6,54.4),(98.4,53.6)]
WF,WR=4.7,5.1
m=np.load('maps.npz');A0=m['A']
def blur(M,s):
    n=int(3*s/G);k=np.exp(-.5*(np.arange(-n,n+1)*G/s)**2);k/=k.sum();P=np.pad(M,n,mode='edge');P=np.apply_along_axis(lambda r:np.convolve(r,k,'valid'),1,P);return np.apply_along_axis(lambda r:np.convolve(r,k,'valid'),0,P)
def dist(pts):
    a,b=pts[:-1],pts[1:]
    def f(x,z):
        q=np.c_[np.ravel(x),np.ravel(z)];d=np.full(len(q),1e9)
        for p,r in zip(a,b):e=r-p;w=q-p;h=np.clip((w@e)/(e@e),0,1);d=np.minimum(d,np.linalg.norm(w-h[:,None]*e,axis=1))
        return d
    return f
rc=lambda t,w:np.where(t<-w,0,np.where(t>w,t,(t+w)**2/(4*w)))        # ramp max(0,t) with a small rounding w
def ramp(t,w=.06):return rc(t,w)-rc(t-1,w)                            # 0..1 straight ramp with slightly rounded ends
# front quarter -----------------------------------------------------
Ctop=np.array([(60,68.6),(86,67.6),(106,66.9),(125,66.2),(140,65.6),(156,64.9),(168,64.6),(200,64.6)])   # lower crease (user's line over the arch)
Cz=lambda x:np.interp(x,Ctop[:,0],Ctop[:,1])
Btop=np.array([(60,84.5),(90,84.5),(104,84.5),(120,82.8),(135,79.8),(150,75.6),(160,71.6),(168,67.6),(200,67)])           # crown under the bonnet gap
Bz=lambda x:np.interp(x,Btop[:,0],Btop[:,1])
xg=lambda z:np.interp(z,[20,30,54,66,75,84],[84.6,84.9,86.0,86.2,86.0,85.0])      # front door gap, nothing moves behind it
lampl=dist(np.array([(168.6,66.5),(172,60.5),(180,51.5),(186.5,50.5)]))
def Df(x,z):
    """push-out of the front quarter"""
    up=ramp((Bz(x)-z)/np.maximum(Bz(x)-Cz(x),2.2),.05)-.2*ramp((Cz(x)-z)/9,.05)
    back=ramp((x-xg(z)-.3)/np.interp(z,[30,52,66,76],[10.5,10.5,22,26]),.1)
    fr=ramp((lampl(x,z)-.4)/np.interp(z,[46,52,60,66],[13,13,11,11]),.1)*(x<186.5)*np.where((x>168.6)&(z>51)&((z-51.5)*(168.6-180)-(x-180)*(66.5-51.5)<0),0,1)
    return WF*up*back*np.where(x>140,fr,1)
BX=np.array([150,160,166,170,175,180,185,190,195,200,206,212,222,240.]);BD=np.array([4.7,4.7,4.5,4.0,2.9,1.3,-.5,-1.8,-2.4,-2.3,-1.5,-.6,0,0])
def Dr_b(x,z):return -1.9*ss((-x-168)/16)*ss((222+x)/14)               # rear bumper sits a little inside the flare's rear edge
_B=np.load('maps.npz')['B'];_xx,_zz=np.meshgrid(np.arange(X0+G/2,X1,G)[:_B.shape[1]],np.arange(Z0+G/2,Z1,G)[:_B.shape[0]]);_k=(_xx>163)&(_xx<206)&(_zz>25)&(_zz<49.5)&~np.isnan(_B)&(np.hypot(_xx-178.5,_zz-27.5)>6)
_bas=lambda x,z:np.stack([((x-185)/22)**i*((z-38)/13)**j for i in range(4) for j in range(3) if i+j<5],-1);_co=np.linalg.lstsq(_bas(_xx[_k],_zz[_k]),_B[_k],rcond=None)[0];Pc=lambda x,z:_bas(np.clip(x,161.5,206),np.clip(z,25,49.5))@_co
_sx=np.arange(150.,190,1.);_Y0=np.array([samp(blur(fill(A0),.8),_sx,np.full(len(_sx),51.5))])[0];_sd=Pc(_sx,np.full(len(_sx),49.5))-_Y0;print('push-out needed at the bumper seam',dict(zip(_sx[10::4],_sd[10::4].round(1))))
Df0=Df
def Df(x,z):
    d=Df0(x,z);k=ss((59-z)/7)*ss((x-146)/8)*(x<188);return d+(np.interp(x,_sx,_sd)-d)*k
def side(t,D):
    """y -> y + side*D(x,z); normals by the inverse transpose"""
    t=t.copy();x,y,z=t[...,0].ravel(),t[...,1].ravel(),t[...,2].ravel();s=np.sign(y);c=np.repeat(t[...,:3].mean(1),3,0);e=.02
    xi,zi=x+(c[:,0]-x)*.02,z+(c[:,2]-z)*.02;d=D(x,z);dx,dz=(D(xi+e,zi)-D(xi-e,zi))/(2*e),(D(xi,zi+e)-D(xi,zi-e))/(2*e);g=ss((abs(y)-58)/9);t[...,1]=(y+s*d*g).reshape(-1,3)
    n=t[...,3:6].reshape(-1,3);n=np.c_[n[:,0]-s*g*dx*n[:,1],n[:,1],n[:,2]-s*g*dz*n[:,1]];t[...,3:6]=unit(n).reshape(-1,3,3);return t
freg=lambda p:(p[:,0]>80)&(p[:,0]<190)&(abs(p[:,1])>60)&(p[:,2]>18)&(p[:,2]<88)
Ybase=blur(fill(A0),.8)
# ---------- FRONT QUARTERS, DOORS, ROOF, QUARTERS from the original
t=orig('BODY.5');t=refine(t,1.9,freg)
roof=[(-110,-51),(-88,-55),(8,-56),(38,-51),(38,51),(8,56),(-88,55),(-110,51)];k=(t[...,2].mean(1)>122);f=poly(roof,[0,1]);keep,_=split(t[k],lambda v:-f(v)*np.where(v[:,2]>120,1,1));t=np.concatenate([t[~k],keep])
# sill part of the body shell below the doors stays under the skirt; holes: front vents and louvres
LV=[[(150.6,73.6),(148.2,73.4),(151.9,68.3),(154.1,68.6)],[(140.0,75.0),(137.0,74.8),(141.0,69.0),(144.2,69.3)],[(128.4,76.8),(125.0,76.6),(129.2,69.4),(133.1,69.5)],[(116.3,78.6),(109.8,78.8),(115.0,69.5),(121.4,69.6)]]
holesF=[rnd(VF,.5,3)]+[rnd(q,1.1,4) for q in LV]
yside=lambda pp,D,off=0.:np.array([samp(Ybase,pp[:,0],pp[:,1])+D(pp[:,0],pp[:,1])+off]).ravel()
cut3=[]
for h in holesF:
    f=poly(h,[0,2]);k=(abs(t[...,1].mean(1))>66)&(t[...,0].max(1)>h[:,0].min()-.01)&(t[...,0].min(1)<h[:,0].max()+.01)&(t[...,2].max(1)>h[:,1].min()-.01)&(t[...,2].min(1)<h[:,1].max()+.01);n,i=split(t[k],lambda v:-f(v));t=np.concatenate([t[~k],n]);cut3.append(i)
# what the rear flare hides goes away (3 cm inside its outline), so nothing can show through
fl=np.vstack([LINE,REAR[1:],BOT[1:]])
arch=[(-131+ (r)*np.cos(np.radians(a)),29.3+r*np.sin(np.radians(a))) for a,r in zip(range(192,-9,-3),np.full(68,34.5))]
_,t=split(t,lambda v:np.where((v[:,0]>-95)&(v[:,0]<96),25.6-v[:,2],-1.))      # the old sill is covered by the new skirt
put('Body','Paint',side(t,Df),'stock')
for k_,s_ in(('BODY.8','Bottom'),('BODY_SUB5.0','Bottom')):
    q=refine(orig(k_),3.,freg);
    for h in holesF:
        f=poly(h,[0,2]);k=(abs(q[...,1].mean(1))>66)&(q[...,0].max(1)>h[:,0].min())&(q[...,0].min(1)<h[:,0].max())&(q[...,2].max(1)>h[:,1].min())&(q[...,2].min(1)<h[:,1].max());n,i=split(q[k],lambda v:-f(v));q=np.concatenate([q[~k],n])
    if k_=='BODY_SUB5.0':q=q[~((q[...,0].mean(1)>195)|(q[...,0].mean(1)<-200))]
    c_=q.mean(1);q=q[~((c_[:,2]<27)|((c_[:,0]<-155)&(q[...,2].min(1)<48)&(abs(c_[:,1])>60))|((c_[:,0]<-188)&(c_[:,2]<50)&(abs(c_[:,1])>60)))];put('Body',s_,side(q,Df),'seams')
# louvres: walls, dark floor, wire mesh
def at(pp,D,off,s):return np.c_[pp[:,0],s*(yside(pp,D)+off),pp[:,1]]
for s in(-1,1):
    for j,h in enumerate(holesF):
        h=dens(h,.9);c=h.mean(0);inw=lambda p,c=c:np.c_[c[0]-p[:,0],0*p[:,0],c[1]-p[:,2]]
        if j==0:       # vent behind the arch: open at the front, its floor rises to the door
            a=at(h,Df,-.02,s);zf=lambda p:-2.6+2.45*ss((110-p[:,0])/20)
            b=np.c_[h[:,0],s*(samp(Ybase,h[:,0],h[:,1])+zf(h)),h[:,1]];put('Body','MatteBlack',quads(a,b,inw),'ventwall')
            g=np.array([[x,z] for x in np.arange(85,113.1,.8) for z in np.arange(53,66.5,.8)]);nx,nz=len(np.arange(85,113.1,.8)),len(np.arange(53,66.5,.8));I=np.arange(nx*nz).reshape(nx,nz);q=np.concatenate([np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,3)])
            V=np.c_[g[:,0],s*(samp(Ybase,g[:,0],g[:,1])+zf(g)),g[:,1]];T=np.concatenate([V[q],np.zeros((len(q),3,5))],2);n=fnorm(T);w=n[:,1]*s<0;T[w]=T[w][:,::-1];T,_=split(T,poly(h,[0,2]))
            e=.3;Y=lambda x,z:samp(Ybase,x,z)+zf(np.c_[x,z]);x,z=T[...,0].ravel(),T[...,2].ravel();T[...,3:6]=unit(np.c_[-(Y(x+e,z)-Y(x-e,z))/(2*e),np.full(len(x),s*1.),-(Y(x,z+e)-Y(x,z-e))/(2*e)]*[1,1,1]).reshape(-1,3,3);put('Body','CarbonBlack',uvplane(T,(0,2),14.),'ventfloor')
        else:
            a,b=at(h,Df,-.02,s),at(h,Df,-2.2,s);b[:,2]-=.9;put('Body','MatteBlack',quads(a,b,inw),'slotwall')
            cc=b.mean(0);put('Body','MatteBlack',np.concatenate([quads(b,np.repeat(cc[None],len(b),0),lambda p:np.tile([0,s*1.,.4],(len(p),1)))]),'slotfloor')
            f=poly(h,[0,1]);S=[]
            for sg in(1,-1):
                d=np.array([.62,.78*sg]);nn=np.array([-d[1],d[0]])
                for o in np.arange(-9,9,.95):
                    u=np.arange(-9,9,.12);P=c+nn*o+u[:,None]*d;I=f(P)>-.02
                    if I.sum()>2:
                        P=P[I][[0,-1]];P=np.array([P[0]+(P[1]-P[0])*i/4 for i in range(5)]);w=.055;y=-.55-.12*(sg>0);S.append(quads(at(P-nn*w,Df,y,s),at(P+nn*w,Df,y,s),lambda p:np.tile([0,s*1.,0],(len(p),1)),False))
            put('Body','BrakeDisc',np.concatenate(S),'wire')
# ---------- REAR FLARE: own panel
Yb2=blur(fill(A0),1.6);dl=dist(LINE);ARC=np.array([(-131+r*np.cos(np.radians(a)),29.3+r*np.sin(np.radians(a))) for a,r in((-14,37.2),(0,37.0),(12,36.6),(25,35.6),(40,34.4),(55,33.9),(70,33.6),(90,33.7),(110,33.8),(125,34.1),(140,34.6),(155,35.0),(168,35.2),(178,35.1),(192,34.9))]);
def smc(P,n=6):        # Catmull-Rom
    P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for a,b,c,d in zip(P,P[1:],P[2:],P[3:]):
        for u in np.arange(n)/n:o.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return np.array(o+[P[-2]])
ARCs=smc(ARC);da=dist(ARCs);S0=.55
def Dr(x,z):
    l,a=dl(x,z),da(x,z);t=l/np.maximum(l+a,1e-6);W=np.interp(x,[-197,-190,-180,-168,-150,-120,-98,-90,-74],[2.3,2.5,3.2,4.3,WR,WR,WR,5.0,4.2]);return S0+(W-S0)*np.sin(np.clip(t,0,1)*np.pi/2)**.85*ss(.25+l/5)
def Yr(x,z):return samp(Yb2,x,z)+Dr(x,z)
i0=np.argmin(abs(ARCs-[-92.6,24.6]).sum(1));i1=np.argmin(abs(ARCs-[-163.9,22.4]).sum(1));lo,hi=sorted((i0,i1));archpart=ARCs[lo:hi+1]
if np.linalg.norm(archpart[0]-BOT[-1])>np.linalg.norm(archpart[-1]-BOT[-1]):archpart=archpart[::-1]
OUTL=np.vstack([rnd(np.vstack([LINE,REAR[1:],BOT[1:]]),1.2,3)[3:-3] if 0 else np.vstack([LINE,REAR[1:],BOT[1:-1]]),archpart,[(-93.0,25.0)]])
h=.9;xs,zs=np.arange(-198,-72,h),np.arange(19,74,h);g=np.array([(x,z) for x in xs for z in zs]);I=np.arange(len(g)).reshape(len(xs),len(zs));q=np.concatenate([np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,3)])
T0=np.zeros((len(q),3,8));T0[...,0],T0[...,2]=g[q][...,0],g[q][...,1];fo=poly(OUTL,[0,2]);keep=(fo(T0.reshape(-1,8)).reshape(-1,3)>-2).any(1);T0,_=split(T0[keep],fo)
gx=lambda z:-np.interp(z,DGAP[:,0],DGAP[:,1]);half=.28
T0f,_=split(T0,lambda v:v[:,0]-gx(v[:,2])-half);T0r,_=split(T0,lambda v:gx(v[:,2])-half-v[:,0]);T0=np.concatenate([T0f,T0r]);vr=rnd(VR,.8,4);fv=poly(vr,[0,2]);T0,_=split(T0,lambda v:-fv(v))
def surf(T,Y,s,uvs=12.):
    T=T.copy();x,z=T[...,0].ravel(),T[...,2].ravel();c=np.repeat(T[...,[0,2]].mean(1),3,0);xi,zi=x+(c[:,0]-x)*.05,z+(c[:,1]-z)*.05;e=.15
    T[...,1]=(s*Y(x,z)).reshape(-1,3);T[...,3:6]=unit(np.c_[-(Y(xi+e,zi)-Y(xi-e,zi))/(2*e),np.full(len(x),1.*s),-(Y(xi,zi+e)-Y(xi,zi-e))/(2*e)]).reshape(-1,3,3);n=-np.cross(T[:,1,:3]-T[:,0,:3],T[:,2,:3]-T[:,0,:3]);k=n[:,1]*s<0;T[k]=T[k][:,::-1];return uvplane(T,(0,2),uvs)
for s in(-1,1):
    put('RearFlare','Paint',surf(T0,Yr,s),'flare')
    P=dens(OUTL,.9);y=Yr(P[:,0],P[:,1]);c=P.mean(0)
    # outward direction of the outline in side view
    d=np.roll(P,-1,0)-np.roll(P,1,0);no=unit(np.c_[d[:,1],-d[:,0]]);ck=fo(np.c_[P[:,0]+no[:,0]*.3,P[:,0]*0,P[:,1]+no[:,1]*.3]);no[ck>0]*=-1
    isarch=(da(P[:,0],P[:,1])<.15)&(P[:,1]<66);isrear=(dist(REAR)(P[:,0],P[:,1])<.05);isline=dl(P[:,0],P[:,1])<.05
    dep=np.where(isarch,2.6,np.where(isrear,np.clip(y-samp(Ybase,np.minimum(P[:,0],-193),P[:,1])-Dr_b(P[:,0]-1,0)+.5,.6,5.),np.where(isline,S0+.35,4.2)))
    a=np.c_[P[:,0],s*y,P[:,1]];b=np.c_[P[:,0],s*(y-dep),P[:,1]]
    nn=np.c_[no[:,0],0*y,no[:,1]];nr=np.roll(nn,-1,0)
    w=quads(a,b,lambda p:np.concatenate([nn,nn])[:len(p)]);put('RearFlare','Paint',w,'flare rim')
    # the flare is a shell: dark inside of the open rear edge
    k=isrear&np.roll(isrear,-1);aa,bb=np.c_[P[:,0]+.45,s*(y-.35),P[:,1]],np.c_[P[:,0]+.45,s*(y-4.2),P[:,1]]
    # vent: walls, sloped floor with a divider, mouth open to the front
    hh=dens(vr,.9);zf=lambda p:-1.0-3.0*ss((p[:,0]+176)/13)+ (1.0)*ss((-p[:,0]-174)/13);Yf=lambda x,z:samp(Yb2,x,z)+Dr(x,z)*ss((-x-170)/16)*.55+zf(np.c_[x,z])
    a=np.c_[hh[:,0],s*(Yr(hh[:,0],hh[:,1])-.02),hh[:,1]];b=np.c_[hh[:,0],s*Yf(hh[:,0],hh[:,1]),hh[:,1]];cv=hh.mean(0);put('RearFlare','MatteBlack',quads(a,b,lambda p:np.c_[cv[0]-p[:,0],0*p[:,0],cv[1]-p[:,2]]),'ventwall')
    V=np.zeros((len(q),3,8));V[...,0],V[...,2]=g[q][...,0],g[q][...,1];k=(fv(V.reshape(-1,8)).reshape(-1,3)>-1.5).any(1);V,_=split(V[k],fv);divx=lambda z:np.interp(z,[51,66],[-173.6,-160.4]);rear_,mouth=split(V,lambda v:divx(v[:,2])-v[:,0]);put('RearFlare','CarbonBlack',surf(rear_,Yf,s,14.),'ventfloor');put('RearFlare','MatteBlack',surf(mouth,lambda x,z:Yf(x,z)-1.6,s),'ventmouth')
    zz=np.linspace(52.6,63.9,16);dv=lambda o,y0:np.c_[divx(zz)+o,s*(Yf(divx(zz),zz)+y0),zz]
    yt=np.minimum(Yr(divx(zz),zz)-.5-Yf(divx(zz),zz),2.6);r0=[(-.5,-1.7),(-.5,1.),(-.2,1.18),(.2,1.18),(.5,1.),(.5,-1.7)]
    row=[np.c_[divx(zz)+u,s*(Yf(divx(zz),zz)+np.where(v>0,yt*v/1.18,v)),zz] for u,v in r0]
    for p_,q_,nx in zip(row,row[1:],(-1,-.7,0,.7,1)):put('RearFlare','MatteBlack',quads(p_,q_,lambda p,nx=nx:np.tile([nx,s*(1.01-abs(nx)),0],(len(p),1)),False),'divider')
    # door gap through the flare: dark walls and floor
    zz=np.linspace(25.2,70.0,46);zz=zz[fo(np.c_[gx(zz),0*zz,zz])>-.2]
    for o,nx in((-half,1),(half,-1)):put('RearFlare','Bottom',quads(np.c_[gx(zz)+o,s*(Yr(gx(zz),zz)-.03),zz],np.c_[gx(zz)+o,s*(Yr(gx(zz),zz)-1.6),zz],lambda p,nx=nx:np.tile([nx,0,0],(len(p),1)),False),'gap')
    put('RearFlare','Bottom',quads(np.c_[gx(zz)-half,s*(Yr(gx(zz),zz)-1.2),zz],np.c_[gx(zz)+half,s*(Yr(gx(zz),zz)-1.2),zz],lambda p:np.tile([0,s*1.,0],(len(p),1)),False),'gap')
np.savez('fld.npz',OUTL=OUTL,ARCs=ARCs)
