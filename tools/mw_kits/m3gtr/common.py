from pathlib import Path
from collections import Counter,defaultdict
import json,os,sys,numpy as np,hashlib
from mathutils.bvhtree import BVHTree
W=Path('C:/Users/noust/mt-work/m3_kits_0101/build1'); S=Path('C:/Users/noust/mt-work/m3_0101/snap_m1'); R=S/'raw';V=W/'v1'
assert Path.cwd()==W==W.resolve() and S.resolve(strict=True)==S
def dump(name,data):
 with (W/name).open('x',encoding='utf8') as f:json.dump(data,f,allow_nan=False,default=lambda a:a.tolist(),separators=(',',':'))
def read(n,d=W):
 p=d/(n+'.json');assert p.resolve(strict=True)==p
 return json.loads(p.read_bytes())
paths=read('slots',S)
def norm(v):return np.linalg.norm(v,axis=-1)
def unit(v):return v/np.maximum(1e-25,norm(v)[...,None])
def fn(t):return unit(np.cross(t[:,2]-t[:,0],t[:,1]-t[:,0]))
def areas(t):return norm(np.cross(t[:,2]-t[:,0],t[:,1]-t[:,0]))*.5
def tree(t):return BVHTree.FromPolygons(t.reshape(-1,3).tolist(),np.arange(t.size//3).reshape(-1,3).tolist(),all_triangles=True)
def subset(m,g):return tuple(x[g] for x in m)
def cat(*m):return tuple(np.concatenate(a) for a in zip(*m))
SW=np.array([(1,0,0),(0,1,0),(0,0,1),(.5,.5,0),(0,.5,.5),(.5,0,.5),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6),(.34,.33,.33)])
def mesh(j):
 t=j['triangles'];s=j['materials'];n=j['normals']
 assert t.keys()==n.keys() and all(0<=q[0]<len(s) for q in t.values())
 return np.array([x[1] for x in t.values()],float),np.array([x[2] for x in t.values()],float),np.array([n[i] for i in t],float),np.array([s[x[0]][0] for x in t.values()])
def valid(m):
 t,u,n,s=m;assert t.shape==n.shape==(len(s),3,3) and u.shape==(len(s),3,2) and all(np.isfinite(a).all() for a in m[:3])
 return float(abs(norm(n)-1).max())
def shell(k):
 j=read('KIT0'+str(k),S/'shells');return tuple(np.array(j[a]) for a in ('tri','uv','normal','slot'))
def names(k):return ['Aero_'+x+'_KIT0'+str(k) for x in ['FrontBumper','RearBumper']+(['SideSkirt'] if k else [])]
def skirt(m):
 c=m[0].mean(1);return np.flatnonzero(np.isin(m[3],['Bottom','Body_01'])&(abs(c[:,0])<70)&(abs(c[:,1])>55)&(c[:,2]<26))
def summary(s):return dict(Counter(s.tolist()))
def rawdata():
 a=np.load('original.npz');return tuple(a[q] for q in ['t','u','n','s','ids','mat'])
