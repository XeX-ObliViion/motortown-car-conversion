import sys   # usage: python wid.py <meshes.npz>
import numpy as np
from c import axes,proj
from PIL import Image
Z=np.load('cams.npz');z=np.load(sys.argv[1]);parts=['Body','Bonnet','FrontBumper','RearBumper','SideSkirts']
X=np.concatenate([z[k+'_pos'].reshape(-1,3) for k in parts]).astype(float);T=X.reshape(-1,3,3);E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]])
t=np.linspace(0,1,9)[None,:,None];D=(E[:,:1]*(1-t)+E[:,1:]*t).reshape(-1,3)
def width(n,x0,rows):
    p=Z[f'c{n}'];q=proj(p,D)
    for v,uL,uR in rows:
        k=abs(q[:,1]-v)<1.2;i=np.where(k)[0];a,b=i[q[i,0].argmin()],i[q[i,0].argmax()];s=abs(D[b,0]-p[0])/p[7]
        print(n,'row',v,'photo',uL,uR,'ours',q[a,0].round(),q[b,0].round(),'ours pt',D[b].round(1),'too wide by cm L R',round((uL-q[a,0])*s,1),round((q[b,0]-uR)*s,1))
width(7,-131,[(345,232,757),(365,224,766),(380,218,775),(400,214,780),(420,209,786),(440,205,792),(480,205,792),(520,209,789),(540,218,780)])
width(1,131,[(300,165,824),(340,149,842),(375,148,843),(400,144,847),(430,141,851)])
def sec(x,name,zs):
    k=abs(D[:,0]-x)<1.5;r=[]
    for h in zs:
        m=k&(abs(D[:,2]-h)<1.5);r.append((h,round(float(abs(D[m,1]).max()),1) if m.any() else None))
    print(name,x,r)
for x in(131.5,100,-100,-131,-165):sec(x,'our half width',[20,30,41,49,57,62,68,74,80])
