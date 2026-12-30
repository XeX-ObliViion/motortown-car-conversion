
import os,json,math,gc
from pathlib import Path
from collections import Counter
root=Path(os.environ['DIABLO_KIT_WORK'])
s=(root/'inspect_diablo.py').read_text()
exec(s[:s.index('def main():')])
gaps=json.loads((root/'gap_restore.json').read_text())
tapers=json.loads((root/'side_join_taper.json').read_text())
edit=next(getattr(u,k) for k in dir(u) if k.startswith('GeometryScript') and hasattr(getattr(u,k),'append_buffers_to_mesh'))
def xyz(v):return (v.x,v.y,v.z)
def sig(r):
 m,p,uv=r
 return (m,tuple(sorted(tuple(round(n,4) for n in (*pt,*st)) for pt,st in zip(p,uv))))
def prop(buf,key,val):
 try: buf.set_editor_property(key,val)
 except Exception:buf.set_editor_property(key[:-1]+'_'+key[-1],val)
def bary(w,t):return [sum(x*row[j] for x,row in zip(w,t)) for j in range(len(t[0]))]
def uvs(dd,ch,i):
 return [(x.x,x.y) for x in seq(resolve(Q,'gettriangleuvs')(dd,ch,i)) if isinstance(x,u.Vector2D)]
def materials(a):
 return [(str(x.material_slot_name),x.material_interface.get_path_name() if x.material_interface else None) for x in a.static_materials]
base='/Game/Cars/Models/MW_DIABLOSV/'
donors={}
proof={}
for name in sorted(set(gaps)|set(tapers)):
 assert name.startswith(('Aero_FrontBumper','Aero_RearBumper','Aero_SideSkirt')) and not name.endswith('KIT00')
 a=u.load_asset(base+name); slots=materials(a)
 dm=extract(a,0,u.GeometryScriptLODType.SOURCE_MODEL); pre=capture(dm)
 n=0; moved=0
 if name in gaps:
  conf=gaps[name]; donor=conf['source']
  if donor not in donors:
   da=u.load_asset(base+donor)
   dd=extract(da,0,u.GeometryScriptLODType.SOURCE_MODEL)
   src=capture(dd)
   j=json.loads((root/(donor+'.json')).read_text())
   assert all(sig(t)==sig(j['triangles'][str(i)]) for i,t in src.items())
   donors[donor]=(da,dd,src)
  da,dd,src=donors[donor]
  chnum=min(3,resolve(Q,'getnumuvsets')(dm),resolve(Q,'getnumuvsets')(dd))
  pos=[];nor=[]; uv=[[] for _ in range(chnum)]; triangles=[]
  dest_array=[k for k,v in enumerate(slots) if v[0]=='Body_0'];assert len(dest_array)==1
  for i,weights in conf['faces']:
   m,pts,st=src[i]
   assert materials(da)[m][0]=='Body_0'
   normal=[xyz(x) for x in seq(resolve(Q,'gettrianglenormals')(dd,i)) if isinstance(x,u.Vector)]
   assert len(normal)==3
   uvsrc=[uvs(dd,ch,i) for ch in range(chnum)]
   assert all(len(x)==3 for x in uvsrc)
   start=len(pos)
   for w in weights:
    p=bary(w,pts); p[2]-=.10
    pos.append(u.Vector(*p)); vec=bary(w,normal);length=max(1e-12,math.sqrt(sum(x*x for x in vec)))
    nor.append(u.Vector(*(x/length for x in vec)))
    for ch in range(chnum):uv[ch].append(u.Vector2D(*bary(w,uvsrc[ch])))
   triangles.append(u.IntVector(start,start+1,start+2))
  b=u.GeometryScriptSimpleMeshBuffers()
  for k,v in (('vertices',pos),('normals',nor),('triangles',triangles)):prop(b,k,v)
  for ch,data in enumerate(uv):prop(b,f'uv{ch}',data)
  result=edit.append_buffers_to_mesh(dm,b,dest_array[0])
  n=len(triangles)
  post=capture(dm)
  assert len(post)==len(pre)+n,(name,len(post),len(pre),n,result)
  assert not Counter(map(sig,pre.values()))-Counter(map(sig,post.values())),name
 else:
  mapping={tuple(p):v for p,v in tapers[name]}
  vids=next(x for x in seq(resolve(Q,'getallvertexids')(dm)) if isinstance(x,u.GeometryScriptIndexList))
  for i in resolve(L,'convertindexlisttoarray')(vids):
   pp=next(v for v in seq(resolve(Q,'getvertexposition')(dm,i)) if isinstance(v,u.Vector));key=tuple(round(v,4) for v in xyz(pp))
   if key in mapping:
    result=edit.set_vertex_position(dm,i,u.Vector(pp.x,mapping[key],pp.z),True)
    assert all(v is not False for v in seq(result))
    moved+=1
  post=capture(dm)
  assert moved>0 and len(post)==len(pre)
  assert Counter((t[0],tuple(tuple(x) for x in t[2])) for t in pre.values())==Counter((t[0],tuple(tuple(x) for x in t[2])) for t in post.values()),name
 options=u.GeometryScriptCopyMeshToAssetOptions()
 options.set_editor_property('replace_materials',False)
 options.set_editor_property('use_original_vertex_order',True)
 ret=A.copy_mesh_to_static_mesh(dm,a,options,u.GeometryScriptMeshWriteLOD(),False)
 assert 'SUCCESS' in str(ret).upper(),(name,ret)
 actual=capture(extract(a,0,u.GeometryScriptLODType.SOURCE_MODEL))
 if Counter(map(sig,actual.values()))!=Counter(map(sig,post.values())):
  from collections import defaultdict
  def coarse(r):
   return tuple(math.floor(sum(v[j] for v in r[1])*2) for j in range(3))
  def comparable(r):
   return sorted(tuple(p)+tuple(t) for p,t in zip(r[1],r[2]))
  groups=defaultdict(list)
  for o in actual.values():groups[(o[0],coarse(o))].append(comparable(o))
  for v in post.values():
   c=coarse(v);d=comparable(v);found=False
   # Only tolerate Unreal float storage noise, not shape or texture remapping.
   for dx in (0,-1,1):
    for dy in (0,-1,1):
     for dz in (0,-1,1):
      k=(v[0],(c[0]+dx,c[1]+dy,c[2]+dz))
      a1=groups[k]
      for ii,row in enumerate(a1):
       if any(all(abs(a-b)<(0.0004 if jj<3 else 0.0003) for one,two in zip(d,order) for jj,(a,b) in enumerate(zip(one,two))) for order in __import__('itertools').permutations(row)):
        a1.pop(ii);found=True;break
      if found:break
     if found:break
    if found:break
   assert found,(name,'geometry/UV mismatch',v[0],d,groups[(v[0],c)][:2])
  assert all(not group for group in groups.values()),name
 assert materials(a)==slots
 assert u.EditorAssetLibrary.save_loaded_asset(a,only_if_is_dirty=False)
 (root/(name+'.seam_final.json')).write_text(json.dumps({'materials':slots,'triangles':actual},separators=(',',':')))
 proof[name]={'before':len(pre),'after':len(actual),'added':n,'vertices_adjusted':moved,'slots':slots}
 print('SEAM VERIFIED',name,len(pre),len(actual),n,moved)
(root/'seams_geometry_verify.json').write_text(json.dumps(proof,indent=2))
