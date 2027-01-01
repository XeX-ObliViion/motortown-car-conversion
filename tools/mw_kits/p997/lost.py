"""lost.py DIR KIT : faces the OLD build always drew (raw/Body) that the new kit has nothing near (>0.8 cm): what the kit lost"""
import json,sys,numpy as np
from build_lib import *
D,k=sys.argv[1:3]
def rd(f):
    j=json.load(open(f));t=list(j['triangles'].values());return np.array([j['materials'][x[0]][0] for x in t]),np.array([x[1] for x in t])
s,Q=rd('raw/Body.json');g=np.isin(s,['Body','Bottom','Tex_997TT_MISC','Tex_997TT_BADGING']);s,Q=s[g],Q[g]
T=np.concatenate([rd(f'{D}/{n}.json')[1] for n in('Body','Aero_FrontBumper_'+k,'Aero_RearBumper_'+k)]);T=T[np.linalg.norm(norm_of(T),axis=1)>1e-4]
c=Q.mean(1);o=np.lexsort((c[:,2],np.round(c[:,1]/15),np.round(c[:,0]/15)));d=np.empty(len(c));d[o]=dist(c[o],T)[0]
i=np.where(d>.8)[0]
# cluster by 12 cm proximity
left=set(i);print(k,'lost faces',len(i))
while left:
    a=[left.pop()];q=a[:]
    while q:
        x=q.pop();n=[y for y in left if np.linalg.norm(c[x]-c[y])<12];left-=set(n);a+=n;q+=n
    P=Q[a].reshape(-1,3);
    if P[:,1].mean()<=1:print('   ',len(a),dict(zip(*np.unique(s[a],return_counts=True))),P.min(0).round(1),P.max(0).round(1),'away %.1f'%d[a].max())
