"""python pick.py DIR KIT x0,y0,z0 x1,y1,z1 ... : rays from eye to target, lists surfaces hit in order (front = faces the eye)"""
import json,sys,numpy as np
D,k=sys.argv[1:3]
S=[]
for n in['Body','Aero_Bonnet_KIT00','Aero_RearWing_STOCK','Aero_FrontBumper_'+k,'Aero_RearBumper_'+k]+(['Aero_SideSkirt_'+k] if k!='KIT00' else []):
    j=json.load(open(f'{D}/{n}.json'))
    for i,t in j['triangles'].items():S.append((n[:16],i,j['materials'][t[0]][0],t[1]))
T=np.array([s[3] for s in S]);a=T[:,0];e1=T[:,1]-a;e2=T[:,2]-a;nn=-np.cross(e1,e2)
A=[np.array([float(v) for v in x.split(',')]) for x in sys.argv[3:]]
for o,t in zip(A[::2],A[1::2]):
    d=(t-o)/np.linalg.norm(t-o);h=np.cross(d,e2);q=(e1*h).sum(1);q=np.where(abs(q)<1e-9,1e-9,q);s=o-a;u=(s*h).sum(1)/q;r=np.cross(s,e1);v=(r@d)/q;w=(e2*r).sum(1)/q
    g=np.where((u>=0)&(v>=0)&(u+v<=1)&(w>1))[0];g=g[w[g].argsort()][:7];print('\n',o,'->',t)
    for i in g:print('   ',S[i][:3],'dist %.1f'%w[i],(o+d*w[i]).round(1),'front' if nn[i]@d<0 else 'BACK')
