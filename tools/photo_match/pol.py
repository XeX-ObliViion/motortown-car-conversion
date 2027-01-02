"""polar unwrap round each hub: columns = angle (0 = front, 90 = top, 180 = rear), rows = radius in cm, on the plane of the arch edge. photo above, ours below.
python pol.py <meshes.npz> [photo folder]  (needs cams.npz and bl/ from blend.py here)"""
import numpy as np,sys
from PIL import Image,ImageDraw
photos=sys.argv[2] if len(sys.argv)>2 else 'photos'
import c
k=np.load('cams.npz')
Z=c.z
def hub(n):
    a=Z[n+'_pos'].astype(float).reshape(-1,3);return a.min(0),a.max(0)
for n in('Wheel_FL','Wheel_RL'):print(n,[v.round(1) for v in hub(n)])
H={'F':(131.5,30.5),'R':(-131.0,30.5)}
def unwrap(img,p,x,z,y,a0=-30,a1=210,r0=24,r1=44):
    A=np.linspace(a0,a1,1440);R=np.linspace(r1,r0,300);a,r=np.meshgrid(np.radians(A),R)
    X=np.stack([x+r*np.cos(a),np.full_like(a,y),z+r*np.sin(a)],-1).reshape(-1,3);uv=c.proj(p,X)
    I=np.asarray(img,float);u,v=uv[:,0].clip(0,I.shape[1]-2),uv[:,1].clip(0,I.shape[0]-2);i,j=u.astype(int),v.astype(int);f,g=(u-i)[:,None],(v-j)[:,None]
    o=I[j,i]*(1-f)*(1-g)+I[j,i+1]*f*(1-g)+I[j+1,i]*(1-f)*g+I[j+1,i+1]*f*g
    o[(uv[:,0]<0)|(uv[:,0]>=I.shape[1]-1)|(uv[:,1]<0)|(uv[:,1]>=I.shape[0]-1)]=255
    return Image.fromarray(o.reshape(300,1440,3).astype('uint8'))
def grid(im):
    d=ImageDraw.Draw(im)
    for a in range(-30,211,10):x=(a+30)*6;d.line([(x,0),(x,299)],fill=(255,255,0) if a%30==0 else (150,150,60));d.text((x+2,1),str(a),fill=(255,255,255))
    for r in range(24,45,2):y=(44-r)*15;d.line([(0,y),(1440,y)],fill=(0,255,255) if r%10==0 else (70,130,130));d.text((2,y),str(r),fill=(255,255,255))
    return im
if __name__=='__main__':
    for w,n,cam in(('F',4,'c4'),('R',4,'c4'),('F',11,'c11'),('R',12,'c12')):
        zc=(hub('Wheel_FL' if w=='F' else 'Wheel_RL'));x=H[w][0];z=29.3
        o=Image.new('RGB',(1440,610))
        P=Image.open(f'{photos}/p{n:02d}.png').convert('RGB');G=Image.open(f'bl/m{n:02d}.jpg').crop((1982,0,2973,661))
        for j,q in enumerate((P,G)):o.paste(grid(unwrap(q,k[cam],x,z,-91)),(0,j*305))
        o.save(f'pol_{w}{n}.png')
