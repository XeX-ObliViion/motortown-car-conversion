import json, numpy as np, shutil, hashlib, itertools, sys
from pathlib import Path
from collections import Counter,defaultdict
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
S=Path('C:/Users/noust/mt-work/z350_0101/snap_z1')
W=Path(__file__).resolve().parent
assert W==Path('C:/Users/noust/mt-work/z350_kits_0101/build2')
V=W/'v1'
# Adapted C6 helper functions, only write() needs path selection per bumper half.
def norm(t):return np.linalg.norm(t,axis=-1)
def unit(t):return t/np.maximum(1e-20,norm(t)[...,None])
def fn(t):return unit(np.cross(t[:,2]-t[:,0],t[:,1]-t[:,0]))
def key(t):return tuple(sorted(map(tuple,np.round(t*100).astype(int))))
def keys(t):return [key(q) for q in t]
def names(k):return ['Aero_'+p+'_KIT0'+str(k) for p in (['FrontBumper','RearBumper']+(['SideSkirt'] if k else []))]
def get(m,g):return tuple(x[g] for x in m)
def cat(*m):return tuple(np.concatenate(t) for t in zip(*m))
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
 r=dict(materials=[[a,path_for(name,a)] for a in slots],triangles={str(i):[idx[a],x,y] for i,(a,x,y) in enumerate(zip(s,v.tolist(),uv.tolist()))},normals=dict(zip(map(str,range(len(s))),N.tolist())))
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
def read(n,d=V):
 return json.loads((d/(n+'.json')).read_bytes())
def mesh(j):
 t=j['triangles']; mats=j['materials']
 return np.array([x[1] for x in t.values()],float),np.array([x[2] for x in t.values()],float),np.array([j['normals'][i] for i in t],float),np.array([mats[x[0]][0] for x in t.values()])
def shell(k):
 j=read('KIT0'+str(k),S/'shells')
 return tuple(np.array(j[a]) for a in ['tri','uv','normal','slot'])
def cabin(s):return np.char.startswith(s,'Tex_ACZ33')
def areas(x):return norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]))*.5
def matcher(T):
 b=kd(T.mean(1));F=fn(T); D=defaultdict(list)
 for j,k in enumerate(keys(T)):D[k].append(j)
 def match(A):
  hits=[];rescued=0
  for i,(tri,f) in enumerate(zip(A,fn(A))):
   if any(f@F[j]>.9 for j in D.get(key(tri),())):hits.append(i);continue
   for _,j,d in b.find_range(tri.mean(0),.0201):
    if f@F[j]<=.9:continue
    r=norm(tri[:,None]-T[j,None,:])
    if any(all(r[a,c]<=.02 for a,c in enumerate(perm)) for perm in itertools.permutations(range(3))):
     hits.append(i);rescued+=1;break
  return np.array(hits,dtype=int),rescued
 return match
def path_for(name,a):
 p=paths[a]
 if len(p)==1:return next(iter(p))
 if a in ('LeftSignalLight','RightSignalLight'):
  half='F' if 'FrontBumper' in name else 'R'
  stem='MI_Lamp_Signal_'+a[0]+'_'+half
  path='/Game/Cars/Models/MW_350Z/'+stem+'.'+stem
  assert path in p
  return path
 return dict(read(name,S/'raw')['materials'])[a]
R=S/'raw'
V.mkdir()
t=shell(0)[0];match=matcher(t)
paths=defaultdict(set);stats={}
for p in R.glob('*.json'):
 for a,b in read(p.stem,R)['materials']:paths[a].add(b)
stats['conflicts']={a:sorted(b) for a,b in paths.items() if len(b)>1}
J=read('Body',R)
def cut(j,n):
 M=mesh(j);g=np.flatnonzero(~cabin(M[3]));ix,r=match(M[0][g]);kill=g[ix]
 ids=list(j['triangles']);keep=np.ones(len(ids),bool);keep[kill]=False
 stats[n]=dict(skin=summary(M[3][kill]),rest=summary(M[3][keep]),rescued=r)
 print(n,stats[n],flush=True)
 for i in kill:
  h=ids[i];del j['triangles'][h],j['normals'][h]
cut(J,'Body')
i=max(map(int,J['triangles']))+1
for side,y in [('L',-40),('R',40)]:
 n='Door_'+side;d=read(n,R);cut(d,n)
 for h,(mi,tri,uv) in d['triangles'].items():
  mat=d['materials'][mi]
  if mat not in J['materials']:J['materials'].append(mat)
  J['triangles'][str(i)]=[J['materials'].index(mat),tri,uv]
  J['normals'][str(i)]=d['normals'][h];i+=1
 mi=next((j for j,m in enumerate(d['materials']) if m[0]=='Bottom'),0)
 d['triangles']={'0':[mi,[[0,y,40],[.01,y,40],[0,y,40.01]],[[.5,.5]]*3]}
 d['normals']={'0':[[0,0,1]]*3}
 (V/(n+'.json')).write_text(safe(d))
(V/'Body.json').write_text(safe(J))
for h in list(J['triangles']):
 if J['materials'][J['triangles'][h][0]][0].startswith('Tex_ACZ33'):del J['triangles'][h],J['normals'][h]
(W/'previewBody.json').write_text(safe(J));del J
for k,expected in enumerate([4971,4075,4400,4362,4448,5011]):
 M,turn=correct(shell(k));T,U,N,A=M;assert len(T)==expected
 front,fi=split(M,1);rear,ri=split(M,-1)
 fr,re,*side=names(k);write(fr,front);write(re,rear)
 F=mesh(read(fr));B=mesh(read(re));fb=cat(F,B)
 assert all(np.array_equal(x,y) for x,y in zip(fb,cat(front,rear)))
 ar=areas(fb[0]);ref=areas(T);counts=np.bincount(np.r_[fi,ri],minlength=len(T))
 stats[str(k)]=z=dict(shell=len(T),front=len(fi),rear=len(ri),cut=len(set(fi)&set(ri)),used=int((counts>0).sum()),turn=turn,area=ref.sum(),out=ar.sum(),error=abs(ref.sum()-ar.sum()),maxError=abs(np.bincount(np.r_[fi,ri],weights=ar,minlength=len(T))-ref).max(),seam=seam(F,B),skirt=0)
 for a in ['LeftSignalLight','RightSignalLight']:
  cf=int(sum(F[3]==a));cr=int(sum(B[3]==a));cross=int(sum(A[list(set(fi)&set(ri))]==a))
  assert (cf,cr,cross)==((7,16,0) if k==0 else (3,16,0) if k==1 else (0,0,0))
  z[a]=[cf,cr,cross]
 if k:
  cc=T.mean(1);ii=np.flatnonzero((cc[:,0]>-95)&(cc[:,0]<105)&(cc[:,2]<24))
  jj=ii[nearby(T[ii],t)<0];sk=get(M,jj);write(side[0],sk)
  assert all(np.array_equal(x,y) for x,y in zip(sk,mesh(read(side[0]))))
  z.update(skirt=len(jj),eligible=len(ii),skirtSplit=len(set(jj)&set(fi)&set(ri)),skirtSlots=summary(sk[3]))
 print(k,safe(z),flush=True)
for p in R.glob('Aero_Bonnet_*.json'):
 shutil.copyfile(p,V/p.name)
 assert p.read_bytes()==(V/p.name).read_bytes()
(W/'build.json').write_text(safe(stats))

