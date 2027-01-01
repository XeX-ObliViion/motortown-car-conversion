import sys,os
sys.path.insert(0,os.getcwd());sys.dont_write_bytecode=True
from common import *
def split(m,sign):
 t,u,n,s=m;rows=[];idx=[];reject=[]
 for i,tri in enumerate(np.concatenate((t,u,n),2)):
  ds=(tri[:,0]+10)*sign
  if ds.max()<0:continue
  if ds.min()>=0:g=tri
  else:
   g=[]
   for j,b in enumerate(tri):
    a=tri[j-1]
    if ds[j-1]*ds[j]<0:
     l,r=(a,b) if a[0]<b[0] else (b,a)
     p=l+(r-l)*((-10-l[0])/(r[0]-l[0]));p[0]=-10;p[5:]=unit(p[5:]);g.append(p)
    if ds[j]>=0:g.append(b)
  for j in range(1,len(g)-1):
   z=np.array([g[0],g[j],g[j+1]])
   if norm(np.cross(z[1,:3]-z[0,:3],z[2,:3]-z[0,:3]))<=1e-6:reject.append(i);continue
   rows.append(z);idx.append(i)
 q=np.array(rows)
 return (q[:,:,:3],q[:,:,3:5],q[:,:,5:],s[idx]),np.array(idx),reject

def emit(name,m,idx,rej):
 t,u,n,s=m;assert valid(m)<.001
 mats=sorted(set(s));q={a:i for i,a in enumerate(mats)}
 dump('v1/'+name+'.json',dict(materials=[[a,paths[a]] for a in mats],triangles={str(i):[q[a],t[i],u[i]] for i,a in enumerate(s)},normals={str(i):v for i,v in enumerate(n)}))
 mapping[name]=dict(index=idx,rejected=rej)
def body():
 t,u,n,s,ids,mat=rawdata();keep=np.load('keep.npy');j=read('kidney');assert not j['corrections']
 mm=read('inputs')['bodyMats'];sel=np.isin(ids,list(j['mapped']));assert keep[sel].all() and (s[sel]=='Bottom').all()
 ma=mm+[['Tex_M3GTR_NEON',paths['Tex_M3GTR_NEON']]];mat[sel]=len(mm)
 used=sorted(set(mat[keep].tolist()));pairs=[ma[i] for i in used]
 assert len(set(map(tuple,pairs)))==len(pairs)
 assert all(count==1 or 'Light' in slot for slot,count in Counter(p[0] for p in pairs).items())
 ii=np.flatnonzero(keep);idx={x:i for i,x in enumerate(used)}
 x=dict(materials=pairs,triangles={ids[i]:[idx[mat[i]],t[i],u[i]] for i in ii},normals={ids[i]:n[i] for i in ii})
 dump('v1/Body.json',x);mapping['Body']='raw ID identity; removals.json and kidney.json'
 print('Body',len(ii),len(pairs),flush=True)
mapping={}
V.mkdir()
body()
for k in range(7):
 m=shell(k);fr,re,*sk=names(k)
 for nm,sg in ((fr,1),(re,-1)):emit(nm,*split(m,sg))
 if k:
  q=skirt(m);emit(sk[0],subset(m,q),q,[])
 print(k,[len(mapping[x]['index']) for x in names(k)],flush=True)
for k in (0,2,3,5,6):
 t=np.array([[[100.,0,30],[100.1,0,30],[100,.1,30]]])
 emit('Aero_Fender_KIT0'+str(k),(t,np.zeros((1,3,2)),np.repeat(fn(t)[:,None],3,axis=1),np.array(['Bottom'])),[None],[])
dump('maps.json',mapping)
assert len(list(V.iterdir()))==len(mapping)==26
