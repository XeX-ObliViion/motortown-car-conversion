import re,struct
from pathlib import Path
u=next(Path('deal/files').rglob('Jeju_World.umap'));b=bytearray(u.read_bytes())
def ent(s):s=s.encode();return struct.pack('<i',len(s)+1)+s+b'\0'
for a,c in(('V10ACR','MWVV10'),('MWD_MW_VIPER_Spot_v16','MWD_MW_VIPER_Spot_v17')):
    e=ent(a);k=[m.start() for m in re.finditer(re.escape(e),b)];print(a,'name entries',k,'others containing',len(re.findall(a.encode(),b)),'new name already there',len(re.findall(re.escape(ent(c)),b)))
    if len(k)==1:
        # name index -> count uses in the uexp
        b[k[0]:k[0]+len(e)]=ent(c)
u.write_bytes(b)
