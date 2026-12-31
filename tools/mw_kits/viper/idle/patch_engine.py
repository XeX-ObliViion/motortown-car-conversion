from pathlib import Path
import json, subprocess, copy, sys
W=Path('C:/Users/noust/mt-work/viper_engine_1230')
assert W.resolve()==W and Path.cwd().resolve()==W
src,work,out=[W/k for k in ('in','work','out')]
assert all(p.resolve()==p for p in (src,work,out))
gui=Path('C:/Users/noust/tools/uassetgui/UAssetGUI.exe')
B='MW_VIPER_V10ACR'
T=[B+'_T'+str(i) for i in range(1,4)]
P,V='DT_VehicleParts','DT_Vehicles'
names=T+[P,V]
def call(op,a,b):
    assert b.is_relative_to(W) and b.resolve()==b and not b.is_relative_to(src) and not b.exists()
    if op=='fromjson': assert not b.with_suffix('.uexp').exists()
    cmd=[gui,op,a,b]+(['VER_UE5_5'] if op=='tojson' else [])+['MT721Dec']
    r=subprocess.run(cmd,cwd=gui.parent,capture_output=True,timeout=120,creationflags=subprocess.CREATE_NO_WINDOW)
    if r.returncode or not b.is_file() or not b.stat().st_size:
        raise RuntimeError((op,a,r.returncode,r.stdout[-1000:],r.stderr[-1000:]))
def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))
def get(d,n):
    return d/(n+'.uasset')
def rows(d): return d['Exports'][0]['Table']['Data']
def fields(row): return {p['Name']:p for p in row['Value']}
def one(rs,key):
    r,=[r for r in rs if r['Name']==key]
    return r
assert sys.argv[1:] in ([],['--verify'])
check=bool(sys.argv[1:])
rt=work/'rt'
if not check:
    rt.mkdir(exist_ok=True)
    for n in names: call('tojson',get(src,n),work/(n+'.json'))
for n in names:
    if not check: call('fromjson',work/(n+'.json'),get(rt,n))
    for ext in ['.uasset','.uexp']:
        a,b=[(p/(n+ext)).read_bytes() for p in (src,rt)]
        print(n+ext,len(a),len(b),sum(x!=y for x,y in zip(a,b))+abs(len(a)-len(b)),flush=True)
D={n:read(work/(n+'.json')) for n in names}
import struct
def f32(v): return struct.unpack('<f',struct.pack('<f',v))[0]
def engine(d): return fields(one(d['Exports'][0]['Data'],'EngineProperty'))
def steer(d):
    p,=[v for k,v in fields(one(rows(d),'MW_VIPER'))['Parts']['Value'] if k['Value']=='EMTVehiclePartSlot::Engine']
    return p
def add(d,s):
    if s not in d['NameMap']: d['NameMap'].append(s)
E=copy.deepcopy(D)
base=E[B]=copy.deepcopy(D[T[0]])
pkg='/Game/Cars/Parts/Engine/'+B
pairs={pkg+'_T1':pkg,T[0]:B}
base['NameMap']=[pairs.get(n,n) for n in base['NameMap']]
for obj in base['Imports']+base['Exports']:
    obj['ObjectName']=pairs.get(obj['ObjectName'],obj['ObjectName'])
assert base['Exports'][0]['ObjectName']==B and pkg in base['NameMap']
for n,idle in zip([B]+T,[0.00015,0.00014,0.00013,0.000125]):
    changes=dict(IdleThrottle=idle,StarterTorque=300000)
    if n==B: changes.update(MaxTorque=10091875,MaxRPM=6400,AfterFireProbability=0.2,FuelConsumption=175.7)
    for k,val in changes.items():
        p=engine(E[n])[k]
        assert 'FloatPropertyData' in p['$type']
        p['Value']=f32(val)
rs=rows(E[P])
assert not any(r['Name']==B for r in rs)
t=one(rs,T[0])
idx=rs.index(t)
r=copy.deepcopy(t)
r['Name']=B
f=fields(r)
assert f['Name']['Value']==T[0]+'_Name'
f['Name']['Value']=B+'_Name'
f['Name']['CultureInvariantString']='Dodge V10 645HP'
assert 'V10ACR - Street Tune' not in str(f['Name2'])
f['EngineAsset']['Value']['AssetPath'].update(PackageName=pkg,AssetName=B)
f['Cost']['Value']=20000
rs.insert(idx,r)
for s in [B,pkg]: add(E[P],s)
if T[0]+'_Name' in E[P]['NameMap']: add(E[P],B+'_Name')
assert steer(E[V])['Value']=='V10ACR'
steer(E[V])['Value']=B
add(E[V],B)
def dif(a,b,path=''):
    if a==b and type(a)==type(b): return
    if isinstance(a,dict) and isinstance(b,dict):
        assert a.keys()==b.keys(),path
        for k in a: yield from dif(a[k],b[k],path+'.'+k)
    elif isinstance(a,list) and isinstance(b,list):
        for i in range(max(len(a),len(b))):
            x=a[i] if i<len(a) else None
            y=b[i] if i<len(b) else None
            yield from dif(x,y,path+'['+str(i)+']')
    else: yield path,a,b
st,verify=work/'modified',work/'verify'
if not check:
    st.mkdir(exist_ok=True)
    verify.mkdir(exist_ok=True)
    for n in [B]+names:
        p=st/(n+'.json')
        p.write_text(json.dumps(E[n],ensure_ascii=False),encoding='utf-8-sig')
        call('fromjson',p,get(out,n))
    for n in [B]+names:
        call('tojson',get(out,n),verify/(n+'.json'))
A={n:read(verify/(n+'.json')) for n in [B]+names}
log=[]
def emit(*args): log.append(' | '.join(map(str,args)))
emit('file','row','property','old','new')
for n,d in A.items():
    orig=D[T[0] if n==B else n]
    expected=E[n]
    offsets=get(out,n).stat().st_size
    expected['SoftObjectPathsOffset']+=offsets-expected['Exports'][0]['SerialOffset']
    expected['Exports'][0]['SerialOffset']=offsets
    expected['Exports'][0]['SerialSize']=get(out,n).with_suffix('.uexp').stat().st_size-4
    expected['Generations'][0]['NameCount']=len(expected['NameMap'])
    diff=list(dif(expected,d))
    assert not diff,(n,str(diff[:5])[:500])
    view=copy.deepcopy(d)
    if n==P:
        newrow=rows(view).pop(idx)
        assert rows(view)==rows(orig) and rows(view)[idx]['Name']==T[0]
        emit(n,B,'Table.Data['+str(idx)+']','absent','insert copy of '+T[0]+' before T1')
        for k,a,b in dif(one(rows(orig),T[0]),newrow):
            for i,p in enumerate(newrow['Value']):
                k=k.replace('.Value['+str(i)+']','.'+p['Name'],1)
            emit(n,B,k[1:],a,b)
    if n==V:
        emit(n,'MW_VIPER','Parts[EMTVehiclePartSlot::Engine]',steer(orig)['Value'],steer(view)['Value'])
        steer(view)['Value']=steer(orig)['Value']
    if n in T+[B]:
        for k,p in engine(view).items():
            old=engine(orig)[k]['Value']
            if p['Value']!=old:
                emit(n,'-','EngineProperty.'+k,old,p['Value'])
                p['Value']=old
    for k,a,b in dif(orig,view):
        emit(n,'-',k[1:],'<absent>' if a is None else a,b)
assert len(rows(A[P]))==len(rows(D[P]))+1 and len(rows(A[V]))==len(rows(D[V]))
print('Parts',len(rows(D[P])),len(rows(A[P])),'Vehicles',len(rows(D[V])),len(rows(A[V])))
print('\n'.join(log))

