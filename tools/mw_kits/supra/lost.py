import bpy,json,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree;from collections import Counter
def L(p):
    j=json.load(open(p));v=list(j['triangles'].values());return np.array([t[1] for t in v],float),[j['materials'][t[0]][0] for t in v]
bv=lambda T:BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(len(T)*3).reshape(-1,3).tolist(),all_triangles=True)
for q in range(6):
    new=bv(np.concatenate([L(f'b3/Aero_{a}Bumper_KIT0{q}.json')[0] for a in('Front','Rear')]))
    for a in('FrontBumper','RearBumper','SideSkirt'):
        if a=='SideSkirt' and not q:continue
        T,s=L(f'raw/Aero_{a}_KIT0{q}.json');d=np.array([max(new.find_nearest(Vector(x))[3] for x in(*t,t.mean(0))) for t in T]);m=d>.15;c=T[m].mean(1)
        print('RAY',q,a,len(T),'not in new',m.sum(),Counter(np.array(s)[m]) if m.any() else '','max %.1f'%d.max(),(c.min(0).round().tolist(),c.max(0).round().tolist()) if m.any() else '')
