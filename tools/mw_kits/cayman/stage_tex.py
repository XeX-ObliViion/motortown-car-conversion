import unreal as u,os
r=os.environ['VIPER_WORK'];B='/Game/Cars/Models/MW_CAYMAN/';E=u.EditorAssetLibrary;M=u.MaterialEditingLibrary;T=u.AssetToolsHelpers.get_asset_tools();P='Base Texture'
def put(n):
    t=u.AssetImportTask()
    for k,v in dict(filename=f'{r}/png/T_CAYMAN_{n}.png',destination_path=B+'Textures',destination_name='T_CAYMAN_'+n,automated=True,replace_existing=True,save=True).items():t.set_editor_property(k,v)
    T.import_asset_tasks([t]);x=u.load_asset(B+'Textures/T_CAYMAN_'+n);assert x,n
    for k,v in dict(never_stream=True,lod_bias=0,mip_gen_settings=u.TextureMipGenSettings.TMGS_SHARPEN2).items():x.set_editor_property(k,v)
    E.save_loaded_asset(x,False);p=B+'MI_CAYMAN_'+n
    mi=u.load_asset(p) if E.does_asset_exist(p) else E.duplicate_asset(B+'MI_CAYMAN_MISC',p);M.set_material_instance_texture_parameter_value(mi,P,x);E.save_loaded_asset(mi,False)
    print('TEX',n,mi.get_editor_property('parent').get_path_name(),M.get_material_instance_texture_parameter_value(mi,P).get_path_name(),flush=True)
for n in('MISCN','MESH','GRILLE'):put(n)
b=u.load_asset(B+'MI_CAYMAN_BADGING');M.set_material_instance_parent(b,u.load_asset(B+'M_TexMasked'));E.save_loaded_asset(b,False)
print('TEX BADGING',b.get_editor_property('parent').get_path_name(),M.get_material_instance_texture_parameter_value(b,P).get_path_name(),flush=True);print('TEX DONE',flush=True)
