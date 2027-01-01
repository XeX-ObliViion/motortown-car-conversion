"""Remaster shells -> snap_c2/shells/KIT0k.json {tri,uv,normal,slot}. Slot = the spec's own texture table (no voting); the old game cabin is left out.
Checked against the installed meshes (slot, uv, normal of every face that is there)."""
import json,struct,shutil,glob,numpy as np,mwgeo
from pathlib import Path
from collections import Counter,defaultdict
d=json.load(open('C:/Users/noust/OneDrive/Documents/claude/ps2motortown/cars/mw_cayman.json'));FN=d['final_slot_names'];ts={int(a,16):FN.get(b,b) for a,b in d['texture_slots'].items() if a.lower().startswith('0x')}
NEW={0x8ee9c6e3:'Tex_CAYMAN_MISCN',0x076ab87b:'Tex_CAYMAN_MESH',0x210f30a3:'Tex_CAYMAN_GRILLE'}   # kit art that used to be flat black
CAB={0x8861efe3,0x9af9da07};P=mwgeo.load("D:/SSD GANG/EA/Need For Speed Most Wanted Remaster Edition/CARS/CAYMANS/GEOMETRY.BIN",'KIT0._BODY_A$')
S=Path('snap_c2');(S/'shells').mkdir(parents=True,exist_ok=True);(S/'raw').mkdir(exist_ok=True)
for f in glob.glob('raw/*.json'):shutil.copy2(f,S/'raw')
def rd(f):
    j=json.load(open(f));return [(j['materials'][m][0],np.array(t),np.array(u),np.array(j['normals'][i])) for i,(m,t,u) in j['triangles'].items()]
def fn(t):n=-np.cross(t[...,1,:]-t[...,0,:],t[...,2,:]-t[...,0,:]);return n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-12)
base=rd('raw/Body.json')
for k in range(6):
    n=f'CAYMANS_KIT0{k}_BODY_A';L,i,v=P[n];tex=next([h for h in x[1] if h] for x in mwgeo.info[n][1] if x[0]=='0x134012');X=v[:,:3]*[100,-100,100];N=v[:,3:6]*[1,-1,1];U=v[:,7:9]
    T=[];sl=[];drop=Counter()
    for m,f in L:
        h=tex[struct.pack('<26I',*f)[24]]
        for t in i[f[17]:f[17]+f[23]].reshape(-1,3):
            s=NEW.get(h) or ts.get(h,'Bottom');c=X[t].mean(0)
            if h in CAB or (s=='Tex_CAYMAN_INTERIOR' and c[0]>-90):drop[hex(h)]+=1;continue
            if np.linalg.norm(np.cross(X[t[1]]-X[t[0]],X[t[2]]-X[t[0]]))<1e-6:drop['zero area']+=1;continue
            T.append(t);sl.append(s)
    T=np.array(T);V,UV,NN=X[T],U[T],N[T];F=fn(V);D=defaultdict(list)
    for r in base+[x for f in glob.glob(f'raw/Aero_[FRS]*KIT0{k}.json') for x in rd(f)]:
        if not r[0].startswith('Tex_ACCAY'):D[tuple(np.floor(r[1].mean(0)).astype(int))].append(r)
    du=[];dn=[];bad=Counter();hit=0
    for t,u,nn,f,s in zip(V,UV,NN,F,sl):
        b=np.floor(t.mean(0)).astype(int);H=[r for e in np.ndindex(3,3,3) for r in D.get(tuple(b+np.array(e)-1),()) if np.abs(np.sort(r[1],0)-np.sort(t,0)).max()<.06 and fn(r[1])@f>.9]
        if not H:continue
        hit+=1;r=next((r for r in H if r[0]==s),H[0]);bad[(s,r[0])]+=s!=r[0];o=[np.linalg.norm(r[1]-p,axis=1).argmin() for p in t];du.append(np.abs(r[2][o]-u).max());dn.append((r[3][o]*nn).sum(1).min())
    print('KIT0%d'%k,len(T),'left out',dict(drop),'also in installed',hit,'slot differs',{a:c for a,c in bad.items() if c},'uv diff p50/p99/max',np.percentile(du,[50,99,100]).round(4),'normal dot min/p1',np.percentile(dn,[0,1]).round(3),'normals against face',int(((F[:,None]*NN).sum(2)<0).any(1).sum()),dict(Counter(sl)))
    json.dump(dict(tri=V.tolist(),uv=UV.tolist(),normal=NN.tolist(),slot=sl),open(S/f'shells/KIT0{k}.json','w'))
