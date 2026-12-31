"""blender -b -P render_kit4.py -- OUTDIR TAG mesh.json [mesh.json ...]
Game-like glossy, back-face-culled renders of assembled Diablo meshes from the user's screenshot views."""
import bpy,json,math,sys,os
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; out,tag,files=a[0],a[1],a[2:]
views=os.environ.get('VIEWS')
bpy.ops.wm.read_factory_settings(use_empty=True)
COL={'paint':(.10,.16,.24),'glass':(.10,.30,.20),'red':(.5,.02,.03),'dark':(.012,.012,.014),'cabin':(.35,.3,.28),'art':(.45,.47,.5)}
M={}
def mat(k):
    if k in M:return M[k]
    m=bpy.data.materials.new(k);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links
    b=n.get('Principled BSDF') or n.new('ShaderNodeBsdfPrincipled');o=n.get('Material Output') or n.new('ShaderNodeOutputMaterial')
    b.inputs['Base Color'].default_value=(*COL[k],1);b.inputs['Roughness'].default_value=(.2 if os.environ.get('METAL') else .32) if k=='paint' else .6
    b.inputs['Metallic'].default_value=(1 if os.environ.get('METAL') else .25) if k=='paint' else 0
    if os.environ.get('METAL') and k=='paint':b.inputs['Base Color'].default_value=(.45,.42,.45,1)
    if os.environ.get('ZEBRA') and k=='paint':      # reflection stripes: a break in a stripe = a break in the shading
        tc=n.new('ShaderNodeTexCoord');sp=n.new('ShaderNodeSeparateXYZ');mu=n.new('ShaderNodeMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=34;si=n.new('ShaderNodeMath');si.operation='SINE';gt=n.new('ShaderNodeMath');gt.operation='GREATER_THAN';gt.inputs[1].default_value=0;em=n.new('ShaderNodeEmission')
        l.new(tc.outputs['Reflection'],sp.inputs[0]);l.new(sp.outputs['Z'],mu.inputs[0]);l.new(mu.outputs[0],si.inputs[0]);l.new(si.outputs[0],gt.inputs[0]);l.new(gt.outputs[0],em.inputs['Strength']);b=em
    if k=='glass' and os.environ.get('CLEAR'):
        tr=n.new('ShaderNodeBsdfTransparent');mx=n.new('ShaderNodeMixShader');mx.inputs[0].default_value=.82;l.new(b.outputs[0],mx.inputs[1]);l.new(tr.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],o.inputs[0]);M[k]=m;return m
    # the game culls back faces: see through them
    t=n.new('ShaderNodeBsdfTransparent');x=n.new('ShaderNodeMixShader');g=n.new('ShaderNodeNewGeometry')
    l.new(g.outputs['Backfacing'],x.inputs[0]);l.new(b.outputs[0],x.inputs[1]);l.new(t.outputs[0],x.inputs[2]);l.new(x.outputs[0],o.inputs[0]);M[k]=m;return m
def kind(s):
    if s.startswith('Body_0'):return 'paint'
    if s in('Glass','Window'):return 'glass'
    if 'TailLight' in s or 'Signal' in s:return 'red'
    if 'ACR34' in s or s=='Gauges':return 'cabin'
    if 'Tex_' in s:return 'art'
    return 'dark'
WC=[(.5,.5,.5),(.9,.1,.1),(.1,.7,.1),(.1,.2,.9),(.9,.8,.1)]
for fi,f in enumerate(files):
    if os.environ.get('WHO'):COL['paint']=WC[fi%5];M.pop('paint',None)
    j=json.load(open(f));off=(0,0,0)
    V=[];F=[];mi=[];seen={};ks=['paint','glass','red','dark','cabin','art']
    for ti,(m,p,*_) in enumerate(j['triangles'].values()):
        ff=[]
        for q in p:
            k=(round(q[0]+off[0],3),round(-(q[1]+off[1]),3),round(q[2]+off[2],3))+((ti,) if os.environ.get('RAW') else ())      # RAW=1: exact file normals, no averaging between faces
            if k not in seen:seen[k]=len(V);V.append(k[:3])
            ff.append(seen[k])
        if len(set(ff))<3:continue
        F.append(ff);mi.append(ks.index(kind(j['materials'][m][0])))
    d=bpy.data.meshes.new(tag);d.from_pydata(V,[],F)
    for k in ks:d.materials.append(mat(k))
    for q,i in zip(d.polygons,mi):q.material_index=i;q.use_smooth=True
    d.set_sharp_from_angle(angle=math.radians(45))
    nm=j.get('normals')
    if nm:
        cn=[]
        for t,(m,p,*_) in j['triangles'].items():
            if len({(round(q[0]+off[0],3),round(-(q[1]+off[1]),3),round(q[2]+off[2],3)) for q in p})<3:continue
            g=nm.get(t);cn+=[(n[0],-n[1],n[2]) for n in g] if g else [(0,0,0)]*3
        d.normals_split_custom_set(cn)
    bpy.context.collection.objects.link(bpy.data.objects.new(os.path.basename(f),d))
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.cycles.transparent_max_bounces=16
try:
    p=bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type='OPTIX';p.get_devices();s.cycles.device='CPU' if os.environ.get('CPU') else 'GPU'
except Exception:pass
s.render.resolution_x=1100;s.render.resolution_y=760;s.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.45,.55,.7,1);w.node_tree.nodes['Background'].inputs[1].default_value=.55
if os.environ.get('METAL'):
    n=w.node_tree.nodes;l=w.node_tree.links;tc=n.new('ShaderNodeTexCoord');sp=n.new('ShaderNodeSeparateXYZ');r=n.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].color=(.08,.06,.07,1);r.color_ramp.elements[1].color=(.9,.85,.95,1);r.color_ramp.elements[0].position=.35;r.color_ramp.elements[1].position=.75
    mr=n.new('ShaderNodeMapRange');mr.inputs[1].default_value=-1;l.new(tc.outputs['Generated'],sp.inputs[0]);l.new(sp.outputs['Z'],mr.inputs[0]);l.new(mr.outputs[0],r.inputs[0]);l.new(r.outputs[0],n['Background'].inputs[0]);n['Background'].inputs[1].default_value=1
L=bpy.data.lights.new('sun','SUN');L.energy=4;L.angle=.03;L.color=(1,.85,.65);lo=bpy.data.objects.new('sun',L);s.collection.objects.link(lo)
bpy.ops.mesh.primitive_plane_add(size=3000,location=(0,0,-20));g=bpy.data.materials.new('g');g.diffuse_color=(1,0,1,1);g.use_nodes=True
g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.25,.19,.13,1);bpy.context.object.data.materials.append(g)
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;c.clip_end=5000
# UE coordinates (x fwd, y right, z up): eye, target, fov, sun direction (from)
VW={'d7_wide':((-190,300,95),(-90,85,50),34,(-100,300,250)),'d4_frontL':((95,-290,75),(72,-85,55),24,(100,-300,250)),'d5_rearL':((-20,-290,80),(-52,-85,52),24,(100,-300,250)),'d6_low':((-20,290,50),(-45,85,25),22,(100,300,250)),'d1_front':((95,290,75),(72,85,55),24,(100,300,250)),'d2_rear':((-20,290,80),(-52,85,52),24,(100,300,250)),'d3_all':((25,330,85),(10,85,55),40,(100,300,250)),'R2':((-160,260,50),(-134,80,20),22,(-120,300,200)),'R3':((-133,420,40),(-133,80,30),20,(-120,300,200)),'Z2':((-60,-150,40),(0,-8,10),26,(100,-300,250)),'Z_barrel':((60,-150,-20),(0,-8,-18),24,(100,-300,250)),'W_sideL':((0,-520,60),(0,-80,45),30,(100,-300,250)),'X_whF':((160,-260,60),(132,-80,20),22,(130,-300,200)),'Y_whR':((-110,-260,60),(-134,-80,20),22,(-120,-300,200)),'P_noseL':((215,-250,90),(162,-84,55),18,(200,-300,250)),'Q_noseR':((215,250,90),(162,84,55),18,(200,300,250)),'S_fuel':((-190,250,110),(-155,85,60),20,(-200,300,250)),'T_quL':((-190,-250,110),(-150,-85,55),20,(-200,-300,250)),'U_wheelF':((132,-300,25),(132,-80,25),24,(130,-300,150)),'V_wheelR':((-137,-300,25),(-137,-80,25),24,(-140,-300,150)),'N_nose':((330,-50,55),(205,-50,38),34,(330,-150,250)),'R_tail':((-330,-40,70),(-222,-40,55),34,(-330,-150,250)),'A_hood':((330,0,190),(130,0,60),40,(150,-250,300)),'B_left':((45,-330,95),(20,-80,45),52,(100,-300,250)),'C_rear':((-420,-60,150),(-120,-10,60),40,(-250,-250,300)),'D_quartR':((-290,105,175),(-60,75,60),34,(-250,250,300)),
'E_right':((40,330,95),(20,80,45),52,(100,300,250)),'F_wingL':((170,-230,95),(115,-80,50),34,(100,-300,250)),'G_sillF':((75,-230,55),(72,-85,20),30,(100,-300,250)),'H_doorR':((-45,-240,75),(-60,-85,30),34,(-100,-300,250)),
'I_wingR':((170,230,95),(115,80,50),34,(100,300,250)),'J_top':((60,0,420),(60,0,60),44,(100,-200,300)),'K_quartL':((-290,-105,175),(-60,-75,60),34,(-250,-250,300)),'L_sillFR':((75,230,55),(72,85,20),30,(100,300,250)),'M_doorRR':((-45,240,75),(-60,85,30),34,(-100,300,250))}
fl=lambda v:Vector((v[0],-v[1],v[2]))
for n,(e,t,fov,sun) in VW.items():
    if views and not any(n.split('_')[0]==x for x in views.split(',')):continue
    e,t=fl(e),fl(t);co.location=e;co.rotation_euler=(t-e).to_track_quat('-Z','Y').to_euler();c.angle=math.radians(fov)
    lo.rotation_euler=(-fl(sun)).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=os.path.join(out,f'{n}_{tag}.png');bpy.ops.render.render(write_still=True)
