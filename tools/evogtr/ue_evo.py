"""Editor step: build_car.py import, then the Evo GTR's own materials (clear-coat paint, metals, carbon, live display)."""
import unreal as U,os,json,runpy,traceback
from pathlib import Path
E=U.EditorAssetLibrary;A=U.AssetToolsHelpers.get_asset_tools();M=U.MaterialEditingLibrary;MP=U.MaterialProperty
B=Path(os.environ['PSCAR_BUILD_DIR']);HERE=Path(str(__import__('pathlib').Path.home()).replace(chr(92),'/')+'/mt-work/evogtr_0101/game/b');D='/Game/Cars/Models/AC_EVOGTR'
car=json.load(open(B/'car.json'))
def new(n):
    p=D+'/'+n
    if E.does_asset_exist(p):E.delete_asset(p)
    return A.create_asset(n,D,U.Material,U.MaterialFactoryNew())
def ex(m,c,x,y,**k):
    e=M.create_material_expression(m,c,x,y)
    for a,v in k.items():e.set_editor_property(a,v)
    return e
def sc(m,n,v,y):return ex(m,U.MaterialExpressionScalarParameter,-400,y,parameter_name=n,default_value=v)
def done(m):
    M.recompile_material(m);assert E.save_loaded_asset(m,False)
    return m
def prop(e,o,p):assert M.connect_material_property(e,o,p),(e,p)
def wire(a,ao,b,bi):assert M.connect_material_expressions(a,ao,b,bi),(a,b,bi)
def surface(n,coat,tex=None):
    """colour (x texture) + metallic + roughness, optional clear coat; parameter names as the game's M_Body"""
    if coat:
        # Python cannot reach the coat pins: start from the engine's clear-coat material (coat 1, Constant_2 = coat roughness)
        if E.does_asset_exist(D+'/'+n):E.delete_asset(D+'/'+n)
        m=E.duplicate_asset('/Engine/EditorMeshes/ColorCalibrator/M_ClearCoat',D+'/'+n)
        k=[e for e in U.ObjectIterator(U.MaterialExpressionConstant) if e.get_path_name().endswith('/%s.%s:MaterialExpressionConstant_2'%(n,n))];assert len(k)==1,k
        k[0].set_editor_property('r',.03)
    else:m=new(n)
    col=ex(m,U.MaterialExpressionVectorParameter,-800,0,parameter_name='Color',default_value=U.LinearColor(1,1,1,1))
    if tex:
        t=ex(m,U.MaterialExpressionTextureSampleParameter2D,-800,250,parameter_name='Base Texture',texture=tex);mul=ex(m,U.MaterialExpressionMultiply,-500,50)
        wire(col,'',mul,'A');wire(t,'RGB',mul,'B');prop(mul,'',MP.MP_BASE_COLOR)
    else:prop(col,'',MP.MP_BASE_COLOR)
    prop(sc(m,'Metallic',0,300),'',MP.MP_METALLIC);prop(sc(m,'Roughness',.5,400),'',MP.MP_ROUGHNESS)
    m.set_editor_property('used_with_skeletal_mesh',True);m.set_editor_property('used_with_instanced_static_meshes',True)
    return done(m)
def inst(n,parent,color=None,tex=None,**k):
    p=D+'/'+n
    if E.does_asset_exist(p):E.delete_asset(p)
    i=A.create_asset(n,D,U.MaterialInstanceConstant,U.MaterialInstanceConstantFactoryNew());M.set_material_instance_parent(i,parent)
    if color:M.set_material_instance_vector_parameter_value(i,'Color',U.LinearColor(*color,1))
    if tex:M.set_material_instance_texture_parameter_value(i,'Base Texture',tex)
    for a,v in k.items():M.set_material_instance_scalar_parameter_value(i,a,v)
    assert E.save_asset(p,only_if_is_dirty=False);return i
try:
    if not os.environ.get('EVO_MATS_ONLY'):runpy.run_path('C:/UE/Projects/MotorTown/Scripts/build_car.py',run_name='__main__')
    T={}
    for k,f in car['own_textures'].items():
        t=U.AssetImportTask();t.filename=f;t.destination_path=D+'/Textures';t.destination_name='T_'+k;t.automated=t.replace_existing=t.save=True;A.import_asset_tasks([t])
        x=U.load_asset(D+'/Textures/T_'+k);assert x,k
        x.set_editor_property('never_stream',True)
        if k=='EV_WheelRM':x.set_editor_property('srgb',False);x.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_MASKS)
        if k.startswith('EV_Wheel'):x.set_editor_property('filter',U.TextureFilter.TF_NEAREST);x.set_editor_property('mip_gen_settings',U.TextureMipGenSettings.TMGS_NO_MIPMAPS)
        elif k!='EV_White':x.set_editor_property('mip_gen_settings',U.TextureMipGenSettings.TMGS_SHARPEN2)
        E.save_loaded_asset(x);T[k]=x
    solid=surface('M_EVOGTR_Solid',False,T['EV_White']);coat=surface('M_EVOGTR_Coat',True,T['EV_White']);paint=surface('M_EVOGTR_Paint',True)
    blue=(.075,.012,.42)
    mats={'Body_01':inst('MI_SKIN_ClearCoat',paint,blue,Metallic=.88,Roughness=.33),
     'CarbonBlack':inst('MI_EV_Carbon',coat,None,T['EV_CarbonBlack'],Roughness=.35,Metallic=.0),
     'MatteBlack':inst('MI_EV_MatteBlack',solid,(.012,.012,.012),Roughness=.7),
     'MeshBlack':inst('MI_EV_MeshBlack',solid,None,T['EV_MeshBlack'],Roughness=.6),
     'Cooler':inst('MI_EV_Cooler',solid,(.55,.57,.6),Roughness=.35,Metallic=.9),
     'Polished':inst('MI_EV_Polished',solid,(.8,.8,.8),Roughness=.12,Metallic=1),
     'BrakeDisc':inst('MI_EV_Steel',solid,(.55,.55,.57),Roughness=.3,Metallic=1),
     'CaliperSilver':inst('MI_EV_Caliper',solid,(.68,.68,.70),Roughness=.33,Metallic=.7),
     'WheelBlack':inst('MI_EV_GlossBlack',coat,(.01,.01,.011),Roughness=.2),
     'Badge':inst('MI_EV_Badge',solid,None,T['EV_Badge'],Roughness=.35),
     'CageSilver':inst('MI_EV_Cage',solid,(.52,.53,.55),Roughness=.38,Metallic=.55),
     'CabinAtlas':inst('MI_EV_Cabin',solid,None,T['EV_CabinAtlas'],Roughness=.72),
     'CabinGloss':inst('MI_EV_CabinGloss',coat,None,T['EV_CabinAtlas'],Roughness=.17)}
    w=new('M_EVOGTR_WheelFixed');a=ex(w,U.MaterialExpressionTextureSample,-600,0,texture=T['EV_WheelFixed']);r=ex(w,U.MaterialExpressionTextureSample,-600,300,texture=T['EV_WheelRM'],sampler_type=U.MaterialSamplerType.SAMPLERTYPE_MASKS)
    prop(a,'RGB',MP.MP_BASE_COLOR);prop(r,'G',MP.MP_ROUGHNESS);prop(r,'B',MP.MP_METALLIC);w.set_editor_property('used_with_skeletal_mesh',True);w.set_editor_property('used_with_instanced_static_meshes',True);mats['WheelFixed']=done(w)
    d=new('M_EVOGTR_Dash');art=ex(d,U.MaterialExpressionTextureSample,-900,-250,texture=T['EV_DashArt'])
    nodes={'UV':(ex(d,U.MaterialExpressionTextureCoordinate,-900,0),''),'Art':(art,'R')}
    for i,(k,v) in enumerate({'MPH':0,'EngineRPM':0,'Gear':10,'Fuel':.5,'Coolant':80,'Ignition':0}.items()):nodes[k]=(ex(d,U.MaterialExpressionScalarParameter,-900,120+100*i,parameter_name=k,default_value=v),'')
    q=ex(d,U.MaterialExpressionCustom,-500,0,code=(HERE/'dash.hlsl').read_text(),output_type=U.CustomMaterialOutputType.CMOT_FLOAT3);ins=[]
    for k in nodes:
        c=U.CustomInput();c.set_editor_property('input_name',k);ins.append(c)
    q.set_editor_property('inputs',ins)
    for k,(e,o) in nodes.items():wire(e,o,q,k)
    g=ex(d,U.MaterialExpressionMultiply,-200,0,const_b=1.2);wire(q,'',g,'A');prop(g,'',MP.MP_EMISSIVE_COLOR)
    prop(ex(d,U.MaterialExpressionConstant3Vector,-200,200,constant=U.LinearColor(.004,.004,.005,1)),'',MP.MP_BASE_COLOR);prop(ex(d,U.MaterialExpressionConstant,-200,330,r=.25),'',MP.MP_ROUGHNESS)
    mats['EvoDash']=done(d)
    for m in car['meshes']:
        s=U.load_asset(m.get('dest',D)+'/'+m['name']);out=[]
        for i,x in enumerate(s.static_materials):
            n=str(x.material_slot_name)
            if n in mats:s.set_material(i,mats[n])
            out.append((n,s.get_material(i).get_name()))
        assert E.save_loaded_asset(s,False)
        U.log_warning('[EVO] %s tris %d %s'%(m['name'],s.get_num_triangles(0),out))
        assert not any(b=='M_Gray' for a_,b in out),out
    U.log_warning('[EVO] ALL DONE')
except Exception:U.log_error('[EVO] '+traceback.format_exc())
finally:U.SystemLibrary.quit_editor()
