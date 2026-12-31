"""python poke.py BUILD : cabin vertices of Body that lie outside each kit's skin (height map from above + side map)"""
import sys,json,numpy as np
from collections import Counter
B=sys.argv[1]
def rd(f):
    j=json.load(open(f));K=list(j['triangles']);return K,np.array([j['materials'][j['triangles'][k][0]][0] for k in K]),np.array([j['triangles'][k][1] for k in K])
def hmap(T,a,b,c,q,sgn=1):
    """outermost c over the (a,b) plane at points q"""
    out=np.full(len(q),np.nan)
    A,Bb,C=T[:,0],T[:,1],T[:,2];D=(Bb[:,a]-A[:,a])*(C[:,b]-A[:,b])-(Bb[:,b]-A[:,b])*(C[:,a]-A[:,a]);D=np.where(abs(D)<1e-6,np.nan,D)
    for i in range(0,len(q),400):
        x=q[i:i+400,a][:,None];y=q[i:i+400,b][:,None]
        u=((x-A[:,a])*(C[:,b]-A[:,b])-(y-A[:,b])*(C[:,a]-A[:,a]))/D;v=((Bb[:,a]-A[:,a])*(y-A[:,b])-(Bb[:,b]-A[:,b])*(x-A[:,a]))/D
        g=(u>=0)&(v>=0)&(u+v<=1);z=A[:,c]+u*(Bb[:,c]-A[:,c])+v*(C[:,c]-A[:,c]);z=np.where(g,z,-1e9);out[i:i+400]=z.max(1)
    return out
if __name__=='__main__':
    K,m,T=rd(f'{B}/Body.json');g=np.array([s.startswith('Tex_ACVIP') or s=='Bottom' for s in m])
    ids=np.where(g)[0];V=T[ids].reshape(-1,3);u,inv=np.unique(V.round(2),axis=0,return_inverse=True);inv=inv.ravel()
    sel=(abs(u[:,1])>58)|(u[:,0]<-145)|(u[:,0]>45)
    u=u[sel];keep=np.where(sel)[0]
    for k in sys.argv[2:]:
        S=np.concatenate([rd(f'{B}/Aero_{p}Bumper_{k}.json')[2] for p in('Front','Rear')]);S=np.concatenate([S,rd('raw/Aero_Bonnet_KIT00.json')[2]])
        q=u.copy();q[:,1]=abs(q[:,1]);SS=S[S[:,:,1].min(1)>-5]
        top=hmap(SS,0,1,2,q);side=hmap(SS,0,2,1,q)
        d=np.where(top>-1e8,q[:,2]-top,-99);e=np.where(side>-1e8,q[:,1]-side,-99)
        o_=((d>-.2)&(d<9)&(q[:,2]<82)&(q[:,2]>50))|(e>-.2)&(e<9)&(q[:,2]<70);o=np.zeros(len(sel),bool);o[keep]=o_;w_=np.full(len(sel),-99.);w_[keep]=np.maximum(np.where((d<9)&(q[:,2]>50),d,-99),np.where((q[:,2]<70)&(e<9),e,-99));print(k,'vertices outside',o.sum())
        t=o[inv].reshape(-1,3).any(1);c=T[ids[t]]
        for s in sorted(set(m[ids[t]])):
            h=m[ids[t]]==s;w=c[h].reshape(-1,3);dd=w_[inv].reshape(-1,3)[t][h].max();print('   ',s,h.sum(),'x',w[:,0].min().round(),w[:,0].max().round(),'|y|',abs(w[:,1]).min().round(),abs(w[:,1]).max().round(),'z',w[:,2].min().round(),w[:,2].max().round(),'worst',round(float(dd),2))
