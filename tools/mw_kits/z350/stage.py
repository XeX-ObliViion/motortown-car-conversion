"""Unreal commandlet: rebuild Diablo kit meshes from <name>.new.json + .new_norm.json in in/, add Body_pillar_fill.json to Body.
env DIABLO_KIT_WORK = this folder. UV1 (decal projection) is refitted from the asset's own mesh."""
import os,json
from pathlib import Path
root=Path(os.environ['VIPER_WORK'])
src=root
exec((s:=(src/'inspect_diablo.py').read_text().replace('MW_DIABLOSV','MW_350Z'))[:s.index('def main():')])
s=(src/'apply_seams.py').read_text().replace('MW_DIABLOSV','MW_350Z');exec(s[s.index('edit='):s.index('donors={}')])
def solve(A,b):
    n=len(b);A=[r[:]+[v] for r,v in zip(A,b)]
    for i in range(n):
        p=max(range(i,n),key=lambda k:abs(A[k][i]));A[i],A[p]=A[p],A[i];assert abs(A[i][i])>1e-9
        for k in range(n):
            if k!=i:
                f=A[k][i]/A[i][i];A[k]=[x-f*y for x,y in zip(A[k],A[i])]
    return [A[i][n]/A[i][i] for i in range(n)]
def fit(dm,cap):
    P=[];U=[]
    for i,(m,p,_) in cap.items():P+=p;U+=uvs(dm,1,i)
    R=[(*p,1.) for p in P]
    N=[[sum(r[a]*r[b] for r in R) for b in range(4)] for a in range(4)]
    C=[solve(N,[sum(r[a]*w[k] for r,w in zip(R,U)) for a in range(4)]) for k in(0,1)]
    err=max(abs(sum(c*x for c,x in zip(C[k],r))-w[k]) for r,w in zip(R,U) for k in(0,1))
    return C,err
out={}
def store(a,dm,name,want,replace):
    o=u.GeometryScriptCopyMeshToAssetOptions()
    o.set_editor_property('replace_materials',False);o.set_editor_property('use_original_vertex_order',True);o.set_editor_property('enable_recompute_tangents',True)
    r=A.copy_mesh_to_static_mesh(dm,a,o,u.GeometryScriptMeshWriteLOD(),False);assert 'SUCCESS' in str(r).upper(),(name,r)
    back=capture(extract(a,0,u.GeometryScriptLODType.SOURCE_MODEL))
    assert len(back)==want,(name,len(back),want)
    bs=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
    assert u.EditorAssetLibrary.save_loaded_asset(a,only_if_is_dirty=False)
    return back
def buffers(dm,J,N,C,remap):
    rec={}
    for i,(m,p,uv) in J['triangles'].items():rec.setdefault(remap[m],[]).append((p,uv,N[i] if N else None))
    for m,rows in sorted(rec.items()):
        pos,nor,u0,u1,T=[],[],[],[],[]
        for p,uv,n in rows:
            k=len(pos)
            if n is None:
                a,b,c=p;V=[c[i]-a[i] for i in range(3)];W=[b[i]-a[i] for i in range(3)]
                q=(V[1]*W[2]-V[2]*W[1],V[2]*W[0]-V[0]*W[2],V[0]*W[1]-V[1]*W[0]);l=sum(x*x for x in q)**.5;n=[[x/l for x in q]]*3
            for a,b,c in zip(p,uv,n):
                pos.append(u.Vector(*a));nor.append(u.Vector(*c));u0.append(u.Vector2D(*b));u1.append(u.Vector2D(*(sum(c_*x for c_,x in zip(C[h],(*a,1.))) for h in(0,1))))
            T.append(u.IntVector(k,k+1,k+2))
        b=u.GeometryScriptSimpleMeshBuffers()
        for k,v in(('vertices',pos),('normals',nor),('triangles',T),('uv0',u0),('uv1',u1)):prop(b,k,v)
        edit.append_buffers_to_mesh(dm,b,m)
_b=u.load_asset(base+'Body');_d=extract(_b,0,u.GeometryScriptLODType.SOURCE_MODEL);CB,_e=fit(_d,capture(_d));assert _e<1e-3
for f in sorted((root/'in').glob('*.new.json')):
    name=f.name[:-len('.new.json')];
    wh=name.startswith('MW_350Z_');a=u.load_asset(('/Game/Cars/Parts/Wheels/' if wh else base)+name);assert a,name
    J=json.loads(f.read_text());nf=root/'in'/(name+'.new_norm.json')
    old=extract(a,0,u.GeometryScriptLODType.SOURCE_MODEL);pre=capture(old)
    if nf.exists():N=json.loads(nf.read_text())
    else:      # triangles kept from the source mesh: same ids, reuse its own normals
        slots0=materials(a)
        near=lambda p,q:max(abs(x-y) for x,y in zip(p,q))<.02
        at={}
        for i,(m,p,_) in pre.items():at.setdefault(slots0[m][0],[]).append((i,p))
        N={}
        for i,t in J['triangles'].items():
            hit=next(((k,r) for k,p in at[J['materials'][t[0]][0]] for r in range(3) if all(near(p[(c+r)%3],t[1][c]) for c in range(3))),None)
            assert hit,(name,i)
            n=[xyz(v) for v in seq(resolve(Q,'gettrianglenormals')(old,hit[0])) if isinstance(v,u.Vector)];N[i]=[n[(c+hit[1])%3] for c in range(3)]
    C,err=fit(old,pre) if wh else (CB,_e);slots=materials(a)
    # exactly one live slot per name: the first slot of that name carries the material
    remap={};L_=list(a.static_materials);miss=[];assert len({tuple(x) for x in J['materials']})==len(J['materials']),name
    for i,(s_,p_) in enumerate(J['materials']):
        k=next((k for k,v in enumerate(slots) if v[0]==s_ and v[1].split('.')[0]==p_.split('.')[0]),None)
        if k is None:k=next((k for k,v in enumerate(slots) if v[0]==s_),None)
        if k is None or slots[k][1].split('.')[0]!=p_.split('.')[0]:
            mi=u.load_asset(p_.split('.')[0]);assert mi,p_
            sm=u.StaticMaterial(material_interface=mi,material_slot_name=s_);miss.append([s_,p_])
            if k is None:k=len(L_);L_.append(sm)
            else:L_[k]=sm
        remap[i]=k
    if miss:a.set_editor_property('static_materials',L_);slots=materials(a)
    dm=u.DynamicMesh();nch=resolve(Q,'getnumuvsets')(old)
    setuv=next(getattr(getattr(u,k),'set_num_uv_sets') for k in dir(u) if k.startswith('GeometryScript') and hasattr(getattr(u,k),'set_num_uv_sets'))
    setuv(dm,nch);buffers(dm,J,N,C,remap)
    back=store(a,dm,name,len(J['triangles']),True)
    if name in('Door_L','Door_R'):   # doors live in the shells: a query-only box keeps "enter car" working (simple AND complex traces)
        bs=a.get_editor_property('body_setup');g=bs.get_editor_property('agg_geom');y=79.5*(-1 if name=='Door_L' else 1)
        g.import_text('(BoxElems=((Center=(X=0,Y=%g,Z=59),X=138,Y=35,Z=88,CollisionEnabled=QueryOnly)))'%y)
        bs.set_editor_property('agg_geom',g);bs.set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX)
        assert u.EditorAssetLibrary.save_loaded_asset(a,False);print('DOORBOX',name,bs.get_editor_property('agg_geom').export_text()[:300],flush=True)
    out[name]={'before':len(pre),'after':len(back),'uv_sets':nch,'uv1_fit_error':err,'slots':slots,'added_slots':miss};print('STAGED',name,json.dumps(out[name]),flush=True)
(root/'stage_receipt.json').write_text(json.dumps(out,indent=1));print('STAGE DONE',flush=True)
