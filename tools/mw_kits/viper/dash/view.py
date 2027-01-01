import json,sys,numpy as np
from PIL import Image
# view.py mesh.json out.png [twosided]: what the driver sees at the dash, back faces culled, each slot its own colour / dial art
j=json.load(open(sys.argv[1]));two=len(sys.argv)>3
EYE=np.array(j.get('eye') or json.load(open('C:/Users/noust/OneDrive/Documents/claude/ps2motortown/cars/mw_viper.json',encoding='utf-8'))['blueprint']['cockpit_camera'],float)
W,H,F=1100,760,1500;t=np.array([19,-40,67.])
f=t-EYE;f/=np.linalg.norm(f);r=np.cross([0,0,1.],f);r/=np.linalg.norm(r);up=np.cross(f,r)
mt=[m[0] for m in j['materials']];K=list(j['triangles']);P=np.array([j['triangles'][k][1] for k in K],float);M=np.array([j['triangles'][k][0] for k in K]);UV=np.array([j['triangles'][k][2] for k in K],float)
D=P-EYE;w=D@f;ok=(w>5).all(1);n=-np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);face=(n*(EYE-P[:,0])).sum(1)>0
if not two:ok&=face
X=W/2+D@r/np.maximum(w,.1)*F;Y=H/2-D@up/np.maximum(w,.1)*F
ok&=(X.max(1)>0)&(X.min(1)<W)&(Y.max(1)>0)&(Y.min(1)<H)&~np.isin(M,[i for i,m in enumerate(mt) if m in('Window','Glass') or 'SW_' in m])
Z=np.zeros((H,W));I=np.full((H,W),-1);B=np.zeros((H,W,2))
for k in np.where(ok)[0]:
    x,y,q=X[k],Y[k],1/w[k];x0,x1=int(max(0,x.min())),int(min(W-1,x.max()+1));y0,y1=int(max(0,y.min())),int(min(H-1,y.max()+1))
    d=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
    if abs(d)<1e-9 or x1<x0 or y1<y0:continue
    gx,gy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
    a=((y[1]-y[2])*(gx-x[2])+(x[2]-x[1])*(gy-y[2]))/d;b=((y[2]-y[0])*(gx-x[2])+(x[0]-x[2])*(gy-y[2]))/d;c=1-a-b
    z=a*q[0]+b*q[1]+c*q[2];s=Z[y0:y1+1,x0:x1+1];h=(a>=0)&(b>=0)&(c>=0)&(z>s)
    if not h.any():continue
    s[h]=z[h];I[y0:y1+1,x0:x1+1][h]=k
    uv=(a[...,None]*q[0]*UV[k,0]+b[...,None]*q[1]*UV[k,1]+c[...,None]*q[2]*UV[k,2])/np.maximum(z,1e-9)[...,None];B[y0:y1+1,x0:x1+1][h]=uv[h]
rng=np.random.RandomState(4);col=rng.randint(40,160,(len(mt),3));im=np.full((H,W,3),(255,0,255),float);v=I>=0
L=abs((n/np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None])@np.array([-.6,.4,.7]))
im[v]=col[M[I[v]]]*(.4+.8*L[I[v]])[:,None]
A=np.array(Image.open('C:/Users/noust/nfs-work/ac/viper/textures/int_gauges.dds').convert('RGB')).astype(float)
g=v&np.isin(M[np.maximum(I,0)],[i for i,m in enumerate(mt) if m=='Gauges' or 'DIALS' in m]);uv=B[g];im[g]=A[(uv[:,1]%1*A.shape[0]).astype(int)%A.shape[0],(uv[:,0]%1*A.shape[1]).astype(int)%A.shape[1]]
Image.fromarray(np.clip(im,0,255).astype('u1')).save(sys.argv[2]);np.savez_compressed(sys.argv[2][:-4]+'.npz',I=I,Z=Z)
print('eye',EYE);hid,ct=np.unique(M[I[v]],return_counts=True);print([(mt[i],c) for i,c in zip(hid,ct)],'nothing',(~v).sum())
