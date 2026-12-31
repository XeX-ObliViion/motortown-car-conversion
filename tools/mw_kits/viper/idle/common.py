import sys,json,shutil,subprocess,copy;from pathlib import Path
sys.path.insert(0,str(Path.home()/'mt-work/viper_1230/eng'));from ej import *
C=Path('common/MotorTown/Content');S=C/'ReservedRegistration/Slots/Slot25'
def fj(d,o):
    t=Path('fin/t.json').resolve();json.dump(d,open(t,'w',encoding='utf-8'));o=Path(o).resolve();subprocess.run([str(gui),'fromjson',str(t),str(o),'MT721Dec'],cwd=gui.parent,check=True,timeout=120)
d=tj('out/DT_VehicleParts.uasset','fin/p.json');x=[r for r in d['Exports'][0]['Table']['Data'] if r['Name']=='MW_VIPER_V10ACR'];assert len(x)==1;x[0]['Name']='MWVV10';d['NameMap'].append('MWVV10');fj(d,S/'DT_VehicleParts.uasset')
d=tj('out/DT_Vehicles.uasset','fin/v.json');s=json.dumps(d);assert s.count('"MW_VIPER_V10ACR"')==2,s.count('"MW_VIPER_V10ACR"');fj(json.loads(s.replace('"MW_VIPER_V10ACR"','"MWVV10"')),S/'DT_Vehicles.uasset')
for n in('','_T1','_T2','_T3'):
    for e in('.uasset','.uexp'):shutil.copy2(f'out/MW_VIPER_V10ACR{n}{e}',C/'Cars/Parts/Engine')
# read back
a=tj(S/'DT_VehicleParts.uasset','fin/p2.json')['Exports'][0]['Table']['Data'];o=tj('in/DT_VehicleParts.uasset','fin/p0.json')['Exports'][0]['Table']['Data']
A={r['Name']:r for r in a};O={r['Name']:r for r in o};print('parts',len(o),len(a),'new',set(A)-set(O),'changed',[k for k in O if json.dumps(O[k])!=json.dumps(A[k])])
print([ (p['Name'],json.dumps(p['Value'])[:230]) for p in A['MWVV10']['Value'] if p['Name'] in('Cost','EngineAsset','VehicleKeys')])
a=tj(S/'DT_Vehicles.uasset','fin/v2.json')['Exports'][0]['Table']['Data'];o=tj('in/DT_Vehicles.uasset','fin/v0.json')['Exports'][0]['Table']['Data'];print('vehicles',len(o),len(a),[x['Name'] for x,y in zip(o,a) if json.dumps(x)!=json.dumps(y)],[json.dumps(y).count('MWVV10') for y in a if y['Name']=='MW_VIPER'])
for n in('','_T1','_T2','_T3'):
    q=props(tj(C/f'Cars/Parts/Engine/MW_VIPER_V10ACR{n}.uasset','fin/e.json'));print(n,q['IdleThrottle'],q['MaxTorque'],q['MaxRPM'],q['StarterTorque'])
