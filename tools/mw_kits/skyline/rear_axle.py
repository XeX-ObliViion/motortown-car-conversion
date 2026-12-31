"""rear wheels onto the car's own axle: x -136.6 -> -133.3"""
import subprocess,json
from pathlib import Path
gui=Path.home()/'tools/uassetgui/UAssetGUI.exe';r=Path.home()/'mt-work/skyline_1230';rel='MotorTown/Content/Cars/Models/MW_SKYLINE/MW_SKYLINE'
def js(a,o):subprocess.run([str(gui),'tojson',str(a),str(o),'VER_UE5_5','MT721Dec'],cwd=gui.parent,check=True,timeout=60);return json.load(open(o,encoding='utf-8-sig'))
src=r/'files'/(rel+'.uasset');d=js(src,r/'bp/bp0.json');n=0
for e in d['Exports']:
    if e['ObjectName'] in('Wheel2','Wheel3'):
        for q in e['Data']:
            if q['Name']=='RelativeLocation':
                v=q['Value'][0]['Value'];assert abs(float(v['X'])+136.6)<.2,v['X'];v['X']=-133.3;n+=1
assert n==2,n
json.dump(d,open(r/'bp/bp1.json','w'));o=r/'extra'/(rel+'.uasset');o.parent.mkdir(parents=True,exist_ok=True)
subprocess.run([str(gui),'fromjson',str(r/'bp/bp1.json'),str(o),'MT721Dec'],cwd=gui.parent,check=True,timeout=60)
b=js(o,r/'bp/bp2.json');a=js(src,r/'bp/bp0.json')
def diff(a,c,p=''):
    if type(a)!=type(c):return [(p,a,c)]
    if isinstance(a,dict):return [x for k in a.keys()|c.keys() for x in diff(a.get(k),c.get(k),p+'/'+k)]
    if isinstance(a,list):return [(p,len(a),len(c))] if len(a)!=len(c) else [x for i,(m,k) in enumerate(zip(a,c)) for x in diff(m,k,p+'/%d'%i)]
    return [] if a==c else [(p,a,c)]
D=diff(a,b);print('differences',len(D),D[:6]);print([(x.name,x.stat().st_size,(r/'files'/rel).with_suffix(x.suffix).stat().st_size) for x in o.parent.iterdir()])
