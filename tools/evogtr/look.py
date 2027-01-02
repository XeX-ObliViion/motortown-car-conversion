"""Look at the built car in the real engine: paint, wheels and the display with test values."""
import unreal as U,math
D='/Game/Cars/Models/AC_EVOGTR/';W=U.EditorLevelLibrary;K=U.MaterialEditingLibrary
U.get_editor_subsystem(U.LevelEditorSubsystem).new_level('/Temp/look')
for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
    if a.get_class().get_name()=='Brush':a.set_is_temporarily_hidden_in_editor(True);a.destroy_actor()
def act(c,l=(0,0,0),r=(0,0,0)):return W.spawn_actor_from_class(c,U.Vector(*l),U.Rotator(roll=r[2],pitch=r[0],yaw=r[1]))
def mesh(p,l=(0,0,0),r=(0,0,0),s=1):
    a=act(U.StaticMeshActor,l,r);c=a.static_mesh_component;c.set_static_mesh(U.load_asset(p));a.set_actor_scale3d(U.Vector(s,s,s));return c
for n in('Body','SideMirror_L','SideMirror_R'):mesh(D+n)
q=U.load_asset(D+'Body').find_socket('RearWing').relative_location;mesh(D+'Aero_Wing',(q.x,q.y,q.z));U.log_warning('[LOOK] wing socket %s'%q)      # exactly how the game mounts it
mesh('/Game/Cars/Parts/SteeringWheels/AC_EVOGTR',(17,37.8,76),(-19,0,0))
for n,x,y in(('R',131.5,80.35),('L',131.5,-80.35),('REAR_R',-131,79.55),('REAR_L',-131,-79.55)):
    c=mesh('/Game/Cars/Parts/Wheels/AC_EVOGTR_'+n,(x,y,29.3),(0,0,0),.6466);i=K  # rim paint default near black
d=mesh(D+'Dashboard');i=U.MaterialInstanceConstantFactoryNew()
mid=d.create_dynamic_material_instance(0,U.load_asset(D+'M_EVOGTR_Dash'))
for k,v in(('MPH',128),('EngineRPM',6650),('Gear',4),('Fuel',.62),('Coolant',88),('Ignition',1)):mid.set_scalar_parameter_value(k,v)
f=mesh('/Engine/BasicShapes/Plane',(0,0,-3.7),(0,0,0),60)
sun=act(U.DirectionalLight,(0,0,500),(-42,60,0));sun.light_component.set_intensity(8);sun.light_component.set_mobility(U.ComponentMobility.MOVABLE)
act(U.SkyAtmosphere);sk=act(U.SkyLight);sk.light_component.set_mobility(U.ComponentMobility.MOVABLE);sk.light_component.set_editor_property('real_time_capture',True)
cam=act(U.SceneCapture2D);cc=cam.capture_component2d;cc.set_editor_property('capture_source',U.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR);cc.set_editor_property('always_persist_rendering_state',True)
pp=cc.get_editor_property('post_process_settings')
for k,v in(('auto_exposure_method',U.AutoExposureMethod.AEM_MANUAL),('auto_exposure_bias',10.6),('motion_blur_amount',0.)):pp.set_editor_property('override_'+k,True);pp.set_editor_property(k,v)
cc.set_editor_property('post_process_settings',pp);cc.set_editor_property('post_process_blend_weight',1)
rt=U.RenderingLibrary.create_render_target2d(W.get_editor_world(),1600,1000,U.TextureRenderTargetFormat.RTF_RGBA8_SRGB);cc.texture_target=rt
V=[('front',(430,330,150),(0,0,55),40),('rear',(-430,-340,170),(0,0,55),40),('side',(0,-620,90),(0,0,55),42),('driver',(-37.9,37.2,101.6),(60,37,82),80),('dash',(5,35.5,88),(43.7,35.5,78.6),28),('wheel',(-150,150,140),(30,20,60),60)]
V.insert(0,V[0]);st={'n':0,'i':0}
def tick(dt):
    st['n']+=1
    if st['n']<700:
        if st['n']%20==0:cc.capture_scene()
        return
    if st['i']>=len(V):
        U.unregister_slate_post_tick_callback(h);U.log_warning('[LOOK] done');U.SystemLibrary.quit_editor();return
    n,p,t,fov=V[st['i']];k=st['n']%40
    if k==1:
        cam.set_actor_location_and_rotation(U.Vector(*p),U.MathLibrary.find_look_at_rotation(U.Vector(*p),U.Vector(*t)),False,False);cc.set_editor_property('fov_angle',fov)
    if k>1:cc.capture_scene()
    if k==39:
        U.RenderingLibrary.export_render_target(W.get_editor_world(),rt,str(__import__('pathlib').Path.home()).replace(chr(92),'/')+'/mt-work/evogtr_0101/game/b/look',n+'.png');st['i']+=1
U.log_warning('[LOOK] mid %s slots %s ign %s'%(d.get_material(0).get_path_name(),d.get_material_slot_names(),mid.get_scalar_parameter_value('Ignition')))
#d2=mesh(D+'Dashboard',(-6,0,11));d2.set_material(0,mid);d3=mesh(D+'Dashboard',(-6,0,20));d3.set_material(0,U.load_asset('/Engine/BasicShapes/BasicShapeMaterial'))
for a in []:
    o,e=a.get_actor_bounds(False);U.log_warning('[LOOK] %s %s %s'%(a.get_name(),[round(x) for x in(o.x,o.y,o.z)],[round(x) for x in(e.x,e.y,e.z)]))
b=U.load_asset(D+'Body');U.log_warning('[LOOK] '+str([(str(x.material_slot_name),x.material_interface.get_name()) for x in b.static_materials]))
h=U.register_slate_post_tick_callback(tick)
