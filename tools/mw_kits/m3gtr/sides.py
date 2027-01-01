# left/right compare per kit: mirrored culled side and diagonal rays on body+kit; prints clusters that differ
import json,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def rd(n):
    j=json.load(open(f'in/{n}.json'));return [(j['materials'][t[0]][0],t[1]) for t in j['triangles'].values()]
body=[x for x in rd('Body') if not x[0].startswith(('Tex_ACE','Gauges'))]
for k in range(7):
    A=body+rd(f'Aero_FrontBumper_KIT0{k}')+rd(f'Aero_RearBumper_KIT0{k}');s=[x[0] for x in A];T=np.array([x[1] for x in A]);t=BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(len(T)*3).reshape(-1,3).tolist(),all_triangles=True);N=-np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
    def hit(o,d):
        o=Vector(o);d=Vector(d)
        for _ in range(40):
            h=t.ray_cast(o,d)
            if h[0] is None:return None
            if N[h[2]]@np.array(d)<0:return h[0],s[h[2]]
            o=h[0]+d*.001
        return None
    bad=[]
    for x in np.arange(-210,245,1.5):
        for z in np.arange(0,90,1.5):
            l=hit((x,-200,z),(0,1,0));r=hit((x,200,z),(0,-1,0));a=abs(l[0].y) if l else -1;b=abs(r[0].y) if r else -1
            if abs(a-b)>1.5:bad.append((x,z,round(a),round(b),l and l[1],r and r[1]))
    g={}
    for q in bad:g.setdefault((int(q[0]//15),int(q[1]//15)),[]).append(q)
    print('KIT',k,'differing',len(bad));[print('   x %d z %d'%(a*15,b*15),len(v),v[len(v)//2]) for (a,b),v in sorted(g.items()) if len(v)>=3]
