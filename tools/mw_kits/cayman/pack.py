"""Swap the cooked Diablo kit meshes (and Body) into a copy of the installed pak; everything else must stay byte-identical.  pack.py [extra relative files...]"""
import hashlib,json,shutil,subprocess,sys
from pathlib import Path
r=Path(__file__).parent;rp=Path.home()/'tools/repak/bin/repak.exe';gui=Path.home()/'tools/uassetgui/UAssetGUI.exe'
rel=Path('MotorTown/Content/Cars/Models/MW_CAYMAN');cf=r/'ue/Saved/Cooked/Windows'/rel
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
tree=lambda p:{x.relative_to(p).as_posix():sha(x) for x in p.rglob('*') if x.is_file()}
proof=json.loads((r/'stage_receipt.json').read_text());before=tree(r/'files');assert len(before)==526
new=r/'newfiles';shutil.rmtree(new,ignore_errors=True);shutil.copytree(r/'files',new)
allowed=set();(r/'chk').mkdir(exist_ok=True)
for name,pr in proof.items():
    rel=Path('MotorTown/Content/Cars/Parts/Wheels' if name.startswith('MW_CAYMAN_') else 'MotorTown/Content/Cars/Models/MW_CAYMAN');cf=r/'ue/Saved/Cooked/Windows'/rel
    j=r/'chk'/(name+'.json');subprocess.run([gui,'tojson',cf/(name+'.uasset'),j,'VER_UE5_5','MT721Dec'],cwd=gui.parent,timeout=60,check=True)
    d=json.loads(j.read_text(encoding='utf-8-sig'));row=next(x for e in d['Exports'] if e['ObjectName']==name for x in e['Data'] if x['Name']=='StaticMaterials')
    got=[]
    for m in row['Value']:
        v={t['Name']:t['Value'] for t in m['Value']};got.append((v['MaterialSlotName'],d['Imports'][-v['MaterialInterface']-1]['ObjectName']))
    assert got==[(s,p.split('.')[-1]) for s,p in pr['slots']],(name,got)
    assert not any((cf/(name+s)).exists() for s in('.ubulk','.uptnl')),name
    for s in('.uasset','.uexp'):shutil.copy2(cf/(name+s),new/rel/(name+s));allowed.add((rel/(name+s)).as_posix())
M='MotorTown/Content/Cars/Models/MW_CAYMAN/'      # kit art + see-through badges
for a in [M+'MI_CAYMAN_BADGING']+[M+p+n for n in('MISCN','MESH','GRILLE') for p in('MI_CAYMAN_','Textures/T_CAYMAN_')]:
    assert not (r/'ue/Saved/Cooked/Windows'/(a+'.ubulk')).exists(),a
    for e in('.uasset','.uexp'):shutil.copy2(r/'ue/Saved/Cooked/Windows'/(a+e),new/(a+e));allowed.add(a+e)
extra=[Path(a) for a in sys.argv[1:]]
for a in extra:
    (new/a).parent.mkdir(parents=True,exist_ok=True);shutil.copy2(r/'extra'/a,new/a);allowed.add(a.as_posix())
out=r/'MW_CAYMAN_P.pak';subprocess.run([rp,'pack','-q','--version','V11',new,out],check=True)
shutil.rmtree(r/'reopen',ignore_errors=True);subprocess.run([rp,'unpack','-q','-o',r/'reopen',out],check=True);after=tree(r/'reopen')
ch={k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)};assert ch<=allowed and set(before)<=set(after),sorted(ch-allowed)
print('entries',len(after),'changed',len(ch),'expected',len(allowed),'not changed',sorted(allowed-ch));print('sha',sha(out),out.stat().st_size)
