"""Read a Most Wanted (PC) GEOMETRY.BIN: load(path) -> {part: [(material, P Nx3x3, N, UV)]}, cm, Motor Town frame (x fwd, y right, z up)"""
import re,struct,numpy as np
def load(path,want='.'):
    b=open(path,'rb').read();out={}
    def kids(o,e):
        while o+8<=e:
            i,s=struct.unpack_from('<II',b,o);yield i,o+8,s;o+=8+s
    def body(o,s):
        while b[o:o+4]==b'\x11'*4 and s>0:o+=4;s-=4
        return b[o:o+s]
    for i,o,s in kids(8,len(b)):
        if i!=0x80134010:continue
        name=None;nm=[];mats=idx=ver=b''
        for j,p,q in kids(o,o+s):
            if j==0x134011:name=re.findall(rb'[A-Z][A-Z0-9_]{4,}',b[p:p+q])[-1].decode();name=name[name.index('VIPER'):]
            if j==0x80134100:
                for a,c,d in kids(p,p+q):
                    if a==0x134b02:mats=body(c,d)
                    if a==0x134b03:idx=np.frombuffer(body(c,d),'<u2').astype(int)
                    if a==0x134b01:ver=np.frombuffer(body(c,d),'<f4').reshape(-1,9)
                    if a==0x134c02:nm.append(b[c:c+d].split(b'\0')[0].decode('latin1'))
        if not re.search(want,name) or not len(mats):continue
        assert len(mats)%104==0 and len(mats)//104==len(nm),(name,len(mats),len(nm));L=[]
        for k in range(len(nm)):
            f=struct.unpack_from('<26I',mats,k*104);L.append((nm[k],f))
        out[name]=(L,idx,ver)
    return out
P0="D:/SSD GANG/Need for Speed - Most Wanted Rework IV/CARS/VIPER/GEOMETRY.BIN"
if __name__=='__main__':
    P=load(P0);print(len(P),[n for n in P if n.endswith('_A')])
    for n in('VIPER_KIT00_BODY_A','VIPER_KIT04_BODY_A'):
        L,i,v=P[n];print(n,len(i),len(v),v[:,:3].min(0),v[:,:3].max(0),i.max())
        for m,f in L:print('  ',m,f[6:])
