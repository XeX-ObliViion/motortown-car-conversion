"""append the bonnet exhaust (pipe_add.json) to AC_CIVICEG Body; every existing triangle stays"""
import os,json
from pathlib import Path
root=Path(os.environ['DIABLO_KIT_WORK'])
s=(root/'inspect_diablo.py').read_text();exec(s[:s.index('def main():')])
s=(root/'apply_seams.py').read_text();exec(s[s.index('edit='):s.index('donors={}')])
s=(root/'stage_mw.py').read_text();exec(s[s.index('def solve('):s.index('out={}')])
p='/Game/Cars/Models/AC_CIVICEG/';a=u.load_asset(p+'Body');RD=u.GeometryScriptLODType.RENDER_DATA;LB=u.EditorStaticMeshLibrary
# the car ships REDUCED (40 %): work on the render mesh, else the save silently brings the full-detail mesh back
dm=extract(a,0,RD);pre=capture(dm);g=resolve(Q,'gettrianglenormals');nrm=lambda d,i:[xyz(v) for v in seq(g(d,i)) if isinstance(v,u.Vector)]
N0={i:nrm(dm,i) for i in pre};U10={i:uvs(dm,1,i) for i in pre};assert len(pre)==a.get_num_triangles(0),(len(pre),a.get_num_triangles(0))
C,err=fit(dm,pre);print('UV1 fit error',err)
add=json.loads((root/'pipe_add.json').read_text());sl=list(a.static_materials);names=[str(x.material_slot_name) for x in sl];n0=len(sl)
for n in sorted({t[0] for t in add}-set(names)):
    m=u.load_asset(p+'MI_'+n[4:]);assert m,n;sl.append(u.StaticMaterial(material_interface=m,material_slot_name=n));names.append(n)
a.set_editor_property('static_materials',sl)
for n in sorted({t[0] for t in add}):
    pos,nor,u0,u1,T=[],[],[],[],[]
    for s_,P,U,N in add:
        if s_!=n:continue
        k=len(pos)
        for x,y,z in zip(P,U,N):pos.append(u.Vector(*x));nor.append(u.Vector(*z));u0.append(u.Vector2D(*y));u1.append(u.Vector2D(*(sum(c*v for c,v in zip(C[h],(*x,1.))) for h in(0,1))))
        T.append(u.IntVector(k,k+1,k+2))
    b=u.GeometryScriptSimpleMeshBuffers()
    for k,v in(('vertices',pos),('normals',nor),('triangles',T),('uv0',u0),('uv1',u1)):prop(b,k,v)
    edit.append_buffers_to_mesh(dm,b,names.index(n))
b=LB.get_lod_build_settings(a,0)
for k in('recompute_normals','recompute_tangents','generate_lightmap_u_vs','remove_degenerates'):b.set_editor_property(k,k=='recompute_tangents')
LB.set_lod_build_settings(a,0,b)
o=u.GeometryScriptCopyMeshToAssetOptions();o.set_editor_property('replace_materials',False);o.set_editor_property('use_original_vertex_order',True);o.set_editor_property('enable_recompute_tangents',True)
r=A.copy_mesh_to_static_mesh(dm,a,o,u.GeometryScriptMeshWriteLOD(),False);assert 'SUCCESS' in str(r).upper()
d2=extract(a,0,RD);back=capture(d2);print('render triangles',len(pre),'+',len(add),'->',a.get_num_triangles(0),len(back),flush=True);assert len(back)==len(pre)+len(add)
from collections import Counter
def key(t,n,w):return (t[0],tuple(sorted(tuple(round(v,1) for v in p)+tuple(round(v,2) for v in q)+tuple(round(v,1)+0. for v in m)+tuple(round(v,2)+0. for v in z) for p,q,m,z in zip(t[1],t[2],n,w))))
# tolerant comparison: same triangle ids come back in the same order per material, so compare pairwise
def rows(c,d,N=None,W=None):
    o={}
    for i,t in c.items():o.setdefault(t[0],[]).append((t,N[i] if N else nrm(d,i),W[i] if W else uvs(d,1,i)))
    return o
A0,B0=rows(pre,dm,N0,U10),rows(back,d2);mx=dict(pos=0.,uv=0.,normal=0.,uv1=0.);bad=0
from math import sqrt
near={}
for m,L_ in B0.items():
    for t,n,w in L_:near.setdefault((m,tuple(round(sum(p[h] for p in t[1])/3) for h in range(3))),[]).append((t,n,w))
for m,L_ in A0.items():
    for t,n,w in L_:
        c=tuple(round(sum(p[h] for p in t[1])/3) for h in range(3));best=None
        for dx in(0,-1,1):
            for dy in(0,-1,1):
                for dz in(0,-1,1):
                    for T,M,W in near.get((m,(c[0]+dx,c[1]+dy,c[2]+dz)),()):
                        for r in range(3):
                            e=max(abs(T[1][(k+r)%3][h]-t[1][k][h]) for k in range(3) for h in range(3))
                            if e<.01:
                                q=(max(abs(T[2][(k+r)%3][h]-t[2][k][h]) for k in range(3) for h in(0,1)),max(abs(M[(k+r)%3][h]-n[k][h]) for k in range(3) for h in range(3)),max(abs(W[(k+r)%3][h]-w[k][h]) for k in range(3) for h in(0,1)))
                                if best is None or sum(q)<sum(best[1:]):best=(e,*q)
            if best:break
        if best is None:bad+=1
        else:
            for k_,v in zip(mx,best):mx[k_]=max(mx[k_],v)
print('STAGED render',len(pre),'->',len(back),'slots',n0,'->',len(sl),'old triangles missing',bad,'largest differences',mx,flush=True)
assert bad==0;assert u.EditorAssetLibrary.save_loaded_asset(a,only_if_is_dirty=False);print('STAGE DONE',flush=True)
