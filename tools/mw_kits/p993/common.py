import json, numpy as np, shutil, hashlib, itertools, sys
from pathlib import Path
from collections import Counter,defaultdict
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
S=Path('C:/Users/noust/mt-work/p993_0101/snap_r1')
W=Path(__file__).resolve().parent
assert W==Path('C:/Users/noust/mt-work/p993_kits_0101/build1')
V=W/'v1'
# Adapted C6 helper functions, only write() needs path selection per bumper half.
def norm(t):return np.linalg.norm(t,axis=-1)
def unit(t):return t/np.maximum(1e-20,norm(t)[...,None])
def fn(t):return unit(np.cross(t[:,2]-t[:,0],t[:,1]-t[:,0]))
def key(t):return tuple(sorted(map(tuple,np.round(t*100).astype(int))))
def keys(t):return [key(q) for q in t]
def names(k):return ['Aero_'+p+'_KIT0'+str(k) for p in (['FrontBumper','RearBumper']+(['SideSkirt'] if k>=1 else []))]
def get(m,g):return tuple(x[g] for x in m)
def cat(*m):return tuple(np.concatenate(t) for t in zip(*m))
def tree(t):return BVHTree.FromPolygons(t.reshape(-1,3).tolist(),np.arange(t.size//3).reshape(-1,3)[:,::-1].tolist(),all_triangles=True)
def kd(p):
 b=KDTree(len(p))
 for i,a in enumerate(p.tolist()):b.insert(a,i)
 b.balance();return b
def SWs():return np.array([(1,0,0),(0,1,0),(0,0,1),(.5,.5,0),(0,.5,.5),(.5,0,.5),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6),(.34,.33,.33)])
def nearby(t,v,slot=None,other=None,tol=.05,cos=.97):
 b=tree(v);n=fn(t);m=fn(v);out=np.full(len(t),-1)
 for i,pts in enumerate((SWs()@t).tolist()):
  for p in pts:
   hits=b.find_nearest_range(p,tol)
   a=[(d,j) for _,_,j,d in hits if d<tol and n[i]@m[j]>cos and (slot is None or slot[i]==other[j])]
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
def cabin(s):return (s=='Tex_993_INTERIOR')|(s=='Gauges')
def areas(x):return norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]))*.5
def path_for(name,a):
 assert len(paths[a])==1,a
 return next(iter(paths[a]))
R=S/'raw'

stock=shell(0);t=stock[0]
paths=defaultdict(set);stats={}

for name,asset in dict(Body='Body/M_Body',Bottom='Body/M_Body_Bottom',Trim='Body/M_Gray',Windows='Windows/M_Glass_Base').items():
 paths[name]={'/Game/Cars/Materials/'+asset+'.'+asset.split('/')[-1]}
for name,mi in dict(HeadLight='MI_Lamp_Tex_993_LAMP',LeftSignalLight='MI_Lamp_Signal_L_F',RightSignalLight='MI_Lamp_Signal_R_F',Tex_993_INTERIOR='MI_993_INTERIOR',Tex_993_BADGING='MI_993_BADGING').items():
 paths[name]={'/Game/Cars/Models/MW_993RWB/'+mi+'.'+mi}
