import numpy as np
from hmap import *
from PIL import Image,ImageDraw
o=np.load('orig.npz');l=np.load('../lead2l/meshes.npz')
A=hmap(np.concatenate([o[k+'_pos'] for k in('BODY.5','F_BUMP.1','R_BUMP.2','HOOD.2')]));ks=('Body','FrontBumper','RearBumper','SideSkirts','Bonnet');sl=[str(s) for s in l['slots']]
B=hmap(np.concatenate([l[k+'_pos'][l[k+'_slot'][:,0]==sl.index('Paint')] for k in ks]).astype(float));np.savez('maps.npz',A=A,B=B)
d=B-A;im=np.zeros(d.shape+(3,),'uint8')
v=np.nan_to_num(d,nan=-99);q=np.clip((v+3)/12,0,1);im[...,0]=q*255;im[...,1]=(abs(v)<.15)*255;im[...,2]=(1-q)*255;im[v==-99]=90;im[np.isnan(A)&~np.isnan(B)]=(255,255,0);im[~np.isnan(A)&np.isnan(B)]=(0,255,255)
i=Image.fromarray(im[::-1]).resize((d.shape[1]*2,d.shape[0]*2),0);r=ImageDraw.Draw(i)
for x in range(-220,236,20):r.line([((x-X0)*4,0),((x-X0)*4,i.height)],fill=(255,255,255));r.text(((x-X0)*4+2,2),str(x),fill=(255,255,255))
for z in range(10,142,10):r.line([(0,(Z1-z)*4),(i.width,(Z1-z)*4)],fill=(150,150,150));r.text((2,(Z1-z)*4),str(z),fill=(255,255,255))
i.save('cmpmap.png');print(i.size)
