"""blender -b -P render_kit4.py -- OUTDIR TAG mesh.json [mesh.json ...]
Game-like glossy, back-face-culled renders of assembled Diablo meshes from the user's screenshot views."""
import bpy,json,math,sys,os
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; out,tag,files=a[0],a[1],a[2:]
views=os.environ.get('VIEWS')
bpy.ops.wm.read_factory_settings(use_empty=True)
COL={'paint':(.10,.16,.24),'glass':(.10,.30,.20),'red':(.5,.02,.03),'dark':(.012,.012,.014),'cabin':(.08,.08,.08),'art':(.45,.47,.5)}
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
    # the game culls back faces: see through them
    t=n.new('ShaderNodeBsdfTransparent');x=n.new('ShaderNodeMixShader');g=n.new('ShaderNodeNewGeometry')
    l.new(g.outputs['Backfacing'],x.inputs[0]);l.new(b.outputs[0],x.inputs[1]);l.new(t.outputs[0],x.inputs[2]);l.new(x.outputs[0],o.inputs[0]);M[k]=m;return m
def kind(s):
    if s.startswith('Body_0'):return 'paint'
    if s in('Glass','Window'):return 'glass'
    if 'TailLight' in s or 'Signal' in s:return 'red'
    if 'ACCLIO' in s or s=='Gauges':return 'cabin'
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
VW={'0_sltop':((-60,-300,110),(84,-82,46),7,(60,-300,200)),'Z_rusill':((-170,330,130),(80,85,24),8,(60,300,200)),'Y_lsill':((-170,-330,110),(82,-85,14),5,(60,-300,200)),'X_usill':((-170,-330,130),(80,-85,24),8,(60,-300,200)),'U_lq':((-190,-300,120),(-140,-80,62),16,(-60,-300,200)),'V_lsill':((-60,-330,110),(82,-85,22),9,(60,-300,200)),'W_lrep':((-60,-330,130),(88,-80,58),8,(60,-300,200)),'Q_crown':((-150,230,70),(-118,86,52),16,(-60,300,200)),'R_tab':((-140,220,45),(-96,86,25),8,(-60,300,200)),'S_flare':((40,-230,50),(84,-82,40),16,(60,-300,200)),'T_belt':((10,-230,90),(-48,-88,66),8,(60,-300,200)),'P_lamp':((-290,190,95),(-172,68,72),16,(-160,300,220)),'O_rledge':((-120,230,110),(-78,86,25),14,(-60,300,200)),'M_rsill':((-190,220,45),(-95,86,12),14,(-60,300,200)),'N_scoop':((10,-230,40),(-46,-84,36),12,(60,-300,200)),'K_slatr':((30,230,110),(-46,84,36),13,(60,300,200)),'L_slatn':((-20,-200,60),(-47,-85,30),12,(60,-300,200)),'G_sillend':((95,230,45),(76,87,8),16,(60,300,200)),'H_slat':((30,-230,110),(-46,-84,36),13,(60,-300,200)),'I_archl':((-175,-215,42),(-150,-84,49),14,(-100,-300,200)),'J_beltr':((-10,190,75),(-33,85,50),12,(60,300,200)),'E_shard':((400,0,205),(131,-90,17),7,(250,-120,260)),'F_shard2':((260,-200,90),(133,-90,18),12,(250,-220,260)),
 'A_sil':((400,0,205),(140,-88,44),6,(250,120,260)),'B_rail':((30,-230,110),(-18,-86,21),13,(60,-300,200)),'C_rail2':((30,-230,110),(-42,-86,24),7,(60,-300,200)),'D_wedge':((160,-230,120),(86,-80,58),10,(60,-300,200)),
 't_tip':((330,120,190),(140,72,60),9,(250,120,260)),'v_join':((330,150,120),(147,86,45),11,(250,200,220)),
 'u_side':((225,-255,185),(45,-62,52),44,(100,-300,260)),'w_front':((400,0,205),(150,0,58),34,(250,120,260)),'x_wingr':((290,170,150),(138,72,60),24,(200,250,220)),'y_wingl':((290,-170,150),(138,-72,60),24,(200,-250,220)),'z_rail':((90,-230,110),(-10,-85,22),32,(60,-300,200)),
 'q_arch':((-175,215,42),(-122,80,46),45,(-100,300,200)),'r_hollow':((-10,190,75),(-34,82,49),40,(60,300,200)),
 'p_speck':((165,130,72),(143,75.7,56.5),40,(200,250,200)),
 'n_corner':((215,190,95),(146,76,57),60,(200,250,200)),'o_sillf':((95,230,45),(62,86,12),50,(60,300,200)),
 'm_belt':((-30,230,112),(-35,82,69),34,(-60,300,200)),
 'l_lock':((-35,-190,60),(-28,-82,48),22,(-60,-300,200)),
 'g_cap':((-120,190,110),(-85,80,70),22,(-60,300,200)),
 'h_sill':((-10,-240,45),(-20,-86,14),34,(60,-300,200)),
 'i_shut':((60,-190,85),(72,-84,48),24,(60,-300,200)),
 'j_rq':((-260,-170,120),(-150,-80,62),26,(-200,-300,200)),
 'k_top':((230,-150,150),(100,-75,66),26,(200,-200,300)),'a_rail':((85,-190,50),(50,-86,20),26,(60,-300,120)),
 'b_intake':((-30,-230,75),(-52,-86,40),24,(60,-300,200)),
 'c_vent':((250,-190,90),(150,-78,55),16,(160,-260,150)),
 'd_belt':((-190,-210,110),(-120,-75,78),20,(-60,-260,140)),
 'e_arch':((100,-260,75),(118,-85,45),30,(60,-300,160)),
 'f_low':((250,-250,35),(20,-80,30),34,(160,-300,160)),
 '1_front':((330,8,175),(120,0,48),38,(200,-120,260)),
 '2_left':((95,-330,150),(5,-60,45),52,(60,-300,220)),
 '3_right':((85,330,150),(5,60,45),52,(60,300,220)),
 '4_fendl':((230,-230,120),(120,-60,50),30,(160,-260,150)),
 '5_fendr':((230,230,120),(120,60,50),30,(160,260,150)),
 '6_quartl':((-190,-250,130),(-110,-70,55),34,(-60,-260,140)),
 '7_quartr':((-190,250,130),(-110,70,55),34,(-60,260,140)),
 '8_silll':((60,-280,40),(0,-85,20),34,(60,-300,120)),
 '9_rear':((-400,-60,150),(-150,0,55),32,(-260,-80,240))}
fl=lambda v:Vector((v[0],-v[1],v[2]))
for n,(e,t,fov,sun) in VW.items():
    if views and not any(n.split('_')[0]==x for x in views.split(',')):continue
    e,t=fl(e),fl(t);co.location=e;co.rotation_euler=(t-e).to_track_quat('-Z','Y').to_euler();c.angle=math.radians(fov)
    lo.rotation_euler=(-fl(sun)).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=os.path.join(out,f'{n}_{tag}.png');bpy.ops.render.render(write_still=True)
