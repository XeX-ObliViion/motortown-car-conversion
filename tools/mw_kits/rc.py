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
    if s.startswith('Body'):return 'paint'
    if s in('Glass','Window','Windows'):return 'glass'
    if 'TailLight' in s or 'Signal' in s:return 'red'
    if 'Tex_AC' in s or s=='Gauges':return 'cabin'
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
bpy.ops.mesh.primitive_plane_add(size=3000,location=(0,0,-14));g=bpy.data.materials.new('g');g.diffuse_color=(1,0,1,1);g.use_nodes=True
g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.25,.19,.13,1);bpy.context.object.data.materials.append(g)
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;c.clip_end=5000
# UE coordinates (x fwd, y right, z up): eye, target, fov, sun direction (from)
VW={'Y1_':((430,-330,130),(40,-20,35),42,(200,-300,300)),'Y2_':((-430,-330,130),(-60,-20,40),42,(-200,-300,300)),'W1_':((-420,-260,95),(-60,-60,40),40,(-200,-300,300)),'W2_':((10,-560,60),(0,-60,40),44,(0,-300,300)),'B1_':((215,-190,75),(155,-92,47),30,(300,-300,300)),'B2_':((-60,-210,60),(-83,-94,35),30,(-100,-300,300)),'B3_':((95,-220,65),(68,-90,36),30,(200,-300,300)),'B4_':((95,220,65),(68,90,36),30,(200,300,300)),'A1_k1':((370,-175,150),(150,-40,45),40,(300,-300,300)),'A2_k2':((-330,-250,190),(-60,-60,45),46,(-200,-300,300)),'A3_k3':((330,330,120),(20,40,45),42,(200,300,300)),'A4_rq':((-330,230,120),(-150,70,50),34,(-200,300,300)),'A5_sill':((20,-420,40),(10,-90,35),40,(0,-300,250)),'A6_nose':((420,-60,70),(190,-10,35),38,(330,-150,250)),'A7_tail':((-440,-60,90),(-190,0,45),38,(-330,-150,250)),'WU_user':((-441,261,13),(-60,60,38),41,(-300,300,300)),'WB_back':((-560,60,40),(-200,60,35),34,(-300,200,300)),'WT_top':((-250,330,170),(-116,80,35),30,(-200,300,300)),'CW_cowl':((230,-40,150),(85,0,72),38,(330,-150,250)),'RB_rear':((20,0,105),(-95,-45,25),70,(0,0,250)),'RL_left':((40,-430,110),(-10,-80,40),54,(100,-300,300)),'RF_front':((430,0,190),(140,0,55),34,(330,-100,300)),'RR_right':((-10,430,110),(-10,80,40),54,(-60,300,300)),'RS_sill':((10,-260,60),(-15,-85,12),44,(100,-300,200)),'RT_qtr':((-180,-260,130),(-125,-75,60),32,(-100,-300,300)),'SC1_r':((-10,250,100),(-62,78,48),26,(100,300,250)),'SC2_l':((-10,-250,100),(-62,-78,48),26,(100,-300,250)),'E1_sill':((60,-230,110),(25,-76,70),34,(150,-300,250)),'E2_qtr':((-20,-260,105),(-55,-80,60),34,(100,-300,250)),'E3_tail':((-260,-230,150),(-140,-65,65),34,(-200,-300,250)),'D1_drv':((-38,-37,88),(75,-33,20),75,(0,0,200)),'U1_front4':((310,120,190),(150,5,55),44,(330,-150,250)),'U2_right':((40,290,115),(-20,75,45),62,(60,300,200)),'U3_rear':((-400,20,190),(-150,0,65),40,(-330,100,250)),'U4_left':((250,-260,130),(70,-70,45),52,(250,-250,250)),'U5_arch':((150,-260,40),(85,-60,25),34,(150,-300,100)),'U6_fend':((140,-190,150),(90,-62,65),34,(200,-250,250)),'M1_foot':((40,-150,120),(-5,-80,70),40,(60,-300,200)),'K2a_front':((330,-230,135),(130,-60,45),40,(330,-250,250)),'K2b_side':((40,-330,75),(10,-80,30),48,(60,-300,200)),'K2c_right':((10,330,65),(10,80,30),48,(60,300,200)),'K2d_nose':((420,0,190),(150,0,50),38,(330,-150,250)),'K3a_hood':((330,-170,170),(110,-45,62),40,(250,-250,250)),'K3b_side':((0,-420,95),(0,-80,45),52,(60,-300,200)),'K3c_rearl':((-400,-210,160),(-150,-50,60),38,(-250,-250,250)),'K3d_rearr':((-270,300,150),(-90,60,55),46,(-150,300,250)),'K4a_cowl':((190,-190,150),(65,-60,68),44,(250,-250,250)),'K4b_rearl':((-330,-270,165),(-120,-60,65),38,(-250,-250,250)),'K4c_rearr':((-300,280,165),(-120,60,65),38,(-250,250,250)),'K4d_badge':((330,0,80),(205,0,45),26,(330,-150,250)),'T1_top':((-60,-1,420),(-60,0,90),50,(-200,-100,300)),'T2_side':((-300,-300,220),(-60,0,85),38,(-200,-100,300)),'S1_left':((-5,-330,55),(-5,-80,25),46,(60,-300,200)),'S2_right':((-5,330,55),(-5,80,25),46,(60,300,200)),
'S7_shelf':((10,-230,110),(35,-85,20),26,(60,-300,200)),'S3_rearend':((-150,-240,70),(-85,-85,12),26,(-60,-300,200)),'S4_frontend':((150,-240,60),(75,-88,14),26,(60,-300,200)),
'S5_low':((-20,-260,20),(-20,-85,12),40,(60,-300,120)),'S6_rearr':((-150,240,70),(-85,85,12),26,(-60,300,200)),
'G1_glass':((-250,-150,190),(-130,0,88),34,(-200,-200,300)),'G2_glassr':((-250,150,190),(-130,0,88),34,(-200,200,300)),'G3_top':((-200,0,260),(-130,0,85),36,(-200,-100,300)),
'G5_rear':((-330,-60,170),(-140,0,85),30,(-200,-150,300)),'G6_left':((-150,-260,170),(-145,-20,85),30,(-100,-250,300)),'G7_low':((-290,130,125),(-140,0,84),26,(-150,200,300)),'G4_shot':((-60,-230,150),(-140,-20,88),30,(-100,-200,300))}
VW.update({'DL_': ((20, -330, 90), (10, -80, 45), 40, (20, -300, 300)), 'DR_': ((20, 330, 90), (10, 80, 45), 40, (20, 300, 300)), 'FA_': ((230, -300, 70), (100, -85, 40), 32, (230, -300, 300)), 'RA_': ((-260, -300, 70), (-140, -85, 40), 32, (-260, -300, 300))})
fl=lambda v:Vector((v[0],-v[1],v[2]))
for n,(e,t,fov,sun) in VW.items():
    if views and not any(n.split('_')[0]==x for x in views.split(',')):continue
    e,t=fl(e),fl(t);co.location=e;co.rotation_euler=(t-e).to_track_quat('-Z','Y').to_euler();c.angle=math.radians(fov)
    lo.rotation_euler=(-fl(sun)).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=os.path.join(out,f'{n}_{tag}.png');bpy.ops.render.render(write_still=True)
