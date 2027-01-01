"""tyre against paint, liners and cabin: sampled tyre points that lie inside a thin shell hit, per kit; old wheel for comparison"""
import json,numpy as np
S=.6466
def rd(f):
    j=json.load(open(f));t=list(j['triangles'].values());return np.array([x[1] for x in t])
def seg(P,Q,T):
    """number of segments P-Q that cross triangles T"""
    a=T[:,0];e1=T[:,1]-a;e2=T[:,2]-a;H=[]
    for p,q in zip(P,Q):
        d=q-p;h=np.cross(d,e2);z=(e1*h).sum(1);z=np.where(abs(z)<1e-9,1e-9,z);s=p-a;u=(s*h).sum(1)/z;r=np.cross(s,e1);v=(r@d)/z;w=(e2*r).sum(1)/z
        g=(u>=0)&(v>=0)&(u+v<=1)&(w>=0)&(w<=1)
        if g.any():H.append((p+d*w[g][0]).round(1))
    return H
an=np.arange(0,360,6)*np.pi/180
for k in range(5):
    T=np.concatenate([rd(f'w2/{n}.json') for n in('Body',f'Aero_FrontBumper_KIT0{k}',f'Aero_RearBumper_KIT0{k}')]);T=T[T[:,:,1].max(1)<-40]
    for ax,x,z,old,new in(('front',130,20,(63.69,86.18),(65.9,90.4)),('rear',-138,20,(63.69,86.18),(62.2,90.7))):
        for tag,(i,o),X in(('old',old,130 if x>0 else -140),('new',new,x)):
            for zz in(z,z+5):
                L=[]
                for r in(33.1,30):L.append(np.stack([X+r*np.cos(an),0*an,zz+r*np.sin(an)],1))
                C=np.concatenate(L);C=C[C[:,2]>-12];P=C.copy();Q=C.copy();P[:,1]=-i;Q[:,1]=-o;V=T[(abs(T[:,:,0]-X).min(1)<40)];h=seg(P,Q,V)
                if tag=='new' or h:print('KIT0%d'%k,ax,tag,'hub z',zz,'crossings',len(h),(np.min(h,0),np.max(h,0)) if h else '')
