"""flat picture without coincident-face leaks: back faces removed before casting. blender -b -P ids.py -- <Body.json> <outprefix>"""
import bpy,json,sys,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree
src,out=sys.argv[-2:];lab=np.load('w/lab_all.npy')
T=[];s=[]
for p in [src,'v2/Aero_FrontBumper_KIT00.json','v2/Aero_RearBumper_KIT00.json','raw/Aero_Bonnet_KIT00.json']:
    for t in (j:=json.load(open(p)))['triangles'].values():T.append(t[1]);s.append(j['materials'][t[0]][0])
T=np.array(T,float);s=np.array(s);N=-np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
C={'Window':(90,170,170),'Tex_COPSPORT_BLACK':(110,130,160),'Body_01':(110,130,160),'Tex_CORVETTE_INTERIOR':(200,185,160),'Tex_CORVETTE_MISC':(190,170,140)};col=np.array([C.get(x,(170,150,150)) for x in s],float)
L=np.zeros(len(s),bool);L[:len(lab)]=lab=='glass';col[L]=(20,20,20);F=np.zeros(len(s),bool);F[:len(lab)]=lab=='frit';col[F]=(60,40,60)
def tree(f):return f,BVHTree.FromPolygons(T[f].reshape(-1,3).tolist(),np.arange(len(f)*3).reshape(-1,3).tolist(),all_triangles=True)
VW=dict(HATL=((-190,-150,130),(-144,-51,82),24),HATR=((-190,150,130),(-144,51,82),24),SEATL=((-38,-37,88),(-41,-80,90),95),OUT=((45,-190,128),(-8,-62,88),44),TOP=((60,-70,150),(-8,-20,103),30))
w,h=520,325
for k,(e,a,fov) in VW.items():
    e=np.array(e,float);d=np.array(a,float)-e;d/=np.linalg.norm(d);r=np.cross(d,[0,0,1]);r=-r/np.linalg.norm(r);u=np.cross(d,r);u=u if u[2]>0 else -u   # y is right-handed the other way
    fc=((e-T[:,0])*N).sum(1)>0;f,t=tree(np.where(fc&(s!='Window'))[0]);gf,gt=tree(np.where(fc&(s=='Window'))[0]);z=np.tan(np.radians(fov/2));im=np.zeros((h,w,3))
    for y in range(h):
        for x in range(w):
            v=d+r*((x+.5)/w*2-1)*z+u*(1-(y+.5)/h*2)*z*h/w;V=Vector(v).normalized();q=t.ray_cast(Vector(e),V);c=np.array((215,225,240.)) if q[0] is None else col[f[q[2]]]*(1 if L[f[q[2]]] else .45+.55*abs(N[f[q[2]]]@np.array(V)))
            if (gq:=gt.ray_cast(Vector(e),V))[0] is not None and (q[0] is None or gq[3]<q[3]-1e-4):c=c*.6+np.array(C['Window'])*.4
            im[h-1-y,x]=c
    b=bpy.data.images.new(k,w,h);px=np.ones((h,w,4));px[:,:,:3]=im/255;b.pixels=px.ravel().tolist();b.filepath_raw=f'{out}_{k}.png';b.file_format='PNG';b.save()
print('RAY done',out)
