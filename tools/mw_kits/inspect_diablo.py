import unreal as u, json, os
from pathlib import Path
root=Path(os.environ['DIABLO_KIT_WORK'])
A=u.GeometryScript_AssetUtils
Q=u.GeometryScript_MeshQueries
M=u.GeometryScript_Materials
L=u.GeometryScript_List
def resolve(cls,name):
 return next(getattr(cls,k) for k in dir(cls) if k.replace('_','').lower()==name.lower())
def seq(x):return (x,) if not isinstance(x,tuple) else x
def extract(mesh, idx, lod_type):
 dm=u.DynamicMesh()
 options=u.GeometryScriptCopyMeshFromAssetOptions()
 lod=u.GeometryScriptMeshReadLOD(lod_type=lod_type,lod_index=idx)
 result=A.copy_mesh_from_static_mesh_v2(mesh,dm,options,lod,False)
 print('TE37 copy',mesh.get_name(),idx,result)
 if any('FAILURE' in str(z).upper() for z in seq(result)):raise RuntimeError('Mesh copy failed')
 return dm
def capture(dm):
 ids=next(x for x in seq(resolve(Q,'getalltriangleids')(dm)) if isinstance(x,u.GeometryScriptIndexList))
 ids=list(resolve(L,'convertindexlisttoarray')(ids))
 result={}
 for idx in ids:
  pts=[(x.x,x.y,x.z) for x in seq(resolve(Q,'gettrianglepositions')(dm,idx)) if isinstance(x,u.Vector)]
  uv=[(x.x,x.y) for x in seq(resolve(Q,'gettriangleuvs')(dm,0,idx)) if isinstance(x,u.Vector2D)]
  mat=next(x for x in seq(next(getattr(M,k) for k in dir(M) if k.replace('_','').lower() in ('gettrianglematerialid','getmaterialidoftriangle'))(dm,idx)) if type(x)==int)
  if len(pts)!=3:raise RuntimeError(f'Bad geometry on {idx}')
  result[idx]=[mat,pts,uv]
 return result
def main():
 base='/Game/Cars/Models/MW_DIABLOSV/'
 names=['Body','Aero_RearWing_STOCK']
 names += [f'Aero_{slot}_KIT{i:02}' for slot in ('FrontBumper','RearBumper','SideSkirt') for i in range(6) if i or slot!='SideSkirt']
 for name in names:
  mesh=u.load_asset(base+name)
  if not mesh: raise RuntimeError('Missing '+name)
  mats=[(str(x.material_slot_name),x.material_interface.get_path_name() if x.material_interface else None) for x in mesh.static_materials]
  dm=extract(mesh,0,u.GeometryScriptLODType.SOURCE_MODEL)
  tri=capture(dm)
  (root/(name+'.json')).write_text(json.dumps(dict(materials=mats,triangles=tri),separators=(',',':')))
  print('DIABLO',name,len(tri),mats)
 (root/'export.ok').write_text('verified source editor geometry for ' + str(len(names)) + ' assets')
main()