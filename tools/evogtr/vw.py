"""blender -b -P vw.py -- <npz> <out dir> <cams e.g. 1,2,nose> [paint|clay] [nowheels]"""
import numpy as np,sys
from pathlib import Path
here=Path(__file__).resolve().parent;src=open(here/'paint_render.py').read()
a=sys.argv[sys.argv.index('--')+1:];mode=a[3] if len(a)>3 else 'paint'
src=src.replace("for k in('Body','Bonnet','FrontBumper','RearBumper','SideSkirts','Mirror_L','Mirror_R'):add(k)","for k in [f[:-4] for f in z.files if f.endswith('_pos') and not f.startswith(('Wheel_','Caliper_','Disc_','Wing','Parachute'))]:add(k)")
src=src.replace("opt=a[2] if len(a)>2 else 'Wing'","opt='Wing' if 'Wing_pos' in z.files else 'none'").replace("for c,h in hub.items():add","W_=z;z=np.load(here/'../lead2l/meshes.npz');sl=[str(s) for s in z['slots']]\nfor c,h in (hub.items() if 'nowheels' not in a else ()):add")
src=src.split('\nfor n in(a[3]')[0];exec(src)
if mode=='clay':
    q=bpy.data.materials['Paint'].node_tree.nodes['Principled BSDF'];q.inputs['Base Color'].default_value=(.45,.45,.48,1);q.inputs['Metallic'].default_value=.3;q.inputs['Roughness'].default_value=.28;q.inputs['Coat Weight'].default_value=.6
sc.cycles.samples=24
Cm=np.load(here/'cams.npz');cam.clip_end=10000
V.update(al=((250,210,110),(130,85,66),60),pc=((270,190,45),(178,85,30),70),lj=((260,175,62),(163,82,52),90),rt=((-330,190,45),(-194,80,35),80),pl=((-420,60,55),(-220,10,44),70),hs=((240,110,150),(172,38,80),70),lc=((330,170,80),(165,75,50),60),rc=((-330,210,90),(-190,70,50),55),sk=((90,250,55),(40,80,18),45),sf=((190,230,50),(90,85,30),55),rb=((-420,90,80),(-215,20,50),45),slot=((260,30,190),(170,0,80),50),rq=((-60,260,110),(-125,80,55),45),u1=((470,-250,190),(120,-25,45),38),u5=((-420,-190,150),(-190,-20,60),38),side=((0,900,70),(0,0,66),60),arch=((150,330,90),(118,70,55),50),q=((-130,330,90),(-130,70,55),50),top2=((120,40,420),(120,0,70),45),fend=((330,210,160),(130,70,65),55))
for k in a[2].split(','):
    if k in V:
        p,t,f=V[k];sc.render.resolution_x,sc.render.resolution_y=1000,620;co.matrix_world=mu.Matrix();co.location=p;co.rotation_euler=(mu.Vector(t)-mu.Vector(p)).to_track_quat('-Z','Y').to_euler();cam.lens=f;nm=k
        if k in('u1','u5'):co.location=(p[0],-p[1],p[2]);co.rotation_euler=(mu.Vector((t[0],-t[1],t[2]))-co.location).to_track_quat('-Z','Y').to_euler()
    else:
        sc.render.resolution_x,sc.render.resolution_y=991,661;cam.sensor_width=36;p=Cm['c'+k];c,t=p[:3],p[3:6];f=t-c;f/=np.linalg.norm(f);R=np.cross([0,0,1],f);R/=np.linalg.norm(R);U=np.cross(f,R);r=p[6];R,U=R*np.cos(r)+U*np.sin(r),U*np.cos(r)-R*np.sin(r)
        g=lambda v:mu.Vector((v[0],-v[1],v[2]));M=mu.Matrix((g(R),g(U),-g(f))).transposed().to_4x4();M.translation=g(c);co.matrix_world=M;cam.lens=p[7]*36/991;nm='m'+k
    sc.render.filepath=str(out/(nm+'.png'));b.render.render(write_still=True)
