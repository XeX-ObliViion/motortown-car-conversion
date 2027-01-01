"""python build_all.py OUT : take the panels that differ between kits out of Body; every front/rear bumper part (stock too) carries its own complete original panels.
Front part = x > CUT, rear part = x < CUT; the side skirt part repeats the kit's own sill faces exactly (same faces, so nothing shows twice on a full kit)."""
import sys
from common import *
OUT=sys.argv[1];os.makedirs(OUT,exist_ok=True);CUT=-10.;PAINT=('Body','Bottom','Tex_997TT_MISC','Tex_997TT_BADGING')
def fn(P):
    n=norm_of(P);return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
def dist(q,T,B=250):
    a,b,c=T[:,0],T[:,1],T[:,2];ab,ac,bc=b-a,c-a,c-b;d00=(ab*ab).sum(-1);d01=(ab*ac).sum(-1);d11=(ac*ac).sum(-1);D=np.maximum(d00*d11-d01**2,1e-12);o=np.empty(len(q));w=np.empty(len(q),int);lo,hi=T.min(1)-.5,T.max(1)+.5
    for s in range(0,len(q),B):
        z=q[s:s+B];g=np.where(((lo<=z.max(0))&(hi>=z.min(0))).all(1))[0]
        if not len(g):o[s:s+B]=99;w[s:s+B]=0;continue
        x=z[:,None];ap=x-a[g];d1=(ab[g]*ap).sum(-1);d2=(ac[g]*ap).sum(-1);v=(d11[g]*d1-d01[g]*d2)/D[g];u=(d00[g]*d2-d01[g]*d1)/D[g]
        def seg(p,e):t=np.clip(((x-p)*e).sum(-1)/np.maximum((e*e).sum(-1),1e-12),0,1);return np.linalg.norm(x-p-t[...,None]*e,axis=-1)
        pl=np.linalg.norm(ap-v[...,None]*ab[g]-u[...,None]*ac[g],axis=-1);d=np.where((v>=0)&(u>=0)&(u+v<=1),pl,np.minimum(np.minimum(seg(a[g],ab[g]),seg(a[g],ac[g])),seg(b[g],bc[g])));i=d.argmin(1);o[s:s+B]=d[np.arange(len(i)),i];w[s:s+B]=g[i]
    return o,w
SW=np.array([(1,0,0),(0,1,0),(0,0,1),(.5,.5,0),(0,.5,.5),(.5,0,.5),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6),(.34,.33,.33)])
def on(P,slot,T,Ts,tol=.05):
    """triangle lies fully on surface T, same slot, same facing"""
    q=np.einsum('sk,tkc->tsc',SW,P).reshape(-1,3);o=np.argsort(np.round(q[:,0]/12)*1e6+np.round(q[:,1]/12)*1e3+q[:,2]);d=np.empty(len(q));w=np.empty(len(q),int);d[o],w[o]=dist(q[o],T);n=np.repeat(fn(P),len(SW),0);ok=(d<tol)&((fn(T)[w]*n).sum(1)>.97)&(Ts[w]==np.repeat(slot,len(SW)));return ok.reshape(-1,len(SW)).all(1)
def match(P,T):
    """index in T of the same triangle (vertices in any order) or -1"""
    c=np.round(T.mean(1)/.5).astype(int);H={}
    for i,k in enumerate(map(tuple,c)):H.setdefault(k,[]).append(i)
    o=np.full(len(P),-1)
    for i,p in enumerate(P):
        k=np.round(p.mean(0)/.5).astype(int)
        for d in np.ndindex(3,3,3):
            for j in H.get(tuple(k+np.array(d)-1),()):
                if max(np.linalg.norm(T[j]-v,axis=1).min() for v in p)<.03 and max(np.linalg.norm(p-v,axis=1).min() for v in T[j])<.03:o[i]=j
    return o
ml,bm,BQ,BU,BN=raw('Body');bs=np.array([a[0] for a in ml])[bm]
paths={}
def note(l):
    for a,b in l:paths.setdefault(a,b)
note(ml);cur={}
for k in KS:
    for p in('FrontBumper','RearBumper','SideSkirt'):
        if k=='KIT00' and p=='SideSkirt':continue
        a=raw(f'Aero_{p}_{k}');note(a[0]);cur[k,p]=(np.array([x[0] for x in a[0]])[a[1]],a[2],a[3],a[4])
slots={}
for k in KS:
    M,T,U,N=Sh[k];s=np.array([sl0(m) for m in M]) if 0 else np.empty(len(M),dtype='U40');src=np.concatenate([cur[k,p][1] for p in('FrontBumper','RearBumper','SideSkirt') if (k,p) in cur]);ss=np.concatenate([cur[k,p][0] for p in('FrontBumper','RearBumper','SideSkirt') if (k,p) in cur])
    if k=='KIT00':b0=match(T,BQ);b0[[i for i,x in enumerate(b0) if x>=0 and bs[x] not in PAINT]]=-1
    src=np.concatenate([src,BQ[np.isin(bs,PAINT)]]);ss=np.concatenate([ss,bs[np.isin(bs,PAINT)]])
    j=match(T,src)
    for m in np.unique(M):
        g=(M==m);h=np.where(g&(j>=0))[0];v=Counter(ss[j[h]]);top=v.most_common(1)[0][0] if v else 'Tex_997TT_BADGING'      # KIT04 m5: the door handle decal, same faces as KIT02/03 but moved
        if not v:assert (k,m)==('KIT04','m5')
        if 'Light' in top:      # lamp material: each face keeps its own lamp, unmatched ones take the nearest face's
            c=T.mean(1);s[h]=ss[j[h]]
            for i in np.where(g&(j<0))[0]:s[i]=s[h[np.linalg.norm(c[h]-c[i],axis=1).argmin()]]
        else:s[g]=top
    c=T.mean(1);h=np.array(['Light' in x for x in s])&(c[:,0]>175)&(c[:,2]<40);s[h]=np.where(c[h,1]<0,'LeftSignalLight','RightSignalLight')
    slots[k]=s;print(k,'matched',(j>=0).sum(),'of',len(T),dict(Counter(s)),flush=True)

# R = stock triangles that stay in Body: in Body now, and every kit has the same surface there
M0,T0,U0,N0=Sh['KIT00'];R=b0>=0
R[:]=False      # the kits differ slightly nearly everywhere: the whole shell moves, no patchwork
for k in KS[1:]:
    g=np.where(R)[0];R[g]=on(T0[g],slots['KIT00'][g],Sh[k][1],slots[k])
print('stock faces',len(T0),'in Body',(b0>=0).sum(),'staying in Body',R.sum(),flush=True)
drop=np.zeros(len(BQ),bool);drop[b0[(b0>=0)&~R]]=True
def cut(P,U,N,s,left):
    """keep the side of the plane x=CUT; left=True keeps x>CUT"""
    sg=1 if left else -1;d=(P[:,:,0]-CUT)*sg;o=[[],[],[],[]]
    for i in range(len(P)):
        a=d[i]>=0
        if a.all():p=[(P[i],U[i],N[i])]
        elif not a.any():continue
        else:
            v=[np.r_[P[i,q],U[i,q],N[i,q]] for q in range(3)];poly=[]
            for q in range(3):
                e,f=v[q],v[(q+1)%3];de,df=d[i,q],d[i,(q+1)%3]
                if de>=0:poly.append(e)
                if (de>=0)!=(df>=0):poly.append(e+(f-e)*de/(de-df))
            p=[]
            for q in range(1,len(poly)-1):
                t=np.array([poly[0],poly[q],poly[q+1]])
                if np.linalg.norm(np.cross(t[1,:3]-t[0,:3],t[2,:3]-t[0,:3]))>1e-4:p.append((t[:,:3],t[:,3:5],t[:,5:]))
        for x in p:o[0].append(x[0]);o[1].append(x[1]);n=x[2];o[2].append(n/np.linalg.norm(n,axis=1,keepdims=True));o[3].append(s[i])
    return [np.array(x) for x in o]
def out(name,P,U,N,s,extra=None):
    if extra:P,U,N,s=(np.concatenate([a,b]) for a,b in zip((P,U,N,s),extra))
    if name!='Body':   # a few source corners shade the wrong way round
        f=norm_of(P);f=f/np.linalg.norm(f,axis=1,keepdims=True);w=(N*f[:,None]).sum(2)<0;N=np.where(w[:,:,None],f[:,None],N);print('shading corners turned',w.sum())
    nm=sorted(set(s));dump(f'{OUT}/{name}',[[a,paths[a]] for a in nm],[nm.index(a) for a in s],P,U,N);print(name,len(P),dict(Counter(s)),flush=True)
c=BQ.mean(1);z=(bs=='Tex_AC997_BLACK')&(c[:,0]>-80)&(c[:,0]<90)&(abs(c[:,1])>62)&(c[:,2]<76)
dd,w=dist(c[z],T0);op=(fn(BQ[z])*fn(T0)[w]).sum(1);z[np.where(z)[0]]=(dd>.3)&(dd<1.3)&(op<-.8);print('stock door lining out of Body',z.sum());drop|=z;LU=BU[z][0]
def lining(T,N,s):
    lo=T.min(1);hi=T.max(1);g=np.isin(s,['Body','Bottom','Tex_997TT_MISC'])&(lo[:,0]>-75)&(hi[:,0]<85)&(np.minimum(abs(lo[:,1]),abs(hi[:,1]))>68)&(lo[:,2]>5)&(hi[:,2]<74)&(fn(T)[:,1]*np.sign(T[:,:,1].mean(1))>.5)
    P=(T[g]-N[g]*.8)[:,::-1];return P,np.repeat(LU[None],len(P),0),-N[g][:,::-1],np.array(['Tex_AC997_BLACK']*len(P),dtype='U40')
RT,RS=T0[R],slots['KIT00'][R];stay=np.zeros(0)
badge=None
for k in KS:
    M,T,U,N=Sh[k];s=slots[k];g=(np.linalg.norm(norm_of(T),axis=1)>1e-4)
    if k=='KIT00':g&=~R
    T,U,N,s=T[g],U[g],N[g],s[g]
    if k in('KIT01','KIT02'):   # the source game gives these two no cowl strip under the windscreen: use the stock one
        c0=T0.mean(1);w=(slots['KIT00']=='Tex_997TT_MISC')&(c0[:,0]>55)&(c0[:,2]>67)&~on(T0,slots['KIT00'],T,s,.05);print(k,'stock cowl faces',w.sum(),T0[w].reshape(-1,3).min(0).round(1),T0[w].reshape(-1,3).max(0).round(1))
        T,U,N,s=(np.concatenate([a,b]) for a,b in zip((T,U,N,s),(T0[w],U0[w],N0[w],slots['KIT00'][w])))
    if k in('KIT02','KIT03','KIT04'):   # their front arch back wall sits behind the cabin's footwell corner: add the stock black wall in front of it
        c0=T0.mean(1);w=(slots['KIT00']=='Bottom')&(fn(T0)[:,0]>.4)&(c0[:,0]>70)&(c0[:,0]<96)&(c0[:,2]<50)&~on(T0,slots['KIT00'],T,s,.05);print(k,'stock arch wall faces',w.sum(),T0[w].reshape(-1,3).min(0).round(1),T0[w].reshape(-1,3).max(0).round(1))
        T,U,N,s=(np.concatenate([a,b]) for a,b in zip((T,U,N,s),(T0[w],U0[w],N0[w],slots['KIT00'][w])))
    L=lining(T,N,s)
    # lining faces that reach the outside of the paint in a tight crease are left out
    W4=np.array([(1,0,0),(0,1,0),(0,0,1),(.34,.33,.33)]);pq=np.einsum('sk,tkc->tsc',W4,L[0]).reshape(-1,3);PT=T[np.isin(s,['Body','Bottom','Tex_997TT_MISC'])];dl,wl=dist(pq,PT);far=((pq-PT[wl].mean(1))*fn(PT)[wl]).sum(1)
    kp=~(((far>.02)&(dl<1.5))|(dl<.1)).reshape(-1,4).any(1);print(k,'lining faces left out',(~kp).sum());L=[x[kp] for x in L]
    print(k,'door lining',len(L[0]));T0k,U0k,N0k,s0k=T,U,N,s;T,U,N,s=(np.concatenate([a,b]) for a,b in zip((T,U,N,s),L))
    out('Aero_FrontBumper_'+k,*cut(T,U,N,s,True));out('Aero_RearBumper_'+k,*cut(T,U,N,s,False))
    if k!='KIT00':
        T,U,N,s=T0k,U0k,N0k,s0k;c=T.mean(1);z=(c[:,0]>-90)&(c[:,0]<89)&(c[:,2]<24)&~on(T,s,T0,slots['KIT00'],.05);out('Aero_SideSkirt_'+k,T[z],U[z],N[z],s[z])
dd,_=dist(BQ.mean(1),T0);left=~drop&(bs=='Body')&(dd<.1);print('stock scraps left in Body removed',left.sum());drop|=left
z2=(bs=='Tex_AC997_BLACK')&~drop&(abs(BQ[:,:,1]).min(1)>79.5)&(BQ[:,:,2].max(1)<65);print('stock scoop lining scraps removed',z2.sum(),BQ[z2].reshape(-1,3).min(0).round(1),BQ[z2].reshape(-1,3).max(0).round(1));drop|=z2
# seat-side panel reaches up to 2 cm through the rear arch's inner wall (y 51): tuck it behind
v=np.array([x.startswith('Tex_AC') for x in bs])[:,None]&(BQ[:,:,0]>-95)&(BQ[:,:,0]<-81)&(abs(BQ[:,:,1])>50.4)&(abs(BQ[:,:,1])<56)&(BQ[:,:,2]<50);print('rear arch: cabin corners tucked',v.sum(),'max cm',(abs(BQ[v,1])-50.4).max().round(2));BQ[v,1]=np.sign(BQ[v,1])*50.4
# mirror backing corner (black) came out through the slimmer doors of KIT03/04: tuck it 4 cm in
v=(bs=='Tex_AC997_BLACK')[:,None]&(abs(BQ[:,:,0]-59.3)<.3)&(abs(BQ[:,:,1])>78)&(BQ[:,:,2]<67)&(BQ[:,:,2]>65);print('mirror backing corners tucked in',v.sum());BQ[v,1]=np.sign(BQ[v,1])*74.6
z=~drop;out('Body',BQ[z],BU[z],BN[z],bs[z]);print('Body',len(BQ),'->',z.sum())
