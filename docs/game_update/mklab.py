import os,shutil
from pathlib import Path
s=Path('D:/SteamLibrary/steamapps/common/Motor Town');d=Path('D:/mt-lab');assert not d.exists()
n=0
for a,ds,fs in os.walk(s):
    r=Path(a).relative_to(s);(d/r).mkdir(parents=True,exist_ok=True)
    for f in fs:
        p=Path(a)/f
        if p.name=='PS_Dealers_P.pak': continue
        # big read-only game data is hard-linked; anything a program may write to is a real copy
        if p.suffix.lower() in('.pak','.ucas','.utoc') : os.link(p,d/r/f)
        else: shutil.copy2(p,d/r/f)
        n+=1
print(n)
