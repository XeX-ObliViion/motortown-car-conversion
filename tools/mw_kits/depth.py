"""signed gap kit - stock along y, side view grid; for every kit"""
from prep import *
import sys
from PIL import Image
xs=np.arange(-160,150,1.);zs=np.arange(4,84,1.)
def ymap(T):
    out=np.full((len(zs),len(xs)),np.nan)
    for t in T:
        a,b,c=t[:,[0,2]];d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(d)<1e-6:continue
        i=np.where((xs>=t[:,0].min())&(xs<=t[:,0].max()))[0];k=np.where((zs>=t[:,2].min())&(zs<=t[:,2].max()))[0]
        if not len(i) or not len(k):continue
        X,Z=np.meshgrid(xs[i],zs[k]);u=((X-a[0])*(c[1]-a[1])-(Z-a[1])*(c[0]-a[0]))/d;v=((b[0]-a[0])*(Z-a[1])-(b[1]-a[1])*(X-a[0]))/d
        o=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6);y=t[0,1]+u*(t[1,1]-t[0,1])+v*(t[2,1]-t[0,1]);S=out[np.ix_(k,i)];y=np.where(o,y,np.nan);out[np.ix_(k,i)]=np.fmax(S,y)
    return out
def side(n):
    M,T,U,N=shell(n);n_=norm_of(T);g=(T[:,:,1].min(1)>30)&(M!='WINDOW_TOP')&(n_[:,1]>0);return ymap(T[g])
s=side('CLIO_KIT00_BODY_A')
if __name__=='__main__':
    for k in range(1,6):
        d=side(f'CLIO_KIT0{k}_BODY_A')-s;ok=~np.isnan(d);print(f'KIT0{k}','area % behind stock >0.3cm',round((d[ok]<-.3).mean()*100,1),'>1cm',round((d[ok]<-1).mean()*100,1),'>3cm',round((d[ok]<-3).mean()*100,1),'| proud >0.3',round((d[ok]>.3).mean()*100,1),'min/max',d[ok].min().round(1),d[ok].max().round(1))
        q=np.nan_to_num(np.clip(d/6,-1,1));I=np.stack([1-np.clip(q,0,1),1-abs(q),1-np.clip(-q,0,1)],2)
        Image.fromarray((I[::-1]*255).astype('uint8')).resize((930,240),0).save(f'out/depth{k}.png')
    S=Image.new('RGB',(1880,740));[S.paste(Image.open(f'out/depth{k}.png'),((k-1)%2*940,(k-1)//2*245)) for k in range(1,6)];S.save('out/depth.png')
