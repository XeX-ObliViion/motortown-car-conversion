"""side and 3/4 culled rays per kit: cabin/lining faces in front of the kit's paint, and who owns given spots"""
import bpy,json,sys,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree;from collections import Counter,defaultdict
k=int(sys.argv[-1]);T=[];s=[];I=[]
for tag,p in(('B','b2/Body.json'),('F',f'b2/Aero_FrontBumper_KIT0{k}.json'),('R',f'b2/Aero_RearBumper_KIT0{k}.json'),('H','raw/Aero_Bonnet_KIT00.json')):
    j=json.load(open(p))
    for i,t in j['triangles'].items():T.append(t[1]);s.append(tag+':'+j['materials'][t[0]][0]);I.append(i)
T=np.array(T,float);s=np.array(s);N=-np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
skin=np.array([x in('F:Body','R:Body') for x in s])
def go(d):
    f=np.where((N@d<0)&~np.array(['Window' in x for x in s]))[0];return f,BVHTree.FromPolygons(T[f].reshape(-1,3).tolist(),np.arange(len(f)*3).reshape(-1,3).tolist(),all_triangles=True)
tot=defaultdict(list)
for sg in(1,-1):
    for dx,dz in((0,0),(.5,-.25),(-.5,-.25)):
        d=np.array([dx,sg,dz],float);d/=np.linalg.norm(d);f,t=go(d)
        for x in np.arange(-225,225,1.5):
            for z in np.arange(8,110,1.5):
                o=np.array([x,0,z])-d*200;h=t.ray_cast(Vector(o),Vector(d))
                if h[0] is None:continue
                i=f[h[2]]
                if s[i].startswith('B:') and not any(a in s[i] for a in('Light','Gauges')):
                    h2=h;n=0
                    while h2[0] is not None and n<12:     # the kit's own paint within 4 cm behind?
                        h2=t.ray_cast(h2[0]+Vector(d)*.01,Vector(d));n+=1
                        if h2[0] is None or (h2[0]-h[0]).length>4:break
                        if skin[f[h2[2]]]:tot['in front of kit paint',s[i]].append((*h[0],I[i],(h2[0]-h[0]).length));break
                    else:continue
                    if h2[0] is None or (h2[0]-h[0]).length>4:
                        if h[0][2]<72 or 'AC' in s[i]:tot['no paint there',s[i]].append((*h[0],I[i],0))
for q,v in sorted(tot.items(),key=lambda x:-len(x[1])):
    a=np.array([x[:3] for x in v]);print('RAY',k,q,len(v),'faces',len({x[3] for x in v}),'x %d..%d |y| %d..%d z %d..%d'%(a[:,0].min(),a[:,0].max(),abs(a[:,1]).min(),abs(a[:,1]).max(),a[:,2].min(),a[:,2].max()),'max depth %.1f'%max(x[4] for x in v))
