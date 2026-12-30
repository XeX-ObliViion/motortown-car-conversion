# gapmap.py kit x0 x1 z0 z1 step : side view, stock minus kit in mm where both have an outward paint face (+ = stock proud), kit y above
import json,numpy as np,sys
kit=sys.argv[1];x0,x1,z0,z1,st=map(float,sys.argv[2:7])
def P(f):
    d=json.load(open(f+'.json'));ml=d['materials'];t=np.array([t[1] for t in d['triangles'].values() if ml[t[0]][0]=='Body_01'],float)
    return t[(t[:,:,1].min(1)>30)&(t[:,:,0].max(1)>x0)&(t[:,:,0].min(1)<x1)&(t[:,:,2].max(1)>z0)&(t[:,:,2].min(1)<z1)]
def Y(T,X,Z):
    a,b,c=T[:,0],T[:,1],T[:,2];d=(b[:,0]-a[:,0])*(c[:,2]-a[:,2])-(c[:,0]-a[:,0])*(b[:,2]-a[:,2]);T=T[abs(d)>1e-7];a,b,c=T[:,0],T[:,1],T[:,2];d=d[abs(d)>1e-7];o=np.full(X.shape,np.nan)
    for i in np.ndindex(X.shape):
        x,z=X[i],Z[i];u=((x-a[:,0])*(c[:,2]-a[:,2])-(c[:,0]-a[:,0])*(z-a[:,2]))/d;v=((b[:,0]-a[:,0])*(z-a[:,2])-(x-a[:,0])*(b[:,2]-a[:,2]))/d;k=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)
        if k.any():o[i]=(a[:,1]+u*(b[:,1]-a[:,1])+v*(c[:,1]-a[:,1]))[k].max()
    return o
X,Z=np.meshgrid(np.arange(x0,x1,st),np.arange(z1,z0,-st));s=Y(P('raw/Body'),X,Z);k=Y(np.concatenate([P(f'N/Aero_{n}_KIT0{kit}') for n in('FrontBumper','SideSkirt','RearBumper')]),X,Z)
if len(sys.argv)>7:o=Y(P(f'K/shell_KIT0{kit}'),X,Z)
print('stock-kit mm; -- no kit; .. no stock');print('      '+''.join('%5d'%v for v in X[0]))
for r in range(len(X)):print('%5.1f '%Z[r,0]+''.join('   --' if np.isnan(k[r,c]) else '   ..' if np.isnan(s[r,c]) else '%5d'%round((s[r,c]-k[r,c])*10) for c in range(X.shape[1])))
if len(sys.argv)>7:
    for t,m in(('kit y',k),('orig y',o)):
        print(t)
        for r in range(len(X)):print('%5.1f '%Z[r,0]+''.join('   --' if np.isnan(m[r,c]) else '%5.1f'%m[r,c] for c in range(X.shape[1])))
