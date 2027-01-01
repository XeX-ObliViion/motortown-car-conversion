"""Read a Most Wanted (PC) GEOMETRY.BIN: load(path) -> {part: [(material, P Nx3x3, N, UV)]}, cm, Motor Town frame (x fwd, y right, z up)"""
import re,struct,numpy as np
def jdlz(b):
    n,=struct.unpack_from('<I',b,8);o=bytearray();p=16;f=g=1
    while p<len(b) and len(o)<n:
        if f==1:f=b[p]|256;p+=1
        if g==1:g=b[p]|256;p+=1
        if f&1:
            if g&1:l=(b[p+1]|(b[p]&0xF0)<<4)+3;t=(b[p]&15)+1
            else:t=(b[p+1]|(b[p]&0xE0)<<3)+17;l=(b[p]&31)+3
            p+=2;g>>=1
            for _ in range(l):o.append(o[-t])
        else:o.append(b[p]);p+=1
        f>>=1
    assert len(o)==n,(len(o),n);return bytes(o)
def unpacked(path):
    import os
    c='K/'+path.split('/')[-2]+'.bin'
    if os.path.exists(c):return open(c,'rb').read()
    b=open(path,'rb').read();o=b[:8];p=b.index(struct.pack('<I',0x134004));n=struct.unpack_from('<I',b,p+4)[0]//24
    for i in range(n):
        h,a,cs,us=struct.unpack_from('<IIII',b,p+8+24*i);x=jdlz(b[a:a+cs]);k=0
        while struct.unpack_from('<I',x,k)[0]!=0x80134010:k+=8+struct.unpack_from('<I',x,k+4)[0]
        o+=x[k:k+8+struct.unpack_from('<I',x,k+4)[0]]
    open(c,'wb').write(o);return o
info={}
def load(path,want='.'):
    b=open(path,"rb").read();out={}      # this file is not packed
    def kids(o,e):
        while o+8<=e:
            i,s=struct.unpack_from('<II',b,o);yield i,o+8,s;o+=8+s
    def body(o,s):
        while b[o:o+4]==b'\x11'*4 and s>0:o+=4;s-=4
        return b[o:o+s]
    for i,o,s in kids(8,len(b)):
        if i!=0x80134010:continue
        name=None;nm=[];tx=[];mats=idx=ver=b''
        for j,p,q in kids(o,o+s):
            if j==0x134011:name=re.findall(rb'[A-Z0-9][A-Z0-9_]{4,}',b[p:p+q])[-1].decode();name=name[name.find('993RWB'):] if '993RWB' in name else name
            if j in(0x134012,0x134013):tx+=[(hex(j),struct.unpack('<%dI'%(q//4),b[p:p+q//4*4]))]
            if j==0x80134100:
                for a,c,d in kids(p,p+q):
                    if a==0x134b02:mats=body(c,d)
                    if a==0x134b03:idx=np.frombuffer(body(c,d),'<u2').astype(int)
                    if a==0x134b01:ver=np.frombuffer(body(c,d),'<f4').reshape(-1,9)
                    if a==0x134c02:nm.append(b[c:c+d].split(b'\0')[0].decode('latin1'))
        if not re.search(want,name) or not len(mats):continue
        L=[];info[name]=(tuple(nm),tx,len(mats))
        if len(nm)!=len(mats)//104:nm=['m%d'%k for k in range(len(mats)//104)]
        for k in range(len(nm)):
            f=struct.unpack_from('<26I',mats,k*104);L.append((nm[k],f))
        out[name]=(L,idx,ver)
    return out
P0="D:/SSD GANG/Need for Speed - Most Wanted Rework IV/CARS/993RWB/GEOMETRY.BIN"
if __name__=='__main__':
    P=load(P0);print(len(P),[n for n in P if n.endswith('_A')])
    for n in('CTS_KIT00_BODY_A','CTS_KIT04_BODY_A'):
        L,i,v=P[n];print(n,len(i),len(v),v[:,:3].min(0),v[:,:3].max(0),i.max())
        for m,f in L:print('  ',m,f[6:])
