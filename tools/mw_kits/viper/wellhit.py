import json,numpy as np
from collections import Counter
# lining (new faces) vs each kit's Bottom: signed side by nearest-face normal, sampled
def L(f):
    j=json.load(open(f));v=list(j['triangles'].values());return np.array([t[1] for t in v],float),np.array([j['materials'][t[0]][0] for t in v])
import sys
for nm in sys.argv[1:]:
    T,m=L(nm);old,_=L('mine/Body_b0.json');S={tuple(np.round(t,2).ravel()) for t in old};k=np.array([tuple(np.round(t,2).ravel()) not in S for t in T])&(m=='Tex_ACVIP_PLAST');A=T[k]
    g=[(i/8,j/8) for i in range(9) for j in range(9-i)];P=np.concatenate([A[:,0]+u*(A[:,1]-A[:,0])+v*(A[:,2]-A[:,0]) for u,v in g])
    for K in range(5):
        W,wm=L(f'b1/Aero_RearBumper_KIT0{K}.json');W=W[(wm=='Bottom')&(abs(W[:,:,0]+124.7).min(1)<45)&(W[:,:,2].max(1)>45)]
        # well top height above each lining point: vertical ray up hitting the well roof = point is inside the well
        a,b,c=W[:,0],W[:,1],W[:,2];D=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]);D=np.where(abs(D)<1e-9,np.nan,D)
        x,y,z=P.T[:,:,None];u=((x-a[:,0])*(c[:,1]-a[:,1])-(y-a[:,1])*(c[:,0]-a[:,0]))/D;v=((b[:,0]-a[:,0])*(y-a[:,1])-(b[:,1]-a[:,1])*(x-a[:,0]))/D
        h=np.where((u>=0)&(v>=0)&(u+v<=1),a[:,2]+u*(b[:,2]-a[:,2])+v*(c[:,2]-a[:,2])-z,-1e9).max(1);q=h>.1
        print(nm,'KIT0%d'%K,'samples under the well roof',int(q.sum()),'of',len(P),'deepest',round(float(h[q].max()),1) if q.any() else 0)
