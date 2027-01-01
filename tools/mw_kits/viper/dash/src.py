import sys,os,numpy as np
sys.path.insert(0,'C:/Users/noust/OneDrive/Documents/claude/ps2motortown/tools')
import ps_to_mt as P
P.PS_SCALE=100.
g=P.load_src('C:/Users/noust/nfs-work/ac/viper/geo','AC_VIPER','COCKPIT_HR','A',{'src_scale':100.})
H={'left lamp':(390,466,236,298),'right lamp':(672,748,236,304),'round':(290,370,410,494)}
EYE=np.array([-58.7,-39,89.2]);W_,H_,F=1100,760,1500;t=np.array([19,-40,67.]);f=t-EYE;f/=np.linalg.norm(f);r=np.cross([0,0,1.],f);r/=np.linalg.norm(r);up=np.cross(f,r)
for gi,(m,tl) in enumerate(g):
    Q=np.array([[c[0] for c in q] for q in tl],float)*100;Q[:,:,1]*=-1;Q+=[-9,0,-11];D=Q-EYE;w=D@f
    X=W_/2+D@r/np.maximum(w,.1)*F;Y=H_/2-D@up/np.maximum(w,.1)*F;n=-np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]);fr=(n*(EYE-Q[:,0])).sum(1)
    for h,(a,b,c,d) in H.items():
        k=(w>5).all(1)&(w<120).all(1)&(X.max(1)>a)&(X.min(1)<b)&(Y.max(1)>c)&(Y.min(1)<d)&(abs(X.mean(1)-(a+b)/2)<60)&(abs(Y.mean(1)-(c+d)/2)<60)
        if k.any():print(h,'group',gi,m,'faces',k.sum(),'of',len(Q),'front-facing',(fr[k]>0).sum(),'x',Q[k][:,:,0].min().round(1),Q[k][:,:,0].max().round(1),'y',Q[k][:,:,1].min().round(1),Q[k][:,:,1].max().round(1),'z',Q[k][:,:,2].min().round(1),Q[k][:,:,2].max().round(1),'uv',np.array([[c[2] for c in q] for q in np.array(tl,dtype=object)[k]],float).reshape(-1,2).min(0).round(2),np.array([[c[2] for c in q] for q in np.array(tl,dtype=object)[k]],float).reshape(-1,2).max(0).round(2))
print([(i,m,len(t)) for i,(m,t) in enumerate(g) if i in(3,4,32,40,41,42,44)])
