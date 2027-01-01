import struct,re
p='wh/deal/MotorTown/Content/Maps/Jeju/Jeju_World';u=open(p+'.umap','rb').read();x=open(p+'.uexp','rb').read()
# name map: find count/offset by walking from a known entry backwards is fragile -> parse summary via first names
def walk(o,n):
    r=[]
    for _ in range(n):
        l=struct.unpack_from('<i',u,o)[0]
        if l>0:s=u[o+4:o+3+l].decode('latin1');o+=4+l
        else:s=u[o+4:o+2-2*l].decode('utf-16le');o+=4-2*l
        r.append(s);o+=4
    return r,o
for so in range(0x20,0x80):
    n,o=struct.unpack_from('<ii',u,so)
    if 1000<n<500000 and 0<o<4000:
        try:
            N,e=walk(o,n)
        except Exception:continue
        if 'MW_CORVETTE' in N:break
ix=N.index('MW_CORVETTE');print('names',len(N),'index',ix,N.count('MW_CORVETTE'))
h=[m.start() for m in re.finditer(re.escape(struct.pack('<ii',ix,0)),x)];print('uses',len(h))
for i in h:print(i,[N[v] if 0<=v<len(N) else v for v in struct.unpack_from('<8i',x,i-32)][::2], x[i+8:i+20].hex())
