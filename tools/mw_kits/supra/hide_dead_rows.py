"""hide the 27 garage rows MW_SUPRA Kit 06-14 (no meshes exist); rows stay so saved cars keep loading"""
import sys,json,re,hashlib,shutil,subprocess;from pathlib import Path
sys.path.insert(0,str(Path.home()/'mt-work/viper_1230/eng'));from ej import *
REL='MotorTown/Content/ReservedRegistration/Slots/Slot26/DT_VehicleParts.uasset'
def fj(d,o):
    o=Path(o).resolve();o.parent.mkdir(parents=True,exist_ok=True);t=Path('t.json').resolve();json.dump(d,open(t,'w',encoding='utf-8'));subprocess.run([str(gui),'fromjson',str(t),str(o),'MT721Dec'],cwd=gui.parent,check=True,timeout=120)
F=lambda r:{q['Name']:q for q in r['Value']};T=lambda d:d['Exports'][0]['Table']['Data'];src=Path('files')/REL
yes=next(F(r)['bIsHidden'] for r in T(json.load(open('p25.json',encoding='utf-8-sig'))) if F(r)['bIsHidden']['Value'] is True)
d=json.load(open('p26.json',encoding='utf-8-sig'));print('hidden row',yes,'\nshown row ',F(T(d)[0])['bIsHidden'])
fj(d,'rt/a.uasset');print('untouched round trip identical',[(Path('rt/a').with_suffix(s).read_bytes()==src.with_suffix(s).read_bytes()) for s in('.uasset','.uexp')])
have={p.stem for p in Path('../files/MotorTown/Content/Cars/Models/MW_SUPRA').glob('*.uasset')}
hit=[r for r in T(d) if re.fullmatch(r'MW_SUPRA_(FrontBumper|RearBumper|SideSkirt)_KIT(0[6-9]|1[0-4])',r['Name'])];assert len(hit)==27
assert not any('Aero_'+r['Name'][9:] in have for r in hit)
dead=[r['Name'] for r in T(d) if r['Name'].startswith('MW_SUPRA_') and 'Aero_'+r['Name'][9:] not in have and r not in hit];print('other Supra rows without a mesh',len(dead),dead)
for r in hit:
    q=F(r)['bIsHidden'];assert q['Value'] is False;q['Value']=True
    if 'IsZero' in q:q['IsZero']=yes['IsZero']
fj(d,'out/'+REL);a=T(tj('out/'+REL,'back.json'));b=T(json.load(open('p26.json',encoding='utf-8-sig')));assert [r['Name'] for r in a]==[r['Name'] for r in b]
ch=[(y['Name'],[p for p in F(y) if F(y)[p]!=F(x)[p]]) for x,y in zip(a,b) if x!=y];print('changed rows',len(ch),{tuple(c[1]) for c in ch},ch[0][0],ch[-1][0]);assert {c[0] for c in ch}=={r['Name'] for r in hit}
rp=str(Path.home()/'tools/repak/bin/repak.exe');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();tree=lambda p:{x.relative_to(p).as_posix():sha(x) for x in p.rglob('*') if x.is_file()}
shutil.rmtree('new',ignore_errors=True);shutil.copytree('files','new');shutil.copytree('out','new',dirs_exist_ok=True);subprocess.run([rp,'pack','-q','--version','V11','new','PS_Common_P.pak'],check=True)
shutil.rmtree('re',ignore_errors=True);subprocess.run([rp,'unpack','-q','-o','re','PS_Common_P.pak'],check=True);A,B=tree(Path('re')),tree(Path('files'));print(len(B),'->',len(A),'changed',[k for k in A.keys()|B.keys() if A.get(k)!=B.get(k)],sha(Path('PS_Common_P.pak'))[:8])
