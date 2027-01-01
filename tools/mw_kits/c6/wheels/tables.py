"""rear wheel part MW_CORVETTE_2 (meshes MW_CORVETTE_REAR_L/R) -> parts row, vehicle row, blueprint rear track, showroom car.
Row key = MW_CORVETTE + name number, so the showroom map only needs two numbers changed and no new name."""
import sys,json,copy,struct,re,shutil,subprocess;from pathlib import Path
sys.path.insert(0,str(Path.home()/'mt-work/viper_1230/eng'));from ej import *
S=Path('wh/common/MotorTown/Content/ReservedRegistration/Slots/Slot25');O=Path('wh/out');HF,HY,RX=80.2,80.5,-138.;K='MW_CORVETTE_2'
def fj(d,o):
    o=Path(o).resolve();o.parent.mkdir(parents=True,exist_ok=True);t=Path('wh/t.json').resolve();json.dump(d,open(t,'w',encoding='utf-8'));subprocess.run([str(gui),'fromjson',str(t),str(o),'MT721Dec'],cwd=gui.parent,check=True,timeout=120)
F=lambda r:{q['Name']:q for q in r['Value']};T=lambda d:d['Exports'][0]['Table']['Data']
SL=O/'common/MotorTown/Content/ReservedRegistration/Slots/Slot25'
# parts
d=json.load(open('wh/p25.json',encoding='utf-8-sig'));R=T(d);src=next(r for r in R if r['Name']=='MW_CORVETTE');assert not any(r['Name']==K for r in R)
n=copy.deepcopy(src);n['Name']=K;I=d['Imports'];ix={}
pk=next(x for x in I if x['ObjectName']=='/Game/Cars/Parts/Wheels/MW_CORVETTE_L');ms=next(x for x in I if x['ObjectName']=='MW_CORVETTE_L')
for s in 'LR':
    m='MW_CORVETTE_REAR_'+s;a=copy.deepcopy(pk);a['ObjectName']='/Game/Cars/Parts/Wheels/'+m;I.append(a);b=copy.deepcopy(ms);b['ObjectName']=m;b['OuterIndex']=-len(I);I.append(b);ix[s]=-len(I);d['NameMap']+=[a['ObjectName'],m]
f=F(n);f['Name']['Value']='MW_CORVETTE_REAR_WheelName';print('display',f['Name'].get('CultureInvariantString'));f['Name']['CultureInvariantString']+=' (rear)'
if 'MW_CORVETTE_WheelName' in d['NameMap']:d['NameMap'].append('MW_CORVETTE_REAR_WheelName')
w={q['Name']:q for q in f['Wheel']['Value']};print({q:w[q]['Value'] for q in w if 'Mesh' in q});w['LeftWheelMesh']['Value']=ix['L'];w['RightWheelMesh']['Value']=ix['R']
R.insert(R.index(src)+1,n);fj(d,SL/'DT_VehicleParts.uasset')
# vehicle
d=json.load(open('wh/v25.json',encoding='utf-8-sig'));r=next(r for r in T(d) if r['Name']=='MW_CORVETTE');c=0
for a,b in F(r)['Parts']['Value']:
    if a['Value'] in('EMTVehiclePartSlot::Wheel2','EMTVehiclePartSlot::Wheel3'):b['Value']=K;c+=1
assert c==2;fj(d,SL/'DT_Vehicles.uasset')
# blueprint
B='MotorTown/Content/Cars/Models/MW_CORVETTE/MW_CORVETTE.uasset';d=json.load(open('wh/bp.json',encoding='utf-8-sig'));c=0
for e in d['Exports']:
    if e['ObjectName'] in('Wheel0','Wheel1','Wheel2','Wheel3'):
        v=next(q for q in e['Data'] if q['Name']=='RelativeLocation')['Value'][0]['Value'];h=HF if v['X']>0 else HY;v['Y']=h if v['Y']>0 else -h;c+=1
        if v['X']<0:v['X']=RX
assert c==4;fj(d,O/'car'/B)
# read back: nothing else may differ
def df(x,y,p=''):
    if type(x)!=type(y):yield p,x,y
    elif isinstance(x,dict):
        for k in x.keys()|y.keys():yield from df(x.get(k),y.get(k),p+'/'+k)
    elif isinstance(x,list):
        if len(x)!=len(y):yield p,len(x),len(y)
        for i,(a,b) in enumerate(zip(x,y)):yield from df(a,b,p+'/'+str(i))
    elif x!=y:yield p,x,y
a=tj(SL/'DT_VehicleParts.uasset','wh/r1.json');A={r['Name']:r for r in T(a)};o=json.load(open('wh/p25.json',encoding='utf-8-sig'));Q={r['Name']:r for r in T(o)}
print('parts',len(Q),len(A),'new',set(A)-set(Q),'changed',[k for k in Q if Q[k]!=A.get(k)]);g=F(A[K]);w={q['Name']:q['Value'] for q in g['Wheel']['Value']};print(g['Name']['CultureInvariantString'],[a['Imports'][-w[q]-1]['ObjectName'] for q in('LeftWheelMesh','RightWheelMesh')])
a=tj(SL/'DT_Vehicles.uasset','wh/r2.json');o=json.load(open('wh/v25.json',encoding='utf-8-sig'));print('vehicles',[(x['Name'],[z[1:] for z in df(x,y)]) for x,y in zip(T(o),T(a)) if x!=y],len(T(o)),len(T(a)))
a=tj(O/'car'/B,'wh/r3.json');o=json.load(open('wh/bp.json',encoding='utf-8-sig'));print('bp',list(df(o,a))[:8],(Path('files')/B).stat().st_size,(O/'car'/B).stat().st_size)
