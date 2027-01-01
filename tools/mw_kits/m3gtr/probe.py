import json,numpy as np,sys
from mathutils.bvhtree import BVHTree
B=np.load('body.npz');m=[x[0] for x in json.load(open('body_mats.json'))];sl=np.array([m[i] for i in B['s']]);v=B['v'].astype(float)
j=json.load(open('snap_m1/shells/KIT00.json'));T=np.array(j['tri']);S=np.array(j['slot']);S=np.where(S=='Tex_M3GTR_NEON','Bottom',S)
fn=lambda t:-np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);un=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
W=np.array([(1,0,0),(0,1,0),(0,0,1),(.5,.5,0),(0,.5,.5),(.5,0,.5),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6),(.34,.33,.33)])
res={}
idx=np.flatnonzero(np.isin(sl,['Body_01','Bottom','Tex_M3GTR_BADGING']));nb=un(fn(v));ns=un(fn(T))
trees={s:(w:=np.flatnonzero(S==s),BVHTree.FromPolygons(T[w].reshape(-1,3).tolist(),np.arange(len(w)*3).reshape(-1,3).tolist(),all_triangles=True)) for s in set(S)}
full=np.zeros(len(v),int);far=np.zeros(len(v))
for i in idx:
    w,t=trees[sl[i]];h=0
    for p in W@v[i]:
        g=t.find_nearest(p);far[i]=max(far[i],g[3])
        if g[3]<=.05 and any(nb[i]@ns[w[k]]>.9 for _,_,k,_ in t.find_nearest_range(p,.051)):h+=1
    full[i]=h
np.save('hit.npy',full);a=np.linalg.norm(fn(v),axis=1)/2
for s in trees:
    q=idx[sl[idx]==s]
    for nme,g in [('removed',full[q]==10),('partial',(full[q]>0)&(full[q]<10)),('kept',full[q]==0)]:
        k=q[g]
        if len(k):c=v[k].mean(1);print(s,nme,len(k),'area',int(a[k].sum()),c.min(0).round(),c.max(0).round(),'max dist %.2f median far %.2f'%(far[k].max(),np.median(far[k])))
