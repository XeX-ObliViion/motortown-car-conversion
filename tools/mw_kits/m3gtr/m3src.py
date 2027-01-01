import json,struct,numpy as np,mwgeo
from collections import Counter
P=mwgeo.load('K/BMWM3GTR_W.bin','_A$')
d=json.load(open('C:/Users/noust/OneDrive/Documents/claude/ps2motortown/cars/mw_m3gtr.json'));ts={int(a,16):b for a,b in d['texture_slots'].items() if a.startswith('0x')}
def sh(n):
    L,i,v=P[n];tx=mwgeo.info[n][1];tex=[q for x in tx if x[0]=='0x134012' for q in x[1]];tex=[q for q in tex if q];T=[];H=[]
    for m,f in L:
        t=i[f[17]:f[17]+f[23]].reshape(-1,3);T.append(t);r=struct.pack('<26I',*f);H+=[hex(tex[r[24]])]*len(t)
    T=np.concatenate(T);return v[:,:3][T]*[100,-100,100],np.array(H),v[:,7:9][T],v[:,3:6][T]*[1,-1,1]
def key(t):return tuple(map(tuple,np.round(np.sort(np.asarray(t).round(1),0),1)+0.))
KN=[n for n in sorted(P) if n.startswith('BMWM3GTR_KIT0') and n.endswith('_BODY_A')]
