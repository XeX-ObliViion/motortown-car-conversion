"""rear wheels to the middle of the rear arch: X -103.8 -> -107.0 in the car blueprint, nothing else"""
import json,subprocess,shutil
from pathlib import Path
gui=Path.home()/'tools/uassetgui/UAssetGUI.exe';r=Path(__file__).resolve().parent;rel='MotorTown/Content/Cars/Models/MW_993RWB/MW_993RWB'
def tojson(a,j):subprocess.run([str(gui),'tojson',str(a),str(j),'VER_UE5_5','MT721Dec'],cwd=gui.parent,timeout=90,check=True);return json.load(open(j,encoding='utf-8-sig'))
def back(d,o):
    j=r/'chk/_t.json';j.write_text(json.dumps(d),encoding='utf-8');o.parent.mkdir(parents=True,exist_ok=True);subprocess.run([str(gui),'fromjson',str(j),str(o),'MT721Dec'],cwd=gui.parent,timeout=90,check=True)
src=r/'files'/(rel+'.uasset');d=tojson(src,r/'chk/bp.json')
back(d,r/'chk/rt/MW_993RWB.uasset')
for s in('.uasset','.uexp'):assert (r/('chk/rt/MW_993RWB'+s)).read_bytes()==(r/'files'/(rel+s)).read_bytes(),'round trip'+s
n=0
def walk(o):
    global n
    if isinstance(o,dict):
        if 'X' in o and 'Y' in o and abs(float(o['X'])+103.8)<1e-3 and abs(abs(float(o['Y']))-80.3)<1e-2:o['X']=-107.0;n+=1
        for v in o.values():walk(v)
    elif isinstance(o,list):
        for v in o:walk(v)
for e in d['Exports']:
    if e['ObjectName'] in('Wheel2','Wheel3'):walk(e['Data'])
assert n==2,n
out=r/'extra'/(rel+'.uasset');back(d,out)
a=(r/'files'/(rel+'.uexp')).read_bytes();b=out.with_suffix('.uexp').read_bytes();assert len(a)==len(b) and src.read_bytes()==out.read_bytes()
print('wheels moved',n,'uexp bytes changed',sum(x!=y for x,y in zip(a,b)))
