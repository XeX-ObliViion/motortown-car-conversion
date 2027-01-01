import sys,re,mwgeo
d=sys.argv[1];F=f'D:/SSD GANG/Need for Speed - Most Wanted Rework IV/CARS/{d}/GEOMETRY.BIN';mwgeo.unpacked(F);P=mwgeo.load(f'K/{d}.bin','.')
for n in sorted(P):
    if not re.search('_A$|BASE',n) or 'STYLE' in n or 'DAMAGE' in n:continue
    L,i,v=P[n];X=v[:,:3]*[100,-100,100];print(d[:3],n,sum(f[23] for _,f in L)//3,X.min(0).round(),X.max(0).round())
print(d,len(P),sorted({re.sub('_[A-E]$','',n) for n in P if 'STYLE' in n})[:40])
