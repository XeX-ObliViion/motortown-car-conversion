"""cabin faces whose centroid is outside the kit's side skin: depth outside, per cluster (ray to the outside hits no kit skin, hits one inward)"""
import json,numpy as np
j=json.load(open('v1/Body.json'));t=list(j['triangles'].values());s=np.array([j['materials'][x[0]][0] for x in t]);P=np.array([x[1] for x in t]);c=P.mean(1)
w=np.char.startswith(s,'Tex_ACZ33')&(abs(c[:,1])>50)&(c[:,2]<85)&(c[:,0]>-75)&(c[:,0]<90)
for k in range(6):
    d=json.load(open(f'snap_z1/shells/KIT0{k}.json'));T=np.array(d['tri']);r=[]
    for sg in(-1,1):
        q=c[w&(sg*c[:,1]>0)];A=T[(sg*T[:,:,1]>40).any(1)];a=A[:,0][:,[0,2]];u=A[:,1][:,[0,2]]-a;v=A[:,2][:,[0,2]]-a;D=u[:,0]*v[:,1]-u[:,1]*v[:,0];ok=abs(D)>1e-9;A,a,u,v,D=A[ok],a[ok],u[ok],v[ok],D[ok]
        for p in q:
            e=p[[0,2]]-a;l=(e[:,0]*v[:,1]-e[:,1]*v[:,0])/D;m=(u[:,0]*e[:,1]-u[:,1]*e[:,0])/D;h=(l>=0)&(m>=0)&(l+m<=1)
            if not h.any():continue
            y=sg*(A[h,0,1]+l[h]*(A[h,1,1]-A[h,0,1])+m[h]*(A[h,2,1]-A[h,0,1]));o=sg*p[1]-y.max()
            if o>0:r.append((*p,o))
    r=np.array(r)
    print('KIT0%d'%k,len(r),('max %.2f cm'%r[:,3].max(),'over 0.3 cm',int((r[:,3]>.3).sum()),r[:,:3].min(0).round(),r[:,:3].max(0).round()) if len(r) else '')
