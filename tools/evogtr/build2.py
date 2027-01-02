from build import *
# ---------- REAR BUMPER: original, cut at the lower edge of the photo car, a little inside the flare
t=orig('R_BUMP.2');t=refine(t,2.,lambda p:abs(p[:,1])>55)
zc=lambda y:np.interp(abs(y),[0,50,60,70,79,86,95],[41.6,41.6,38.6,38.0,34.5,26.5,24]);t,_=split(t,lambda v:v[:,2]-zc(v[:,1]))
for s in(-1,1):
    c=np.array([(s*69+5.0*np.cos(a),46.8+5.0*np.sin(a)) for a in np.arange(24)*np.pi/12]);k=t[...,0].mean(1)<-205;n,_=split(t[k],lambda v,f=poly(c,[1,2]):-f(v));t=np.concatenate([t[~k],n])
plate=[(-29.5,41.0),(-27,51.3),(27,51.3),(29.5,41.0)];k=t[...,0].mean(1)<-205;n,_=split(t[k],lambda v,f=poly(plate,[1,2]):-f(v));t=np.concatenate([t[~k],n])
# nothing of it may stand outside the flare: drop what lies well inside the flare outline
ins=poly(OUTL,[0,2]);c=t.mean(1);k=abs(c[:,1])>70;_,w_=split(t[k],lambda v:ins(v)-3.);t=np.concatenate([t[~k],w_]);put('RearBumper','Paint',side(t,Dr_b),'bumper')
putlead('RearBumper',['apron','new','vent','wall','platejoin'],lambda t:~((t[...,0].mean(1)>-190)&(abs(t[...,1].mean(1))>50)))
bk=np.array([[-206.,-72,31],[-206,72,31],[-206,72,54],[-206,-72,54]]);put('RearBumper','MatteBlack',quads(bk[:2],bk[[3,2]],lambda p:np.tile([-1.,0,0],(len(p),1)),False),'backing')
# ---------- FRONT BUMPER: centre stays, the corners become one clean surface
B=m['B'];xx,zz=np.meshgrid(np.arange(X0+G/2,X1,G)[:B.shape[1]],np.arange(Z0+G/2,Z1,G)[:B.shape[0]])
k=(xx>163)&(xx<206)&(zz>25)&(zz<49.5)&~np.isnan(B)&(np.hypot(xx-178.5,zz-27.5)>6);u=lambda x:(x-185)/22;w=lambda z:(z-38)/13
bas=lambda x,z:np.stack([u(x)**i*w(z)**j for i in range(4) for j in range(3) if i+j<5],-1);co=np.linalg.lstsq(bas(xx[k],zz[k]),B[k],rcond=None)[0];P=lambda x,z:bas(x,z)@co;print('front corner fit, cm',np.abs(P(xx[k],zz[k])-B[k]).mean().round(2),np.percentile(abs(P(xx[k],zz[k])-B[k]),95).round(2))
def snap(t):
    t=t.copy();x,y,z=t[...,0].ravel(),t[...,1].ravel(),t[...,2].ravel();g=ss((abs(y)-58)/12)*ss((207-x)/8)*ss((x-150)/6);zc_=np.clip(z,25,49.5);xc=np.clip(x,163,206);n=t[...,3:6].reshape(-1,3);ok=ss((n[:,1]*np.sign(y)-.12)/.4);g=g*ok
    Y=P(xc,zc_);e=.2;t[...,1]=(y+np.sign(y)*(Y-abs(y))*g).reshape(-1,3);nn=unit(np.c_[-(P(xc+e,zc_)-P(xc-e,zc_))/(2*e),np.sign(y),-(P(xc,zc_+e)-P(xc,zc_-e))/(2*e)]);roll=ss((zc_-47)/3)[:,None]*0
    t[...,3:6]=unit(n*(1-g[:,None])+nn*g[:,None]).reshape(-1,3,3);return t
tl,s_,g_=lead('FrontBumper',None,lambda t:np.ones(len(t),bool));cm=tl.mean(1)
drop=np.isin(g_,['vent','wall'])|((g_=='new')&(cm[:,0]<184)&(cm[:,0]>171)&(abs(cm[:,1])>76)&(cm[:,2]>21)&(cm[:,2]<34))
for g in sorted(set(g_[~drop])):
    for i in sorted(set(s_[~drop&(g_==g)])):
        q=tl[~drop&(g_==g)&(s_==i)];put('FrontBumper',LS[i],snap(q) if g in('front1','archF','lipjoin','fascia') else q,g)
def patch(f,x0,x1,z0,z1,Y,h=.5):
    xs,zs=np.arange(x0,x1,h),np.arange(z0,z1,h);g=np.array([(x,z) for x in xs for z in zs]);I=np.arange(len(g)).reshape(len(xs),len(zs));q=np.concatenate([np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,3)]);V=np.zeros((len(q),3,8));V[...,0],V[...,2]=g[q][...,0],g[q][...,1]
    for u in f:V,_=split(V,u)
    return V
for s in(-1,1):
    V=patch([lambda v:np.hypot(v[:,0]-131.5,v[:,2]-29.3)-35.7,lambda v:np.where(v[:,0]<168.3,1.,168.3-v[:,0]+.01),],159.5,182,46,54.5,None);put('FrontBumper','Paint',surf(V,lambda x,z:Pc(x,np.clip(z,25,49.5))-.3-.1*rc(z-49.5,.5),s),'seam skin')
V=patch([lambda v:np.hypot(v[:,0]-178.0,v[:,2]-27.65)-4.0,lambda v:7.4-np.hypot(v[:,0]-178.0,v[:,2]-27.65),lambda v:np.where(np.hypot(v[:,0]-178.0,v[:,2]-27.65)<5.5,1.,v[:,2]-24.)],170,187,19,36,None,.4);put('FrontBumper','Paint',surf(V,lambda x,z:Pc(x,z)-.06,-1),'pipe collar')
# ---------- front side pipe (car's left): a real steel tube that comes out of the bumper, like photos 10 and 11
def tube(part,slot,c,ax,prof,N=40):
    c=np.array(c,float);ax=unit(np.array(ax,float));u_=unit(np.cross(ax,[0,0,1]));v_=np.cross(ax,u_);a=np.arange(N+1)*2*np.pi/N;rr=np.cos(a)[:,None]*u_+np.sin(a)[:,None]*v_;L_=[]
    for (l0,r0),(l1,r1) in zip(prof,prof[1:]):
        A,B_=c+ax*l0+rr*r0,c+ax*l1+rr*r1;T=np.concatenate([np.stack([A[:-1],A[1:],B_[1:]],1),np.stack([A[:-1],B_[1:],B_[:-1]],1)]);T=np.concatenate([T,np.zeros((len(T),3,5))],2)
        nd=np.array([l1-l0,-(r1-r0)]);nd=nd/np.linalg.norm(nd);rad=unit((T[...,:3]-c)-((T[...,:3]-c)@ax)[...,None]*ax);n=rad*nd[0]+ax*nd[1];T[...,3:6]=n;f=fnorm(T);k=(f*n.mean(1)).sum(1)<0;T[k]=T[k][:,::-1];L_.append(uvplane(T,(0,2),8.))
    put(part,slot,np.concatenate(L_),'pipe')
c=np.array([178.2,-83.6,27.6]);ax=[-.10,-1,.03]
tube('FrontBumper','Polished',c,ax,[(-9,3.75),(6.6,3.75),(7.0,3.85),(7.25,3.7),(7.25,3.35),(6.9,3.2),(-3,3.2)]);tube('FrontBumper','MatteBlack',c,ax,[(-2.9,3.25),(-3,.01)])
# ---------- BONNET: original creases, scoop opening closed by one tight surface
H=np.load('hood.npz');Zo=np.where(H['O']>-1e8,H['O'],np.nan);hx=lambda i:96.25+.5*i;hy=lambda j:-75.75+.5*j
REG=[(136,-30),(138,-46.5),(166,-45),(183,-41.5),(195,-31),(200,-14),(200,14),(195,31),(183,41.5),(166,45),(138,46.5),(136,30)];REG=rnd(REG,8,6);fr=poly(REG,[0,1])
# coarse grid, smallest bending energy, value and slope taken from the stock panel around it
cx,cy=np.arange(128,210,1.),np.arange(-52,53,1.);X,Y_=np.meshgrid(cx,cy,indexing='ij');nn_=lambda x,y:Zo[np.clip(np.round((y+75.75)/.5).astype(int),0,Zo.shape[0]-1),np.clip(np.round((x-96.25)/.5).astype(int),0,Zo.shape[1]-1)]
Zg=nn_(X,Y_);free=(fr(np.c_[X.ravel(),Y_.ravel()]).reshape(X.shape)>0)|np.isnan(Zg);far=np.isnan(Zg)&(fr(np.c_[X.ravel(),Y_.ravel()]).reshape(X.shape)<-3)
free&=~far;N=X.size;I=np.arange(N).reshape(X.shape);rows=[]
def add(off):
    a=[]
    for (i,j),v in off.items():a.append((np.roll(np.roll(I,-i,0),-j,1),v))
    rows.append(a)
add({(-1,0):1,(0,0):-2,(1,0):1});add({(0,-1):1,(0,0):-2,(0,1):1});add({(0,0):1.414,(1,1):1.414,(1,0):-1.414,(0,1):-1.414})
fi=np.full(N,-1);fi[free.ravel()]=np.arange(free.sum());Zv=np.nan_to_num(Zg.ravel());AtA=np.zeros((free.sum(),)*2);Atb=np.zeros(free.sum());inn=np.zeros(X.shape,bool);inn[1:-1,1:-1]=True
for a in rows:
    k=inn.copy()
    for j,v in a:k&=~far.ravel()[j]
    for j1,v1 in a:
        q=fi[j1[k]];ok=q>=0
        for j2,v2 in a:
            p=fi[j2[k]];o2=p>=0;np.add.at(AtA,(q[ok&o2],p[ok&o2]),v1*v2);np.add.at(Atb,q[ok&~o2],-v1*v2*Zv[j2[k]][ok&~o2])
sol=np.linalg.solve(AtA+1e-9*np.eye(len(Atb)),Atb);Zs=Zv.copy();Zs[free.ravel()]=sol;Zs=Zs.reshape(X.shape)
def Zn(x,y):
    u=np.clip(x-128,0,len(cx)-1.001);v=np.clip(y+52,0,len(cy)-1.001);i,j=u.astype(int),v.astype(int);f,g=u-i,v-j;return (Zs[i,j]*(1-f)+Zs[i+1,j]*f)*(1-g)+(Zs[i,j+1]*(1-f)+Zs[i+1,j+1]*f)*g
Zl=np.where(H['L']>-1e8,H['L'],np.nan)
def fillm(M):
    M=M.copy()
    for _ in range(40):
        n=np.isnan(M)
        if not n.any():break
        P_=np.pad(M,1,constant_values=np.nan);S=np.stack([P_[1:-1,:-2],P_[1:-1,2:],P_[:-2,1:-1],P_[2:,1:-1]]);c=(~np.isnan(S)).sum(0);v=np.nansum(S,0)/np.maximum(c,1);k=n&(c>0);M[k]=v[k]
    return M
Zlf=fillm(Zl);Zof=fillm(Zo);top=lambda M,x,y:(lambda u,v:(lambda i,j,f,g:(M[j,i]*(1-f)+M[j,i+1]*f)*(1-g)+(M[j+1,i]*(1-f)+M[j+1,i+1]*f)*g)(u.astype(int),v.astype(int),u-u.astype(int),v-v.astype(int)))(np.clip((x-96.25)/.5,0,M.shape[1]-1.001),np.clip((y+75.75)/.5,0,M.shape[0]-1.001))
Zn0=Zn
def Zn(x,y):w=ss(fr(np.c_[x,y])/2.2);return Zn0(x,y)*w+top(Zof,x,y)*(1-w)
def Hadd(x,y):
    a=abs(y);yl=np.interp(x,[112,125,171,190,200],[43,40,33,36,38]);edge=ramp((yl+1.7-a)/3.4,.18)
    return edge*(.75*ss((x-112)/14)*ss((172.-x)/3)-.95*ss((x-169.)/3)*ss((200-x)/24))
def hump(t):
    t=t.copy();x,y=t[...,0].ravel(),t[...,1].ravel();c=np.repeat(t[...,:2].mean(1),3,0);xi,yi=x+(c[:,0]-x)*.05,y+(c[:,1]-y)*.05;e=.1;t[...,2]+=Hadd(x,y).reshape(-1,3);n=t[...,3:6].reshape(-1,3);dx,dy=(Hadd(xi+e,yi)-Hadd(xi-e,yi))/(2*e),(Hadd(xi,yi+e)-Hadd(xi,yi-e))/(2*e);t[...,3:6]=unit(np.c_[n[:,0]-dx*n[:,2],n[:,1]-dy*n[:,2],n[:,2]]).reshape(-1,3,3);return t
def Znew(x,y):return np.where(fr(np.c_[x,y])>0,Zn(x,y),top(Zof,x,y))
t=orig('HOOD.2');t=refine(t,2.,lambda p:(p[:,0]>110)&(p[:,0]<202)&(abs(p[:,1])<47)&(p[:,2]>60));_,t2=split(t,fr)
# keep only the outer skin near the scoop (its inner lip goes)
c=t2.mean(1);inn_=(fr(t2.mean(1))>-3.5)&(c[:,2]<Znew(c[:,0],c[:,1])-.35);t2=t2[~inn_]
h=.9;xs,ys=np.arange(134,203,h),np.arange(-49,50,h);g=np.array([(x,y) for x in xs for y in ys]);I=np.arange(len(g)).reshape(len(xs),len(ys));q=np.concatenate([np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,3)])
T=np.zeros((len(q),3,8));T[...,0],T[...,1]=g[q][...,0],g[q][...,1];T=T[(fr(T.reshape(-1,8)).reshape(-1,3)>-2).any(1)];T,_=split(T,fr);x,y=T[...,0].ravel(),T[...,1].ravel();T[...,2]=Zn(x,y).reshape(-1,3);e=1.;T[...,3:6]=unit(np.c_[-(Zn(x+e,y)-Zn(x-e,y))/(2*e),-(Zn(x,y+e)-Zn(x,y-e))/(2*e),np.ones(len(x))]).reshape(-1,3,3);n=fnorm(T);k=n[:,2]<0;T[k]=T[k][:,::-1];T=uvplane(T,(0,1),12.)
allh=np.concatenate([t2,T])
# the vent cells and the slot: outlines from the accepted bonnet
tl,s_,g_=lead('Bonnet');cells=[]
for src in('cell','slot'):
    p=tl[g_==src][...,:2];u_,i=np.unique(p.reshape(-1,2).round(2),axis=0,return_inverse=True);tr=i.reshape(-1,3);Pn=np.arange(len(u_))
    def F(x):
        while Pn[x]!=x:x=Pn[x]
        return x
    for a,b,c in tr:r=F(a);Pn[F(b)]=r;Pn[F(c)]=r
    rt=np.array([F(x) for x in range(len(u_))])
    for r in np.unique(rt):
        q=u_[rt==r];o=[];q=q[np.lexsort((q[:,1],q[:,0]))]
        def half(q):
            o=[]
            for v in q:
                while len(o)>1 and (o[-1][0]-o[-2][0])*(v[1]-o[-2][1])-(o[-1][1]-o[-2][1])*(v[0]-o[-2][0])<=1e-6:o.pop()
                o.append(v)
            return o[:-1]
        cells.append((src,np.array(half(q)+half(q[::-1]))))
print('bonnet openings',len(cells),[c[0]+str(np.ptp(c[1],0).round(1).tolist()) for c in cells][:6])
for src,c in cells:
    f=poly(c,[0,1]);k=(allh[...,0].max(1)>c[:,0].min())&(allh[...,0].min(1)<c[:,0].max())&(allh[...,1].max(1)>c[:,1].min())&(allh[...,1].min(1)<c[:,1].max());n,_=split(allh[k],lambda v:-f(v));allh=np.concatenate([allh[~k],n])
put('Bonnet','Paint',hump(allh),'hood')
def lift(t,up=0.):t=refine(t,3.,lambda p:np.ones(len(p),bool));x,y=t[...,0].ravel(),t[...,1].ravel();t[...,2]+=(Znew(x,y)+Hadd(x,y)-top(Zlf,x,y)+up).reshape(-1,3);return t
for g in('cell','slot','wall','new'):
    for i in set(s_[g_==g]):put('Bonnet',LS[i],lift(tl[(g_==g)&(s_==i)],.18 if g=='new' else 0.),g)
put('Bonnet','Bottom',orig('HOOD_SUB0.0'),'under')
# ---------- SIDE SKIRTS: section swept along the car, with a real duct
ZT=lambda x:np.interp(x,[-96,-60,0,60,84,95],[25.2,25.6,26.2,26.6,26.9,27.2]);ZB=lambda x:np.interp(x,[-96,-60,0,60,95],[11.2,10.6,10.0,9.0,8.6])
DT=[(83.,22.4),(40.,22.6),(15.,21.9),(33.,15.6),(50.,13.4)]        # duct outline, tip at the front (photo 4)
def tri_(t_):return np.clip(t_,0,1)
door=lambda x:np.interp(x,[-96,-74,-60,0,60,84,95],[86.0,85.2,84.6,84.2,84.4,85.6,86.2])
def prof(x):
    zt,zb=ZT(x),ZB(x);yd=door(x)-.6;f=ss((x-70)/16);r=ss((-x-70)/14);o=89.4+1.6*f+1.4*r;return [(yd-5,zt+.15),(yd,zt+.15),(o-1.0,zt-2.6),(o-.25,zt-3.3),(o,zt-4.3),(o+.5,zb+4.2),(o+.45,zb+1.6),(o+.1,zb+.7),(o-.6,zb+.15),(o-1.6,zb),(74.,zb+.6)]
xs=np.unique(np.r_[np.arange(-96.4,95.6,1.),95.4]);sec=[np.array(prof(x)) for x in xs]
def sweep(sec,xs):
    """points: dense along the section; returns triangles with smooth normals except at marked corners"""
    K=[];n0=[]
    for a,b in zip(range(len(sec[0])-1),range(1,len(sec[0]))):K.append((a,b))
    return K
T=[]
dz_=[1,1,4,1,1,15,3,1,1,1,1]
for i in range(len(xs)-1):
    for a in range(len(sec[0])-1):
        n=dz_[a]
        for j in range(n):
            u0,u1=j/n,(j+1)/n;q=[np.r_[xs[ii],sec[ii][a]*(1-u)+sec[ii][a+1]*u] for ii,u in((i,u0),(i+1,u0),(i+1,u1),(i,u1))];T+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
T=np.array(T);T=np.concatenate([T,np.zeros((len(T),3,5))],2)
def smoothn(T,ang=35):
    """normals averaged over neighbours within ang degrees"""
    f=fnorm(T);ar=np.linalg.norm(np.cross(T[:,1,:3]-T[:,0,:3],T[:,2,:3]-T[:,0,:3]),axis=1);_,i=np.unique(T[...,:3].reshape(-1,3).round(3),axis=0,return_inverse=True);i=i.ravel();o=np.argsort(i,kind='stable');T=T.copy();N=np.zeros((len(i),3));st=np.r_[0,np.flatnonzero(np.diff(i[o]))+1,len(o)];c=np.cos(np.radians(ang))
    for a,b in zip(st[:-1],st[1:]):
        k=o[a:b];ff=f[k//3];w=(ff@ff.T>c)*ar[k//3][None];N[k]=w@ff
    T[...,3:6]=unit(N).reshape(-1,3,3);return T
T[...,1],T[...,2]=T[...,1].copy(),T[...,2].copy()
k=fnorm(T)[:,1];face=T[...,1].mean(1)>80;
# orientation: outward = away from the section's middle
mid=np.stack([T[...,0].mean(1),np.full(len(T),80.),np.full(len(T),18.)],1);k=(fnorm(T)*(T[...,:3].mean(1)-mid)).sum(1)<0;T[k]=T[k][:,::-1]
duct=rnd(DT,1.2,4);fd=poly(duct,[0,2])
# lower lip of the duct: the blade under the opening is drawn outward, a crease runs on to the rear
low=np.array([(95,13.5),(70,14.8),(50,12.6),(33,14.8),(15,21.2),(-20,21.6),(-60,20.5),(-82,20.)])
def lipD(x,z):
    zl=np.interp(-x,-low[:,0],low[:,1]);d=zl-z;amp=np.interp(x,[-86,-60,0,20,50,80,96],[0,.6,1.5,2.1,2.3,.9,0]);return amp*ramp((d+.7)/1.4,.15)*ramp((z-ZB(x)+.5)/2.2,.15)
T[...,1]+=lipD(T[...,0].ravel(),T[...,2].ravel()).reshape(-1,3)*(T[...,1]>85)
kd=T[...,1].mean(1)>85;n,_=split(T[kd],lambda v:-fd(v));T=np.concatenate([T[~kd],n])
pc=np.array([(-89.6+4.35*np.cos(a),17.6+4.35*np.sin(a)) for a in np.arange(36)*np.pi/18]);kd=T[...,1].mean(1)>85;n,_=split(T[kd],lambda v,f=poly(pc,[0,2]):-f(v));T=np.concatenate([T[~kd],n]);T=uvplane(smoothn(T),(0,2),12.)
def ysk(x,z):
    x,z=np.ravel(x),np.ravel(z);o=np.empty(len(x))
    for i,(a,b) in enumerate(zip(x,z)):
        p=np.array(prof(a))[2:9];o[i]=np.interp(-b,-p[:,1],p[:,0])
    return o+lipD(x,z)
def mirror(t):t=t.copy();t[...,1]*=-1;t[...,4]*=-1;return t[:,::-1]
put2=lambda slot,t,tag:(put('SideSkirts',slot,t,tag),put('SideSkirts',slot,mirror(t),tag))
put2('Paint',T,'skirt')
D_=dens(duct,1.);a=np.c_[D_[:,0],ysk(*D_.T)-.02,D_[:,1]]
depth=lambda x,z:-.4-7.5*ss((84-x)/52)          # flush at the front tip, deepest at the rear: air goes in
inn2=np.c_[D_[:,0],ysk(*D_.T)+depth(*D_.T),D_[:,1]];cd=D_.mean(0);mid2=a*.72+inn2*.28;tow=lambda p:np.c_[cd[0]-p[:,0],0*p[:,0]+.2,cd[1]-p[:,2]];put2('Paint',quads(a,mid2,tow),'duct lip');put2('MatteBlack',quads(mid2,inn2,tow),'duct wall')
xs2,zs2=np.arange(12,86,1.2),np.arange(11,25,1.2);g=np.array([(x,z) for x in xs2 for z in zs2]);I=np.arange(len(g)).reshape(len(xs2),len(zs2));q=np.concatenate([np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,3)]);V=np.zeros((len(q),3,8));V[...,0],V[...,2]=g[q][...,0],g[q][...,1];V=V[(fd(V.reshape(-1,8)).reshape(-1,3)>-2).any(1)];V,_=split(V,fd);Ydf=lambda x,z:ysk(x,z)+depth(x,z);front_,back_=split(V,lambda v:v[:,0]-47.);put2('MatteBlack',surf(front_,Ydf,1,14.),'duct floor');put2('MatteBlack',surf(back_,Ydf,1),'duct floor')
# rear outlet: real pipe with a dark bore, end caps
for s in(-1,1):
    c=np.array([-89.6,s*88.6,17.6]);ax=[-.05,s*1.,0];tube('SideSkirts','MatteBlack',c,ax,[(1.,4.35),(-8,4.35)]);tube('SideSkirts','Polished',c,ax,[(-8,3.95),(2.6,3.95),(2.85,3.8),(2.85,3.55),(2.5,3.45),(-6,3.45)]);tube('SideSkirts','MatteBlack',c,ax,[(-5.9,3.5),(-6,.01)])
for xe,nx in((xs[0],-1),(xs[-1],1)):
    p=np.array(prof(xe));p3=np.c_[np.full(len(p),xe),p];p3[:,1]+=lipD(p3[:,0],p3[:,2])*(p3[:,1]>85);ce=p3.mean(0);put2('Paint',quads(p3,np.repeat(ce[None],len(p3),0),lambda v,nx=nx:np.tile([nx,0,0],(len(v),1))),'skirt end')
# ---------- what stays from the accepted body
def keepnew(t):
    lo,hi=t[...,:3].min(1),t[...,:3].max(1);c=t.mean(1);return ~((abs(c[:,1])>68)&(c[:,2]<82))&~((abs(c[:,1])>42)&(abs(c[:,1])<45)&(c[:,2]<70)&False)
for g in sorted(set(L['Body_source'])):
    if g.startswith(('glass','lamp','roof')) or g in('stock0','stock2','stock3','stock4'):putlead('Body',[g])
putlead('Body',['new'],keepnew)
# wheel houses: dark, just inside the new arch edge, never outside it
fA=np.array([(131.5+r*np.cos(np.radians(a)),29.3+r*np.sin(np.radians(a))) for a,r in zip(np.arange(-6,203,6),np.full(40,38.2))]);rA=np.array([(-131+r*np.cos(np.radians(a)),29.3+r*np.sin(np.radians(a))) for a,r in zip(np.arange(-20,188,6),np.full(40,37.6))])
for s in(-1,1):
    for P_,cx_,D in((fA,131.5,Df),(rA,-131.,Dr)):
        r=np.hypot(P_[:,0]-cx_,P_[:,1]-29.3);Yo=samp(Ybase,P_[:,0],P_[:,1])+(Df(P_[:,0],P_[:,1]) if cx_>0 else Dr(P_[:,0],P_[:,1]))-1.0;Yo=np.minimum(Yo,np.where(P_[:,1]<24,84,99))
        cen=lambda p,cx_=cx_:np.c_[cx_-p[:,0],0*p[:,0],29.3-p[:,2]];a=np.c_[P_[:,0],s*Yo,P_[:,1]];b=np.c_[P_[:,0],np.full(len(P_),s*52.),P_[:,1]];put('Body','Bottom',quads(a,b,cen,False),'well');cc=np.array([cx_,s*52.,29.3]);put('Body','Bottom',quads(b,np.repeat(cc[None],len(b),0),lambda p:np.tile([0,s*1.,0],(len(p),1)),False),'well')
t,s_,g_=lead('Body',['stock6']);t=t[(abs(t[...,1]).max(1)<74)];c=t.mean(1);t=t[~((c[:,0]<-165)&(abs(c[:,1])>50)&(c[:,2]<30))];put('Body',LS[s_[0]],t,'stock6')
# ---------- write
parts={};slots=list(LS)
def sid(s):
    if s not in slots:slots.append(s)
    return slots.index(s)
out['Body']+=out.pop('RearFlare')
for k in L.files:
    p=k.rsplit('_',1)[0]
    if k!='slots' and p not in('Body','FrontBumper','RearBumper','SideSkirts','Bonnet'):parts[k]=L[k]
for p,v in out.items():
    parts[p+'_pos']=np.concatenate([t[...,:3] for _,t,_ in v]).astype('f4');parts[p+'_normal']=np.concatenate([t[...,3:6] for _,t,_ in v]).astype('f4');parts[p+'_uv']=np.concatenate([t[...,6:8] for _,t,_ in v]).astype('f4')
    parts[p+'_slot']=np.concatenate([np.full((len(t),3),sid(s)) for s,t,_ in v]).astype('f4');parts[p+'_source']=np.concatenate([np.full(len(t),g) for _,t,g in v]);print(p,sum(len(t) for _,t,_ in v))
    assert all(np.isfinite(parts[p+e]).all() for e in('_pos','_normal','_uv'))
    f=-np.cross(parts[p+'_pos'][:,1]-parts[p+'_pos'][:,0],parts[p+'_pos'][:,2]-parts[p+'_pos'][:,0]);bad=(f*parts[p+'_normal'].mean(1)).sum(1)<0;g=parts[p+'_source'];print('   faces against their normal:',{str(x):int((bad&(g==x)).sum()) for x in set(g[bad])})
np.savez('meshes.npz',slots=np.array(slots),**parts)
