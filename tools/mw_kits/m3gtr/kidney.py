import sys,os
sys.path.insert(0,os.getcwd());sys.dont_write_bytecode=True
from common import *
t,u,n,s,ids,mat=rawdata();keep=np.load('keep.npy');j=read('kidney_grille',S);x=np.array(j['tri']);uv=np.array(j['uv']);assert x[:,:,0].min()>220
ix=np.isin(ids,read('removals')['slivers']);c=t[ix].mean(1)
# Reproduce probe.py's rounded centroid display, not an additional selection filter.
assert (abs(c[:,0].round())<=75).all() and (abs(c[:,2]-11)<=1).all()
print('probe cm',c.min(0).round(),c.max(0).round(),'full',c.min(0),c.max(0))
b=tree(x);near=np.flatnonzero(keep&(s=='Bottom')&(t[:,:,0].max(1)>220));g=fn(x);f=fn(t);a=areas(t);info={};stay={};corrections={}
for q in near:
 pts=SW@t[q];res=[b.find_nearest(p) for p in pts];far=max(h[3] for h in res)
 if far>.05 or min(t[q,:,0])<=220:
  stay[ids[q]]=[t[q].mean(0),a[q],far];continue
 # Handle seams: compare all geometrically tied tracks, favor aligned face then closest UV.
 source=[]
 for p,w,r in zip(pts,SW,res):
  cand=[]
  for pt,_,i,d in b.find_nearest_range(p,r[3]+.0001):
   p0,p1,p2=x[i];h,l=np.linalg.lstsq(np.array([p1-p0,p2-p0]).T,np.asarray(pt)-p0,rcond=None)[0];uu=np.array([1-h-l,h,l])@uv[i]
   cand.append([float(abs(uu-w@u[q]).max()),float(d),int(i),uu.tolist()])
  source.append(min(cand))
 err=max(r[0] for r in source[:3]);info[ids[q]]=[float(a[q]),float(far),err,max(r[0] for r in source),source]
 if err>.002:corrections[ids[q]]=[z[3] for z in source[:3]]
print('kidney',len(info),'area',sum(r[0] for r in info.values()),'stay',len(stay),'err',max(r[2] for r in info.values()),max(r[3] for r in info.values()),'change',len(corrections))
print('lamps',[q for q in read('inputs')['bodyMats'] if 'Light' in q[0]])
dump('kidney.json',dict(mapped=info,stay=stay,corrections=corrections))
