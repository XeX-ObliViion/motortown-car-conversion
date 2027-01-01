"""w1 -> w2: remove the seam strips (DOORLINE) on the nose and in the Kit 2 rear vent, with their lining"""
import json,os,numpy as np
from build_lib import *
os.makedirs('w2',exist_ok=True)
for f in os.listdir('w1'):
    if f.startswith('Aero_Bonnet') or f in('Body.json',) or 'SideSkirt' in f:open('w2/'+f,'wb').write(open('w1/'+f,'rb').read())
for k in range(5):
    d=json.load(open(f'snap_d1/shells/KIT0{k}.json'));m=np.array(d['material']);t=np.array(d['tri']);c=t.mean(1);com=np.array(d['common'])
    line=(m=='DOORLINE')&~com;ids=line&(c[:,0]>140)
    if k==2:ids|=line&(abs(c[:,1])>90)&(c[:,2]>36)&(c[:,2]<51.5)&(c[:,0]<-75)&(c[:,0]>-90)
    solid=t[~np.isin(m,['DOORLINE'])];D=t[ids];C=D.mean(1)
    d0=dist(C,solid)[0] if len(C) else np.array([])
    print('KIT0%d'%k,'strip faces',ids.sum(),'x',C[:,0].min().round(),C[:,0].max().round(),'z',C[:,2].min().round(),C[:,2].max().round(),'distance to real surface max %.2f'%d0.max(),'over 1 cm:',[(C[i].round().tolist(),round(float(d0[i]),1)) for i in np.where(d0>1)[0]])
    fn=norm_of(D);fn/=np.linalg.norm(fn,axis=1)[:,None]
    for p in('Front','Rear'):
        n=f'Aero_{p}Bumper_KIT0{k}';j=json.load(open(f'w1/{n}.json'));rm=[]
        for i,x in j['triangles'].items():
            q=np.array(x[1]);e=np.linalg.norm(C-q.mean(0),axis=1);h=e.argmin()
            if e[h]>.45:continue
            g=norm_of(q[None])[0];g/=max(np.linalg.norm(g),1e-9);s=j['materials'][x[0]][0]
            if (s=='Body_01' and e[h]<.02 and g@fn[h]>.97) or (s=='Tex_ACC6_PDARK' and g@fn[h]<-.97 and abs(np.linalg.norm(q[1]-q[0],axis=0)+np.linalg.norm(q[2]-q[1])+np.linalg.norm(q[0]-q[2])-sum(np.linalg.norm(D[h][a]-D[h][a-1]) for a in range(3)))<.3):rm.append(i)
        from collections import Counter
        print('   ',n,'removed',Counter(j['materials'][j['triangles'][i][0]][0] for i in rm))
        for i in rm:del j['triangles'][i];del j['normals'][i]
        json.dump(j,open(f'w2/{n}.json','w'))
