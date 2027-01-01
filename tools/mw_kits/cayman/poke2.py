import json,numpy as np
j=json.load(open('b2/v1/Body.json'));t=list(j['triangles'].values());s=np.array([j['materials'][x[0]][0] for x in t]);P=np.array([x[1] for x in t]);c=P.mean(1)
def out(k,w,ax):  # depth outside along ax (1 = side, 2 = up); nan = no skin
    T=np.array(json.load(open(f'snap_c2/shells/KIT0{k}.json'))['tri']);o=np.full(len(c),np.nan);ij=[0,3-ax]
    for sg in((-1,1) if ax==1 else (1,)):
        A=T[(sg*T[:,:,ax]>40).any(1)];a=A[:,0][:,ij];u=A[:,1][:,ij]-a;v=A[:,2][:,ij]-a;D=u[:,0]*v[:,1]-u[:,1]*v[:,0];ok=abs(D)>1e-9;A,a,u,v,D=A[ok],a[ok],u[ok],v[ok],D[ok]
        for i in np.flatnonzero(w&(sg*c[:,ax]>0)):
            e=c[i,ij]-a;l=(e[:,0]*v[:,1]-e[:,1]*v[:,0])/D;m=(u[:,0]*e[:,1]-u[:,1]*e[:,0])/D;h=(l>=0)&(m>=0)&(l+m<=1)
            if h.any():o[i]=sg*c[i,ax]-(sg*(A[h,0,ax]+l[h]*(A[h,1,ax]-A[h,0,ax])+m[h]*(A[h,2,ax]-A[h,0,ax]))).max()
    return o
cab=np.char.startswith(s,'Tex_ACCAY')
for ax,w in((1,cab&(abs(c[:,1])>50)&(c[:,2]<85)&(c[:,0]>-75)&(c[:,0]<90)),(2,cab&(c[:,2]>60))):
    b=out(0,w,ax)
    for k in range(1,6):
        o=out(k,w,ax);n=np.flatnonzero((o>.1)&~(b>.1));g=np.flatnonzero((o>.1)&(b>.1)&(o-b>.3));print('axis',ax,'KIT0%d'%k,'new',len(n),'deeper',len(g))
        for i in n[np.argsort(-o[n])][:8]:print('   ',s[i],c[i].round(1),'out',o[i].round(2),'stock',b[i].round(2))
