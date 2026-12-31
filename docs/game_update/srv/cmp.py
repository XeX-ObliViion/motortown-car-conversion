import subprocess,os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
h=Path.home();k=open(h/'mt-work/aes.key').read().strip();r=h/'tools/repak/bin/repak.exe'
o=h/'mt-server/local721/MotorTown/Content/Paks/MotorTown-WindowsServer.pak';n=Path('new/MotorTown-WindowsServer.pak')
g=lambda p,f:subprocess.run([r,'-a',k,'get',p,f],capture_output=True).stdout
fs=Path('ov.txt').read_text().split('\n');fs=[f for f in fs if f]
m={}
for l in open('mods.txt'):
    a,b=l.rstrip('\n').split('\t');m.setdefault(a,[]).append(b)
def d(f):
    a,b=g(o,f),g(n,f); assert a and b,f
    return f,a!=b
with ThreadPoolExecutor(12) as x:
    for f,c in x.map(d,fs):
        if c: print('CHANGED',f,m[f])
print('compared',len(fs))
