"""seen from both seats: directions that reach the outside without glass or panel; kit against installed stock"""
import sys,json;k=int(sys.argv[-1]);a=open('rays.py').read();exec(a[:a.index('parts=')].replace("k=int(sys.argv[sys.argv.index('--')+1])",""))
P=lambda d,k:[x for n in [f'Aero_{a}_KIT0{k}' for a in('FrontBumper','RearBumper')+(('SideSkirt',) if k else ())] for x in rd(f'{d}/{n}.json','K:')]
def see(A):
    T=np.array([x[1] for x in A]);t=BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(len(T)*3).reshape(-1,3).tolist(),all_triangles=True);N=-np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);o=[]
    for y in(-37,37):
        for i in range(12000):
            z=1-2*(i+.5)/12000;p=i*2.399963;q=(1-z*z)**.5;d=Vector((q*np.cos(p),q*np.sin(p),z));x=Vector((-38,y,88));r=True
            for _ in range(60):
                h=t.ray_cast(x,d)
                if h[0] is None:break
                if N[h[2]]@np.array(d)<0 or 'Window' in A[h[2]][0]:r=False;break
                x=h[0]+d*.002
            o.append(r)
    return np.array(o)
H=rd('raw/Aero_Bonnet_KIT00.json','H:');a=see(rd('raw/Body.json','B:')+H+P('raw',0));b=see(rd('v2/Body.json','B:')+H+P('v2',k));print('EYE kit',k,'open stock before',a.sum(),'now',b.sum(),'new openings',int((b&~a).sum()))
