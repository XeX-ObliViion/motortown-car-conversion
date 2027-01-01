import struct,re
from pathlib import Path
p=Path('wh/deal/MotorTown/Content/Maps/Jeju');x=bytearray((p/'Jeju_World.uexp').read_bytes());u=bytearray((p/'Jeju_World.umap').read_bytes());e=struct.pack('<ii',69524,0);h=[m.start() for m in re.finditer(re.escape(e),x)]
assert len(h)==5 and [b-a for a,b in zip(h[1:],h[2:])]==[12]*3 and [struct.unpack_from('<H',x,i-3)[0]>>0 for i in h[1:]],h
print('slot bytes before each',[x[i-3:i].hex() for i in h[1:]])
for i in h[3:]:struct.pack_into('<i',x,i+4,3)          # Wheel2/3 -> MW_CORVETTE_2
en=lambda s:struct.pack('<i',len(s)+1)+s.encode()+b'\0'
a,b=en('MWD_MW_CORVETTE_Spot_v16'),en('MWD_MW_CORVETTE_Spot_v17');assert u.count(a)==1 and u.count(b)==0;u=u.replace(a,b)
o=Path('wh/out/deal/MotorTown/Content/Maps/Jeju');o.mkdir(parents=True,exist_ok=True);(o/'Jeju_World.uexp').write_bytes(x);(o/'Jeju_World.umap').write_bytes(u)
for f in('uexp','umap'):
    q,w=(p/f'Jeju_World.{f}').read_bytes(),(o/f'Jeju_World.{f}').read_bytes();print(f,len(q)==len(w),'bytes changed',sum(1 for k in range(0,len(q),1<<16) if q[k:k+(1<<16)]!=w[k:k+(1<<16)] for c in range(k,min(len(q),k+(1<<16))) if q[c]!=w[c]))
