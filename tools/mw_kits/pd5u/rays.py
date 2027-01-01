"""culled rays from outside: what shows first. Kits are compared with the approved C6 kit (shape) and stock with the installed stock. arg = kit"""
import json,sys,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
k=int(sys.argv[sys.argv.index('--')+1])
def rd(p,tag,sk=()):
    j=json.load(open(p));return [(tag+j['materials'][t[0]][0],t[1]) for t in j['triangles'].values() if j['materials'][t[0]][0] not in sk]
def tree(A):
    T=np.array([x[1] for x in A]);return np.array([x[0] for x in A]),T,-np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),{}
def hit(M,o,d):      # only faces that look at the viewer, so coincident linings cannot hide a panel
    s,T,N,C=M;d=Vector(d);key=tuple(round(x,4) for x in d)
    if key not in C:
        w=np.where(N@np.array(d)<-1e-9)[0];C[key]=(w,BVHTree.FromPolygons(T[w].reshape(-1,3).tolist(),np.arange(len(w)*3).reshape(-1,3).tolist(),all_triangles=True))
    w,t=C[key];h=t.ray_cast(Vector(o),d)
    return None if h[0] is None else (h[0],s[w[h[2]]])
parts=[f'Aero_{a}_KIT0{k}' for a in('FrontBumper','RearBumper')+(('SideSkirt',) if k else ())];C='../c6_0101/'
A=rd('b1/Body.json','B:')+rd('raw/Aero_Bonnet_KIT00.json','H:')+[x for n in parts for x in rd(f'b1/{n}.json','K:')]
if k:R=rd(C+'in/Body.new.json','B:')+rd(C+'raw/Aero_Bonnet_KIT00.json','H:')+[x for n in parts for x in rd(C+f'in/{n}.new.json','K:')]
else:R=rd('raw/Body.json','B:')+rd('raw/Aero_Bonnet_KIT00.json','H:')+[x for n in parts for x in rd(f'raw/{n}.json','K:')]
A,R=tree(A),tree(R);bad=[];n=0
q=[((x,s*260,z),(0,-s,0)) for s in(-1,1) for x in np.arange(-225,226,1.7) for z in np.arange(-2,80,1.7)]
q+=[((s*420,y,z),(-s,0,0)) for s in(-1,1) for y in np.arange(-98,99,1.7) for z in np.arange(-2,80,1.7)]
for sx in(-1,1):
    for sy in(-1,1):
        d=Vector((-sx,-sy,-.25)).normalized();u=Vector((sx,-sy,0)).normalized()
        q+=[(tuple(Vector((0,0,40))-d*420+u*a+Vector((0,0,b))),tuple(d)) for a in np.arange(-230,231,2) for b in np.arange(-45,60,2)]
for o,d in q:
    a,r=hit(A,o,d),hit(R,o,d);n+=1
    if a and a[1]=='K:Bottom' and r and 'PDARK' not in r[1] and 'Bottom' not in r[1]:bad.append(('LINING in front',r[1],tuple(round(v) for v in a[0]),tuple(round(v) for v in r[0])));continue
    if (a is None)!=(r is None) or a and (a[0]-r[0]).length>1:bad.append((a[1] if a else '-',r[1] if r else '-',tuple(round(v) for v in (a or r)[0]),tuple(round(v) for v in (r or a)[0])))
g={}
for b in bad:g.setdefault(b[:2],[]).append(b)
print('RAY kit',k,'rays',n,'different',len(bad))
for p,v in sorted(g.items(),key=lambda x:-len(x[1]))[:14]:print('RAY   new',p[0],'| ref',p[1],len(v),'e.g.',v[0][2:],v[len(v)//2][2:])
