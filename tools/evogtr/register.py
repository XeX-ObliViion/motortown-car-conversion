"""Evo GTR: blueprint, own engine/gearbox/turbo/final drive/wing/chute rows (Slot23) and the car pak. Nothing is installed."""
import copy,importlib.util,json,shutil,struct,subprocess,hashlib,sys
from pathlib import Path
H=Path.home();W=H/'mt-work';HERE=W/'evogtr_0101/game/b';G=HERE.parent;CAR='AC_EVOGTR';C=Path('MotorTown/Content')
im=importlib.util.spec_from_file_location('r32',W/'r32_drag_1219/registration/build_registration.py');u=importlib.util.module_from_spec(im);im.loader.exec_module(u)
NEW=W/'upd1231/new/MotorTown/Content';MAPF=H/'AppData/Local/UAssetGUI/Mappings/MT721Dec.usmap'
u.MAP=MAPF;u.STOCK=NEW;u.TEMPLATE=G/'mt/MotorTown/Content';u.DST='ReservedRegistration/Slots/Slot23/';u.CAR=CAR
def read(p,out):   # current game files first, More Tuning's for its engine and sound
    p=Path(p)
    if not p.exists() and p.is_relative_to(NEW):p=u.TEMPLATE/p.relative_to(NEW)
    u.run(u.BRIDGE,'read',MAPF,p,out);return u.load(out)
u.bridge_read=read;m=u.tools();prop=u.property_item;ROWS=u.table
f32=lambda x:struct.unpack('<f',struct.pack('<f',x))[0]
def names(t,*a):t['NameMap']=list(dict.fromkeys([*t['NameMap'],*a]))
def keyrow(r,key,title):
    r=copy.deepcopy(r);r['Name']=key;m.text_literal(prop(r['Value'],'Name'),key+'_Name',title)
    prop(r['Value'],'VehicleKeys')['Value']=[{'$type':'UAssetAPI.PropertyTypes.Objects.NamePropertyData, UAssetAPI','Name':'0','ArrayIndex':0,'IsZero':False,'PropertyTagFlags':'None','PropertyTagExtensions':'NoExtension','Value':CAR}]
    return r
def merge(pt,src,rows):
    cache={}
    for r in rows:m.remap_imports(r,src['Imports'],pt,cache);ROWS(pt).append(r)
    names(pt,*src['NameMap'],CAR,*(r['Name'] for r in rows))
FW=G/'fw/MotorTown/Content/DataAsset';(HERE/'fw').mkdir(exist_ok=True);u.HERE=HERE/'fw'
for a_,b_ in(('Vehicles','Vehicles/Vehicles'),('VehicleParts','VehicleParts/VehicleParts')):read(FW/(b_+'.uasset'),HERE/'fw'/(a_+'.json'))
try:u.check_framework()
except AssertionError as e:      # a rebuild: only this car's own installed pak may hold the slot
    if e.args!=(('Slot29 already in use',['AC_EVOGTR_P.pak']),):raise
s=u.load(H/'OneDrive/Documents/claude/ps2motortown/cars/ac_evogtr.json')
st=HERE/'stage';shutil.rmtree(st,ignore_errors=True);pay=st/'payload';wk=st/'work';gen=st/'gen';wk.mkdir(parents=True)
m.clone_blueprint(s,str(wk),str(pay))
vp,_,_=m.make_table([s],str(wk),str(gen));pp,_,_=m.make_wheel_table([s],str(wk),str(gen))
# engine, curve, cue and gearbox assets were written next to the wheel table: everything but the table ships
src=gen/C/'Cars';shutil.copytree(src,pay/C/'Cars',dirs_exist_ok=True)
v=read(vp,wk/'v.json');p=read(pp,wk/'p.json')
ap,_,_=m.make_aero_table([s],str(wk),str(gen));a=read(ap,wk/'a.json')
for r in ROWS(a):prop(r['Value'],'BodyMaterialNames')['Value']=[];prop(r['Value'],'DecalableMaterialSlotNames')['Value']=[];prop(r['Value'],'ColorSlots')['Value']=[]
merge(p,a,ROWS(a))
fd=read(NEW/'DataAsset/VehicleParts/FinalDriveRatio.uasset',wk/'fd.json');r=keyrow(next(x for x in ROWS(fd) if x['Name']=='103'),CAR+'_FD','3.31 Final Drive (Evo GTR)');prop(r['Value'],'FinalDriveRatio')['Value']=f32(3.31);merge(p,fd,[r])
tb=read(G/'common/MotorTown/Content/ReservedRegistration/Slots/Slot28/DT_VehicleParts.uasset',wk/'tb.json');t=s['turbo_row'];r=keyrow(next(x for x in ROWS(tb) if x['Name']=='MWGTRTwins'),t['row'],t['display_name']);prop(r['Value'],'Cost')['Value']=32000
# big twins: little help off boost (also keeps the idle calm), full 3.4 on boost
want=m.psi_turbo(t['psi'])['Turbocharger'];want['BaseTorqueMultiplier']=1.7;assert want['TorqueMultiplier']==t['torque_multiplier'];n=0
for fuel in prop(r['Value'],'Turbocharger')['Value']:
    if isinstance(fuel.get('Value'),list):
        for q in fuel['Value']:
            if q['Name'] in want:q['Value']=f32(want[q['Name']]);n+=1
assert n==14,n
merge(p,tb,[r])
for name,doc,old in(('DT_Vehicles',v,'DataAsset/Vehicles/Vehicles_ProStreet'),('DT_VehicleParts',p,'DataAsset/VehicleParts/Wheels_ProStreet')):
    u.rename_table(doc,u.DST+name,old);out=pay/C/(u.DST+name+'.uasset');u.bridge_write(doc,wk/(name+'_w.json'),out);ck=read(out,wk/(name+'.json'))
    assert [x['Name'] for x in ROWS(ck)]==[x['Name'] for x in ROWS(doc)] and ck['Imports']==doc['Imports'] and ck['Exports'][0]['ObjectName']==name
# engine: idle calm with and without the turbo
ep=pay/C/f'Cars/Parts/Engine/{CAR}_VR38.uasset';e=read(ep,wk/'e.json');q=prop(e['Exports'][0]['Data'],'EngineProperty')['Value'];prop(q,'IdleThrottle')['Value']=f32(.0015);u.bridge_write(e,wk/'e_w.json',ep)
e=read(ep,wk/'e.json');q={x['Name']:x['Value'] for x in prop(e['Exports'][0]['Data'],'EngineProperty')['Value']};print('engine',q);print('imports',[i['ObjectName'] for i in e['Imports'] if i['ClassName'] in('SoundCue','CurveFloat')])
cu=s['custom_parts']['engines'][0]['curve']
def at(x):
    for (a0,b0),(a1,b1) in zip(cu,cu[1:]):
        if x<=a1:return b0+(b1-b0)*max(0,x-a0)/(a1-a0)
for mul,lab in((1,'no turbo'),(1.7,'turbo')):print('idle strength',lab,[(rp,round(1000*q['IdleThrottle']*q['MaxTorque']*mul*at(rp/q['MaxRPM'])/(q['FrictionCoulombCoeff']+q['FrictionViscosityCoeff']*rp*.10472),2)) for rp in(600,800,1000,1300,1600)])
pk=max((x*q['MaxRPM']*y*q['MaxTorque']/1e4/7120.909,x*q['MaxRPM']) for x,y in cu if x<=1);print('peak hp without / with turbo',pk,pk[0]*3.4,'Nm',q['MaxTorque']/1e4*3.4)
# sound cue: only our seven loops may be referenced
cp=pay/C/f'Cars/Parts/Engine/Sound/{CAR}/SC_{CAR}.uasset';d=read(cp,wk/'cue.json');base=f'/Game/Cars/Parts/Engine/Sound/{CAR}/';mp={'idle':'l1','mid':'l4','high':'l7'};mp.update({base+k:base+x for k,x in list(mp.items())})
def tr(o):
    if isinstance(o,str):return mp.get(o,o)
    if isinstance(o,list):return [tr(x) for x in o]
    if isinstance(o,dict):return {k:tr(x) if k!='NameMap' else x for k,x in o.items()}
    return o
d=tr(d);names(d,*mp.values());u.bridge_write(d,wk/'cue_w.json',cp);d=read(cp,wk/'cue.json');tx=json.dumps(d['Exports'])
used={l for l in('l1','l2','l3','l4','l5','l6','l7') if f'"{base}{l}"' in tx};print('cue loops',sorted(used));assert len(used)==7
# blueprint
bp=pay/C/f'Cars/Models/{CAR}/{CAR}.uasset';d=read(bp,wk/'bp0.json');E=lambda n:next(x for x in d['Exports'] if x['ObjectName']==n)
m.add_skins(d,CAR,['ClearCoat']);cdo=E(f'Default__{CAR}_C')['Data'];b=prop(cdo,'BodyMaterialList')['Value'];assert len(b)==2;b.reverse()
for i,x in enumerate(b):x['Name']=str(i)
bc=prop(cdo,'BodyColors');bc['Value']=bc['Value'][:1];c=[x for x in json.loads(json.dumps(bc))['Value'][0]['Value']];
def paint(o):
    if isinstance(o,dict):
        if 'ColorPropertyData' in o.get('$type','') and isinstance(o.get('Value'),str):print('colour',o['Value']);o['Value']='78, 28, 174'
        for x in o.values():paint(x)
    elif isinstance(o,list):
        for x in o:paint(x)
paint(bc)
def fin(o):
    if isinstance(o,dict):
        if o.get('Name') in('DefaultMetallic','DefaultRoughness'):print('paint',o['Name'],o['Value']);o['Value']=f32(.88 if o['Name']=='DefaultMetallic' else .33);o['IsZero']=False
        for x in o.values():fin(x)
    elif isinstance(o,list):
        for x in o:fin(x)
fin(prop(cdo,'ColorSlots'))
for n,sx in(('Wheel0','_R'),('Wheel1','_L'),('Wheel2','_REAR_R'),('Wheel3','_REAR_L')):prop(E(n)['Data'],'StaticMesh')['Value']=m._imp(d,f'/Game/Cars/Parts/Wheels/{CAR}{sx}','StaticMesh')
# the game's new wiper kit is shaped for the Neo's screen; this body has its own wiper arms
n0=len(cdo);cdo[:]=[x for x in cdo if x['Name']!='WiperDefinition'];assert len(cdo)==n0-1
ds=E('Dashboard')['Data'];prop(ds,'GaugeConfigs')['Value']=[];prop(ds,'MFDParams')['Value']=[]
# no interior mirror on this car: shrink the base car's
sc=copy.deepcopy(next(x for e_ in d['Exports'] for x in e_.get('Data') or [] if x['Name']=='RelativeScale3D'));rm=E('RoomMirror_GEN_VARIABLE')['Data'];assert all(x['Name']!='RelativeScale3D' for x in rm);m.set_vector(sc,(.001,.001,.001));rm.append(sc);names(d,'RelativeScale3D')
u.bridge_write(d,wk/'bp_w.json',bp);ck=read(bp,wk/'bp.json');assert ck['Imports']==d['Imports'] and len(ck['Exports'])==len(d['Exports'])
txt=[i['ObjectName'] for i in ck['Imports'] if i['ClassName']=='StaticMesh'];print('meshes',txt);print('left of the base car',sorted({i['ObjectName'] for i in ck['Imports'] if 'Neo' in str(i['ObjectName']) or 'Micky' in str(i['ObjectName'])}))
# fitted parts exist, and the weight on the scales
allr={}
for f in NEW.glob('DataAsset/VehicleParts/*.uasset'):
    if f.stem!='VehicleParts':
        try:allr.update({r['Name']:r for r in ROWS(read(f,wk/'x.json'))})
        except Exception as ex:print('skip',f.stem,str(ex)[:80])
allr.update({r['Name']:r for r in ROWS(p)});pa={a_['Value'].split('::')[-1]:b_['Value'] for a_,b_ in u.one_property(ROWS(v)[0],'Parts')};print(pa)
assert all(x in allr for x in pa.values()),{x for x in pa.values() if x not in allr}
ms=sum(float(u.one_property(allr[x],'MassKg')) for x in pa.values());print('weight: body',s['blueprint']['body_mass'],'+ parts',ms,'=',s['blueprint']['body_mass']+ms)
print('rows',[r['Name'] for r in ROWS(p)])
if '--pack' in sys.argv:
    cook=u.UE_COOK;fs=[x for d_ in(cook/f'Cars/Models/{CAR}',cook/f'Cars/Parts/Engine/Sound/{CAR}') for x in d_.rglob('*') if x.is_file()]+[x for k in('Wheels','SteeringWheels') for x in (cook/f'Cars/Parts/{k}').glob(CAR+'*')]
    for x in fs:
        o=pay/C/x.relative_to(cook);assert not o.exists(),o;o.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(x,o)
    pak=HERE/(CAR+'_P.pak');u.run(u.PATHS,'pack','-q','--version','V11','-m','../../../',pay,pak);ck=st/'check';u.run(u.PATHS,'unpack','-q','-o',ck,pak)
    hs=lambda r:{x.relative_to(r).as_posix():hashlib.sha256(x.read_bytes()).hexdigest() for x in r.rglob('*') if x.is_file()}
    A=hs(pay);assert A==hs(ck);print('PAK',len(A),'files',round(pak.stat().st_size/1e6,1),'MB',hashlib.sha256(pak.read_bytes()).hexdigest()[:8])
    have={k[len('MotorTown/Content/'):-7] for k in A if k.endswith('.uasset')}
    miss=set()
    for k in A:   # every own asset a file names must be inside the pak
        if k.endswith('.uasset'):
            import re
            for g in re.findall(rb'/Game/([\w/]*EVOGTR[\w/]*)',(pay/k).read_bytes()):
                g=g.decode()
                if g not in have:miss.add((k.split('/')[-1],g))
    print('missing references',miss)
