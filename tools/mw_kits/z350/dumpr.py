import os,json
from pathlib import Path
root=Path(os.environ['VIPER_WORK']);os.environ['DIABLO_KIT_WORK']=str(root)
s=(root/'inspect_diablo.py').read_text();exec(s[:s.index('def main():')])
s=(root/'apply_seams.py').read_text();exec(s[s.index('edit='):s.index('donors={}')])
base='/Game/Cars/Models/MW_350Z/'
for f in [root/'ueold/Content/Cars/Models/MW_350Z/Body.uasset']:
    n=f.stem
    if not(n=='Body' or n.startswith(('Aero_','Door_'))):continue
    a=u.load_asset(base+n);dm=extract(a,0,u.GeometryScriptLODType.RENDER_DATA);c=capture(dm);g=resolve(Q,'gettrianglenormals')
    N={i:[xyz(v) for v in seq(g(dm,i)) if isinstance(v,u.Vector)] for i in c}
    (root/'raw'/(n+'_render.json')).write_text(json.dumps({'materials':materials(a),'triangles':c,'normals':N}));print('DUMP',n,len(c),flush=True)
print('DUMP DONE')
