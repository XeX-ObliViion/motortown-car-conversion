"""Free Buildings v5. Use with FreeDepots for depots and large garages. Run on v2 only."""
from pathlib import Path
import subprocess, copy, json, sys, hashlib
home=Path.home()
repak=home/'tools/repak/bin/repak.exe'
uag=home/'tools/uassetgui/UAssetGUI.exe'
pak='ZZZZZ_FreeBuildings_P.pak'
asset=Path('MotorTown/Content/DataAsset/Buildings/Buildings_Houses.uasset')
def run(*args):
    subprocess.run(list(map(str,args)),check=True,cwd=uag.parent,timeout=90)
def read(root,out):
    run(uag,'tojson',root/asset,out,'VER_UE5_5','MotorTown')
    return json.loads(out.read_text(encoding='utf-8-sig'))
def prop(row,key):
    return next(v for v in row['Value'] if v['Name']==key)['Value']
def rows(d):
    return d['Exports'][0]['Table']['Data']
def build(platform,src,work):
    work.mkdir(parents=True,exist_ok=False)
    stage=work/'stage'
    run(repak,'unpack','-q','-o',stage,src)
    files={str(p.relative_to(stage)) for p in stage.rglob('*') if p.is_file()}
    assert files=={str(asset),str(asset.with_suffix('.uexp'))}
    data=read(stage,work/'original.json')
    found=[]
    for row in rows(data):
        key=row['Name']
        if key not in ('Depot_01','Depot_02','LargeGarage_01'): continue
        finished = 'Garage_01' if key == 'LargeGarage_01' else key
        initial = 'Garage_01_Construction_C' if key == 'LargeGarage_01' else 'Depot_01_Construction_C'
        steps=prop(row,'Steps')
        assert len(steps)==2 and not any(prop(x,'Materials') for x in steps)
        def actor(step): return prop(step,'ActorClass')['AssetPath']
        assert actor(steps[0])['AssetName']==initial
        assert actor(steps[1])['AssetName']==finished+'_C'
        assert actor(steps[1])['PackageName'].endswith('/'+finished)
        # Copy all finished fields while retaining the step's serialized array identity.
        steps[0]['Value']=copy.deepcopy(steps[1]['Value'])
        found.append(key)
    assert sorted(found)==['Depot_01','Depot_02','LargeGarage_01']
    edited=work/'patched.json'
    edited.write_text(json.dumps(data),encoding='utf-8')
    run(uag,'fromjson',edited,stage/asset,'MotorTown')
    run(repak,'pack','--version','V11',stage,work/pak)
    run(repak,'unpack','-q','-o',work/'verify',work/pak)
    checked=read(work/'verify',work/'readback.json')
    assert rows(data)==rows(checked), 'round-trip changed rows'
    print(platform,len(rows(data)),'rows verified, both stages use finished actors for depots and large garage',hashlib.sha256((work/pak).read_bytes()).hexdigest())
if __name__=='__main__':
    build(sys.argv[1],Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve())
