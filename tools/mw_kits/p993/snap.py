"""Rework shells -> snap_r1/shells/KIT0k.json {tri,uv,normal,slot}; the badge sheet is opaque: dark texels = black trim (Bottom), art = Tex_993_BADGING, amber lamp texels = turn signal.
snap_r1/base_black.json + hood_black.json: source faces of BASE / stock engine lid that are solid black (the port drew them as paint + a see-through decal)."""
import shutil,glob
from pathlib import Path
exec(open('mapq.py').read().split("for nm,s in [('BASE'")[0])
SL={'0x6cf1a174':'Body','0x7ab9c92b':'Windows','0xbf30889b':'Trim','0x69c032ba':'Bottom','0x4c95c6f8':'Bottom','0xeab2b6a4':'Tex_993_ENGINE','0x314f3e5a':'Tex_993_INTERIOR'}
Q=Path('snap_r1');(Q/'shells').mkdir(parents=True,exist_ok=True);(Q/'raw').mkdir(exist_ok=True)
for f in glob.glob('raw/*.json'):shutil.copy2(f,Q/'raw')
fn=lambda t:(lambda n:n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-12))(-np.cross(t[...,1,:]-t[...,0,:],t[...,2,:]-t[...,0,:]))
def slots(s):
    T,H,U,N=s;o=np.array([SL.get(h,'?') for h in H],object);w=np.flatnonzero(H=='0x3b904e9a')
    if len(w):o[w]=np.where(tx('0x3b904e9a',U[w])[:,:,:3].max((1,2))<45,'Bottom','Tex_993_BADGING')
    w=np.flatnonzero((H=='0x12cdb35a')|(H=='0x2b52399'))
    if len(w):
        X=tx('0x12cdb35a',U[w]).mean(1);am=(X[:,0]>90)&(X[:,0]>1.5*X[:,2])&(X[:,0]>1.3*X[:,1]);L=T[w].mean(1)[:,1]<0;o[w]=np.where(am,np.where(L,'LeftSignalLight','RightSignalLight'),'HeadLight')
    assert '?' not in set(o),Counter(H[o=='?']);return o
def rd(f):
    j=json.load(open(f));return [(j['materials'][m][0],np.array(t),np.array(u),np.array(j['normals'][i])) for i,(m,t,u) in j['triangles'].items()]
base=rd('raw/Body.json')
for k in S:
    T,H,U,N=S[k];o=slots(S[k]);ok=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)>1e-6;T,U,N,o=T[ok],U[ok],N[ok],o[ok];F=fn(T);D=defaultdict(list)
    for r in (base if k==0 else [])+[x for f in glob.glob(f'raw/Aero_[FRS]*KIT0{k}.json') for x in rd(f)]:D[tuple(np.floor(r[1].mean(0)).astype(int))].append(r)
    du=[];dn=[];bad=Counter();hit=0
    for ii,(t,u,n,f,s) in enumerate(zip(T,U,N,F,o)):
        b=np.floor(t.mean(0)).astype(int);M=[r for e in np.ndindex(3,3,3) for r in D.get(tuple(b+np.array(e)-1),()) if np.abs(np.sort(r[1],0)-np.sort(t,0)).max()<.06 and fn(r[1])@f>.9]
        if not M:continue
        g=next((r[0] for r in M if 'Signal' in r[0]),0)      # keep faces that already work as a turn signal
        if g and s=='HeadLight':o[ii]=s=g
        hit+=1;r=next((r for r in M if r[0]==s),M[0]);bad[(s,r[0])]+=s!=r[0];i=[np.linalg.norm(r[1]-p,axis=1).argmin() for p in t];du.append(np.abs(r[2][i]-u).max());dn.append((r[3][i]*n).sum(1).min())
    print('KIT0%d'%k,len(T),'dropped zero',int((~ok).sum()),'in installed',hit,'slot changes',{a:c for a,c in bad.items() if c},'uv p50/99/max',np.percentile(du,[50,99,100]).round(4),'n',np.percentile(dn,[0,1]).round(3),'against',int(((F[:,None]*N).sum(2)<0).any(1).sum()),dict(Counter(o)))
    json.dump(dict(tri=T.tolist(),uv=U.tolist(),normal=N.tolist(),slot=o.tolist()),open(Q/f'shells/KIT0{k}.json','w'))
for nm,part in(('base_black','993RWB_BASE_A'),('hood_black','993RWB_KIT00_HOOD_A')):
    s=sh(part);w=(s[1]=='0x3b904e9a');q=w.copy();q[w]=tx('0x3b904e9a',s[2][w])[:,:,:3].max((1,2))<45
    json.dump(dict(tri=s[0][q].tolist()),open(Q/(nm+'.json'),'w'));print(nm,int(w.sum()),'black',int(q.sum()))
