# snapshot for the kit build: shells/KIT00..06.json (tri, uv, normal, slot), duplicates of parts that stay on the body left out
from m3src import *
from pathlib import Path
q=Path('snap_m1');(q/'shells').mkdir(parents=True,exist_ok=True)
SL={0x41751dc1:'Tex_M3GTR_NEON',0x41742e82:'Tex_M3GTR_LOGO',0x4174a2dd:'Tex_M3GTR_MISC',0x33ccb33d:'Tex_M3GTR_BADGING',0x9296e376:'Tex_M3GTR_BADGING',0xdffa0770:'Tex_M3GTR_BADGING',0x427b4565:'Tex_MWG_INTERCOOLER',0x69c032b9:'Tex_MWG_GRILL01',0x69c032ba:'Tex_MWG_GRILL02',0x71679462:'Trim'}
base=set()
for n in('BMWM3GTR_BASE_A','BMWM3GTR_KIT00_ATTACHMENT4_A','BMWM3GTR_KIT00_ATTACHMENT9_A'):base|=set(map(key,sh(n)[0]))
for i,n in enumerate(KN):
    T,H,U,N=sh(n);ks=[key(t) for t in T];seen=set();keep=[];why=Counter()
    a=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)
    fn=-np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
    for k,(t,h) in enumerate(zip(T,H)):
        d=(ks[k],tuple(np.sign(fn[k].round(2))))
        r='base dup' if ks[k] in base or h=='0xdffa0770' else 'above roofline' if t[:,2].min()>92 else 'self dup' if d in seen else 'zero area' if a[k]<=1e-6 else None
        seen.add(d)
        if r:why[r]+=1
        else:keep.append(k)
    s=[SL.get(int(h,16)) or {'Paint':'Body_01'}.get(ts[int(h,16)],ts[int(h,16)]) for h in H[keep]]
    nn=N[keep]/np.maximum(np.linalg.norm(N[keep],axis=-1,keepdims=True),1e-9);dot=(nn.mean(1)*fn[keep]).sum(1)/np.maximum(a[keep],1e-9)
    json.dump(dict(tri=T[keep].tolist(),uv=U[keep].tolist(),normal=nn.tolist(),slot=s),open(q/'shells'/f'KIT0{i}.json','w'),allow_nan=False)
    c=T[keep].mean(1);sk=(abs(c[:,0])<70)&(abs(c[:,1])>55)&(c[:,2]<26)&np.isin(s,['Body_01','Bottom'])
    print(i,len(keep),dict(why),'normal against winding',int((dot<0).sum()),'skirt',int(sk.sum()),Counter(s))
