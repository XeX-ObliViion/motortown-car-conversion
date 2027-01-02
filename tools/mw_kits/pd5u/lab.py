import sys;sys.argv=['x'];from build import *
F=Path.home()/'OneDrive/Documents/claude/ps2motortown/cars/fill'
I,T,U,N,S=L('v2/Body.json');c=T.mean(1);s=np.array([x[0] for x in S]);lab=np.full(len(I),'-',object)
for n in('glass','lining','frit'):
    a=np.array(json.load(open(F/f'mw_copsport_{n}.json'))['positions'],float).reshape(-1,3,3).mean(1);h=defaultdict(list)
    for q in a:h[tuple(np.floor(q).astype(int))].append(q)
    for i in np.where((s=='Tex_CORVETTE_MISC')&(lab=='-'))[0]:
        k=np.floor(c[i]).astype(int)
        if any(np.abs(c[i]-q).max()<.03 for x in(-1,0,1) for y in(-1,0,1) for z in(-1,0,1) for q in h.get((k[0]+x,k[1]+y,k[2]+z),())):lab[i]=n
print(Counter(lab[s=='Tex_CORVETTE_MISC']));np.save('w/lab_all.npy',lab.astype(str))
