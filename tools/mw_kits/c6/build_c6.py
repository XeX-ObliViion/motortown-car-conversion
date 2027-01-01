from pathlib import Path
import sys, json, numpy as np,shutil
from collections import defaultdict, Counter
S=Path.home()/'mt-work/c6_0101/snap_d1'
W=Path.home()/'mt-work/c6_kits_0101/build1'
paint=['Body_01','Bottom','Tex_CORVETTE_MISC'];pd='Tex_ACC6_PDARK';dash='Tex_ACC6_DASH'
opts=paint+['Tex_CORVETTE_BADGING','Window']
def norm(t):return np.linalg.norm(t,axis=-1)
def unit(t):return t/np.maximum(1e-20,norm(t)[...,None])
def fn(t):return unit(np.cross(t[:,2]-t[:,0],t[:,1]-t[:,0]))
def key(t):return tuple(sorted(map(tuple,np.round(t*100).astype(int))))
def keys(t):return [key(q) for q in t]
def names(k):return ['Aero_'+p+'_KIT0'+str(k) for p in (['FrontBumper','RearBumper']+(['SideSkirt'] if k else []))]
def get(m,g):return tuple(x[g] for x in m)
def cat(*m):return tuple(np.concatenate(t) for t in zip(*m))
paths={}
def raw(n,d=S/'raw'):
 j=json.loads((d/(n+'.json')).read_bytes());t=j['triangles'];m=j['materials']
 for a,b in m:
  paths.setdefault(a,b)
 return np.array([x[1] for x in t.values()]),np.array([x[2] for x in t.values()]),np.array([j['normals'][i] for i in t]),np.array([m[x[0]][0] for x in t.values()])
def shell(k):
 j=json.loads((S/f'shells/KIT0{k}.json').read_bytes());return tuple(np.array(j[a]) for a in ['tri','uv','normal','material','common'])

from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
def tree(t):return BVHTree.FromPolygons(t.reshape(-1,3).tolist(),np.arange(t.size//3).reshape(-1,3)[:,::-1].tolist(),all_triangles=True)
def kd(p):
 b=KDTree(len(p))
 for i,a in enumerate(p.tolist()):b.insert(a,i)
 b.balance();return b
def SWs():return np.array([(1,0,0),(0,1,0),(0,0,1),(.5,.5,0),(0,.5,.5),(.5,0,.5),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6),(.34,.33,.33)])
def nearby(t,v,slot=None,other=None):
 b=tree(v);n=fn(t);m=fn(v);out=np.full(len(t),-1)
 for i,pts in enumerate((SWs()@t).tolist()):
  for p in pts:
   hits=b.find_nearest_range(p,.05)
   a=[(d,j) for _,_,j,d in hits if d<.05 and n[i]@m[j]>.97 and (slot is None or slot[i]==other[j])]
   if not a:break
  else:out[i]=min(a)[1]
 return out
def safe(n):
 return json.dumps(n,default=lambda x:x.tolist(),allow_nan=False)
def summary(s):return {str(i):int(c) for i,c in zip(*np.unique(s,return_counts=True))}

V=W/sys.argv[-1];assert V.parent==W and V.name in ('v1','v2','v3','v4')
B=raw('Body');t,u,n,m,common=shell(0);K=keys(t);f=fn(t);D=dict(zip(K,range(len(t))))
P=cat(B,*[raw(h) for h in names(0)]);pf=fn(P[0]);keysP=keys(P[0]);direct={};rev={};at={};nb=len(B[0])
def rescue(A,T,hs,D,allowed):
 b=kd(T.mean(1));out=list(hs)
 for i in allowed:
  if hs[i] in D:continue
  for _,j,d in b.find_range(A[i].mean(0),.001):
   r=norm(A[i,:,None]-T[j,None,:])
   if max(r.min(0).max(),r.min(1).max())<.001:
    out[i]=key(T[j]);break
 return out
keysP=rescue(P[0],t,keysP,D,np.where(np.isin(P[3],opts+[pd,dash])|(np.arange(len(P[3]))>=nb))[0])
for i,h in enumerate(keysP):
 if h not in D:continue
 j=D[h]
 if pf[i]@f[j]>.97:direct[j]=i;at[i]=j
 elif pf[i]@f[j]<-.97 and i<nb and P[-1][i]==pd:rev[j]=i
keep={K[j] for j,i in direct.items() if i<nb and common[j]}
nk=np.array([i for i,h in enumerate(K) if h not in keep])
print('keep',len(keep),'unmatched',len(t)-len(direct))
drop={i:j for i,j in at.items() if i<nb and K[j] not in keep}
cand=np.array([i for i in np.where(np.isin(B[3],opts))[0] if i not in at])
hit=nearby(B[0][cand],t[nk])
clip={i:nk[h] for i,h in zip(cand,hit) if h>=0}
print('same',summary(B[3][list(drop)]),'clipped',summary(B[3][list(clip)]))
drop.update(clip);reversals={keysP[i]:i for i in drop};back=set()
for i in np.where(np.isin(B[3],[pd,dash]))[0]:
 a=reversals.get(keysP[i])
 if a is not None and pf[a]@pf[i]<-.97:
  back.add(i)
  if B[3][i]==pd:rev[drop[a]]=i
# Stock also carries rigid translated reverse duplicates. Require identical centered
# vertices to 0.001 cm, 0.8 cm displacement and opposite winding, removed originals only.
orig=np.array(list(drop));bc=B[0].mean(1);kt=kd(bc[orig]);offsets=[]
for i in np.where(np.isin(B[3],[pd,dash]))[0]:
 if i in back or i in drop:continue
 for _,j,d in kt.find_range(bc[i],.801):
  a=orig[j];shift=bc[i]-bc[a]
  if abs(d-.8)>.001 or pf[i]@pf[a]>-.99999 or shift@pf[i]<=0:continue
  if norm(B[0][i,:,None]-B[0][a,None,:]-shift).min(1).max()>.001:continue
  back.add(i);offsets.append((i,a))
  if B[3][i]==pd:rev[drop[a]]=i
  break
print('translated',len(offsets))
print('back',summary(B[3][list(back)]))
changed=np.array([j for j in nk if j in direct and P[3][direct[j]]==pd])
print('changed',len(changed),summary(m[changed]));assert len(changed)==14
remove=set(drop)|back; J=json.loads((S/'raw/Body.json').read_bytes())
for i,h in enumerate(list(J['triangles'])):
 if i in remove:del J['triangles'][h];del J['normals'][h]
stats={'translated':len(offsets),'keep':len(keep),'removed':summary(B[3][list(remove)]),'reversed':summary(B[3][list(back)]),'clip':summary(B[3][list(clip)]),'Body':summary(B[3][[i for i in range(nb) if i not in remove]])}
cent=t.mean(1);near=kd(cent[nk])
def split(M,sign):
 v,uv,N,slot=M;faces=[];lab=[];orig=[]
 for i,tri in enumerate(np.concatenate([v,uv,N],axis=2)):
  ds=(tri[:,0]+10)*sign
  if np.all(ds>=0):faces.append(tri);lab.append(slot[i]);orig.append(i);continue
  if max(ds)<=0:continue
  g=[]
  for j in range(3):
   a,b=tri[j-1],tri[j]
   if ds[j-1]*ds[j]<0:
    l,r=(a,b) if a[0]<b[0] else (b,a)
    p=l+(r-l)*((-10-l[0])/(r[0]-l[0]));p[0]=-10;g.append(p)
   if ds[j]>=0:g.append(b)
  for k in range(1,len(g)-1):
   face=np.array([g[0],g[k],g[k+1]])
   if norm(np.cross(face[1,:3]-face[0,:3],face[2,:3]-face[0,:3]))>1e-10:
    faces.append(face);lab.append(slot[i]);orig.append(i)
 q=np.array(faces);return (q[:,:,:3],q[:,:,3:5],q[:,:,5:],np.array(lab)),np.array(orig)
def correct(M):
 v,uv,N,s=M;F=fn(v);mask=(F[:,None]*N).sum(2)<0
 N=np.where(mask[:,:,None],F[:,None],N)
 return (v,uv,N,s),int(mask.sum())
def write(name,M):
 v,uv,N,s=M;slots=sorted(set(s));idx={a:i for i,a in enumerate(slots)}
 assert np.isfinite(N).all() and np.isfinite(uv).all() and np.isfinite(v).all()
 r=dict(materials=[[a,paths[a]] for a in slots],triangles={str(i):[idx[a],x,y] for i,(a,x,y) in enumerate(zip(s,v.tolist(),uv.tolist()))},normals=dict(zip(map(str,range(len(s))),N.tolist())))
 (V/(name+'.json')).write_text(safe(r))
def seam(a,b):
 rows=[]
 for M in (a,b):
  v,uv,N,s=M;g,c=np.where(abs(v[:,:,0]+10)<1e-8)
  rows.append((v[g,c],unit(N[g,c]),s[g]))
 gap=angle=0
 for (x,y,l),(p,q,r) in (rows,rows[::-1]):
  for v0,n0,s0 in zip(x,y,l):
   ds=norm(p-v0);gap=max(gap,ds.min());ii=np.where((ds<ds.min()+1e-7)&(r==s0))[0]
   angle=max(angle,np.degrees(np.arccos(np.clip((q[ii]@n0).max(),-1,1))))
 return [gap,angle,len(rows[0][0]),len(rows[1][0])]
V.mkdir()
(V/'Body.json').write_text(safe(J));del J
for p in (S/'raw').glob('Aero_Bonnet_*.json'):shutil.copyfile(p,V/p.name)
for k in range(5):
 T,U,N,A,C=shell(k);F=fn(T);cc=T.mean(1);h=keys(T)
 h=rescue(T,t,h,D,np.flatnonzero(C))
 G=np.array([i for i,key0 in enumerate(h) if key0 not in keep]);assert len(G)+len(keep)==len(T)
 lookup=defaultdict(Counter)
 if k==0:
  for j,i in direct.items():lookup[m[j]][P[3][i]]+=1
  base={a:b.most_common(1)[0][0] for a,b in lookup.items()}
  s=np.array([P[3][direct[i]] if i in direct else base[a] for i,a in enumerate(A)],dtype='U64')
  stock=s.copy()
 else:
  part=cat(*[raw(h0) for h0 in names(k)]);di=dict(zip(h,range(len(h))))
  for p0,ns,v0 in zip(keys(part[0]),fn(part[0]),part[3]):
   if p0 in di and ns@F[di[p0]]>.97:lookup[A[di[p0]]][v0]+=1
  missing=set(A)-set(lookup)-set(base);assert not missing,missing
  s=np.array([lookup[a].most_common(1)[0][0] if lookup[a] else base[a] for a in A],dtype='U64')
  for j in changed:s[(norm(cc-cent[j])<1)&((F@f[j])>.9)]=pd
 shell0,turn=correct((T,U,N,s));skin=get(shell0,G);N=shell0[2]
 lined=[];uv=[]
 for i in G:
  if s[i] not in paint:continue
  for count in [4,32,256,len(nk)]:
   cand0=[nk[j] for _,j,d in near.find_n(cc[i],count) if cc[i,1]*cent[nk[j],1]>=0 and F[i]@f[nk[j]]>.5]
   if cand0:break
  if cand0 and cand0[0] in rev:lined.append(i);uv.append(B[1][rev[cand0[0]]])
 L=(T[lined]-.3*N[lined])[:,::-1];painted=T[np.isin(s,paint)];b=tree(painted);ff=fn(painted)
 def good(row):
  for p in [*row,row.mean(0)]:
   q,_,j,d=b.find_nearest(p)
   if d<.1 or d<1.5 and (p-q)@ff[j]>.02:return False
  return True
 g=np.array([good(r) for r in L]);lining=(L[g],np.array(uv)[g],-N[lined][:,::-1][g],np.repeat(pd,int(g.sum())))
 all0=cat(skin,lining);front,fi=split(all0,1);rear,ri=split(all0,-1)
 front,nt=correct(front);rear,nr=correct(rear)
 assert len(set(fi)|set(ri))==len(all0[0])
 def areas(x):return norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]))*.5
 ae=abs(np.bincount(np.r_[fi,ri],weights=areas(cat(front,rear)[0]))-areas(all0[0])).max()
 assert ae<1e-6
 fr,re,*side=names(k);write(fr,front);write(re,rear)
 fset=set(fi[fi<len(G)]);rset=set(ri[ri<len(G)])
 z=stats[str(k)]=dict(total=len(T),keep=len(keep),onlyF=len(fset-rset),onlyR=len(rset-fset),both=len(fset&rset),area_error=ae,lining=[len(g),int(g.sum())],dark=int((s[G]==pd).sum()),turn=turn+nt+nr,seam=seam(front,rear),front=summary(front[3]),rear=summary(rear[3]))
 if k:
  ii=G[(cc[G,0]>-95)&(cc[G,0]<92)&(cc[G,2]<24)]
  ii=ii[nearby(T[ii],t,s[ii],stock)<0];sk=get(shell0,ii);write(side[0],sk)
  assert all(np.array_equal(a,b) for a,b in zip(sk,get(skin,np.searchsorted(G,ii))))
  z['skirt']=summary(sk[3]);z['skirtExact']=len(ii)
 print(k,safe(z),flush=True)
(W/(V.name+'_C1C2.json')).write_text(safe(stats))
