"""python post.py IN OUT : Kit 1 side part. Where the stock body stands in front of the kit, the kit's own surface is moved just over it and keeps its own shading."""
import sys,json,os,shutil,numpy as np
A,B=sys.argv[1:3];os.makedirs(B,exist_ok=True)
for n in('FrontBumper','RearBumper'):shutil.copy(f'{A}/Aero_{n}_KIT01.json',B)
def L(f):
    j=json.load(open(f));K=list(j['triangles']);return j['materials'],np.array([j['triangles'][k][0] for k in K]),np.array([j['triangles'][k][1] for k in K]),np.array([j['triangles'][k][2] for k in K]),np.array([j['normals'][k] for k in K])
fn=lambda T:(lambda n:n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12))(-np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]))
ml,M,P,U,N=L(f'{A}/Aero_SideSkirt_KIT01.json');bl,bm,BT,_,_=L('raw/Body.json');BT=BT[np.array([bl[i][0]=='Body_01' for i in bm])];bf=fn(BT)
def height(a,b,c,T,x):      # highest coordinate c of triangles T over the points x=(a,b)
    o=np.full(len(x),-np.inf)
    for t in T:
        p=t[:,[a,b]];u,v=p[1]-p[0],p[2]-p[0];D=u[0]*v[1]-u[1]*v[0]
        if abs(D)<1e-9:continue
        i=np.where((x>=p.min(0)-1e-6).all(1)&(x<=p.max(0)+1e-6).all(1))[0];q=x[i]-p[0];r=(q[:,0]*v[1]-q[:,1]*v[0])/D;s=(u[0]*q[:,1]-u[1]*q[:,0])/D;g=(r>=-1e-6)&(s>=-1e-6)&(r+s<=1+1e-6);h=t[0,c]+r*(t[1,c]-t[0,c])+s*(t[2,c]-t[0,c]);o[i[g]]=np.maximum(o[i[g]],h[g])
    return o
def split(k,mx,P,D):      # longest edge first, both neighbours cut at the same midpoint
    P,D,ix=P.copy(),D.copy(),np.arange(len(P));act=k.copy();out=[(P[~act],D[~act],ix[~act])];P,D,ix=P[act],D[act],ix[act]
    while len(P):
        e=np.linalg.norm(P-np.roll(P,-1,1),axis=2);g=e.max(1)>mx;out.append((P[~g],D[~g],ix[~g]));P,D,ix,j=P[g],D[g],ix[g],e[g].argmax(1)
        if not len(P):break
        r=(j[:,None]+np.arange(3))%3;w=np.arange(len(P))[:,None];P,D=P[w,r],D[w,r];mp,md=(P[:,0]+P[:,1])/2,(D[:,0]+D[:,1])/2
        P,D,ix=np.concatenate([np.stack([P[:,0],mp,P[:,2]],1),np.stack([mp,P[:,1],P[:,2]],1)]),np.concatenate([np.stack([D[:,0],md,D[:,2]],1),np.stack([md,D[:,1],D[:,2]],1)]),np.tile(ix,2)
    return [np.concatenate(a) for a in zip(*out)]
lo,hi=P.min(1),P.max(1);reg=(hi[:,0]>-52)&(lo[:,0]<90)&(hi[:,2]>-5)&(lo[:,2]<50)&(abs(P[:,:,1]).min(1)>70)
P00,U00,N00=P,U,N;P,D,ix=split(reg,.7,P,np.concatenate([U,N],2));m=P.mean(1);P,D,j2=split((m[:,0]>5)&(m[:,0]<70)&(m[:,2]>.5)&(m[:,2]<6.2)&(abs(m[:,1])>78),.35,P,D);ix=ix[j2];M=M[ix];reg=reg[ix];strip=np.load(f'{A}/strips.npy')[ix];U,N=D[...,:2],D[...,2:]
q,iv=np.unique(np.round(P.reshape(-1,3),3),axis=0,return_inverse=True);iv=iv.reshape(-1,3);f=fn(P);Q=q.copy();rg=np.zeros(len(q),bool);rg[np.unique(iv[reg])]=True;paint=np.array([ml[i][0]=='Body_01' for i in M])
for s in(1,-1):
    S=BT[(BT[:,:,1].mean(1)*s>60)];Sf=fn(S);sd=q[:,1]*s>0
    # 1. sill shelf at the front corner: raised over the stock shelf, running out to the kit's own outer edge
    led=paint&(f[:,2]>.6)&(P[:,:,0].min(1)>40)&(P[:,:,0].max(1)<84)&(P[:,:,2].min(1)>7.5)&(P[:,:,2].max(1)<13.5)&(P[:,:,1].mean(1)*s>76);v=np.unique(iv[led])
    top=S[(Sf[:,2]>.5)&(S[:,:,2].min(1)>7)&(S[:,:,2].max(1)<14)&(S[:,:,0].max(1)>38)];zs=height(0,1,2,top,q[v][:,:2]);lf=np.where(np.isfinite(zs),np.maximum(zs+.2-q[v,2],0),0);lf=np.where(np.isfinite(zs),np.array([lf[(abs(q[v,:2]-p[:2])<.6).all(1)].max() for p in q[v]]) if len(v) else lf,0)
    y=q[v,1]*s;Lf=lf.copy()
    for i in range(len(v)):      # beyond the stock edge: fall to zero at the kit's edge
        n=abs(q[v,0]-q[v[i],0])<.8;c=n&np.isfinite(zs)
        if np.isfinite(zs[i]) or not c.any():continue
        ye=y[c].max();yk=y[n].max()
        if y[i]>ye:Lf[i]=lf[c][y[c]>ye-1].max()*np.clip((yk-y[i])/max(yk-ye-.9,.3),0,1)
    # one height per spot, no small steps
    for _ in range(3):Lf=np.array([np.average(Lf,weights=np.exp(-((q[v,:2]-q[j,:2])**2).sum(1)/.5)) if 0<Lf[k] else 0 for k,j in enumerate(v)]) if _<1 else Lf
    Lf=np.where(np.isfinite(zs),np.maximum(Lf,lf),Lf);Q[v,2]+=Lf;print('shelf',s,led.sum(),'raised max',Lf.max().round(2))
    st=np.zeros(len(q),bool);st[np.unique(iv[strip])]=True;ins=np.where(st&sd&(q[:,0]>44)&(q[:,0]<77)&(q[:,2]>8.5)&(q[:,2]<18)&~np.isin(np.arange(len(q)),v))[0]      # the thin strip at the shelf's inner end rides up with it
    for i in ins:
        n=np.where(abs(q[v,0]-q[i,0])<.9)[0]
        if len(n):n=n[y[n]<y[n].min()+1.5];Q[i,2]+=Lf[n].max()*np.clip((18-q[i,2])/5.5,0,1)*np.clip((76-q[i,0])/3.5,0,1)
    # the wall beside the shelf stretches up with it, or a crack opens along its foot
    w=np.where(rg&sd&~st&(q[:,0]>40)&(q[:,0]<84)&(q[:,2]>8)&(q[:,2]<18)&~np.isin(np.arange(len(q)),v))[0]
    for i in w:
        dd=np.linalg.norm(q[v]-q[i],axis=1);j=dd.argmin()
        if dd[j]<5:Q[i,2]+=np.average(Lf,weights=np.exp(-((dd-dd[j])/.4)**2))*(1-dd[j]/5)*np.clip((q[i,0]-71)/2,0,1)
    # 2. everything else on the side: moved sideways to just outside the stock paint
    k=np.where(rg&sd&(q[:,0]>np.where(q[:,2]<18,-52,np.where((q[:,2]>41)&(q[:,2]<53),-41,-38)))&(q[:,0]<81)&(q[:,2]>-5)&(q[:,2]<50))[0];hs=height(0,2,1,S[Sf[:,1]*s>.02]*[1,s,1],Q[k][:,[0,2]]);e=q[k,1]*s-hs;d=.03+.1*np.exp(np.minimum(e-.13,0))+.06*st[k]-e
    shelf=np.isin(k,v);H=height(0,1,2,S[(Sf[:,2]>.3)&(S[:,:,2].min(1)>7)&(S[:,:,2].max(1)<17)&(S[:,:,0].max(1)>38)],np.stack([q[k,0],0*k+84.5*s],1));g=np.isfinite(hs)&(d>0)&(d<3)&~shelf&~((q[k,0]<-35)&(q[k,2]>12)&(q[k,2]<18)&((e>.02)|~st[k]))&~(Q[k,2]<np.where(q[k,2]>7.5,H,-99)+.05);o=np.where((q[k,0]<-6)&(q[k,2]>35)&(q[k,2]<53))[0];need=np.where(g[o],d[o],0)      # door panel: gentle slope round every push, decals go along
    src=np.where(need>0)[0];d[o]=np.array([max(0,(need[src]-.12*np.linalg.norm(q[k[o[src]]][:,[0,2]]-p[[0,2]],axis=1)).max()) for p in q[k[o]]]) if len(src) else 0;d[o]*=np.clip((q[k[o],0]+41)/2.4,0,1);g[o]=d[o]>0.002
    Q[k[g],1]+=s*d[g];print('pushed',s,g.sum(),'max',d[g].max().round(2),'median',np.median(d[g]).round(2))
for s in(1,-1):      # door-gap strips below the hollow lie on top of the paint, as in the kit
    sk_=P[(~strip)&paint&reg&(P[:,:,1].mean(1)*s>60)];T=np.concatenate([Q[iv[(~strip)&paint&reg&(P[:,:,1].mean(1)*s>60)]],BT[BT[:,:,1].mean(1)*s>60]]);T=T[(fn(T)[:,1]*s>.1)&(T[:,:,2].min(1)<25)&(T[:,:,2].max(1)>9)]
    st=np.zeros(len(q),bool);st[np.unique(iv[strip&reg])]=True;k=np.where(st&(q[:,1]*s>0)&(Q[:,2]>9)&(Q[:,2]<24)&(q[:,0]>-60)&(q[:,0]<81))[0];o=height(0,2,1,T*[1,s,1],Q[k][:,[0,2]])+.16-Q[k,1]*s;g=np.isfinite(o)&(o>0)&(o<.9)&(q[k,0]>-35);Q[k[g],1]+=s*o[g];print('strip points laid on top',g.sum())
mv=(abs(Q-q).max(1)>.002)[iv].any(1);pm=np.zeros(len(P00),bool);np.logical_or.at(pm,ix,mv);keep=pm[ix];first=np.unique(ix,return_index=True)[1];first=first[~pm[ix[first]]]      # untouched triangles stay whole
roof=paint&(f[:,2]<-.6)&(P[:,:,0].min(1)>4)&(P[:,:,0].max(1)<72)&(P[:,:,2].min(1)>1.5)&(P[:,:,2].max(1)<7);rv=np.zeros(len(q),bool);rv[np.unique(iv[roof])]=True;print('groove roof',roof.sum())
Qw=Q.copy();wall=~roof&(abs(f[:,1])>.7)&(f[:,2]>-.15)&(P[:,:,2].max(1)<5.5)      # groove roof stays put; the wall under it runs on up behind the lip
for s in(1,-1):
    k=np.unique(iv[wall]);k=k[(q[k,1]*s>0)&(q[k,0]>4)&(q[k,0]<72)&(q[k,2]>1)&(q[k,2]<6)&(abs(Q[k,1]-q[k,1])>.05)];h=height(0,1,2,P[roof&(P[:,:,1].mean(1)*s>0)],q[k][:,:2]);k=k[np.isfinite(h)&(abs(h-q[k,2])<.12)]
    S=BT[(BT[:,:,1].mean(1)*s>60)];S=S[fn(S)[:,1]*s>.02];Qw[k,2]+=.8;h=height(0,2,1,S*[1,s,1],Qw[k][:,[0,2]]);Qw[k,1]=s*np.maximum(Qw[k,1]*s,np.where(np.isfinite(h),h+.05,0));print('groove wall top',len(k))
mvw=(abs(Qw-Q).max(1)>.002)[iv].any(1)&wall;np.logical_or.at(pm,ix,mvw);keep=pm[ix];first=np.unique(ix,return_index=True)[1];first=first[~pm[ix[first]]]
P=np.where(roof[:,None,None],q[iv],np.where(wall[:,None,None],Qw[iv],Q[iv]));P=np.concatenate([P[keep],P00[ix[first]]]);U=np.concatenate([U[keep],U00[ix[first]]]);N=np.concatenate([N[keep],N00[ix[first]]]);M=np.concatenate([M[keep],M[first]]);ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1);ok=ar>1e-6;P,U,N,M=P[ok],U[ok],N[ok],M[ok];N=N/np.linalg.norm(N,axis=2,keepdims=True);assert np.isfinite(P).all() and np.isfinite(N).all()
json.dump({'materials':ml,'triangles':{str(i):[int(a),p.tolist(),u.tolist()] for i,(a,p,u) in enumerate(zip(M,P,U))},'normals':{str(i):n.tolist() for i,n in enumerate(N)}},open(f'{B}/Aero_SideSkirt_KIT01.json','w'));print('triangles',len(P))
