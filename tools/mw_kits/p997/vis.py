"""vis.py DIR KIT : cabin and lining surfaces visible from OUTSIDE. Rays from a dome of eyes to a grid over the car; first surface facing the eye (glass stops the ray)."""
import json,sys,numpy as np
from collections import defaultdict
D,k=sys.argv[1:3];S=[]
for n in['Body','Aero_Bonnet_KIT00','Aero_FrontBumper_'+k,'Aero_RearBumper_'+k]:
    j=json.load(open(f'{D}/{n}.json'))
    for i,t in j['triangles'].items():S.append((n[:10]+n[-5:],i,j['materials'][t[0]][0],t[1]))
T0=np.array([s[3] for s in S]);nn=-np.cross(T0[:,1]-T0[:,0],T0[:,2]-T0[:,0]);R=256;hit=defaultdict(int);pos={}
for az in range(0,360,30):
    for el in(5,25):
        if not (az%60==0 or el==25):continue
        f=-np.array([np.cos(np.radians(az))*np.cos(np.radians(el)),np.sin(np.radians(az))*np.cos(np.radians(el)),np.sin(np.radians(el))]);r=np.cross(f,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,f)
        ok=np.where(nn@f<0)[0];T=T0[ok]-[0,0,40];X=T@r;Y=T@u;Z=T@f;h=R/2;sx=250/h    # parallel rays, z-buffer ~2 cm... refined below
        H=int(h*2);W=int(500/0.9);Hh=int(150/0.9);zb=np.full((Hh,W),1e9);ib=np.full((Hh,W),-1)
        x=(X+250)/.9;y=(Y+75)/.9
        for q in range(len(ok)):
            a,b=x[q],y[q];x0,x1=int(max(a.min(),0)),int(min(a.max()+1,W));y0,y1=int(max(b.min(),0)),int(min(b.max()+1,Hh))
            if x1<=x0 or y1<=y0:continue
            gx,gy=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5);d=(b[1]-b[2])*(a[0]-a[2])+(a[2]-a[1])*(b[0]-b[2])
            if abs(d)<1e-9:continue
            l0=((b[1]-b[2])*(gx-a[2])+(a[2]-a[1])*(gy-b[2]))/d;l1=((b[2]-b[0])*(gx-a[2])+(a[0]-a[2])*(gy-b[2]))/d;l2=1-l0-l1;m=(l0>=0)&(l1>=0)&(l2>=0)
            if not m.any():continue
            z=l0*Z[q][0]+l1*Z[q][1]+l2*Z[q][2];s=zb[y0:y1,x0:x1];g=m&(z<s);s[g]=z[g];ib[y0:y1,x0:x1][g]=ok[q]
        v,c=np.unique(ib[ib>=0],return_counts=True)
        for a,b in zip(v,c):
            if S[a][2].startswith('Tex_AC') and T0[a][:,2].max()<69.5:hit[a]+=b
g=defaultdict(list)
for a,b in hit.items():c=T0[a].mean(0);g[S[a][0],S[a][2],tuple((c/25).round().astype(int))].append((b,S[a][1],c.round(1).tolist()))
print(k,'cabin/lining faces visible from outside below the sill',len(hit),'pixels',sum(hit.values()))
for q,v in sorted(g.items(),key=lambda x:-sum(a[0] for a in x[1])):
    v=[a for a in v if q[0][:4]=='Aero' or abs(a[2][1])>60]
    if v:print('  ',q[0],q[1],sum(a[0] for a in v),v[0][1:],len(v))
