"""rays at the window surrounds, v2 against a candidate: what newly shows where the seal used to be"""
import bpy,json,sys,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree;from collections import Counter
cand,half=sys.argv[-2],int(sys.argv[-1]);lab2=np.load('w/lab_all.npy')
def rd(p):
    j=json.load(open(p));return np.array([t[1] for t in j['triangles'].values()],float),[j['materials'][t[0]][0] for t in j['triangles'].values()]
P=[rd(f'v2/Aero_{a}Bumper_KIT00.json') for a in('Front','Rear')]+[rd('raw/Aero_Bonnet_KIT00.json')]
def car(b):
    q=[rd(b)]+P;return np.concatenate([x[0] for x in q]),np.array(sum([x[1] for x in q],[]))
A,B=car('v2/Body.json'),car(cand);nl=lambda T:-np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);NA,NB=nl(A[0]),nl(B[0])
def tree(T,s,N,e):
    f=np.where((((e-T[:,0])*N).sum(1)>0)&(s!='Window'))[0];return f,BVHTree.FromPolygons(T[f].reshape(-1,3).tolist(),np.arange(len(f)*3).reshape(-1,3).tolist(),all_triangles=True)
seal=A[0][:len(lab2)][lab2=='glass'];rng=np.random.default_rng(1)
for nm,e in dict(outL=(45,-190,128),outR=(45,190,128),front=(220,30,140),rearL=(-240,-90,140),rearR=(-240,90,140),top=(0,-60,260),seatL=(-38,-37,88),seatR=(-38,37,88)).items():
    half-=1
    if (half+20)%4:continue
    e=np.array(e,float);fa,ta=tree(*A,NA,e);fb,tb=tree(*B,NB,e);q=np.repeat(seal,10,0);w=rng.dirichlet((1,1,1),len(q));p=(q*w[:,:,None]).sum(1);c=Counter();pos=[];n=0
    for x in p:
        d=Vector((x-e)/np.linalg.norm(x-e));h=ta.ray_cast(Vector(e),d);g=tb.ray_cast(Vector(e),d);n+=1
        if h[0] is None:continue
        sa=A[1][fa[h[2]]]
        if g[0] is None:c[sa,'SKY']+=1;pos.append(x)
        elif g[3]-h[3]>1.5:c[sa,B[1][fb[g[2]]]]+=1
    print('RAY',nm,n,'deeper now',sum(c.values()),c.most_common(5));
    if pos:print('RAY   sky at',np.round(pos[:6],0).tolist())
