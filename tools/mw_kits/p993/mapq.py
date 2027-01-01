exec(open('diffk.py').read().split("def key(")[0])
from PIL import Image
S={k:sh(f'993RWB_KIT0{k}_BODY_A') for k in range(6)};B=sh('993RWB_BASE_A')
A={h:np.array(Image.open(f'tex/{h[2:].upper().zfill(8)}.png').convert('RGBA')) for h in('0x3b904e9a','0x12cdb35a')}
print('badge alpha values',np.unique(A['0x3b904e9a'][:,:,3],return_counts=True))
W=np.array([(1,1,1),(4,1,1),(1,4,1),(1,1,4),(2,2,.5)],float);W/=W.sum(1,keepdims=True)
def tx(h,U):
    a=A[h];q=(W@U).reshape(-1,2)%1;return a[(q[:,1]*a.shape[0]).astype(int)%a.shape[0],(q[:,0]*a.shape[1]).astype(int)%a.shape[1]].reshape(len(U),-1,4).astype(int)
def sect(x):
    return 'dark' if x[:,:3].max()<45 else 'art'
for nm,s in [('BASE',B)]+[('KIT0%d'%k,S[k]) for k in S]:
    T,H,U,N=s;w=np.flatnonzero(H=='0x3b904e9a');X=tx('0x3b904e9a',U[w]);c=T[w].mean(1);ar=np.linalg.norm(np.cross(T[w][:,1]-T[w][:,0],T[w][:,2]-T[w][:,0]),axis=1)/2
    d=X[:,:,:3].max((1,2))<45;v=U[w][:,:,1].mean(1)%1;u=U[w][:,:,0].mean(1)%1
    print(nm,'badge faces',len(w),'all dark',int(d.sum()),'area',int(ar[d].sum()),'| lettering',int((~d&(v>.86)).sum()),'crest',int((~d&(v<.86)&(u<.6)).sum()),'swatch',int((~d&(v<.86)&(u>=.6)).sum()))
    z=~d
    for nn,q in(('letter',z&(v>.86)),('crest',z&(v<.86)&(u<.6)),('swatch',z&(v<.86)&(u>=.6))):
        if q.any():print('    ',nn,c[q].min(0).round(),c[q].max(0).round(),'area',int(ar[q].sum()))
    for h in('0x12cdb35a','0x2b52399'):
        w=np.flatnonzero(H==h)
        if not len(w):continue
        X=tx('0x12cdb35a',U[w]).mean(1);am=(X[:,0]>90)&(X[:,0]>1.5*X[:,2])&(X[:,0]>1.3*X[:,1]);c=T[w].mean(1);L=c[:,1]<0
        for nn,q in(('AMBER',am),('other',~am)):
            if (q&L).any():print('     lamp',h,nn,int((q&L).sum()),c[q&L].min(0).round(),c[q&L].max(0).round())
# installed slots of those faces
from collections import defaultdict
J=json.load(open('raw/Body.json'));D=defaultdict(list)
for m,t,u in J['triangles'].values():
    t=np.array(t);D[tuple(np.round(t.mean(0)).astype(int))].append((t.mean(0),J['materials'][m][0]))
for nm,s,lim in(('BASE',B,(-999,999)),('KIT00',S[0],(-146,158))):
    T,H,U,N=s;C=defaultdict(Counter)
    for t,h in zip(T,H):
        c=t.mean(0)
        if not lim[0]<c[0]<lim[1]:continue
        b=np.round(c).astype(int);r=sorted({x[1] for e in np.ndindex(3,3,3) for x in D.get(tuple(b+np.array(e)-1),()) if np.abs(x[0]-c).max()<.12});C[h]['+'.join(r) or 'none']+=1
    for h in C:print(nm,h,C[h].most_common(6))
