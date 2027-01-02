import sys,struct,importlib.util,json
from pathlib import Path
s=importlib.util.spec_from_file_location('s',Path.home()/'mt-work/turbo_0101/final/spots.py');sys.argv=['s','a','b'];m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
B=Path(sys.argv[0] if 0 else max(Path('.').glob('bay-*'),key=lambda p:p.stat().st_mtime));J='MotorTown/Content/Maps/Jeju/Jeju_World'
L=lambda d:[(B/d/(J+e)).read_bytes() for e in('.umap','.uexp')]
(u,x),(u2,x2)=L('source'),L('payload');N,_,_,_=m.parse(u);N2,_,_,_=m.parse(u2);i32,i64=m.i32,m.i64
ne,eo=struct.unpack_from('<ii',u,91);n2,e2=struct.unpack_from('<ii',u2,91);print('exports',ne,n2,'names',len(N),len(N2),'old names keep place',N2[:len(N)]==N,N2[len(N):])
bad=[];h,h2=i32(u,28),i32(u2,28)
for k in range(ne):
    a,b=eo+96*k,e2+96*k;s1,o1=i64(u,a+28),i64(u,a+36)-h;s3,o3=i64(u2,b+28),i64(u2,b+36)-h2
    if x[o1:o1+s1]!=x2[o3:o3+s3]:bad.append((N[i32(u,a+16)],s1,s3))
print('changed old exports',bad[:6],len(bad))
# the new spot: 23 parts in the same layout as the Ford GT's
b=next(e2+96*k for k in range(ne,n2) if "DealerSpot" in N2[i32(u2,e2+96*k+16)]);s3,o3=i64(u2,b+28),i64(u2,b+36)-h2;d=x2[o3:o3+s3]
import re
ks=[q.start() for q in re.finditer(rb'\0\x05.\0',d,re.S) if 0<=i32(d,q.start()+4)<len(N2)];a=next(q for q in ks if q+12 in ks and q+24 in ks);c=i32(d,a-4)
got={d[a+12*t+2]:N2[i32(d,a+12*t+4)]+(('_%d'%(i32(d,a+12*t+8)-1)) if i32(d,a+12*t+8) else '') for t in range(c)};P=json.load(open('parts.json'));print('parts',c,len(P),'missing',set(P.values())-set(got.values()),'turbo slot 7 =',got.get(7),'engine slot 2 =',got.get(2))
