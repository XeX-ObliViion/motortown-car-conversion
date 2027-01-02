import numpy as np
from PIL import Image,ImageDraw
l=np.load('../lead2l/meshes.npz');o=np.load('orig.npz');sl=[str(s) for s in l['slots']]
# front and rear views of the lead bumpers by source group; top map of the bonnet
def ras(T,a,b,c,A0,A1,B0,B1,g,ids):
    W,H=int((A1-A0)/g),int((B1-B0)/g);D=np.full((H,W),-1e9);I=np.full((H,W),-1)
    for n,t in enumerate(T):
        u=(t[:,a]-A0)/g;v=(t[:,b]-B0)/g;y=t[:,2] if c==2 else t[:,0]*c
        i0,i1=int(max(0,np.ceil(u.min()-.5))),int(min(W-1,np.floor(u.max()-.5)));j0,j1=int(max(0,np.ceil(v.min()-.5))),int(min(H-1,np.floor(v.max()-.5)))
        q=(u[1]-u[0])*(v[2]-v[0])-(u[2]-u[0])*(v[1]-v[0])
        if i1<i0 or j1<j0 or abs(q)<1e-9:continue
        uu,vv=np.meshgrid(np.arange(i0,i1+1)+.5,np.arange(j0,j1+1)+.5);s=((uu-u[0])*(v[2]-v[0])-(u[2]-u[0])*(vv-v[0]))/q;r=((u[1]-u[0])*(vv-v[0])-(uu-u[0])*(v[1]-v[0]))/q
        k=(s>=-1e-6)&(r>=-1e-6)&(s+r<=1+1e-6);yy=y[0]+s*(y[1]-y[0])+r*(y[2]-y[0]);R=D[j0:j1+1,i0:i1+1];k&=yy>R;R[k]=yy[k];I[j0:j1+1,i0:i1+1][k]=ids[n]
    return D,I
if __name__=='__main__':
    for part,c,B0,B1 in(('FrontBumper',1,2,66),('RearBumper',-1,2,70)):
        src=l[part+'_source'];un=sorted(set(src));ids=np.array([un.index(s) for s in src]);D,I=ras(l[part+'_pos'].astype(float),1,2,c,-102,102,B0,B1,.2,ids)
        pal=np.random.RandomState(4).randint(60,255,(len(un)+1,3));pal[-1]=20;im=Image.fromarray(pal[I].astype('uint8')[::-1]);d=ImageDraw.Draw(im)
        for i,n in enumerate(un):
            k=np.argwhere(I==i)
            if len(k)>30:j=k[len(k)//2];d.text((j[1]-10,im.height-j[0]-5),n,fill=(0,0,0))
        for y in range(-100,101,10):d.line([((y+102)*5,0),((y+102)*5,6)],fill=(255,255,255));d.text(((y+102)*5,6),str(y),fill=(255,255,255))
        for z in range(10,66,10):d.text((0,(B1-z)*5),str(z),fill=(255,255,255))
        im.save('src_'+part+'.png')
    P=lambda z,k:z[k+'_pos'].astype(float)
    Dl,_=ras(P(l,'Bonnet')[np.isin(l['Bonnet_source'],['bonnet2'])],0,1,2,96,218,-76,76,.5,np.zeros(99999,int));Do,_=ras(P(o,'HOOD.2'),0,1,2,96,218,-76,76,.5,np.zeros(99999,int));np.savez('hood.npz',L=Dl,O=Do)
    d=np.where((Dl>-1e8)&(Do>-1e8),Dl-Do,np.nan);print('hood lead minus orig, rows x, cols y 0..70 step 10')
    for x in range(100,216,6):print(x,[('%.1f'%d[int((y+76)/.5),int((x-96)/.5)]) for y in range(0,74,8)],'orig z',[('%.0f'%v) for v in Do[[int((y+76)/.5) for y in range(0,74,8)],int((x-96)/.5)]])
    for s in('cell','slot','new'):
        p=l['Bonnet_pos'][l['Bonnet_source']==s].astype(float);c=p.mean(1);k=c[:,1]>2;print(s,p[k].reshape(-1,3).min(0).round(1),p[k].reshape(-1,3).max(0).round(1))
