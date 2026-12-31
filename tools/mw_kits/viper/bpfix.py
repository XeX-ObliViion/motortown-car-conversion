"""bpfix.py OUTDIR [engine] : wheel positions (and the calm-idle engine) in the shipped MW_VIPER blueprint"""
from ej import *
rel='MotorTown/Content/Cars/Models/MW_VIPER/MW_VIPER.uasset';out=Path(sys.argv[1]).resolve()/rel;out.parent.mkdir(parents=True,exist_ok=True)
d=tj('../files/'+rel,'bp0.json');ref=json.dumps(d)
X={'Wheel0':128.4,'Wheel1':128.4,'Wheel2':-122.7,'Wheel3':-122.7}
for e in d['Exports']:
    for q in e.get('Data') or []:
        if e['ObjectName'] in X and q['Name']=='RelativeLocation':
            v=q['Value'][0]['Value'];print(e['ObjectName'],v['X'],v['Y'],v['Z'],'-> x',X[e['ObjectName']]);v['X']=X[e['ObjectName']]
if 'engine' in sys.argv:
    f=lambda n:{'V10ACR':'MW_VIPER_V10ACR','/Game/Cars/Parts/Engine/V10ACR':'/Game/Cars/Parts/Engine/MW_VIPER_V10ACR'}.get(n,n)
    d['NameMap']=[f(n) for n in d['NameMap']]
    for i in d['Imports']:i['ObjectName']=f(i['ObjectName'])
t=Path('bp1.json').resolve();json.dump(d,open(t,'w',encoding='utf-8'))
subprocess.run([str(gui),'fromjson',str(t),str(out),'MT721Dec'],cwd=gui.parent,check=True,timeout=120)
b=json.dumps(tj(out,'bp2.json'));a=json.dumps(d);print('sizes',Path('../files/'+rel).stat().st_size,out.stat().st_size)
A=json.loads(ref);B=json.loads(b);n=[0]
def df(x,y,p=''):
    if type(x)!=type(y):print(p,x,y)
    elif isinstance(x,dict):
        for k in x.keys()|y.keys():df(x.get(k),y.get(k),p+'/'+k)
    elif isinstance(x,list):
        if len(x)!=len(y):print(p,'len',len(x),len(y))
        for i,(q,w) in enumerate(zip(x,y)):df(q,w,p+'/'+str(i))
    elif x!=y:print('diff',p,str(x)[:60],'->',str(y)[:60])
df(A,B)
