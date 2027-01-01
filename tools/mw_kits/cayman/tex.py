import struct,mwgeo,numpy as np
from PIL import Image
from pathlib import Path
b=open("D:/SSD GANG/EA/Need For Speed Most Wanted Remaster Edition/CARS/CAYMANS/TEXTURES.BIN",'rb').read();Path('tex').mkdir(exist_ok=True)
p=b.index(struct.pack('<I',0x33310003));n=struct.unpack_from('<I',b,p+4)[0]//24
for i in range(n):
    h,o,cs,us=struct.unpack_from('<IIII',b,p+8+24*i);d=b[o:o+cs];x=mwgeo.jdlz(d) if d[:4]==b'JDLZ' else d
    q=max(x.rfind(b'DXT1'),x.rfind(b'DXT3'),x.rfind(b'DXT5'));hp=x.find(struct.pack('<I',h));nm=x[hp-24:hp].split(b'\0')[0] if hp>=24 else b'';w=hh=0
    for off in range(hp,hp+80,2):
        a,c=struct.unpack_from('<HH',x,off)
        if a in(64,128,256,512,1024,2048) and c in(32,64,128,256,512,1024,2048):w,hh=a,c;break
    f=x[q:q+4] if q>0 else None;print(hex(h),nm,w,hh,f,len(x))
    if f and w:
        bs=8 if f==b'DXT1' else 16;size=w*hh*bs//16;dds=b'DDS '+struct.pack('<7I44x',124,0x81007,hh,w,size,0,0)+struct.pack('<2I4s5I',32,4,f,0,0,0,0,0)+struct.pack('<5I',0x1000,0,0,0,0)+x[:size];Path('tex/t.dds').write_bytes(dds)
        try:Image.open('tex/t.dds').convert('RGBA').save(f'tex/{h:08X}.png')
        except Exception as e:print(e)
