"""python build.py KIT04 [tag] -> N/Aero_{FrontBumper,SideSkirt,RearBumper}_<KIT>.json
The kit's own complete shell, resting just outside the stock body wherever the stock body would show through it."""
import sys
from prep import *
from ideal import sl
KIT=sys.argv[1];os.makedirs('N',exist_ok=True)
s=open('../diablo_kit5_1229/build.py').read();exec(s[s.index('def split('):s.index('def nrm(')])
def smooth(a,b,v):t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
unit=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
AY,AZ=42.,30.
def cast(p,T,N=None,chunk=300):
    """outermost radial hit on T for every point (own side of the car): radius, normal"""
    sg=np.where(p[:,1]>=0,1.,-1.);q=p.copy();q[:,1]*=sg;R=np.full(len(p),np.nan);O=np.zeros((len(p),3))
    d=np.stack([0*q[:,0],q[:,1]-AY,q[:,2]-AZ],1);d=unit(d)
    for s_ in(1.,-1.):
        t=T*[1,s_,1];g=t[:,:,1].max(1)>AY-8;t=t[g];n=N[g]*[1,s_,1];lo,hi=t[:,:,0].min(1),t[:,:,0].max(1);I=np.where(sg==s_)[0];I=I[np.argsort(q[I,0])]
        for c in range(0,len(I),chunk):
            i=I[c:c+chunk];k=np.where((lo<=q[i,0].max()+1e-6)&(hi>=q[i,0].min()-1e-6))[0]
            if not len(k):continue
            a,u,v=t[k,0],t[k,1]-t[k,0],t[k,2]-t[k,0];D=d[i][:,None];h=np.cross(D,v[None]);det=(u*h).sum(2);ok=abs(det)>1e-9;det=np.where(ok,det,1)
            o=np.stack([q[i,0],0*q[i,0]+AY,0*q[i,0]+AZ],1)[:,None]-a;U=(o*h).sum(2)/det;w=np.cross(o,u[None]);V=(w*D).sum(2)/det;r=(w*v).sum(2)/det
            ok&=(U>=-1e-5)&(V>=-1e-5)&(U+V<=1+1e-5)&(r>3);r=np.where(ok,r,-1);j=r.argmax(1);m=np.arange(len(i));best=r[m,j];g_=best>0
            R[i[g_]]=best[g_];x=(n[k[j],0]*(1-U-V)[m,j,None]+n[k[j],1]*U[m,j,None]+n[k[j],2]*V[m,j,None]);O[i[g_]]=(unit(x)*[1,s_,1])[g_]
    return R,O
names=sorted(set(sl.values()));mats={}
for a in('Body','Aero_FrontBumper_'+KIT,'Aero_SideSkirt_'+KIT,'Aero_RearBumper_'+KIT):
    for x in raw(a)[0]:mats.setdefault(x[0],x[1])
M,T,U,N=shell(f'CLIO_{KIT}_BODY_A');g=M!='WINDOW_TOP';M,T,U,N=M[g],T[g],U[g],N[g];S=np.array([sl[a] for a in M]);door=M=='DOORLINE'
# same front / side / rear ownership as the current parts
fr=set(map(kk,raw('Aero_FrontBumper_'+KIT)[2]));re_=set(map(kk,raw('Aero_RearBumper_'+KIT)[2]))
own=np.array([0 if kk(t) in fr else 2 if kk(t) in re_ else 1 for t in T]);print('own front/side/rear',np.bincount(own))
# stock surface that stays on the car = the stock shell inside Body
j=json.load(open('K/BodyShell.json'));K_=list(j['triangles']);ST=np.array([j['triangles'][k][1] for k in K_]);SN=np.array([j['normals'][k] for k in K_]);sm=np.array([j['materials'][j['triangles'][k][0]][0] for k in K_])
b=np.isin(sm,('Body_01','Tex_CLIO_MISC','Tex_CLIO_BADGING'))&(ST[:,:,2].min(1)<88);ST,SN=ST[b],SN[b]
idx=np.arange(len(T));A=np.concatenate([U,N],2);body=(S!='Bottom')
skinT=(~door)&body;KT,KN=T[skinT],N[skinT]
FILL={'KIT05':[(-114,-36,59.5,80,4.5)],'KIT03':[(-84,-43,21,57,7.),(-104,92,-2,24.5,5.)]}.get(KIT,[])
def filled(p):
    k=np.zeros(p.shape[:-1])
    for a,b,c,d,h in FILL:k=np.where((p[...,0]>a)&(p[...,0]<b)&(p[...,2]>c)&(p[...,2]<d),np.maximum(k,h),k)
    return k
zone=lambda p:(p[...,0]>-178)&(p[...,0]<160)&(p[...,2]<86)&(abs(p[...,1])>AY+6)
def fields(p):
    q,iv=np.unique(np.round(p.reshape(-1,3),3),axis=0,return_inverse=True);iv=iv.ravel();rs=np.full(len(q),np.nan);sn=np.zeros((len(q),3));rk=np.full(len(q),np.nan);z=np.where(zone(q))[0]
    rs[z],sn[z]=cast(q[z],ST,SN);rk[z],_=cast(q[z],KT,KN);r=np.hypot(abs(q[:,1])-AY,q[:,2]-AZ);return q,iv,rs,sn,rk,r
def where(mid):
    q,iv,rs,sn,rk,r=fields(mid);return (((abs(r-rs+.3)<1.4)|((KIT!='KIT04')&(r-rs<1.2)&(r-rs>-filled(q))))&(rk-r<.35)|((KIT=='KIT03')&(q[:,0]>-84)&(q[:,0]<-43)&(q[:,2]>21)&(q[:,2]<57)&(abs(q[:,1])>84)&(abs(r-rs)<7))|((KIT=='KIT03')&(q[:,2]<24.5)&(q[:,2]>-6)&(q[:,0]>-70)&(q[:,0]<92)&(abs(q[:,1])>66))|((KIT=='KIT03')&(q[:,0]>116)&(q[:,2]>42)&(q[:,2]<68))|((KIT=='KIT03')&(q[:,0]<-20)&(q[:,0]>-48)&(q[:,2]>44)&(q[:,2]<56)&(abs(r-rs)<3))|((KIT=='KIT02')&(q[:,2]<25)&(q[:,2]>-6)&(q[:,0]>-100)&(q[:,0]<92)&(abs(q[:,1])>66)))[iv].reshape(mid.shape[:-1])
# refine only where the kit comes near or behind the stock body
I0=np.where(body)[0];big=np.zeros(len(T),bool);big[I0]=(zone(T[I0])).any(1)
i2,P,A2=split(idx[big],T[big],A[big],4.,where)
if KIT=='KIT02':
    fine=lambda p:where(p)&(p[...,0]>-100)&(p[...,0]<92)&(p[...,2]<25);j2,P,A2=split(np.arange(len(P)),P,A2,2.4,fine);i2=i2[j2]
if KIT=='KIT03':
    # finer still in the sill hollow and on the slats, where two surfaces are joined into one
    fine=lambda p:where(p)&(((p[...,0]>116)&(p[...,2]>42)&(p[...,2]<68))|(p[...,0]>-104)&(p[...,0]<92)&((p[...,2]<24.5)|((p[...,0]<-43)&(p[...,0]>-84)&(p[...,2]<57)&(abs(p[...,1])>84))|((p[...,0]<-20)&(p[...,0]>-48)&(p[...,2]>44)&(p[...,2]<56))))
    j2,P,A2=split(np.arange(len(P)),P,A2,2.4,fine);i2=i2[j2]
i2=np.concatenate([i2,idx[~big]]);P=np.concatenate([P,T[~big]]);A=np.concatenate([A2,A[~big]])
q,iv,rs,sn,rk,r=fields(P);n=unit(A[...,2:].reshape(-1,3))
gx,gz=np.arange(-80,-34,1.),np.arange(18,66,1.);GX,GZ=np.meshgrid(gx,gz)
def ymap(T):
    o=np.full(GX.shape,np.nan)
    for t in T:
        a,b_,c=t[:,[0,2]];d=(b_[0]-a[0])*(c[1]-a[1])-(b_[1]-a[1])*(c[0]-a[0])
        if abs(d)<1e-6:continue
        i=np.where((gx>=t[:,0].min())&(gx<=t[:,0].max()))[0];k=np.where((gz>=t[:,2].min())&(gz<=t[:,2].max()))[0]
        if not len(i) or not len(k):continue
        X,Z=GX[np.ix_(k,i)],GZ[np.ix_(k,i)];u=((X-a[0])*(c[1]-a[1])-(Z-a[1])*(c[0]-a[0]))/d;v=((b_[0]-a[0])*(Z-a[1])-(b_[1]-a[1])*(X-a[0]))/d
        y=np.where((u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6),t[0,1]+u*(t[1,1]-t[0,1])+v*(t[2,1]-t[0,1]),np.nan);o[np.ix_(k,i)]=np.fmax(o[np.ix_(k,i)],y)
    return o
skin=(rk-r<.35);skin[np.unique(iv.reshape(P.shape[:2])[~body[i2]])]=False
gap=np.where(np.isnan(rs)|~skin,99.,r-rs)          # + proud, - buried
# close to the stock surface: rest just above it; clearly behind it: leave, the stock panel is the visible floor there
dec=np.zeros(len(q),bool);dec[np.unique(iv.reshape(P.shape[:2])[np.isin(M[i2],('BADGING','BODY_DULL_PLASTIC'))])]=True
if KIT=='KIT02':dec[np.unique(iv.reshape(P.shape[:2])[S[i2]=='Body_01'])]=False      # points shared with the skin stay with the skin, or the key lock pulls a crease into the door
gr=np.zeros(len(q),bool);gr[np.unique(iv.reshape(P.shape[:2])[np.isin(M[i2],('GRILL_02','GRILL_01'))])]=True;gr&=(q[:,0]>50)&((KIT!='KIT02')|(q[:,2]>26))      # front wing vents: always over the stock wing
top=np.where(dec,.65,.22);tgt=np.where(gap<-.6,top-(top+.12)*(-.6-gap)/.8,top);ps=np.where((gap<top)&(gap>-1.4),tgt-gap,0);ps=np.clip(ps,0,None);ps=np.where(gr&(gap<.22)&(gap>-6),.22-gap,ps)
fi=(KIT=='KIT05')&(gap<top)&(gap>-filled(q))&~gr;ps=np.where(fi,top-gap,ps)
up=np.zeros(len(q),bool);lw=np.zeros(len(q))
if KIT=='KIT03':
    lw=smooth(118,126,q[:,0])*smooth(41,46,q[:,2])*(1-smooth(66,69,q[:,2]))*~gr*~dec;ps=ps*(1-lw)      # wing beside the headlight: left alone, see the wing cover below
    # side intake slats: the stock panel fills the recess, so keep the saw-tooth shape, flatter, just in front of it
    sv=np.zeros(len(q),bool);sv[np.unique(iv.reshape(P.shape[:2])[S[i2]=='Tex_CLIO_MISC'])]=True;sl_=sv&(q[:,0]>-84)&(q[:,0]<-43)&(q[:,2]>21)&(q[:,2]<57)&(abs(q[:,1])>82)&~np.isnan(rs)
    g0=r-rs;h=np.clip(abs(q[:,1])-85.4,0,6);ps=np.where(sl_,np.maximum(.3+.28*h-g0,0),ps);up|=sl_;print('slat verts',sl_.sum())
    # everywhere else low down: only what is within 5 mm of the stock surface is lifted
    lo_=(q[:,2]<24.5)&(q[:,0]>-104)&(q[:,0]<92)&~gr&~dec
    sv2=np.zeros(len(q),bool);sv2[np.unique(iv.reshape(P.shape[:2])[S[i2]=='Body_01'])]=True
    # sill hollow: floor = one smooth sheet just over the stock panel (max filter, then blur), joined softly to the kit's own lip
    _g=(gx,gz,GX,GZ);gx,gz=np.arange(-112,100,1.),np.arange(0,26,1.);GX,GZ=np.meshgrid(gx,gz);pt=np.isin(sm[b],('Body_01',));mir=np.array([1,-1,1])
    sy=np.fmax(ymap(ST[pt&(ST[:,:,1].min(1)>50)]),ymap(ST[pt&(ST[:,:,1].max(1)<-50)]*mir));ky=ymap(KT[(KT[:,:,1].min(1)>50)&(S[skinT]=='Body_01')])
    # deepest kit surface within 3 cm above/below: the lower lip's ledge belongs to the floor too
    kf=np.where(np.isnan(ky),999,ky);km=np.min([np.roll(np.pad(kf,((3,3),(0,0)),'edge'),d,0)[3:-3] for d in range(-3,4)],0);km=np.where(km>900,0,np.where(GZ<9,km,np.where(np.isnan(ky),0,ky)))
    lip=np.array([max([z for z in range(5,25) if ky[z,i]>88.8] or [24]) for i in range(len(gx))],float);lip=np.convolve(np.pad(lip,3,'edge'),np.ones(7)/7,'valid')
    T_=np.where(np.isnan(sy),0,sy)+.25;T_[:4]=T_[4]
    for ax,R0 in((0,3),(1,3)):T_=np.max([np.roll(np.pad(T_,[(4,4) if a==ax else (0,0) for a in(0,1)],'edge'),d,ax).take(range(4,4+T_.shape[ax]),ax) for d in range(-R0,R0+1)],0)
    kr=np.array([1,2,3,4,3,2,1])/16
    for ax in(0,1):T_=np.apply_along_axis(lambda v:np.convolve(np.pad(v,3,'edge'),kr,'valid'),ax,T_)
    ty,tx=np.gradient(T_);bi=lambda F,x,z:(lambda i,k,a,c:F[k,i]*(1-a)*(1-c)+F[k,i+1]*a*(1-c)+F[k+1,i]*(1-a)*c+F[k+1,i+1]*a*c)(np.clip((x-gx[0]).astype(int),0,len(gx)-2),np.clip((z-gz[0]).astype(int),0,len(gz)-2),np.clip((x-gx[0])%1,0,1),np.clip((z-gz[0])%1,0,1))
    qn=np.zeros((len(q),3));np.add.at(qn,iv,np.repeat(norm_of(P),3,0));qn=unit(qn)
    x_,z_=q[:,0],q[:,2];lz=np.interp(x_,gx,lip);ay=abs(q[:,1]);wf=smooth(-66,-46,x_)*(1-smooth(76,88,x_))*smooth(-5.2,-4.6,z_)*(z_<lz+.6)*lo_*(ay>70)*(ay>np.nan_to_num(bi(km,x_,z_))-1.5)*sv2*~((qn[:,2]>.8)&(z_>lz-2))      # not the ledge above the lip
    TV=bi(T_,x_,z_);k_=.18;t_=np.clip((ay-TV)/k_,-30,30);fy=TV+k_*np.log1p(np.exp(t_));sT=unit(np.stack([-bi(tx,x_,z_),1+0*x_,-bi(ty,x_,z_)],1)*np.stack([1+0*x_,np.where(q[:,1]>=0,1,-1.),1+0*x_],1));cT=(1-1/(1+np.exp(-t_)))*wf
    FL=(gx.copy(),gz.copy(),GX,GZ,T_,tx,ty,ky,lip);wf=wf*0;cT=cT*0;gx,gz,GX,GZ=_g
    ps=np.where(lo_&(gap<top),np.where(gap>-.45,top*smooth(-.45,-.1,gap)-np.minimum(gap,0)*smooth(-.45,-.1,gap)-np.maximum(gap,0),0),ps);ps=np.clip(ps,0,None);up|=wf>0
elif KIT!='KIT04':
    lo_=(q[:,2]<24.5)&(q[:,0]>-104)&(q[:,0]<90)&~gr&~dec;ps=np.where(lo_&(gap<top),np.where(gap>-.45,top*smooth(-.45,-.1,gap)-np.minimum(gap,0)*smooth(-.45,-.1,gap)-np.maximum(gap,0),0),ps);ps=np.clip(ps,0,None)
if KIT=='KIT02':
    # below: the kit's skin stays as it is, the sill panel further down is the floor
    lg=(q[:,2]<np.where(q[:,0]<-46,28.5,25.6))&(q[:,0]>-108)&(q[:,0]<92)&~gr&~dec;ps=np.where(lg,np.maximum(.2*smooth(-42,-47,q[:,0])*smooth(18,21,q[:,2]),.35*smooth(-90,-92.5,q[:,0])*(1-smooth(19,23,q[:,2]))),ps);k=~dec&(((abs(q[:,0]+47)<2)&(abs(q[:,2]-44)<6))|((abs(q[:,0]-75)<6)&(abs(q[:,2]-51)<5)))&(abs(q[:,1])<83)&(gap<0);ps[k]=np.minimum(ps[k],.05)
    k=~dec&(abs(q[:,0]+51.5)<3.5)&(q[:,2]>56)&(q[:,2]<71)&(gap<0);ps[k]=np.minimum(ps[k],.05)      # door gap at the belt: the strip on top hides it
    k=~dec&(q[:,0]>79)&(q[:,0]<91)&(q[:,2]>36)&(q[:,2]<52)&(gap<-.04);ps[k]=0      # hollow behind the front wheel: the stock body fills it
    ps=np.where(lg&(q[:,0]<-94),np.maximum(ps,.5*smooth(-94,-96.5,q[:,0])*smooth(22.5,24,q[:,2])*(1-smooth(26,28.4,q[:,2]))),ps)      # rear quarter tip over the stock one      # rear quarter: the kit's own ledge lies just over the stock one
    _g=(gx,gz,GX,GZ);gx,gz=np.arange(-106,96,1.),np.arange(-6,26,.5);GX,GZ=np.meshgrid(gx,gz);pt=np.isin(sm[b],('Body_01',));mir=np.array([1,-1,1])
    sy=np.fmax(ymap(ST[pt&(ST[:,:,1].min(1)>50)]),ymap(ST[pt&(ST[:,:,1].max(1)<-50)]*mir));ky=ymap(KT[(KT[:,:,1].min(1)>50)&(S[skinT]=='Body_01')])
    T_=np.where(np.isnan(sy),0,sy)
    for i in range(len(gx)):      # below the stock sill's lower edge: go straight on
        k=np.where(~np.isnan(sy[:,i]))[0]
        if len(k):T_[:k[0],i]=sy[k[0],i]-1.0*(gz[k[0]]-gz[:k[0]])
    zp=T_[gz<12].argmax(0);T_=np.maximum(T_,np.where(gz[:,None]>gz[zp],T_[zp,np.arange(len(gx))]-.16*(gz[:,None]-gz[zp]),0))      # no shelf at the top of the bulge: run on up behind the kit's skin
    for ax,R0 in((0,2),(1,3)):T_=np.max([np.roll(np.pad(T_,[(4,4) if a==ax else (0,0) for a in(0,1)],'edge'),d,ax).take(range(4,4+T_.shape[ax]),ax) for d in range(-R0,R0+1)],0)
    kr=np.array([1,2,3,4,3,2,1])/16
    for ax in(0,1,0,1):T_=np.apply_along_axis(lambda v:np.convolve(np.pad(v,3,'edge'),kr,'valid'),ax,T_)
    T_=np.maximum(T_,np.where(np.isnan(sy),0,sy)+.15)+.1;t_=smooth(-94.5,-89.5,GX);mx=np.fmax(ky-.05,sy+.1);T_=np.where(np.isnan(mx),T_,T_*t_+mx*(1-t_));tz_,tx=np.gradient(T_)      # at the rear corner it becomes a thin cover over kit and stock
    tz_=tz_/.5
    FL=(gx.copy(),gz.copy(),GX,GZ,T_,tx,tz_,ky);gx,gz,GX,GZ=_g
sill=(KIT=='KIT04')&~fi&(q[:,2]<23.5)&(q[:,2]>8)&(q[:,0]>-62)&(q[:,0]<86)&(gap<-.2)&~gr;ps[sill]=0
# parts identical to the stock body are left out, large areas only; the edge of what stays lies on the stock surface
vi=iv.reshape(P.shape[:2]);same=(abs(gap[vi]).max(1)<.03)&(own[i2]==1)&~dec[vi].all(1)&~door[i2];par=np.arange(len(q))
def fd(a):
    while par[a]!=a:par[a]=par[par[a]];a=par[a]
    return a
if KIT=='KIT02':      # wherever the kit follows the stock body to 3 mm and faces the same way, the stock panel is the skin
    sN,kN=unit(sn)[vi],n.reshape(P.shape);hi_=P[:,:,2].min(1)>60;same=(abs(gap[vi]).max(1)<np.where((P[:,:,0].min(1)<-140)&(P[:,:,2].min(1)>54)&(P[:,:,2].max(1)<71),.04,np.where(hi_,.6,.35)))&((sN*kN).sum(2).min(1)>np.where((P[:,:,2].min(1)>72)&(P[:,:,0].max(1)<-90),-1,np.where(hi_|(P[:,:,0].min(1)>78),.97,.992)))&(own[i2]==1)&~dec[vi].all(1)&~door[i2]&~lg[vi].any(1)
for t in vi[same]:
    for a in t[1:]:par[fd(a)]=fd(t[0])
ar=np.linalg.norm(norm_of(P),axis=1)/2;ro=np.array([fd(t[0]) for t in vi]);tot=defaultdict(float)
for a,b__ in zip(ro[same],ar[same]):tot[a]+=b__
same&=np.array([tot.get(a,0)>(4 if KIT=='KIT02' else 400) for a in ro]);ed=np.zeros(len(q),bool);ed[np.unique(vi[same])]=True;ps=np.where(ed&~dec,(.03-gap)*(abs(gap)<2) if KIT=='KIT02' else np.minimum(ps,.03),ps);
if KIT=='KIT02':      # side repeater: the stock panel with its lamp stays in view there
    c=P.mean(1);lm=(c[:,0]>77.5)&(c[:,0]<92.5)&(c[:,2]>55.5)&(c[:,2]<62.5)&(abs(c[:,1])>70)&(own[i2]==1)&(gap[vi].max(1)<.06)&(gap[vi].min(1)>-1.2);same|=lm;ed[np.unique(vi[lm])]=True;ps[np.unique(vi[lm])]=0
print('left to stock',same.sum(),round(ar[same].sum()))
f=1+ps/np.maximum(r,1);np_=q.copy();sg=np.where(q[:,1]>=0,1.,-1.);np_[:,1]=sg*(AY+(abs(q[:,1])-AY)*f);np_[:,2]=AZ+(q[:,2]-AZ)*f
if KIT=='KIT03':np_=np.where((wf>0)[:,None],np.stack([q[:,0],np.where(q[:,1]>=0,1,-1)*np.maximum(abs(np_[:,1])*(1-wf)+fy*wf,ay),q[:,2]*wf+np_[:,2]*(1-wf)],1),np_)
print('verts',len(q),'skin',skin.sum(),'raised',(ps>0).sum(),'max',ps.max().round(2))
R_=lambda v:v[iv].reshape(P.shape[:2]+v.shape[1:])
P2,G,SNN,DC=R_(np_),R_(gap),R_(sn),R_(dec);NN=n.reshape(P.shape)
w=((1-smooth(.1,1.4,G))*((SNN*NN).sum(2)>.5) if KIT=='KIT04' else np.maximum(1-smooth(-.25,.15,G),R_(ed*1.)*(abs(G)<(.4 if KIT=='KIT02' else .1)))*((SNN*NN).sum(2)>np.where(R_(fi),-.9,.5)))*(G<98);wb=0 if KIT=='KIT05' else smooth(57,61,P2[:,:,2])*(P2[:,:,0]<100);w=w*(1-wb)      # window line: the kit's own normals, no mixing (stock normals there come from the seal ledge)
w=w*np.where(P2[:,:,0]>78,1,R_(ed*1.))*(1-R_(lg*1.)) if KIT=='KIT02' else w
w=w if KIT!='KIT03' else np.where(R_(sl_),0,w*(1-R_(wf))*(1-smooth(84,92,P2[:,:,0])*smooth(40,46,P2[:,:,2])));NN=unit(NN*(1-w[...,None])+SNN*w[...,None])
S2=S[i2].astype(object);U2=A[...,:2].copy();O2=own[i2];d2=door[i2];dd=DC.all(1)
drop=same|(d2&(G<98).all(1)&(G.max(1)<(.8 if KIT=='KIT04' else .03)))|(np.linalg.norm(norm_of(P2),axis=1)<2e-3)|((G.max(1)<-1.4)&(O2==1)&~R_(up).any(1)&~(R_(lw)>0).any(1))
if KIT=='KIT04':
    # hollow side intake: one mesh insert resting on the stock panel; the kit's own opening frames it
    c=P.mean(1);drop|=d2&(c[:,0]<-42)&(c[:,0]>-76)&(c[:,2]>24)&(c[:,2]<59)&(G.min(1)<1.)
    for s_ in(1,-1):
        t_=ST*[1,s_,1];Y=ymap(t_[(t_[:,:,1].min(1)>50)&np.isin(sm[b],('Body_01',))])
        for k in range(len(gz)):                      # the mesh ends just behind the scoop's painted lip
            i_=np.searchsorted(gx,-44.3-(gz[k]-28)*.245-1.2)-1;Y[k,i_+1:]=Y[k,i_]
        kr=np.array([1,2,1])/4
        for ax in(0,1,0,1):Y=np.apply_along_axis(lambda v:np.convolve(np.pad(v,1,'edge'),kr,'valid'),ax,Y)
        Y=Y+.6;gy,gx_=np.gradient(Y);nn=unit(np.stack([-gx_,np.ones_like(Y),-gy],2));V=np.stack([GX,Y,GZ],2)
        fe=-44.3-(GZ-28)*.245-1.5;be=-64.5+(GZ-26)*(-5/18)-4       # front / rear edge of the opening, a little over
        X=np.clip(GX,np.maximum(be,-79),fe);V[...,0]=X;ok=(GZ>=23)&(GZ<=59);o=[];on=[]
        for k in range(len(gz)-1):
            for i in range(len(gx)-1):
                if not(ok[k,i] and ok[k+1,i]):continue
                for tr in(((k,i),(k+1,i),(k+1,i+1)),((k,i),(k+1,i+1),(k,i+1))):
                    o.append([V[a] for a in tr]);on.append([nn[a] for a in tr])
        o,on=np.array(o),np.array(on);g=np.linalg.norm(norm_of(o),axis=1)>1e-3;o,on=o[g],on[g]
        if (norm_of(o)[:,1]).mean()<0:o,on=o[:,::-1],on[:,::-1]
        if s_<0:o,on=(o*[1,-1,1])[:,::-1],(on*[1,-1,1])[:,::-1]
        P2=np.concatenate([P2,o]);NN=np.concatenate([NN,on]);U2=np.concatenate([U2,o[:,:,[0,2]]*[1/9.,-1/9.]]);S2=np.concatenate([S2,np.array(['Tex_MWG_GRILL02']*len(o),object)]);O2=np.concatenate([O2,np.ones(len(o),int)]);drop=np.concatenate([drop,np.zeros(len(o),bool)]);print('intake mesh',len(o),np.isnan(o).sum())
print('triangles',len(P2),'dropped',drop.sum())
if KIT=='KIT03':
    W=R_(cT)*(1-smooth(.5,.8,unit(norm_of(P2))[:,2])*(P2.mean(1)[:,2]>16))[:,None];NN=NN*(1-W[...,None])+R_(sT)*W[...,None]      # floor shading only on upright faces, not on the ledges
    # single points whose mixed normal leans far off their panel: back to the kit's own normal
    fo,f2=unit(norm_of(P)),unit(norm_of(P2));n0=n.reshape(P.shape);od=((unit(NN)*f2[:,None]).sum(2)<.75)&((n0*fo[:,None]).sum(2)>.85)&((n0*f2[:,None]).sum(2)>.85)&(S2=='Body_01')[:,None];NN[od]=n0[od];print('odd normals reset',od.sum())
NN=unit(NN)
if KIT=='KIT04':
    # one corner of the stock wing stands just above the lamp-side vent: lift the vent over it
    for s_ in(1,-1):
        tip=np.array([150.6,76.8*s_,52.1]);q3=norm_of(P2);ln=np.linalg.norm(q3,axis=1)+1e-9;h=np.einsum('ij,ij->i',tip-P2[:,0],q3)/ln
        def bary(t):
            a,b_,c_=t;v0,v1,v2=b_-a,c_-a,tip-a;d=[v0@v0,v0@v1,v1@v1,v2@v0,v2@v1];D=d[0]*d[2]-d[1]**2+1e-12;v=(d[2]*d[3]-d[1]*d[4])/D;w_=(d[0]*d[4]-d[1]*d[3])/D;return np.array([1-v-w_,v,w_])
        k=[i for i in np.where((S2=='Tex_MWG_GRILL02')&(abs(h)<3)&(np.linalg.norm(P2.mean(1)-tip,axis=1)<8))[0] if bary(P2[i]).min()>=-.02];assert len(k)==1,(k,)
        k=k[0];w_=bary(P2[k]);print('vent corner',s_,'stock stands',h[k].round(2))
        nv=tip+NN[k].mean(0)*.35;nn=NN[k].mean(0);kk_=lambda p:tuple(np.round(p,2))
        # the wedge crosses into the next vent triangle: fan the pair as one patch
        e={kk_(p) for p in P2[k]};o=[i for i in np.where((S2=='Tex_MWG_GRILL02')&~drop)[0] if i!=k and len({kk_(p) for p in P2[i]}&e)==2 and any(np.linalg.norm(p-[147.1,75.5*s_,55.5])<.3 for p in P2[i])]
        assert len(o)==1,o
        o=o[0];ed=[(t,a,(a+1)%3) for t in(k,o) for a in range(3)];ed=[(t,a,b_) for t,a,b_ in ed if not (kk_(P2[t,a]) in e and kk_(P2[t,b_]) in e and kk_(P2[t,a]) in {kk_(p) for p in P2[o]} and kk_(P2[t,b_]) in {kk_(p) for p in P2[o]})]
        assert len(ed)==4;nu=w_@U2[k];drop[[k,o]]=True
        for t,a,b_ in ed:
            P2=np.concatenate([P2,[[P2[t,a],P2[t,b_],nv]]]);U2=np.concatenate([U2,[[U2[t,a],U2[t,b_],nu]]]);NN=np.concatenate([NN,[[NN[t,a],NN[t,b_],nn]]]);S2=np.append(S2,S2[k]);O2=np.append(O2,O2[k]);drop=np.append(drop,False)
def near(p,T,N):
    """normal of the closest point on T for every point"""
    o=np.zeros((len(p),3));a,e0,e1=T[:,0],T[:,1]-T[:,0],T[:,2]-T[:,0];A0,B0,C0=(e0*e0).sum(1),(e0*e1).sum(1),(e1*e1).sum(1);de=A0*C0-B0*B0+1e-12
    for i,x in enumerate(p):
        d=x-a;D0,E0=(d*e0).sum(1),(d*e1).sum(1);u=(C0*D0-B0*E0)/de;v=(A0*E0-B0*D0)/de;ins=(u>=0)&(v>=0)&(u+v<=1);t=np.clip((E0-D0+A0-B0)/(A0+C0-2*B0+1e-12),0,1)
        u=np.stack([u,np.clip(D0/(A0+1e-12),0,1),0*u,1-t]);v=np.stack([v,0*v,np.clip(E0/(C0+1e-12),0,1),t]);ds=np.linalg.norm(x-(a+u[...,None]*e0+v[...,None]*e1),axis=2);ds[0]=np.where(ins,ds[0],1e9);h,m=np.unravel_index(ds.argmin(),ds.shape)
        o[i]=N[m,0]*(1-u[h,m]-v[h,m])+N[m,1]*u[h,m]+N[m,2]*v[h,m]
    return unit(o)
def add(p,uv,nn,mat,o):
    global P2,U2,NN,S2,O2,drop
    m=len(p);P2=np.concatenate([P2,p]);U2=np.concatenate([U2,uv]);NN=np.concatenate([NN,nn]);S2=np.concatenate([S2,np.array([mat]*m,object)]);O2=np.concatenate([O2,np.full(m,o)]);drop=np.concatenate([drop,np.zeros(m,bool)])
if KIT=='KIT05':
    # vent beside the tail light: mesh across the opening, just inside its rim
    A_=np.array([[-158.6,-85.0,63.4],[-158.9,-87.2,61.0],[-162.5,-86.9,54.6],[-166.6,-86.4,48.0],[-170.9,-85.4,40.4]]);B_=np.array([[-160.9,-68.0,67.3],[-161.6,-68.6,62.5],[-162.5,-70.0,54.6],[-165.0,-72.0,47.5],[-171.5,-74.0,40.4]])
    for s_ in(1,-1):
        o=[]
        for k in range(4):
            for a in range(6):
                g_=lambda k,a:(A_[k]+(B_[k]-A_[k])*a/6)*[1,s_,1]
                o+=[[g_(k,a),g_(k+1,a),g_(k+1,a+1)],[g_(k,a),g_(k+1,a+1),g_(k,a+1)]]
        o=np.array(o);
        if norm_of(o)[:,0].mean()>0:o=o[:,::-1]
        nn=np.broadcast_to(unit(norm_of(o).sum(0)[None]),o.shape).copy();add(o,o[:,:,[1,2]]/11.,nn,'Tex_MWG_GRILL02',2)
if KIT in('KIT05','KIT02'):
    # fuel cap: the stock decal again, on top of the kit skin
    ml,m_,Q,BU,QN=raw('Body');bm=(np.array([ml[a][0] for a in m_])=='Tex_CLIO_BADGING');c=Q.mean(1);k=bm&(c[:,1]>60)&(c[:,0]>-110)&(c[:,0]<-40)&(c[:,2]>58)&(c[:,2]<80);print('cap',k.sum(),Q[k].reshape(-1,3).min(0),Q[k].reshape(-1,3).max(0))
    _,cp,ca=split(np.arange(k.sum()),Q[k],np.concatenate([BU[k],QN[k]],2),.6,lambda p:np.ones(p.shape[:-1],bool));kp=~drop&(S2=='Body_01')
    v=cp.reshape(-1,3);rn,nn=cast(v,P2[kp],NN[kp]);r0=np.hypot(abs(v[:,1])-AY,v[:,2]-AZ);h_=np.isnan(rn);rn=np.where(h_,r0,rn);nn=np.where(h_[:,None],ca[...,2:].reshape(-1,3),nn);f=(np.maximum(rn,r0)+.3)/r0;v=np.stack([v[:,0],AY+(v[:,1]-AY)*f,AZ+(v[:,2]-AZ)*f],1);add(v.reshape(cp.shape),ca[...,:2],unit(ca[...,2:]),'Tex_CLIO_BADGING',1)
if KIT=='KIT03':
    # the stock wing has a V notch above and below the corner standing over the lamp edge: close both flush, so the paint ends in one straight line
    bt=np.isin(sm[b],('Body_01',));cov=[]
    # panel-gap strips across the front flare stand proud of it and stick out at the arch
    fl=np.zeros(len(drop),bool);fl[:len(d2)]=d2&(P2[:len(d2)].mean(1)[:,0]>100)&(abs(P2[:len(d2)].mean(1)[:,1])>66);drop|=fl;print('front gap strips',fl.sum(),P2[fl].reshape(-1,3).min(0).round(1),P2[fl].reshape(-1,3).max(0).round(1))
    for s_,S_ in [(a,np.array(t)) for a in(1,-1) for t in([[145.7,69.2,60.],[143.2,75.7,56.8],[150.6,76.8,52.1]],)]:
        pv,nv=ST[bt].reshape(-1,3),SN[bt].reshape(-1,3);ix=[np.linalg.norm(pv-c_*[1,s_,1],axis=1).argmin() for c_ in S_];o,on=pv[ix],unit(nv[ix]);assert np.abs(o-S_*[1,s_,1]).max()<.2,o
        if norm_of(o[None])[0]@on.mean(0)<0:o,on=o[::-1],on[::-1]
        cov.append((o,on))
    # wing beside the headlight: the stock panel stands up to 8 mm over the kit there. Cover it with itself, shaded like the kit, so no edge shows where the two cross
    c=ST.mean(1);k=bt&(ST[:,:,0].max(1)>116)&(ST[:,:,2].min(1)>40)&(ST[:,:,2].min(1)<70)&(abs(c[:,1])>50)
    cp,cn=np.concatenate([ST[k],[a for a,_ in cov]]),np.concatenate([SN[k],[a for _,a in cov]]);_,cp,cn=split(np.arange(len(cp)),cp,cn,2.,lambda p:np.ones(p.shape[:-1],bool));v=cp.reshape(-1,3);vq,vi_=np.unique(np.round(v,3),axis=0,return_inverse=True);vi_=vi_.ravel()
    kz=(S[skinT]=='Body_01')&(KT[:,:,0].max(1)>105)&(KT[:,:,2].max(1)>34);kn=np.zeros((len(vq),3))
    for s_ in(1,-1):g=vq[:,1]*s_>0;h=kz&(KT[:,:,1].mean(1)*s_>0);kn[g]=near(vq[g],KT[h],KN[h])
    # the kit has a crease here: soften it over 2-3 cm, a hard one would zigzag along the triangles
    kn=unit(np.concatenate([(np.exp(-((vq[i:i+500,None]-vq[None])**2).sum(2)/2/1.5**2)[...,None]*kn[None]).sum(1) for i in range(0,len(vq),500)]))
    kn=kn[vi_].reshape(cn.shape);a=(smooth(84,92,cp[:,:,0])*smooth(40,46,cp[:,:,2]))[...,None];fN=unit(norm_of(cp))[:,None];of=np.zeros((len(vq),3));np.add.at(of,vi_,unit(cn).reshape(-1,3));
    # 3 mm past the stock panel's open edges, so its cut edge stays covered from every side
    tv=vi_.reshape(-1,3);ec=defaultdict(list)
    for t in tv:
        for a_,b_,c_ in((0,1,2),(1,2,0),(2,0,1)):ec[tuple(sorted((t[a_],t[b_])))].append(t[c_])
    ov=np.zeros((len(vq),3))
    for (a_,b_),c_ in ec.items():
        if len(c_)==1:
            e=unit((vq[b_]-vq[a_])[None])[0];w_=vq[a_]-vq[c_[0]];w_=unit((w_-e*(w_@e))[None])[0];ov[a_]+=w_;ov[b_]+=w_
    ov=np.where((np.linalg.norm(ov,axis=1)>.1)[:,None],unit(ov),0)*(~((vq[:,0]>143)&(abs(vq[:,1])<76)))[:,None]
    add(cp+unit(of)[vi_].reshape(cp.shape)*.08+ov[vi_].reshape(cp.shape)*.3,cp[:,:,[0,2]]/50,unit(kn*a+cn*(1-a)),'Body_01',1);print('wing cover',len(cp),'min lean',(kn*fN).sum(2).min().round(2))
if KIT=='KIT03':
    bt=np.isin(sm[b],('Body_01',))
    # side repeater: the stock lamp with its rim, seated on the kit's skin (the kit's own one is a flat cut-out)
    c=P2.mean(1);drop|=(S2=='Tex_CLIO_MISC')&(c[:,0]>76)&(c[:,0]<94)&(c[:,2]>54)&(c[:,2]<64)&(abs(c[:,1])>70)
    ml,m_,Q,BU,QN=raw('Body');c=Q.mean(1);k=(np.array([ml[a][0] for a in m_])=='Tex_CLIO_MISC')&(abs(c[:,1])>70)&(c[:,0]>76)&(c[:,0]<94)&(c[:,2]>54)&(c[:,2]<64);kp=~drop&(S2=='Body_01')
    v=Q[k].reshape(-1,3);rn,_=cast(v,P2[kp],NN[kp]);r1,_=cast(v,ST[bt],SN[bt]);rn=np.where(np.isnan(rn),r1,rn);r0=np.hypot(abs(v[:,1])-AY,v[:,2]-AZ);print('repeater',k.sum(),'kit over stock',np.nanmin(rn-r1).round(2),np.nanmax(rn-r1).round(2),'height',np.nanmin(r0-r1).round(2),np.nanmax(r0-r1).round(2))
    f=(rn+np.maximum(r0-r1,-.3)+.03)/r0;assert not np.isnan(f).any();sg_=np.where(v[:,1]>=0,1.,-1.);v=np.stack([v[:,0],sg_*(AY+(abs(v[:,1])-AY)*f),AZ+(v[:,2]-AZ)*f],1);add(v.reshape(-1,3,3),BU[k],QN[k],'Tex_CLIO_MISC',1)
if KIT=='KIT03':
    # sill hollow: its floor as one smooth panel just over the stock sill; the kit's own lip and ledge cut it off cleanly
    fx,fz,FX,FZ,FY,tx,ty,ky,lip=FL;fn_=unit(np.stack([-tx,1+0*tx,-ty],2));ks=np.where(np.isnan(ky),-99,ky);use=(FY>ks-.4)&(FZ<=lip[None]+1.5)&(FX>-72)&(FX<90)&~np.isnan(ky)
    h=(S[skinT]=='Body_01')&(KT[:,:,1].mean(1)>0)&(KT[:,:,2].min(1)<30)&(KT[:,:,0].min(1)<95)&(KT[:,:,0].max(1)>-80);g=use&(ks-FY>-1.5);kn=near(np.stack([FX[g],ks[g],FZ[g]],1),KT[h],KN[h]);w_=smooth(-1.5,0,(ks-FY)[g])*smooth(.75,.95,(kn*fn_[g]).sum(1));fn_[g]=unit(fn_[g]*(1-w_[:,None])+kn*w_[:,None])
    fn_[...,2]=np.maximum(fn_[...,2],0);fn_=unit(fn_)      # the stock sill tucks under; the kit's floor stands upright, or it mirrors the ground
    V=np.stack([FX,FY,FZ],2);o,on=[],[]
    for k in range(len(fz)-1):
        for i in range(len(fx)-1):
            if use[k:k+2,i:i+2].sum()<3:continue
            for tr in(((k,i),(k+1,i),(k+1,i+1)),((k,i),(k+1,i+1),(k,i+1))):o.append([V[a] for a in tr]);on.append([fn_[a] for a in tr])
    o,on=np.array(o),np.array(on)
    if norm_of(o)[:,1].mean()<0:o,on=o[:,::-1],on[:,::-1]
    m_=np.array([1,-1,1])
    for O_,N_ in((o,on),((o*m_)[:,::-1],(on*m_)[:,::-1])):add(O_,O_[:,:,[0,2]]/50,N_,'Body_01',1)
    print('sill floor',len(o))
    # the stock intake lip shows between the front slat and the recess wall: cover it in slat material, lit like the kit's nearest slat
    c=ST.mean(1);k=(sm[b]=='Body_01')&(ST[:,:,0].max(1)>-54)&(ST[:,:,0].min(1)<-40)&(ST[:,:,2].max(1)>20)&(ST[:,:,2].min(1)<58)&(abs(c[:,1])>75);_,cp,cn=split(np.arange(k.sum()),ST[k],SN[k],1.5,lambda p:np.ones(p.shape[:-1],bool))
    c=cp.mean(1);x0=-44.3-(c[:,2]-28)*.245;kp=~drop&(S2=='Body_01');rn,_=cast(c,P2[kp],NN[kp]);r0=np.hypot(abs(c[:,1])-AY,c[:,2]-AZ);g=(c[:,0]<x0+1.5)&(c[:,0]>x0-5)&(c[:,2]>20.5)&(c[:,2]<57)&(np.isnan(rn)|(r0-rn>.12)|(c[:,2]<25));cp,cn=cp[g],cn[g]
    c=T.mean(1);m=(S=='Tex_CLIO_MISC')&(c[:,0]>-60)&(c[:,0]<-42)&(c[:,2]>20)&(c[:,2]<58)&(abs(c[:,1])>75);v=cp.reshape(-1,3);uv=near(v,T[m],np.concatenate([U[m],np.ones((m.sum(),3,1))],2));uv=uv[:,:2]/uv[:,2:]
    ln=near(v,T[m],N[m]).reshape(-1,3,3);w=smooth(.1,.5,(ln*unit(norm_of(cp))[:,None]).sum(2).min(1))[:,None,None];ln=unit(ln*w+cn*(1-w))      # never lit from behind
    _q,i_=np.unique(np.round(cp.reshape(-1,3),2),axis=0,return_inverse=True);vo=np.zeros((len(_q),3));np.add.at(vo,i_.ravel(),np.repeat(unit(norm_of(cp)),3,0));vo=unit(vo)[i_.ravel()].reshape(cp.shape)      # one direction per point, so folds stay closed
    add(cp+vo*.1,uv.reshape(-1,3,2),ln,'Tex_CLIO_MISC',1);print('intake lip',len(cp))
    # the kit's rear arch opening is larger than the stock one: cover the stock paint left inside it with the dark liner material
    # same for the stock wing corner that stands over the black surround of the headlight
    kp=~drop&(S2=='Body_01');KP,KN_=P2[kp],NN[kp];sp=sm[b]=='Body_01';lo,hi=ST.min(1),ST.max(1)
    for tag,k,sz,sh in(('arch',(hi[:,0]<-80)&(lo[:,0]>-170)&(hi[:,2]<72)&(lo[:,2]>10),1.5,.15),):
        k&=sp;_,cp,cn=split(np.arange(k.sum()),ST[k],SN[k],sz,lambda p:np.ones(p.shape[:-1],bool))
        if tag=='lamp':c=cp.mean(1);g=(c[:,0]>138)&(c[:,0]<158)&(c[:,2]>44)&(c[:,2]<66);cp,cn=cp[g],cn[g]
        v=cp.reshape(-1,3);rn,_n=cast(v,KP,KN_);r0=np.hypot(abs(v[:,1])-AY,v[:,2]-AZ);g=(np.isnan(rn)|(rn-r0>.2)).reshape(-1,3).all(1)&(cp[:,:,0].min(1)>-157)
        cp,cn=cp[g],cn[g];print(tag,'liner',g.sum(),cp.reshape(-1,3).min(0).round(1),cp.reshape(-1,3).max(0).round(1));add(cp+unit(norm_of(cp))[:,None]*sh,cp[:,:,[0,2]]/50,cn,'Bottom',1)
if KIT=='KIT02':
    k=(S2=='Tex_CLIO_BADGING');P2[k]+=np.sign(P2[k][:,:,1:2])*np.array([0,.3,0])*(abs(P2[k][:,:,1:2])>60)      # decals just over the skin
    # hood line: the kit's thin gap strips cross the raised skin there and only show as dashes
    c=P2.mean(1);fl=np.zeros(len(drop),bool);fl[:len(d2)]=d2&(c[:len(d2),0]>84)&(c[:len(d2),2]>58);drop|=fl;print('hood line strips',fl.sum())
    c=P2.mean(1);drop|=(S2=='Body_01')&(c[:,0]<-119.5)&(c[:,0]>-132.5)&(c[:,2]>51.5)&(c[:,2]<57)&(abs(c[:,1])>85)&(abs(unit(norm_of(P2))[:,1])>.95)      # arch crown: same as stock, stock shows
    f_=unit(norm_of(P2));z_=(S2=='Body_01')&(np.arange(len(P2))<len(P))&(abs(c[:,1])<84.5)&(abs(c[:,1])>79)
    drop|=z_&(c[:,0]>86)&(c[:,0]<89.5)&(c[:,2]>45.5)&(c[:,2]<50.5)&(f_[:,2]<-.2)      # end face of the hollow behind the front wheel: only a dark sliver of it cleared the stock body
    drop|=z_&(c[:,0]>77.8)&(c[:,0]<82)&(c[:,2]>32.5)&(c[:,2]<42)&(abs(c[:,1])<82)      # sliver between that hollow and the door: stock shows
    # the kit's wheel openings are larger than the stock ones: the stock paint left inside them becomes dark liner
    bt=sm[b]=='Body_01';w2_=2**-.5;pc=P.mean(1);nf=unit(norm_of(P));N0=n.reshape(P.shape);paint_=np.array([a=='Body_01' for a in S2[:len(P)]])
    reg=paint_&(pc[:,0]>-38)&(pc[:,0]<np.where(d2,84,np.where(pc[:,2]<15,80.5,84)))&(abs(pc[:,1])>70)&(pc[:,2]>5)&(pc[:,2]<20.6)&(nf[:,2]>-.6)&(d2|(abs(nf[:,0])<.6))&((nf[:,2]>.35)|(pc[:,2]<18.2))&~((pc[:,0]>70)&(pc[:,2]>17.4)&(~d2|(abs(pc[:,1])<84)));sr=reg&d2;sk=reg&~d2;
    def rays(o,d,T_):
        # first front-facing hit of parallel rays: distance, triangle, barycentric
        t=np.full(len(o),np.nan);ix=np.full(len(o),-1);bc=np.zeros((len(o),3));a=T_[:,0];e0=T_[:,1]-a;e1=T_[:,2]-a;h=np.cross(d,e1);D=(e0*h).sum(1);f=np.where((norm_of(T_)@d<0)&(abs(D)>1e-9))[0];a,e0,e1,h,D=a[f],e0[f],e1[f],h[f],D[f]
        for k_,p in enumerate(o):
            q_=p-a;u=(q_*h).sum(1)/D;c_=np.cross(q_,e0);v=(c_@d)/D;r=(e1*c_).sum(1)/D;g=np.where((u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6))[0]
            if len(g):b_=g[np.argmin(r[g])];t[k_]=r[b_];ix[k_]=f[b_];bc[k_]=1-u[b_]-v[b_],u[b_],v[b_]
        return t,ix,bc
    bt=sm[b]=='Body_01'
    for s_ in(1,-1):
        # the stock side repeater stands out of the wing; this kit has none: carry the paint over it
        hx,hz=np.meshgrid(np.arange(77.6,95,.35),np.arange(55.,61.9,.35));o_=np.stack([hx,0*hx+s_*120.,hz],2).reshape(-1,3);d=np.array([0,-s_*1.,0])
        near_=lambda T_:(T_[:,:,0].max(1)>74)&(T_[:,:,0].min(1)<98)&(T_[:,:,1].mean(1)*s_>65)&(T_[:,:,2].max(1)>53)&(T_[:,:,2].min(1)<64)
        kc=~drop&(S2=='Body_01');cur=np.concatenate([P2[kc][near_(P2[kc])],ST[bt][near_(ST[bt])]]);tc=rays(o_,d,cur)[0]
        ml,m_,Q,BU,QN=raw('Body');c=Q.mean(1);rp=(np.array([ml[a][0] for a in m_])=='Tex_CLIO_MISC')&(c[:,1]*s_>70)&(c[:,0]>76)&(c[:,0]<94)&(c[:,2]>54)&(c[:,2]<64);tr_=rays(o_,d,Q[rp])[0]
        h_=np.nan_to_num(tc-tr_,nan=-1.);xy=np.stack([hx.ravel(),hz.ravel()],1);g=h_>0;bm=np.zeros(len(xy))
        for p_,q_ in zip(xy[g],h_[g]):bm=np.maximum(bm,(q_+.1)*(1-smooth(.4,1.7,np.linalg.norm(xy-p_,axis=1))))
        B_=bm.reshape(hx.shape)*smooth(77.6,79.3,hx)
        for ax in(0,1):B_=np.maximum(B_,np.apply_along_axis(lambda v:np.convolve(np.pad(v,1,'edge'),[.25,.5,.25],'valid'),ax,B_))
        print('repeater height',h_.max().round(2),'cells',g.sum());pt=(o_+(tc-.04-B_.ravel())[:,None]*d).reshape(hx.shape+(3,));hk=near_(KT);kn=near(pt.reshape(-1,3),KT[hk],KN[hk]).reshape(pt.shape);use=B_>.002;ok=~np.isnan(pt).any(2);o,on=[],[]
        for k_ in range(hx.shape[0]-1):
            for i in range(hx.shape[1]-1):
                if use[k_:k_+2,i:i+2].any() and ok[k_:k_+2,i:i+2].all():
                    for tr in(((k_,i),(k_+1,i),(k_+1,i+1)),((k_,i),(k_+1,i+1),(k_,i+1))):o.append([pt[a] for a in tr]);on.append([kn[a] for a in tr])
        o,on=np.array(o),np.array(on);fl_=norm_of(o)@d>0;o[fl_]=o[fl_][:,::-1];on[fl_]=on[fl_][:,::-1];add(o,o[:,:,[0,2]]/50,on,'Body_01',1)
    # panel gap strips: laid whole on top of whatever is outermost there, so they read as one clean line
    k=d2&(np.abs(gap[vi]).min(1)<1.5)&~fl[:len(d2)]&~sr&(P[:,:,0].min(1)>-60);drop[:len(d2)]|=k;_,cp,cn=split(np.arange(k.sum()),P[k],np.concatenate([A[k][...,:2],n.reshape(P.shape)[k]],2),1.,lambda p:np.ones(p.shape[:-1],bool))
    v=cp.reshape(-1,3);bt=sm[b]=='Body_01';kp=~drop&(S2=='Body_01');r0=np.hypot(abs(v[:,1])-AY,v[:,2]-AZ);rn=np.fmax(cast(v,P2[kp],NN[kp])[0],cast(v,ST[bt],SN[bt])[0]);rn=np.where(np.isnan(rn)|(rn-r0>1.3),r0,np.maximum(rn,r0));f=(rn+.08)/r0
    v=np.stack([v[:,0],np.sign(v[:,1])*(AY+(abs(v[:,1])-AY)*f),AZ+(v[:,2]-AZ)*f],1).reshape(cp.shape);add(v,cn[...,:2],unit(cn[...,2:]),'Body_01',1);print('gap strips',len(cp))
    bt=sm[b]=='Body_01'
    lo,hi=ST.min(1),ST.max(1);k=bt&(((hi[:,0]<-80)&(lo[:,0]>-170))|((hi[:,0]>80)&(lo[:,0]<160)))&(hi[:,2]<76)&(abs(ST[:,:,1]).min(1)>55);_,cp,cn=split(np.arange(k.sum()),ST[k],SN[k],1.,lambda p:np.ones(p.shape[:-1],bool))
    v=cp.reshape(-1,3);rn=cast(v-np.array([1.,0,0])*((v[:,0]<-90)&(v[:,2]<23))[:,None],KT,KN)[0];c=cp.mean(1);g=np.where(c[:,2]<np.where(c[:,0]<0,25.6,24),np.isnan(rn).reshape(-1,3).any(1),np.isnan(rn).reshape(-1,3).all(1))&(np.hypot(c[:,0]-np.where(c[:,0]>0,119,-126),c[:,2]-16)<46)
    cp,cn=cp[g],cn[g];add(cp+unit(norm_of(cp))[:,None]*.05,cp[:,:,[0,2]]/50,cn,'Bottom',1);print('arch liner',g.sum(),[(cp[h].reshape(-1,3).min(0).round(1),cp[h].reshape(-1,3).max(0).round(1)) for h in(c[g][:,0]>0,c[g][:,0]<0) if h.any()])
    # inner ledge of the door hollow: the stock ledge stands a few mm over the kit's towards the front. Cover it with itself, lit like the kit's own face of the same direction
    c=ST.mean(1);k=(sm[b]=='Body_01')&(ST[:,:,0].max(1)>-108)&(ST[:,:,0].min(1)<92)&(ST[:,:,2].max(1)>12)&(ST[:,:,2].min(1)<29)&(abs(c[:,1])>70);_,cp,cn=split(np.arange(k.sum()),ST[k],SN[k],1.5,lambda p:np.ones(p.shape[:-1],bool))
    c=cp.mean(1);g=(c[:,0]>-90)&(c[:,0]<90)&(c[:,2]>13)&(c[:,2]<np.where(c[:,0]<-47,18,26));cp,cn=cp[g],cn[g];fN=unit(norm_of(cp));kf_=unit(norm_of(KT));kz=(KT[:,:,2].min(1)<30)&(KT[:,:,2].max(1)>12)&(KT[:,:,0].max(1)>-115)&(KT[:,:,0].min(1)<96);kn=cn.copy()
    for s_ in(1,-1):
        for up_ in(0,1):
            g=(cp.mean(1)[:,1]*s_>0)&((fN[:,2]>.55)==bool(up_));h=kz&(KT[:,:,1].mean(1)*s_>0)&((kf_[:,2]>.55)==bool(up_))
            if g.any() and h.any():kn[g]=near(cp[g].reshape(-1,3),KT[h],KN[h]).reshape(-1,3,3)
    w=smooth(.2,.6,(kn*fN[:,None]).sum(2).min(1))[:,None,None];kn=unit(kn*w+cn*(1-w))
    _q,i_=np.unique(np.round(cp.reshape(-1,3),2),axis=0,return_inverse=True);vo=np.zeros((len(_q),3));np.add.at(vo,i_.ravel(),np.repeat(fN,3,0));vo=unit(vo)[i_.ravel()].reshape(cp.shape)
    LC=len(P2);add(cp+vo*.1,cp[:,:,[0,2]]/50,kn,'Body_01',1);LC=np.arange(LC,len(P2));print('ledge cover',len(cp))
    # vent slot between the front arch flare and the door: open and dark on the kit, filled by the stock wing's slope. Dark face over the slope, the kit's painted tabs stay
    LS_=(fN[:,0]<-.45)&(cp[:,:,0].min(1)>74)&(cp[:,:,2].mean(1)>18.3);drop[LC[LS_]]=True
    k=(sm[b]=='Body_01')&(ST[:,:,0].max(1)>74)&(ST[:,:,0].min(1)<94)&(ST[:,:,2].max(1)>18)&(ST[:,:,2].min(1)<62)&(abs(ST[:,:,1]).min(1)>70)&(abs(ST[:,:,1]).max(1)>85);_,cp,cn=split(np.arange(k.sum()),ST[k],SN[k],.8,lambda p:np.ones(p.shape[:-1],bool));fN=unit(norm_of(cp));c=cp.mean(1);g=(fN[:,0]<-.35)&(c[:,0]>74)&(c[:,0]<94)&(cp[:,:,2].max(1)>18.2)&(c[:,2]<49.4)&(c[:,0]<88.5);cp,cn,fN=cp[g],cn[g],fN[g];kg=np.zeros(len(cp),bool)
    kp_=S[skinT]=='Body_01';print('slot candidates',len(cp),flush=True)
    def side(c,T_,s_):      # outermost |y| of these faces at (x,z)
        o_=np.full(len(c),-99.)
        for t_ in T_:
            a_,e0,e1=t_[0],t_[1]-t_[0],t_[2]-t_[0];D=e0[0]*e1[2]-e0[2]*e1[0]
            if abs(D)<1e-9:continue
            q_=c-a_;u=(q_[:,0]*e1[2]-q_[:,2]*e1[0])/D;v=(e0[0]*q_[:,2]-e0[2]*q_[:,0])/D;g=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6);o_[g]=np.maximum(o_[g],((a_[1]+u*e0[1]+v*e1[1])*s_)[g])
        return o_
    for s_ in(1,-1):
        h=np.where(cp[:,:,1].mean(1)*s_>0)[0];c=cp[h].mean(1);kb=np.where(kp_&(KT[:,:,1].mean(1)*s_>60)&(KT[:,:,0].max(1)>72)&(KT[:,:,0].min(1)<96)&(norm_of(KT)[:,1]*s_>0))[0];ky_=side(c,KT[kb],s_)
        kg[h]=(c[:,2]<47)|(abs(c[:,1]*s_-ky_)>.25)
    cp,cn,fN=cp[kg],cn[kg],fN[kg]
    def lift(p,f,h):
        q_,i_=np.unique(np.round(p.reshape(-1,3),2),axis=0,return_inverse=True);o_=np.zeros((len(q_),3));np.add.at(o_,i_.ravel(),np.repeat(f,3,0));return p+unit(o_)[i_.ravel()].reshape(p.shape)*h
    dk=lift(cp,fN,.13);dk[:,:,2]=np.maximum(dk[:,:,2],18.2);add(dk,cp[:,:,[0,2]]/50,cn,'Bottom',1);bk=dk-fN[:,None]*.02;m_=bk.mean(1,keepdims=True);add(m_+(bk-m_)*1.12,cp[:,:,[0,2]]/50,cn,'Bottom',1)      # the slightly larger copy behind closes hairlines
    for s_ in(1,-1):      # the kit's honeycomb mesh over the dark face, so it reads as a vent
        h=dk[:,:,1].mean(1)*s_>0;n_=norm_of(dk[h]).sum(0);n_[2]=0;n_=n_/np.linalg.norm(n_);t_=np.array([-n_[1],n_[0],0]);o=dk[h]+n_*.05;add(o,np.stack([o@t_,-o[:,:,2]],2)/12.16,cn[h],'Tex_MWG_GRILL02',1);print('vent mesh',s_,h.sum(),n_.round(2))
    c=KT.mean(1);f_=unit(norm_of(KT));k=kp_&(f_[:,0]<-.6)&(c[:,0]>74)&(c[:,0]<94)&(c[:,2]>18.6)&(c[:,2]<62)&(abs(c[:,1])>78);
    _,tp,tn=split(np.arange(k.sum()),KT[k],KN[k],.8,lambda p:np.ones(p.shape[:-1],bool));tl=lift(tp,unit(norm_of(tp)),.2)
    for s_ in(1,-1):
        h=tp[:,:,1].mean(1)*s_>0;v=tl[h].reshape(-1,3);dy=side(v,dk[dk[:,:,1].mean(1)*s_>0],s_);v[:,1]=s_*np.maximum(v[:,1]*s_,dy+.1);tl[h]=v.reshape(-1,3,3)
    add(tl,tp[:,:,[0,2]]/50,tn,'Body_01',1);print('tabs',k.sum(),len(tp))
    print('front slot',len(cp),len(kg),cp.reshape(-1,3).min(0).round(1),cp.reshape(-1,3).max(0).round(1))
    # sill hollow: the stock sill bulges out where the kit is hollow. One smooth panel just over it, cut off by the kit's skin above and its lip below
    fx,fz,FX,FZ,FY,tx,tz_,ky=FL;fn_=unit(np.stack([-tx,1+0*tx,-tz_],2));ks=np.where(np.isnan(ky),-99,ky);use=(FY>ks-.5)&(FZ<=17.5)&(FX>-93.5)&(FX<82)&~np.isnan(ky)
    h=(S[skinT]=='Body_01')&(KT[:,:,1].mean(1)>0)&(KT[:,:,2].min(1)<30)&(KT[:,:,0].min(1)<95)&(KT[:,:,0].max(1)>-110);g=use&(ks-FY>-1.);kn=near(np.stack([FX[g],ks[g],FZ[g]],1),KT[h],KN[h]);w_=smooth(-1.,0,(ks-FY)[g])*smooth(.75,.95,(kn*fn_[g]).sum(1));fn_[g]=unit(fn_[g]*(1-w_[:,None])+kn*w_[:,None])
    for ax in(0,1,1,0,1,1):fn_=np.apply_along_axis(lambda v:np.convolve(np.pad(v,3,'edge'),np.array([1,2,3,4,3,2,1])/16,'valid'),ax,fn_)      # no steps in the shine where the panel meets the kit
    g=use&(FX<-88.5);t_=smooth(-93,-89,FX[g])[:,None];fn_[g]=fn_[g]*t_+near(np.stack([FX[g],ks[g],FZ[g]],1),KT[h&(kf_[:,1]>.95)],KN[h&(kf_[:,1]>.95)])*(1-t_)      # thin cover at the rear corner: the kit's own shine
    fn_=unit(fn_)
    V=np.stack([FX,FY,FZ],2);o,on=[],[]
    for k in range(len(fz)-1):
        for i in range(len(fx)-1):
            if use[k:k+2,i:i+2].sum()<3:continue
            for tr in(((k,i),(k+1,i),(k+1,i+1)),((k,i),(k+1,i+1),(k,i+1))):o.append([V[a] for a in tr]);on.append([fn_[a] for a in tr])
    o,on=np.array(o),np.array(on)
    if norm_of(o)[:,1].mean()<0:o,on=o[:,::-1],on[:,::-1]
    m_=np.array([1,-1,1])
    FT,FN=np.concatenate([o,(o*m_)[:,::-1]]),np.concatenate([on,(on*m_)[:,::-1]])
    for O_,N_ in((o,on),((o*m_)[:,::-1],(on*m_)[:,::-1])):add(O_,O_[:,:,[0,2]]/50,N_,'Body_01',1)
    print('sill floor',len(o))
    # front half of the sill: one skin over the outermost paint, seen from 45 degrees above, lit like the kit's own surface
    drop[:len(P)]|=sr;lc_=P2[LC].mean(1);drop[LC]|=(lc_[:,0]>-37)&(lc_[:,0]<69)&(lc_[:,2]<20)      # the skin below replaces the ledge cover
    for s_ in(1,-1):
        d=np.array([0,-s_*w2_,-w2_]);near_=lambda T_:(T_[:,:,0].max(1)>-48)&(T_[:,:,0].min(1)<90)&(T_[:,:,1].mean(1)*s_>65)&(T_[:,:,2].min(1)<30)
        for tag,k,up_ in(('skin',sk,.12),('strips',sr,.06)):
            k=k&(pc[:,1]*s_>0);_,cp,cn=split(np.arange(k.sum()),P[k],N0[k],1.,lambda p:np.ones(p.shape[:-1],bool));kc=~drop&(S2=='Body_01');cur=np.concatenate([P2[kc][near_(P2[kc])],ST[bt][near_(ST[bt])]])
            v,iv_=np.unique(np.round(cp.reshape(-1,3),3),axis=0,return_inverse=True);t=rays(v-40*d,d,cur)[0];lf=np.nan_to_num(40-t);tv=iv_.reshape(-1,3);ok_=lf<3;lf=np.where(ok_,np.clip(lf,0,3),0);A_,B_,C_=[],[],[]
            for a_ in range(0,len(v),400):      # single rays slip through seams: fill those points from their neighbours
                q_=((v[a_:a_+400,None]-v[None])**2).sum(2);w_=np.exp(-q_/.5);A_.append(w_@(lf*ok_)/np.maximum(w_@ok_,1e-9));B_.append(np.where(q_<1.7,lf,0).max(1));C_.append((w_@ok_)/w_.sum(1))
            A_,B_,C_=map(np.concatenate,(A_,B_,C_));g=(C_[tv]>.45).all(1);lf=np.concatenate([(lambda w_:w_@np.maximum(B_,A_)/w_.sum(1))(np.exp(-((v[a_:a_+400,None]-v[None])**2).sum(2)/.7)) for a_ in range(0,len(v),400)]);v=v-d*(lf+up_)[:,None]
            
            if tag=='skin':      # fades into the sill panel where it runs out
                a_=np.maximum(smooth(1.3,2.4,lf),1-smooth(.5,.8,C_))[tv];h=(a_>0).any(1)&g;hf=near_(FT);cn=cn.copy();cn[h]=cn[h]*(1-a_[h])[...,None]+near(v[tv[h]].reshape(-1,3),FT[hf],FN[hf]).reshape(-1,3,3)*a_[h][...,None]
            add(v[tv][g],cp[g][:,:,[0,2]]/50,unit(cn[g]),'Body_01',1);print('sill',tag,len(cp),g.sum(),'lift',np.percentile(lf,[50,90,100]).round(2))
# finger hollow under the door handle: a soft shadow decal, drawn as a hard dark blob by the masked badge material; the stock body has none
c=P2.mean(1);drop|=(S2=='Tex_CLIO_BADGING')&(abs(c[:,1])>60)&(c[:,0]>-40)&(c[:,0]<-15)&(U2.mean(1)[:,0]<.55)&(c[:,2]>44)&(c[:,2]<54)
if __name__=='__main__':
    for o,a in enumerate(('FrontBumper','SideSkirt','RearBumper')):
        k=(O2==o)&~drop;ns=sorted(set(S2[k]));dump(f'N/Aero_{a}_{KIT}',[[x,mats.get(x,'')] for x in ns],[ns.index(x) for x in S2[k]],P2[k],U2[k],NN[k]);print(a,k.sum(),ns)
