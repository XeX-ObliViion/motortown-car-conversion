"""Kits 1 and 4: the game draws lamp covers solid, so the clear cover over the amber corner hid the turn signal.
The cover faces over the amber become the signal: same shape, amber art from the nearest lamp face behind them."""
import json,numpy as np
V='C:/Users/noust/mt-work/p993_kits_0101/build1/v1/'
def nearest(p,T):
    a,b,c=T;best=None
    n=np.cross(b-a,c-a);d=n@n
    if d>1e-12:
        q=p-n*((p-a)@n)/d;w=np.array([np.cross(c-b,q-b)@n,np.cross(a-c,q-c)@n,np.cross(b-a,q-a)@n])/d
        if (w>=0).all():best=(np.linalg.norm(p-q),w)
    for i,j in((0,1),(1,2),(2,0)):
        e=T[j]-T[i];t=np.clip((p-T[i])@e/(e@e+1e-12),0,1);w=np.zeros(3);w[i]=1-t;w[j]+=t;x=(np.linalg.norm(p-w@T),w)
        if best is None or x[0]<best[0]:best=x
    return best
for k in(1,4):
    n=f'Aero_FrontBumper_KIT0{k}';J=json.load(open(V+n+'.json'));N=J.pop('normals');tr=J['triangles'];sl=[m[0] for m in J['materials']]
    for side,slot in((-1,'LeftSignalLight'),(1,'RightSignalLight')):
        m=sl.index(slot);am=[(np.array(t[1],float),np.array(t[2],float)) for t in tr.values() if t[0]==m];assert len(am)==13
        hit=[i for i,t in tr.items() if sl[t[0]]=='HeadLight' and min(p[1]*side for p in t[1])>70 and max(p[0] for p in t[1])<183.5]
        for i in hit:
            uv=[]
            for p in tr[i][1]:
                (_,w),u=min(((nearest(np.array(p,float),T),u) for T,u in am),key=lambda a:a[0][0]);uv.append([float(x) for x in w@u])
            tr[i]=[m,tr[i][1],uv]
        print(n,slot,'cover faces turned amber',len(hit),'area',round(sum(np.linalg.norm(np.cross(np.subtract(tr[i][1][1],tr[i][1][0]),np.subtract(tr[i][1][2],tr[i][1][0])))/2 for i in hit),1))
    json.dump(J,open(f'in/{n}.new.json','w'));J['normals']=N;json.dump(J,open(f'view2/{n}.json','w'))
