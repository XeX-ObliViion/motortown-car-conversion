# matmap.py x0 x1 z0 z1 step  : letter = outermost surface seen from the side (new Kit 3 | original)
import json,numpy as np,sys
x0,x1,z0,z1,st=map(float,sys.argv[1:6]);kit=sys.argv[6]
def load(fs):
    M=[];T=[];W=[]
    for w,f in fs:
        d=json.load(open(f+'.json'));ml=d['materials']
        for t in d['triangles'].values():
            p=np.array(t[1],float)
            if p[:,1].min()>40 and p[:,0].max()>x0 and p[:,0].min()<x1 and p[:,2].max()>z0 and p[:,2].min()<z1:M.append(ml[t[0]][0]);T.append(p);W.append(w)
    return M,np.array(T),W
def show(fs):
    M,T,W=load(fs);X=np.arange(x0,x1,st);r=[]
    a,b,c=T[:,0],T[:,1],T[:,2];d=(b[:,0]-a[:,0])*(c[:,2]-a[:,2])-(c[:,0]-a[:,0])*(b[:,2]-a[:,2]);ok=d<-1e-9
    for z in np.arange(z1,z0,-st):
        l='';ys=[]
        for x in X:
            with np.errstate(all='ignore'):u=((x-a[:,0])*(c[:,2]-a[:,2])-(c[:,0]-a[:,0])*(z-a[:,2]))/d;v=((b[:,0]-a[:,0])*(z-a[:,2])-(x-a[:,0])*(b[:,2]-a[:,2]))/d
            k=(u>=0)&(v>=0)&(u+v<=1)&(abs(d)>1e-9);y=np.where(k,a[:,1]+u*(b[:,1]-a[:,1])+v*(c[:,1]-a[:,1]),-1)
            if not k.any():l+='.';continue
            i=y.argmax();n=M[i];ch={'Body_01':'p','Bottom':'b','Window':'w'}.get(n,'l');l+=ch.upper() if W[i]=='B' else ch
        r.append('%5.1f '%z+l)
    return r
n=[('B','raw/Body'),('h','N/Aero_Bonnet_KIT00')]+[('k',f'N/Aero_{s}_KIT0{kit}') for s in('FrontBumper','SideSkirt','RearBumper')]
o=[('B','K/BodyNoShell'),('k','K/shell_KIT0'+kit)]
print('x',x0,'->',x1,' UPPER=stock body  p paint b black l lamp/other')
for a,b in zip(show(n),show(o)):print(a,'|',b[6:])
