# normals only: (1) door-gap strips leaning >10 deg from the paint under them take its smooth normal; (2) Kit 1 left arch patch takes the normals of its neighbours
import json,numpy as np,os
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from mathutils.geometry import barycentric_transform
st=json.load(open('lead/strips.json'));os.makedirs('in2',exist_ok=True);un=lambda a:a/np.linalg.norm(a,axis=-1,keepdims=True)
K=lambda t:tuple(np.round(np.array(t),2).ravel()+0.)
b1=json.load(open('snap_m1/shells/KIT00.json'));patch=set();bk={K(t) for t in b1['tri']}
ok={K(t) for t in json.load(open('snap_m1/shells/KIT01.json'))['tri']}
for k in range(7):
    S={K(t) for t in st[str(k)]};P=[n for n in(f'Aero_FrontBumper_KIT0{k}',f'Aero_RearBumper_KIT0{k}')]
    J={n:json.load(open(f'in/{n}.new.json')) for n in P};M={n:json.load(open(f'in/{n}.new_norm.json')) for n in P}
    T=[];N=[]
    for n in P:
        for i,t in J[n]['triangles'].items():
            if J[n]['materials'][t[0]][0]=='Body_01' and K(t[1]) not in S:T.append(t[1]);N.append(M[n][i])
    T=np.array(T);N=np.array(N);f=un(-np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])+1e-12);tr=BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(len(T)*3).reshape(-1,3).tolist(),all_triangles=True)
    for n in P:
        ch=[]
        for i,t in J[n]['triangles'].items():
            if J[n]['materials'][t[0]][0]!='Body_01':continue
            if K(t[1]) in S:
                o=np.array(M[n][i]);p=np.array(t[1])
                if not(-60<p[:,0].mean()<110 and abs(p[:,1]).min()>75 and p[:,2].mean()<75):continue      # doors only
                new=[]
                for c in p:
                    best=None
                    for loc,nn,q,d in tr.find_nearest_range(Vector(c),1.0):
                        if f[q]@un(o.mean(0))>.8 and (best is None or d<best[0]):best=(d,q,loc)
                    if best is None:break
                    w=barycentric_transform(best[2],*map(Vector,T[best[1]]),*map(Vector,N[best[1]]));new.append(un(np.array(w)))
                if len(new)==3 and un(o.mean(0))@un(np.array(new).mean(0))<np.cos(np.radians(10)):M[n][i]=np.array(new).tolist();ch.append(np.array(p.mean(0)).round().tolist())
        if k==1 and 'Rear' in n:
            new={i for i,t in J[n]['triangles'].items() if K(t[1]) in bk and K(t[1]) not in ok and t[1][0][1]<0 and min(p[0] for p in t[1])>-100 and max(p[0] for p in t[1])<-60};print('arch faces',len(new));assert len(new)==6
            at={}
            R={}
            for i,t in J[n]['triangles'].items():
                if J[n]['materials'][t[0]][0]!='Body_01' or i in new or K(t[1]) in S:continue
                for p,q in zip(t[1],M[n][i]):
                    at.setdefault(tuple(np.round(p,1)+0.),[]).append(q)
            for i in new:
                fc=un(-np.cross(np.subtract(J[n]['triangles'][i][1][1],J[n]['triangles'][i][1][0]),np.subtract(J[n]['triangles'][i][1][2],J[n]['triangles'][i][1][0])))
                for c,p in enumerate(J[n]['triangles'][i][1]):
                    g=at.get(tuple(np.round(p,1)+0.)) or [[x,-y,z] for x,y,z in at.get((round(p[0],1)+0.,-round(p[1],1)+0.,round(p[2],1)+0.),[])]
                    assert g,p
                    w=max(g,key=lambda q:np.dot(q,fc));M[n][i][c]=list(w) if np.dot(w,M[n][i][c])>.985 else M[n][i][c]
        if ch or (k==1 and 'Rear' in n):json.dump(J[n],open(f'in2/{n}.new.json','w'));json.dump(M[n],open(f'in2/{n}.new_norm.json','w'))
        print(k,n[5:],'strips matched',len(ch),ch[:12])
