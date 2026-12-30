"""rays from the eye to a grid over a mirror's box: count rays whose FIRST hit is a culled back face (see-through)
   or that pass the box with no front face and no mirror glass. usage: mirhole.py spec x0,y0,z0,x1,y1,z1 [eye]"""
import json,os,sys,numpy as np
s=json.load(open(sys.argv[1])); M=os.path.join(os.path.dirname(os.path.expanduser(s["out_dir"])),"meshes")
eye=np.array(eval(sys.argv[3]) if len(sys.argv)>3 else s["blueprint"]["cockpit_camera"],float)
lo,hi=np.array(eval(sys.argv[2])[:3],float),np.array(eval(sys.argv[2])[3:],float)
T=[];K=[]
for f in os.listdir(M):
    if not f.endswith(".json") or f=="car.json": continue
    try: J=json.load(open(os.path.join(M,f)))
    except Exception: continue
    for sl in J.get("slots",[]):
        if sl["slot"] in ("Glass","Window","Windows"): continue
        A=np.array(sl["positions"],float).reshape(-1,3,3)
        if not len(A): continue
        c=A.mean(1); m=np.all((c>lo-15)&(c<hi+15),axis=1)
        T.append(A[m]); K+= [(f,sl["slot"])]*int(m.sum())
T=np.concatenate(T); print("faces near",len(T))
bad=0;tot=0;where=[]
for x in np.linspace(lo[0],hi[0],4):
  for y in np.linspace(lo[1],hi[1],40):
    for z in np.linspace(lo[2],hi[2],30):
        d=np.array([x,y,z])-eye; L=np.linalg.norm(d); d/=L
        e1=T[:,1]-T[:,0]; e2=T[:,2]-T[:,0]; h=np.cross(d,e2); det=(e1*h).sum(1); ok=np.abs(det)>1e-9; inv=np.where(ok,1/np.where(ok,det,1),0)
        s_=eye-T[:,0]; u=(s_*h).sum(1)*inv; q=np.cross(s_,e1); v=(q@d)*inv; t=(e2*q).sum(1)*inv
        hit=(u>=0)&(v>=0)&(u+v<=1)&(t>1)&ok
        if not hit.any(): continue
        i=np.argmin(np.where(hit,t,1e9)); front=(np.cross(e1[i],e2[i])@-d)>0
        tot+=1
        if not front:
            # first face is culled: is there any front face behind it?
            fr=hit&((np.cross(e1,e2)@-d)>0)
            p_=eye+d*t[i]
            if not fr.any() and np.all((p_>=lo-1)&(p_<=hi+1)): bad+=1; where.append((K[i],p_.round(1)))
print("rays hitting the mirror area",tot,"see-through (only culled faces)",bad)
from collections import Counter; print(Counter([w[0] for w in where]).most_common(5)); print([w[1].tolist() for w in where[:6]])
