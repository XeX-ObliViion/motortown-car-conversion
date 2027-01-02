"""Give dealer spots a new engine + one extra part, as an exact binary edit of a cooked map. python spots.py <in dir> <out dir> [-server]
Edit: names appended to the name table, 12 bytes per spot, count+1, spot version +1, every shifted offset fixed, all read back."""
import struct,sys,re,zlib
from pathlib import Path
A,B=Path(sys.argv[1]),Path(sys.argv[2]);J='MotorTown/Content/Maps/Jeju/Jeju_World'
CARS={'MW_SUPRA':('MWD_MW_SUPRA_Spot_v','PS_2JZGTE_PS','MWJZFactory','MWJZTwins'),'MW_SKYLINE':('MWD_MW_SKYLINE_Spot_v','PS_SKYLINE_RB26','MWGTRFactory','MWGTRTwins'),'MW_RX7FC':('MW_RX7FC_DealerSpot_v','MW_RX7FC_ENG','MWFCFactory','MWFCSingle')}
i32=lambda b,o:struct.unpack_from('<i',b,o)[0];i64=lambda b,o:struct.unpack_from('<q',b,o)[0]
T=[]
for i in range(256):
    c=i<<24
    for _ in range(8):c=((c<<1)^0x04C11DB7 if c&0x80000000 else c<<1)&0xffffffff
    T.append(c)
def nhash(s):
    h=0
    for c in s.upper():h=(h>>8)^T[(h^ord(c))&255]
    return struct.pack('<HH',h&0xffff,zlib.crc32(s.encode('utf-32-le'))&0xffff)
def parse(u):
    n,p=struct.unpack_from('<ii',u,67);N=[];H=[];P=[]
    for _ in range(n):
        P.append(p);l=i32(u,p);z=l if l>0 else -2*l;N.append(u[p+4:p+4+z].decode('latin1' if l>0 else 'utf-16-le').rstrip('\0'));H.append(u[p+4+z:p+8+z]);p+=z+8
    return N,H,P,p
OFF=[79,87,95,103,107,115,123,199,211,223,239]          # header fields that hold file offsets (0/-1 = unused)
def spots(u,x):
    """{car:(export entry offset, start in uexp, count position, {slot:(name,number)})}"""
    N,_,_,_=parse(u);ne,eo=struct.unpack_from('<ii',u,91);th=i32(u,28);R={}
    for k in range(ne):
        e=eo+96*k;nm=N[i32(u,e+16)];num=i32(u,e+20);full=nm+(f'_{num-1}' if num else '')
        for c,(pre,*_) in CARS.items():
            if full.startswith(pre):
                s,o=i64(u,e+28),i64(u,e+36)-th;d=x[o:o+s];ks=[m.start() for m in re.finditer(rb'\0\x05.\0',d,re.S) if 0<=i32(d,m.start()+4)<len(N)]
                a=next(q for q in ks if q+12 in ks and q+24 in ks);cnt=i32(d,a-4);assert 10<cnt<40
                L=[(d[a+12*t+2],N[i32(d,a+12*t+4)],i32(d,a+12*t+8),d[a+12*t:a+12*t+2]+d[a+12*t+3:a+12*t+4]) for t in range(cnt)];assert all(q[3]==b'\0\x05\0' for q in L)
                assert c in [N[i32(d,t)] for t in range(0,len(d)-7) if 0<=i32(d,t)<len(N) and N[i32(d,t)]==c]
                assert c not in R;R[c]=(e,o,s,o+a,cnt,{q[0]:(q[1],q[2]) for q in L},full)
    return R
if __name__=='__main__':
    u=(A/(J+'.umap')).read_bytes();x=(A/(J+'.uexp')).read_bytes();N,H,P,end=parse(u)
    bad=sum(nhash(s)!=h for s,h in zip(N[:20000],H[:20000]) if s.isascii());print('name hashes that do not match my formula',bad,'of 20000')
    th=i32(u,28);ne,eo=struct.unpack_from('<ii',u,91);assert i32(u,79)==end and i32(u,151)==i32(u,227)==len(N) and i64(u,203)==len(u)+len(x)-4 and i64(u,eo+36)==th==len(u),'header layout'
    assert (i32(u,107)-eo)==96*ne
    new=[n for c in CARS.values() for n in c[2:]];assert not set(new)&set(N)
    add=b''.join(struct.pack('<i',len(s)+1)+s.encode()+b'\0'+nhash(s) for s in new);g=len(add);ix={s:len(N)+i for i,s in enumerate(new)}
    S=spots(u,x);assert len(S)==3;U=bytearray(u);X=bytearray(x);ins=[]
    for c,(e,o,s,a,cnt,L,full) in S.items():
        _,old,eng,tur=CARS[c];assert L[2]==(old,0) and 7 not in L,(c,L[2])
        t=next(a+12*k for k in range(cnt) if X[a+12*k+2]==2);struct.pack_into('<i',X,t+4,ix[eng]);struct.pack_into('<i',X,a-4,cnt+1)
        ins.append((a+12*cnt,b'\0\x05\x07\0'+struct.pack('<ii',ix[tur],0),e))
        k=N.index(full);b=re.sub(r'\d+$',lambda m:str(int(m[0])+1),full);assert len(b)==len(full) and b not in N,b
        U[P[k]+4:P[k]+4+len(b)]=b.encode();U[P[k]+5+len(b):P[k]+9+len(b)]=nhash(b);print(c,full,'->',b,'parts',cnt,'->',cnt+1)
    ins.sort()
    for p,_,e in ins:struct.pack_into('<q',U,e+28,i64(U,e+28)+12)
    for k in range(ne):
        e=eo+96*k;o=i64(u,e+36)-th;struct.pack_into('<q',U,e+36,i64(u,e+36)+g+12*sum(p<=o for p,_,_ in ins))
    for p,b,_ in reversed(ins):X[p:p]=b
    for f in OFF:
        if i32(u,f)>0:assert i32(u,f)>=end,f;struct.pack_into('<i',U,f,i32(u,f)+g)
    struct.pack_into('<i',U,28,th+g);struct.pack_into('<q',U,203,i64(u,203)+g+36)
    for f in(67,151,227):struct.pack_into('<i',U,f,len(N)+len(new))
    U[end:end]=add;q=B/J;q.parent.mkdir(parents=True,exist_ok=True);Path(str(q)+'.umap').write_bytes(U);Path(str(q)+'.uexp').write_bytes(X)
    # read back: every export's bytes the same except the three spots, every table the same after the shift
    u2=Path(str(q)+'.umap').read_bytes();x2=Path(str(q)+'.uexp').read_bytes();N2,_,_,end2=parse(u2);eo2=i32(u2,95);d=[]
    last=i32(u2,28)
    for k in range(ne):
        e,f=eo+96*k,eo2+96*k;s,o=i64(u,e+28),i64(u,e+36)-th;s2,o2=i64(u2,f+28),i64(u2,f+36)-i32(u2,28)
        if x[o:o+s]!=x2[o2:o2+s2]:d.append(N2[i32(u2,f+16)])
        assert u[e:e+28]==u2[f:f+28] and u[e+44:e+96]==u2[f+44:f+96]
    print('exports',ne,'changed data:',d,'| other tables same',u[end:eo]==u2[end2:eo2] and u[eo+96*ne:]==u2[eo2+96*ne:],'| sizes',len(u2)-len(u),len(x2)-len(x),'tail same',x[-400000:]==x2[-400000:] or 'n/a','names changed',[(a,b) for a,b in zip(N,N2) if a!=b],N2[len(N):])
    for c,r in spots(u2,x2).items():print(c,r[6],'engine',r[5][2],'turbo',r[5][7],'others same',{k:v for k,v in r[5].items() if k not in(2,7)}=={k:v for k,v in S[c][5].items() if k!=2})
    # data resources: serial offsets relative to the bulk start, or file positions?
    o=i32(u,239);print('data resources head',struct.unpack_from('<IIIqqqqiI',u,o) if len(u)>o+52 else u[o:o+40].hex(),'size',th-o)
