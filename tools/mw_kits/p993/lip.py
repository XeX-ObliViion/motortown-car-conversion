import json,numpy as np
from collections import Counter
def vis(S,D,mask_box):
    """share of signal face sample points not covered by any other face, seen along direction D (towards viewer)"""
    T=np.array(S['tri']);s=np.array(S['slot']);c=T.mean(1);D=np.array(D,float);D/=np.linalg.norm(D)
    near=(c[:,0]>150)&(c[:,1]<-30);V=T[near];vs=s[near];e1=V[:,1]-V[:,0];e2=V[:,2]-V[:,0];N=-np.cross(e1,e2)
    idx=np.where((s=='LeftSignalLight')&(c[:,0]>150)&(c[:,1]<0))[0];tot=0;see=0;blk=Counter()
    for i in idx:
        n=-np.cross(T[i,1]-T[i,0],T[i,2]-T[i,0]);a=np.linalg.norm(n)/2
        if n@D<=0:continue
        o=T[i].mean(0);P=np.cross(D,e2);det=(e1*P).sum(1);ok=np.abs(det)>1e-9;inv=np.where(ok,1/np.where(ok,det,1),0)
        tv=o-V[:,0];u=(tv*P).sum(1)*inv;q=np.cross(tv,e1);v=(q@D)*inv;t=(e2*q).sum(1)*inv
        h=ok&(u>=0)&(v>=0)&(u+v<=1)&(t>.01)&(N@D>0);w=a*(n@D)/np.linalg.norm(n);tot+=w
        if h.any():j=np.where(h)[0][t[h].argmin()];blk[(vs[j],round(float(t[h].min()),1))]+=1
        else:see+=w
    return round(tot,1),round(see,1),blk.most_common(5)
for k in(0,1,4):
    S=json.load(open(f'snap_r1/shells/KIT0{k}.json'))
    for n,D in dict(front=(1,0,0),f30=(.87,-.5,.1),f45=(1,-1,.15),f60=(.5,-.87,.1),side=(0,-1,0)).items():print('kit',k,n,'facing area, visible area, blockers',vis(S,D,0))
# arch openings: paint silhouette by height, left side, first paint or trim face from the side
S={k:json.load(open(f'snap_r1/shells/KIT0{k}.json')) for k in(0,5)};B=json.load(open('C:/Users/noust/mt-work/p993_kits_0101/build1/v1/Body.json'))
bt=np.array([t[1] for t in B['triangles'].values() if B['materials'][t[0]][0] in('Body','Windows')])
for k in(0,5):
    T=np.array(S[k]['tri']);T=np.concatenate([T[np.array(S[k]['slot'])=='Body'],bt]);N=-np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);N/=np.linalg.norm(N,axis=1)[:,None]+1e-12;T=T[(N[:,1]<-.05)&(T[:,:,1].min(1)<-55)]
    for nm,x0 in(('front',117.1),('rear',-104)):
        r=[]
        for z in(15,20,25,30,35,40,45,50):
            X=[]
            for a,b in((0,1),(1,2),(2,0)):
                p,q=T[:,a],T[:,b];m=(p[:,2]-z)*(q[:,2]-z)<0;f=(z-p[m,2])/(q[m,2]-p[m,2]);X+=list(p[m,0]+f*(q[m,0]-p[m,0]))
            X=np.array(X);l=X[X<x0-3];g=X[X>x0+3]
            if len(l) and len(g):r.append((z,round(l.max(),1),round(g.min(),1),round((l.max()+g.min())/2,1)))
        print('kit',k,nm,'z, behind, ahead, middle',r)
