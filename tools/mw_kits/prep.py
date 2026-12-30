"""original MW shells as meshes with our slots, uvs and normals -> K/<name>.json ; Body minus the stock shell -> K/BodyNoShell.json"""
import json,numpy as np,os
from collections import Counter,defaultdict
from mwgeo import load,P0
from cmpkit import raw
os.makedirs('K',exist_ok=True)
P=load(P0,'CLIO_KIT0[0-5]_BODY_A|CLIO_KIT00_HOOD_A')
def shell(n):
    L,i,v=P[n];T=[];M=[]
    for m,f in L:
        t=i[f[17]:f[17]+f[23]].reshape(-1,3);T.append(t);M+=[m]*len(t)
    T=np.concatenate(T);X=v[:,:3]*[100,-100,100];N=v[:,3:6]*[1,-1,1];U=v[:,7:9]
    return np.array(M),X[T],U[T],N[T]
kk=lambda t:tuple(np.round(t.mean(0),1)+0.)
def norm_of(P):return -np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])
def dump(n,mats,m,P,U,N,note=''):
    us=sorted(set(map(int,m)));mp={o:i for i,o in enumerate(us)}
    json.dump({'materials':[mats[i] for i in us],'triangles':{str(i):[mp[int(a)],p.tolist(),u.tolist()] for i,(a,p,u) in enumerate(zip(m,P,U))},'normals':{str(i):x.tolist() for i,x in enumerate(N)}},open(n+'.json','w'))
def assemble(kit):
    """MW material -> our slot, learned from the meshes that kept source triangles"""
    M,T,U,N=shell(f'CLIO_{kit}_BODY_A');have={};mats=[];ix={}
    for a in('Aero_FrontBumper_','Aero_RearBumper_')+(('Aero_SideSkirt_',) if kit!='KIT00' else ()):
        ml,m,Q,UU,NN=raw(a+kit)
        for q,k,u,nn in zip(Q,m,UU,NN):have.setdefault(kk(q),[]).append((tuple(ml[k]),q,u,nn))
    if kit=='KIT00':
        ml,m,Q,UU,NN=raw('Body')
        for q,k,u,nn in zip(Q,m,UU,NN):have.setdefault(kk(q),[]).append((tuple(ml[k]),q,u,nn))
    vote=defaultdict(Counter);du=[];dn=[];flip=Counter()
    for a,t,u,n in zip(M,T,U,N):
        for s,q,uu,nn in have.get(kk(t),[]):
            if s[0].startswith('Tex_AC') or s[0] in('Window','HeadLight'):continue
            for ordr,tt in(('same',[0,1,2]),('rev',[0,2,1])):
                for r in range(3):
                    p=np.roll(tt,r)
                    if np.abs(t[p]-q).max()<.02:vote[a][s]+=1;du.append(np.abs(u[p]-uu).max());dn.append(((n[p]*nn).sum(1)).min());flip[ordr]+=1
    print(kit,'uv diff',np.percentile(du,[50,95,100]).round(4),'normal dot',np.percentile(dn,[0,5,50]).round(3),flip)
    for a in dict.fromkeys(M):print('  ',a,[(s[0],c) for s,c in vote[a].most_common(3)],(M==a).sum())
    return M,T,U,N,vote
if __name__=='__main__':
    for k in('KIT00','KIT04'):assemble(k)
