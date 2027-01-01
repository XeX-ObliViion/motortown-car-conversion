# faces prep.py left out of the shells, judged with an exact vertex-set key; real losses go to lead/lost.json
import sys;sys.path.insert(0,'.')
from m3src import *
E=lambda t:frozenset(tuple(np.round(p,2)+0.) for p in t)
base=set()
for n in('BMWM3GTR_BASE_A','BMWM3GTR_KIT00_ATTACHMENT4_A','BMWM3GTR_KIT00_ATTACHMENT9_A'):base|=set(map(E,sh(n)[0]))
SL={0x41751dc1:'Tex_M3GTR_NEON',0x41742e82:'Tex_M3GTR_LOGO',0x4174a2dd:'Tex_M3GTR_MISC',0x33ccb33d:'Tex_M3GTR_BADGING',0x9296e376:'Tex_M3GTR_BADGING',0xdffa0770:'Tex_M3GTR_BADGING',0x71679462:'Trim'}
out={}
for i,n in enumerate(KN):
    T,H,U,N=sh(n);s=json.load(open(f'snap_m1/shells/KIT0{i}.json'));have=Counter(tuple(np.round(t,3).ravel()+0.) for t in s['tri'])
    fn=-np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);seen=set();rows=[];why=Counter()
    hs={(E(t)) for t in s['tri']}
    for t,h,u,nn,f in zip(T,H,U,N,fn):
        q=tuple(np.round(t,3).ravel()+0.)
        if have[q]:have[q]-=1;continue
        if np.linalg.norm(f)<=1e-6:why['zero area']+=1;continue
        if E(t) in base:why['true base copy']+=1;continue
        if t[:,2].min()>92:why['roof']+=1;continue
        if h=='0xdffa0770':why['handle']+=1;continue
        if E(t) in hs:
            why['true copy in shell']+=1;continue
        why['REAL LOSS']+=1;nn=nn/np.linalg.norm(nn,axis=-1,keepdims=True);S=SL.get(int(h,16)) or {'Paint':'Body_01'}.get(ts[int(h,16)],ts[int(h,16)])
        rows.append([S,t.tolist(),u.tolist(),nn.tolist()]);print('   ',i,S,'area %.1f'%(np.linalg.norm(f)/2),t.mean(0).round(1).tolist())
    out[i]=rows;print('KIT',i,dict(why))
json.dump(out,open('lead/lost.json','w'))
