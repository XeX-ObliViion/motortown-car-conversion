"""Read one file from an Assetto Corsa data.acd inside a mod zip (no unpacking to disk).
usage: python -I tools/ac_acd.py <zip> <member path of data.acd> <car folder name> <file, e.g. car.ini>
Key = 8 checksums of the car folder name; byte = (int32 - key[i % len]) & 0xff."""
import sys,struct,zipfile
def key(name):
    o=lambda c: ord(c); k=[]
    k.append(sum(map(o,name)))
    n=0
    for i in range(0,len(name)-1,2): n*=o(name[i]); n-=o(name[i+1])
    k.append(n)
    n=0
    for i in range(1,len(name)-3,3): n*=o(name[i]); n//= (o(name[i+1])+0x1b); n+=-0x1b-o(name[i-1])
    k.append(n + 3)   # verified on lotus_elise_111r_05: without +3 the text reads 'Ootus'
    n=0x1683
    for i in range(1,len(name)): n-=o(name[i])
    k.append(n)
    n=0x42
    for i in range(1,len(name)-4,4): n=(o(name[i])+0xf)*n*(o(name[i-1])+0xf)+0x16
    k.append(n)
    n=0x65
    for i in range(0,len(name)-2,2): n-=o(name[i])
    k.append(n)
    n=0xab
    for i in range(0,len(name)-2,2): n%=o(name[i])
    k.append(n)
    n=0xab
    for i in range(0,len(name)-1): n=int(n/o(name[i]))+o(name[i+1])
    k.append(n)
    return '-'.join(str(x&0xff) for x in k)
z,member,folder,want=sys.argv[1:5]
b=zipfile.ZipFile(z).read(member); K=key(folder).encode(); p=0
(first,)=struct.unpack_from('<i',b,0)
if first<0: p=8
while p<len(b):
    (nl,)=struct.unpack_from('<i',b,p); p+=4; name=b[p:p+nl].decode(); p+=nl
    (dl,)=struct.unpack_from('<i',b,p); p+=4
    vals=struct.unpack_from('<%di'%dl,b,p); p+=4*dl
    data=bytes((v-K[i%len(K)])&0xff for i,v in enumerate(vals))
    if name==want: sys.stdout.write(data.decode('latin1'))
