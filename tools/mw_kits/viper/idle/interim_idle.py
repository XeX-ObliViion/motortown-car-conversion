"""interim Viper idle: IdleThrottle .00015 (stalls, test 1) -> .00025 (~980 rpm), tunes scaled the same"""
import sys,struct,subprocess,hashlib,json
from pathlib import Path
sys.path.insert(0,str(Path.home()/'mt-work/viper_1230/eng'));from ej import tj,props
R=Path.cwd();rp=str(Path.home()/'tools/repak/bin/repak.exe');E=Path('MotorTown/Content/Cars/Parts/Engine')
subprocess.run([rp,'unpack','-q','-o',str(R/'tree'),str(R/'before/PS_Common_P.pak')],check=True)
h=lambda p:{x.relative_to(p).as_posix():hashlib.sha256(x.read_bytes()).hexdigest() for x in p.rglob('*') if x.is_file()}
b=h(R/'tree')
for n,o,v in(('MW_VIPER_V10ACR',.00015,.00025),('MW_VIPER_V10ACR_T1',.00014,.000233),('MW_VIPER_V10ACR_T2',.00013,.000217),('MW_VIPER_V10ACR_T3',.000125,.000208)):
    f=R/'tree'/E/(n+'.uexp');d=f.read_bytes();a=struct.pack('<f',o);assert d.count(a)==1,(n,d.count(a));f.write_bytes(d.replace(a,struct.pack('<f',v)))
    q=props(tj(f.with_suffix('.uasset'),R/(n+'.json')));print(n,'idle',q['IdleThrottle'],'starter',q['StarterTorque'],'torque',q['MaxTorque'],q['MaxRPM'])
subprocess.run([rp,'pack','-q','--version','V11',str(R/'tree'),str(R/'PS_Common_P.pak')],check=True)
subprocess.run([rp,'unpack','-q','-o',str(R/'re'),str(R/'PS_Common_P.pak')],check=True);a=h(R/'re');print('entries',len(b),len(a),'changed',sorted(k for k in b.keys()|a.keys() if a.get(k)!=b.get(k)))
