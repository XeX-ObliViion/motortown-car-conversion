import json,struct,numpy as np,mwgeo
from collections import Counter,defaultdict
P=mwgeo.load('K/993RWB.bin','_A$')
d=json.load(open('C:/Users/noust/OneDrive/Documents/claude/ps2motortown/cars/mw_993rwb.json'));ts={int(a,16):b for a,b in d['texture_slots'].items() if not a.endswith('_ov')}
def sh(n):
    L,i,v=P[n];tx=mwgeo.info[n][1];tex=[q for x in tx if x[0]=='0x134012' for q in x[1]];tex=[q for q in tex if q];T=[];H=[];I=[]
    for m,f in L:
        t=i[f[17]:f[17]+f[23]].reshape(-1,3);T.append(t);r=struct.pack('<26I',*f);H+=[hex(tex[r[24]])]*len(t)
    T=np.concatenate(T);return v[:,:3][T]*[100,-100,100],np.array(H),v[:,7:9][T],v[:,3:6][T]*[1,-1,1]
def key(t):return tuple(map(tuple,np.round(np.sort(t.round(1),0),1)+0.))
S={k:sh(f'993RWB_KIT0{k}_BODY_A') for k in range(6)};B=sh('993RWB_BASE_A')
K0=Counter(map(key,S[0][0]));KB=Counter(map(key,B[0]))
def desc(T,H):
    c=T.mean(1);a=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2
    for h in sorted(set(H)):
        w=H==h;print('     ',h,ts.get(int(h,16),'?'),int(w.sum()),'area',int(a[w].sum()),c[w].min(0).round(),c[w].max(0).round())
print('BASE');desc(B[0],B[1]);print('KIT00');desc(S[0][0],S[0][1])
for k in range(1,6):
    kk=[key(t) for t in S[k][0]];ks=Counter(kk);new=np.array([q not in K0 for q in kk]);inb=np.array([q in KB for q in kk]);gone=np.array([key(t) not in ks for t in S[0][0]])
    print('KIT0%d'%k,len(kk),'same as stock',int((~new).sum()),'new',int(new.sum()),'also in BASE',int(inb.sum()),'stock faces missing',int(gone.sum()))
    print('   new:');desc(S[k][0][new],S[k][1][new]);print('   stock gone:')
    if gone.any():desc(S[0][0][gone],S[0][1][gone])
