"""Append only the NSX-R bay to an exactly pinned installed dealership map."""
from pathlib import Path
import argparse, hashlib, json, math, re, subprocess, tempfile

root=Path(__file__).resolve().parent
work=root.parents[2]
src=Path("D:/SteamLibrary/steamapps/common/Motor Town/MotorTown/Content/Paks/PS_Dealers_P.pak")
rep=Path.home()/"tools/repak/bin/repak.exe"
mp=Path.home()/"tools/mappatch-bin/mappatch.exe"
mapping=Path.home()/'AppData/Local/UAssetGUI/Mappings/MT721Dec.usmap'
path=Path("MotorTown/Content/Maps/Jeju/Jeju_World.umap")
CAR="AC_EVOGTR"
SPOT=CAR+"_DealerSpot_v1"
XYZ=(387816,1130378,-19100)
YAW=180
TEMPLATE="Seo-Gui-Po-PremiumDealership_1"
EXPECTED_R32="AC_FORDGT_DealerSpot_v1"
NEIGHBOR="AC_FORDGT_DealerSpot_v1"
ACTOR_RE="^(MTDealerVehicleSpawnPoint|CarDealershipMapIconActor)$"

def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def run(*a,to=None):
    q=subprocess.run([str(v) for v in a],check=True,capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=240)
    if to:to.write_text(q.stdout,encoding="utf-8")
    return q.stdout

def records(dump):
    return {m[0].splitlines()[0].split()[1]: m[0].splitlines()[1:]
            for m in re.finditer(r"(?m)^#\d+ \S+ [\s\S]*?(?=^#\d+ |\Z)",dump)}

def xyz(lines):
    for l in lines:
        m=re.search(r"RelativeLocation=\((-?\d+),(-?\d+),(-?\d+)\)",l)
        if m:return tuple(map(int,m.groups()))
    return None

def main():
    p=argparse.ArgumentParser()
    p.add_argument("registration",type=Path,help="verified.json from NSX scratch registration")
    args=p.parse_args()
    parts=json.loads(args.registration.read_text())
    assert parts['Engine']==CAR+'_VR38' and parts['Turbocharger']=='EVOGTRTwins' and parts['Wheel2']==parts['Wheel3']==CAR+'_REAR'
    assert all(re.fullmatch(r"[A-Za-z0-9_.-]+",v) for v in [*parts,*parts.values()])
    line="  ".join([TEMPLATE,SPOT,CAR,*map(str,(*XYZ,YAW)),",".join(f"{k}={v}" for k,v in parts.items())])
    stage=Path(tempfile.mkdtemp(prefix="bay-",dir=root))
    (stage/"spot.txt").write_text(line+"\n",encoding="utf-8")
    baseline=sha(src)
    members=run(rep,"list",src).splitlines()
    assert set(members)=={path.as_posix(),path.with_suffix(".uexp").as_posix()},members
    source=stage/"source"
    run(rep,"unpack","-q","-o",source,src)
    target=stage/"payload"
    target_path=target/path
    target_path.parent.mkdir(parents=True,exist_ok=True)
    before=run(mp,"dump",source/path,mapping,ACTOR_RE,to=stage/"before.txt")
    old=records(before)
    assert TEMPLATE in old and EXPECTED_R32 in old and NEIGHBOR in old and SPOT not in old
    assert "VehicleKey=name:AC_FORDGT" in "\n".join(old[EXPECTED_R32])
    existing={name:xyz(ls) for name,ls in old.items() if xyz(ls)}
    near=sorted((math.dist(XYZ,v),k) for k,v in existing.items())
    assert near[0]==(600.0,NEIGHBOR),near[:4]
    old_n=int(next(l for l in before.splitlines() if l.startswith("level actors:")).split(":",1)[1])
    run(mp,"clone",source/path,mapping,target_path,stage/"spot.txt",to=stage/"clone.txt")
    after=run(mp,"dump",target_path,mapping,ACTOR_RE,to=stage/"after.txt")
    new=records(after)
    assert set(new)-set(old)=={SPOT} and set(new)>set(old)
    assert all(new[k]==old[k] for k in old),[k for k in old if new[k]!=old[k]][:8]
    assert f"level actors: {old_n+1}" in after
    assert xyz(new[SPOT])==XYZ and "VehicleKey=name:"+CAR in "\n".join(new[SPOT])
    print(run('py','-3.13',root/'cmp.py'))
    pak=stage/"PS_Dealers_P.pak"
    run(rep,"pack","-q","--version","V11","-m","../../../",target,pak)
    assert set(run(rep,"list",pak).splitlines())==set(members)
    check=stage/"check"
    run(rep,"unpack","-q","-o",check,pak)
    assert all(sha(check/i)==sha(target/i) for i in members)
    assert sha(src)==baseline, "Live dealer file changed during staging. Rebase before installing."
    manifest={"candidate":str(pak),"live_source_sha256":baseline,"candidate_sha256":sha(pak),
              "spot":SPOT,"position":XYZ,"yaw":YAW,"parts":parts,"minimum_distance_cm":near[0][0],
              "unchanged_existing_dealers_and_map_icons":len(old),"preserved":EXPECTED_R32}
    (stage/"verified.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    (root/"latest.txt").write_text(str(stage),encoding="utf-8")
    print("STAGED",pak,manifest)

if __name__=="__main__":main()
