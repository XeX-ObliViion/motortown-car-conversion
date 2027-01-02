"""lead's render: game coordinates (left handed) -> y flipped for Blender, back faces see-through like the game. blender -b -P r.py -- <meshes.npz> <out> [Wing|Parachute]"""
import bpy,sys,json,numpy as np,mathutils as mu,math
from pathlib import Path
a=sys.argv[sys.argv.index('--')+1:];H=Path('C:/mt-work/evogtr_work_0101/phase2_body');z=np.load(a[0]);out=Path(a[1]).resolve();out.mkdir(exist_ok=True);sl=[str(s) for s in z['slots']]
b=bpy.ops;b.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
C={'Paint':(.07,.015,.45,.25,.3),'CarbonBlack':(.015,.015,.018,.35,0),'MatteBlack':(.012,.012,.012,.7,0),'MeshBlack':(.01,.01,.01,.6,0),'Cooler':(.55,.57,.6,.35,.9),'Polished':(.8,.8,.8,.1,1),'WheelBlack':(.01,.01,.011,.15,0),'Tyre':(.012,.012,.012,.85,0),'BrakeDisc':(.5,.5,.52,.3,1),'CaliperSilver':(.6,.6,.62,.35,.6),'CentreCap':(.5,.05,.04,.3,.3)}
def mat(n):
    m=bpy.data.materials.get(n)
    if m:return m
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree;p=N.nodes['Principled BSDF'];l=n.lower()
    c=C.get(n) or ((.02,.025,.03,.05,0) if 'glass' in l or 'window' in l else (.5,.03,.02,.2,0) if 'tail' in l else (.9,.3,.03,.2,0) if 'signal' in l or 'sigevo' in l or 'amber' in l else (.7,.72,.75,.2,.5) if 'light' in l or 'head' in l or 'rev' in l else (.03,.03,.03,.6,0))
    p.inputs['Base Color'].default_value=(*c[:3],1);p.inputs['Roughness'].default_value=c[3];p.inputs['Metallic'].default_value=c[4]
    g=N.nodes.new('ShaderNodeNewGeometry');t=N.nodes.new('ShaderNodeBsdfTransparent');x=N.nodes.new('ShaderNodeMixShader');o=N.nodes['Material Output']
    N.links.new(g.outputs['Backfacing'],x.inputs[0]);N.links.new(p.outputs[0],x.inputs[1]);N.links.new(t.outputs[0],x.inputs[2]);N.links.new(x.outputs[0],o.inputs[0]);return m
S=json.load(open(H/'sockets.json'));ht=81.4;hub={'FL':(131.5,-ht,31.65),'FR':(131.5,ht,31.65),'RL':(-131,-ht,31.65),'RR':(-131,ht,31.65)}
def add(k,off=(0,0,0),nm=None):
    P=z[k+'_pos'].astype(float)+off;Nn=z[k+'_normal'].astype(float);P[...,1]*=-1;Nn[...,1]*=-1;sid=z[k+'_slot'][:,0].astype(int)
    n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);ok=np.linalg.norm(n,axis=1)>1e-9;P,Nn,sid=P[ok],Nn[ok],sid[ok]   # y flip turns outward=-cross into +cross
    m=bpy.data.meshes.new(k);m.from_pydata(P.reshape(-1,3).tolist(),[],np.arange(len(P)*3).reshape(-1,3).tolist());u=sorted(set(sid));[m.materials.append(mat(sl[i])) for i in u];m.polygons.foreach_set('material_index',[u.index(i) for i in sid]);m.polygons.foreach_set('use_smooth',[True]*len(P));m.update()
    m.normals_split_custom_set(Nn.reshape(-1,3).tolist());o=bpy.data.objects.new(nm or k,m);sc.collection.objects.link(o)
for k in('Body','Bonnet','FrontBumper','RearBumper','SideSkirts','Mirror_L','Mirror_R'):add(k)
opt=a[2] if len(a)>2 else 'Wing'
if opt!='none':add(opt)
for c,h in hub.items():add('Wheel_'+c,h);add('Caliper_'+c,h);add('Disc_'+c[0],h,'Disc_'+c)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.77,.8,1);w.node_tree.nodes['Background'].inputs[1].default_value=.7
b.mesh.primitive_plane_add(size=6000);g=mat('ground');g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.5,.5,.5,1);bpy.context.object.data.materials.append(g)
for p,s,e in(((0,0,520),500,500000),((450,-450,330),220,350000),((-450,450,330),220,350000)):
    L=bpy.data.lights.new('a','AREA');L.size=s;L.energy=e*4;o=bpy.data.objects.new('a',L);o.location=p;o.rotation_euler=(mu.Vector((0,0,40))-o.location).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o)
cam=bpy.data.cameras.new('c');cam.clip_end=5000;co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co
sc.render.engine='BLENDER_EEVEE_NEXT';sc.eevee.taa_render_samples=16;sc.render.resolution_x,sc.render.resolution_y=1000,620;sc.view_settings.view_transform='AgX'
# game side names: left = -y (Blender +y)
V=dict(f=((900,0,110),(0,0,62),50),fl=((760,430,150),(20,0,60),50),l=((0,900,80),(0,0,66),50),r=((-900,0,110),(0,0,70),50),rr=((-720,-470,140),(-20,0,65),50),nose=((420,120,75),(205,15,42),45),fw=((230,330,95),(125,60,55),45),rw=((-190,360,90),(-140,70,55),45),hood=((330,60,260),(95,0,85),50),top=((-350,150,420),(-60,0,100),45),sill=((60,330,50),(0,70,25),50),wing=((-420,260,170),(-215,0,100),45),fr=((760,-430,150),(20,0,60),50))
for n in(a[3].split(',') if len(a)>3 else V):
    p,t,f=V[n];co.location=p;co.rotation_euler=(mu.Vector(t)-mu.Vector(p)).to_track_quat('-Z','Y').to_euler();cam.lens=f;sc.render.filepath=str(out/(n+'.png'));b.render.render(write_still=True)
