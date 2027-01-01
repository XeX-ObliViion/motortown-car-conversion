import os,json
from pathlib import Path
root=Path(os.environ['VIPER_WORK']);os.environ['DIABLO_KIT_WORK']=str(root)
s=(root/'inspect_diablo.py').read_text();exec(s[:s.index('def main():')])
s=(root/'apply_seams.py').read_text();exec(s[s.index('edit='):s.index('donors={}')])
base='/Game/Cars/Parts/Wheels/'
for f in sorted((root/'ue/Content/Cars/Parts/Wheels').glob('MW_997TT_[LR].uasset')):
    n=f.stem
    n=n
    a=u.load_asset(base+n);dm=extract(a,0,u.GeometryScriptLODType.SOURCE_MODEL);c=capture(dm);g=resolve(Q,'gettrianglenormals')
    N={i:[xyz(v) for v in seq(g(dm,i)) if isinstance(v,u.Vector)] for i in c}
    (root/'wh/raw'/(n+'.json')).write_text(json.dumps({'materials':materials(a),'triangles':c,'normals':N}));print('DUMP',n,len(c),flush=True)
print('DUMP DONE')
