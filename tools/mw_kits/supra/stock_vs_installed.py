"""part 0..2: installed stock vs b3 stock, culled rays"""
import bpy,json,sys,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree;from collections import Counter
def car(d):
    T=[];s=[]
    for p in(f'{d}/Body.json',f'{d}/Aero_FrontBumper_KIT00.json',f'{d}/Aero_RearBumper_KIT00.json','raw/Aero_Bonnet_KIT00.json'):
        j=json.load(open(p))
        for t in j['triangles'].values():T.append(t[1]);s.append(j['materials'][t[0]][0])
    T=np.array(T,float);return T,s,-np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
A,Z=car('raw'),car('b3');D=[(np.cos(a),np.sin(a),e) for e in(0,-.5) for a in np.radians(range(0,360,45))]+[(0,.01,-1)];n=0;C=Counter();P={}
for d in D[int(sys.argv[-1])::3]:
    d=np.array(d,float);d/=np.linalg.norm(d);r=np.cross(d,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,d);tr=[]
    for T,s,N in(A,Z):f=np.where(N@d<0)[0];tr.append((BVHTree.FromPolygons(T[f].reshape(-1,3).tolist(),np.arange(len(f)*3).reshape(-1,3).tolist(),all_triangles=True),f,s))
    for a in np.arange(-240,240,2.):
        for b in np.arange(-130,130,2.):
            o=Vector(np.array([0,0,55])+r*a+u*b-d*400);h=[t.ray_cast(o,Vector(d)) for t,f,s in tr]
            if h[0][0] is None and h[1][0] is None:continue
            n+=1;q=[None if x[0] is None else t[2][t[1][x[2]]] for x,t in zip(h,tr)]
            if None in q or abs(h[0][3]-h[1][3])>.3 or q[0]!=q[1]:k=(q[0],q[1]);C[k]+=1;P.setdefault(k,[]).append(tuple((h[0][0] or h[1][0])))
print('RAY',n,'differ',sum(C.values()),[(k,v,np.median(np.abs(P[k]),0).round().tolist()) for k,v in C.most_common(7)])
