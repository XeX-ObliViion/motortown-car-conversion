import json,numpy as np
S=.6466
for s,sg in(('L',-1),('R',1)):
    j=json.load(open(f'wh/raw/MW_CORVETTE_{s}.json'));ty=next(i for i,(a,_) in enumerate(j['materials']) if 'TYRE' in a)
    y=np.array([t[1] for t in j['triangles'].values() if t[0]==ty])[...,1];F=sg*(sg*y).max();W=np.ptp(y)*S
    for name,w in((f'MW_CORVETTE_{s}',24.5),(f'MW_CORVETTE_REAR_{s}',28.5)):
        k=w/W;T={i:[t[0],[[p[0],F+(p[1]-F)*k,p[2]] for p in t[1]],t[2]] for i,t in j['triangles'].items()}
        N={}
        for i,n in j['normals'].items():
            v=np.array(n)/[1,k,1];N[i]=(v/np.linalg.norm(v,axis=1)[:,None]).tolist()
        json.dump({'materials':j['materials'],'triangles':T},open(f'wh/in/{name}.new.json','w'));json.dump(N,open(f'wh/in/{name}.new_norm.json','w'));print(name,'width %.2f -> %.2f'%(W,w),'outer face from hub %.2f'%(F*S))
