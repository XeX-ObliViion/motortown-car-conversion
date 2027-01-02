"""every exterior-type face of the installed Body: on the stock shell (same side / reversed), near behind it, on BASE, or other"""
import bpy,json,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree;from collections import Counter
j=json.load(open('raw/Body.json'));K=list(j['triangles']);T=np.array([j['triangles'][i][1] for i in K],float);s=np.array([j['materials'][j['triangles'][i][0]][0] for i in K]);U=np.array([j['triangles'][i][2] for i in K],float)
n=lambda T:(lambda q:q/(np.linalg.norm(q,axis=1)[:,None]+1e-12))(-np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]))
z=np.load('K/src_KIT00.npz');A=z['T'][:,::-1];M=z['M'];An=n(A);B=np.load('K/base.npz');BT=B['T'][:,::-1]
bv=lambda T:BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(len(T)*3).reshape(-1,3).tolist(),all_triangles=True)
ta,tb=bv(A),bv(BT);N=n(T);W=np.array([[1,0,0],[0,1,0],[0,0,1],[1/3]*3,[.5,.5,0],[0,.5,.5],[.5,0,.5]])
sel=np.where(~np.char.startswith(s,'Tex_AC')&(s!='Gauges'))[0];out=np.full(len(K),'cabin',object)
for i in sel:
    p=W@T[i];h=[ta.find_nearest(Vector(x)) for x in p];d=max(x[3] for x in h);c=ta.find_nearest(Vector(T[i].mean(0)));dot=N[i]@An[c[2]];hb=max(tb.find_nearest(Vector(x))[3] for x in p)
    sd=(Vector(T[i].mean(0))-c[0]).dot(Vector(An[c[2]]))
    out[i]='shell' if d<.08 and dot>.5 else 'shellrev' if d<.08 and dot<-.5 else 'base' if hb<.08 else ('lining' if d<1.5 and dot<-.3 else 'near' if d<1.5 else 'other')
C=Counter(zip(out[sel],s[sel]));
for k,v in sorted(C.items(),key=lambda x:-x[1]):print('RAY',k,v)
ar=lambda T:np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2
m=(A.mean(1)[:,0]<157.6)&(A.mean(1)[:,0]>-141.8);print('RAY area stock shell middle',ar(A[m]).sum().round(),'installed shell faces',ar(T[out=='shell']).sum().round(),'rev',ar(T[out=='shellrev']).sum().round())
b=bv(T[out=='shell']);mis=[i for i in np.where(m)[0] if b.find_nearest(Vector(A[i].mean(0)))[3]>.1];print('RAY stock faces not on the installed body',len(mis),Counter(M[mis]),np.round(ar(A[mis]).sum()))
for o in('near','other','lining'):
    q=[i for i in sel if out[i]==o and s[i] in('Body','Trim','Tex_SUPRA_MISC','Bottom')];c=T[q].mean(1)
    if len(q):print('RAY',o,len(q),'x',np.percentile(c[:,0],[0,50,100]).round(),'|y|',np.percentile(abs(c[:,1]),[0,50,100]).round(),'z',np.percentile(c[:,2],[0,50,100]).round())
np.save('K/cls.npy',out.astype(str))
i0=[i for i in sel if out[i]=='shell' and s[i]=='Body'][:3]
for i in i0:
    c=ta.find_nearest(Vector(T[i].mean(0)))[2];print('RAY uv',T[i].round(1).tolist(),U[i].round(3).tolist(),A[c].round(1).tolist(),z['U'][:,::-1][c].round(3).tolist())
