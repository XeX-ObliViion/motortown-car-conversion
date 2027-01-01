import sys,os
sys.path.insert(0,os.getcwd());sys.dont_write_bytecode=True
from common import *
t,u,n,s,ids,mat=rawdata()
x,_,_,ss=shell(0);ss=np.where(ss=='Tex_M3GTR_NEON','Bottom',ss)
f=fn(t);g=fn(x);areas0=areas(t)
hits=np.zeros(len(t),int);far=np.zeros(len(t));ref=hits.copy();stats={}
for name,num in [('Bottom',20826),('Body_01',36902),('Tex_M3GTR_BADGING',24)]:
 sub=np.flatnonzero(ss==name);bv=tree(x[sub])
 for j in np.flatnonzero(s==name):
  for p in (SW@t[j]).tolist():
   dd=bv.find_nearest(p)[3];far[j]=max(dd,far[j])
   if dd>.05:continue
   good=min((dist for _,_,l,dist in bv.find_nearest_range(p,.051) if f[j]@g[sub[l]]>.9),default=999)
   ref[j]+=good<1
   hits[j]+=good<=.05
 complete=(s==name)&(hits==10);partial=(s==name)&(hits>0)&~complete
 print(name,complete.sum(),partial.sum(),'probe-only diff',sum((ref==10)!=(hits==10)),flush=True)
 stats[name]=dict(removed=int(complete.sum()),expected=num,partial=ids[partial],partialFar=far[partial])
extra=(s=='Bottom')&(hits>0)&(hits<10)&(far<=.1)
print('slivers',extra.sum(),areas0[extra].sum(),flush=True)
if extra.any():print('range',t[extra].min((0,1)),t[extra].max((0,1)),far[extra].max(),flush=True)
remove=(hits==10)|extra
stats.update(slivers=ids[extra],sliverArea=areas0[extra].sum(),removed=ids[remove],kept=int(sum(~remove)))
dump('removals.json',stats)
assert all(abs(stats[z]['removed']-stats[z]['expected'])<=5 for z in ['Bottom','Body_01','Tex_M3GTR_BADGING'])
assert abs(len(stats['Body_01']['partial'])-68)<=5 and extra.sum()<=39
with open('keep.npy','xb') as q:np.save(q,~remove)
