import hashlib,json,shutil,subprocess;from pathlib import Path
rp=str(Path.home()/'tools/repak/bin/repak.exe');gui=Path.home()/'tools/uassetgui/UAssetGUI.exe';r=Path.cwd();W=r/'wh';G=Path('D:/SteamLibrary/steamapps/common/Motor Town/MotorTown/Content/Paks')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();tree=lambda p:{x.relative_to(p).as_posix():sha(x) for x in p.rglob('*') if x.is_file()}
def run(*a):subprocess.run([rp,*map(str,a)],check=True)
wr=Path('MotorTown/Content/Cars/Parts/Wheels');c=W/'out/car'/wr;c.mkdir(parents=True,exist_ok=True);rc=json.loads((W/'receipt.json').read_text());assert set(rc)=={'MW_997TT_REAR_L','MW_997TT_REAR_R'}
for n,q in rc.items():
    for s in('.uasset','.uexp'):shutil.copy2(r/'ue/Saved/Cooked/Windows'/wr/(n+s),c/(n+s))
    assert not(r/'ue/Saved/Cooked/Windows'/wr/(n+'.ubulk')).exists()
    j=W/(n+'.j');subprocess.run([gui,'tojson',c/(n+'.uasset'),j,'VER_UE5_5','MT721Dec'],cwd=gui.parent,check=True,timeout=60);d=json.loads(j.read_text(encoding='utf-8-sig'))
    print(n,q['after'],[(t[0],d['Imports'] and any(t[1].split('.')[-1]==i['ObjectName'] for i in d['Imports'])) for t in q['slots']])
for pak,key in(('MW_997TT','car'),('PS_Common','common'),('PS_Dealers','deal')):
    b=W/'b'/key;shutil.rmtree(b,ignore_errors=True);run('unpack','-q','-o',b,G/(pak+'_P.pak'));B=tree(b)
    shutil.copytree(W/'out'/key,b,dirs_exist_ok=True);o=W/(pak+'_P.pak');run('pack','-q','--version','V11',b,o)
    a=W/'a'/key;shutil.rmtree(a,ignore_errors=True);run('unpack','-q','-o',a,o);A=tree(a);ch=sorted(k for k in A.keys()|B.keys() if A.get(k)!=B.get(k));exp=sorted(tree(W/'out'/key));assert set(ch)<=set(exp) and set(B)<=set(A)
    bk=W/'before'/(pak+'_P.pak');bk.parent.mkdir(exist_ok=True);shutil.copy2(G/(pak+'_P.pak'),bk)
    print(pak,len(B),'->',len(A),'changed',[Path(k).name for k in ch],'unexpected none',sha(o)[:8],'was',sha(bk)[:8])
