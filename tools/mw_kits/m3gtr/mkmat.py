import unreal as u,os
r=os.environ['VIPER_WORK'];E=u.EditorAssetLibrary;ML=u.MaterialEditingLibrary;D='/Game/Cars/Models/MW_M3GTR/';L='/Game/Cars/Models/MW_ELISE/'
ref=u.load_asset(D+'Textures/T_M3GTR_MISC')
def done(mi,tex):
    ML.set_material_instance_texture_parameter_value(mi,'Base Texture',tex);assert [t.parameter_value for t in mi.texture_parameter_values]==[tex];ML.update_material_instance(mi)
    assert E.save_loaded_asset(tex,False) and E.save_loaded_asset(mi,False)
    print('MAT',mi.get_name(),mi.parent.get_path_name(),[t.parameter_value.get_path_name() for t in mi.texture_parameter_values],tex.blueprint_get_size_x())
for n in('NEON','LOGO'):
    t=u.AssetImportTask()
    for k,v in dict(filename=f'{r}/newtex/T_M3GTR_{n}.png',destination_path=D+'Textures',destination_name=f'T_M3GTR_{n}',automated=True,save=False,replace_existing=True).items():t.set_editor_property(k,v)
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]);x=u.load_asset(D+f'Textures/T_M3GTR_{n}');assert x
    for p in('srgb','compression_settings','never_stream','mip_gen_settings','lod_group'):x.set_editor_property(p,ref.get_editor_property(p))
    done(E.duplicate_asset(D+'MI_M3GTR_MISC',D+f'MI_M3GTR_{n}'),x)
for n in('GRILL01','GRILL02','INTERCOOLER'):
    x=E.duplicate_asset(L+f'Textures/T_MWG_{n}',D+f'Textures/T_MWG_{n}');m=E.duplicate_asset(L+f'MI_MWG_{n}',D+f'MI_MWG_{n}')
    if n!='INTERCOOLER':ML.set_material_instance_parent(m,u.load_asset(D+'M_TexMasked'))
    done(m,x)
print('MAT DONE')
