"""camera fit to the user's screenshot -> wheel hub heights in car space"""
import json,numpy as np
def rd(f,s):
    j=json.load(open(f));return np.array([x[1] for x in j['triangles'].values() if j['materials'][x[0]][0]==s])
B='v8/Body.json';t=rd(B,'TailLight').reshape(-1,3);t=t[t[:,1]>20]
w=rd(B,'Windows');w=w[w[:,:,1].mean(1)>50].reshape(-1,3)
bp=np.concatenate([rd('v8/Aero_RearBumper_KIT00.json','Body'),rd('v8/Aero_FrontBumper_KIT00.json','Body')]).reshape(-1,3);bp=bp[bp[:,1]>70]
def apex(ax):
    g=bp[(abs(bp[:,0]-ax)<10)&(bp[:,2]>45)];return g[g[:,2].argmin()]
P=[(t[t[:,0].argmax()],(281,157)),(t[t[:,1].argmin()],(111,163)),(apex(-116.5),(374,181)),(apex(116.5),(541,240)),(w[w[:,0].argmin()],(300,112)),(w[(w[:,0]+ -w[:,2]).argmax()],(470,193))]
for p,q in P:print(p.round(1),q)
X=np.array([p for p,_ in P]);U=np.array([q for _,q in P],float);HU=np.array([(364,271),(538,290)],float)
def proj(v,X):
    c=v[:3];f=np.array([np.cos(v[4])*np.cos(v[3]),np.cos(v[4])*np.sin(v[3]),np.sin(v[4])]);r=np.cross([0,0,1],f);r/=np.linalg.norm(r);u=np.cross(f,r)
    R=np.cos(v[5])*r+np.sin(v[5])*u;Q=np.cos(v[5])*u-np.sin(v[5])*r;d=X-c;return np.stack([356+v[6]*(d@R)/(d@f),203.5-v[6]*(d@Q)/(d@f)],1)
def res(v):return np.concatenate([(proj(v,X)-U).ravel(),(proj(v,np.array([[-116.5,86.6,v[7]],[116.5,86.6,v[8]]]))-HU).ravel()])
best=None
for x0 in(-350,-450,-600):
  for y0 in(150,250,400):
    for F in(350,600,900):
        d=np.array([-50,60,40])-[x0,y0,30];v=np.array([x0,y0,30,np.arctan2(d[1],d[0]),0,0,F,25,25],float);l=1.
        for _ in range(300):
            r=res(v);J=np.stack([(res(v+e)-r)/1e-4 for e in np.eye(9)*1e-4],1);S=np.diag(1/np.maximum(np.linalg.norm(J,axis=0),1e-9));A=J@S
            s=S@np.linalg.solve(A.T@A+l*1e-2*np.eye(9),-A.T@r);n=np.linalg.norm(res(v+s))
            if n<np.linalg.norm(r):v=v+s;l=max(l/3,1e-9)
            else:l*=4
            if l>1e9:break
        e=np.linalg.norm(res(v))
        if np.isfinite(e) and(best is None or e<best[0]):best=(e,v)
e,v=best;print('rms px %.1f'%(e/16**.5),'cam',v[:3].round(0),'f',v[6].round(0),'rear hub z %.1f front hub z %.1f'%(v[7],v[8]));print(res(v).reshape(-1,2).round(1).tolist())
