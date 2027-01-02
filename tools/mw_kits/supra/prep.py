"""source shells KIT00-05 -> K/src_KITnn.npz (tri, uv, normal, material); then match against the installed parts"""
import mwgeo,json,numpy as np;from collections import Counter,defaultdict;from pathlib import Path
P=mwgeo.load(mwgeo.P0,'SUPRA_(KIT0[0-5]_BODY|BASE)_A')
def shell(n):
    L,i,v=P[n];T=[];M=[]
    for m,f in L:
        c,s=f[16],f[17];q=i[s:s+3*c].reshape(-1,3);assert len(q)==c,(n,m,c,len(q));T.append(q);M+=[m]*c
    q=np.concatenate(T);return v[:,:3][q]*[100,-100,100],v[:,3:6][q]*[1,-1,1],v[:,7:9][q],np.array(M)
def L(n):
    j=json.load(open(f'raw/{n}.json'));return list(j['triangles']),np.array([t[1] for t in j['triangles'].values()],float),[j['materials'][t[0]][0] for t in j['triangles'].values()],np.array([t[2] for t in j['triangles'].values()],float)
fn=lambda T:-np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
class Ix:
    def __init__(s,T):
        s.T=T;s.c=T.mean(1);s.h=defaultdict(list);[s.h[tuple(k)].append(i) for i,k in enumerate(np.floor(s.c/2).astype(int))]
    def find(s,t,tol=.06):
        c=t.mean(0);k=np.floor(c/2).astype(int);r=[]
        for a in(-1,0,1):
            for b in(-1,0,1):
                for d in(-1,0,1):
                    for i in s.h.get((k[0]+a,k[1]+b,k[2]+d),()):
                        if abs(s.c[i]-c).max()<tol and max(np.linalg.norm(s.T[i]-p,axis=1).min() for p in t)<tol:r.append(i)
        return r
if __name__=='__main__':
    S={}
    for k in range(6):
        T,N,U,M=shell(f'SUPRA_KIT0{k}_BODY_A');print(k,len(T),'normal scale',np.linalg.norm(N[0,0]).round(2),'winding agrees',(np.einsum('ij,ij->i',fn(T),N.mean(1))>0).mean().round(3));np.savez(f'K/src_KIT0{k}.npz',T=T,N=N,U=U,M=M);S[k]=(T,N,U,M)
    parts={n:L(n) for n in['Body']+[f'Aero_{a}_KIT0{k}' for k in range(6) for a in('FrontBumper','RearBumper','SideSkirt') if k or a!='SideSkirt']}
    ix={n:Ix(p[1]) for n,p in parts.items()};sm=defaultdict(Counter);used=Counter()
    for k in range(6):
        T,N,U,M=S[k];miss=Counter();where=Counter()
        for t,m in zip(T,M):
            hit=0
            for n in parts:
                if n!='Body' and not n.endswith(f'KIT0{k}'):continue
                r=ix[n].find(t)
                if r:
                    hit=1;where[n]+=1;sm[m][parts[n][2][r[0]]]+=1
                    if k==0:used.update([(n,i) for i in r])
            if not hit:miss[m]+=1
        print('KIT',k,'found',dict(where),'not installed',dict(miss))
    print('SLOTS',{m:dict(c) for m,c in sm.items()})
    b=[i for n,i in used if n=='Body'];print('Body faces equal to the stock shell',len(b),Counter(parts['Body'][2][i] for i in b));np.save('K/body_stock.npy',np.array(sorted(b)))
    I=[Ix(S[k][0]) for k in range(6)];com=[all(I[k].find(t) for k in range(1,6)) for t in S[0][0]];com=np.array(com);c=S[0][0][com].mean(1);print('stock faces in every kit',com.sum(),Counter(S[0][3][com]));np.save('K/common.npy',com)
    for z0,z1 in((-10,30),(30,60),(60,80),(80,100),(100,120)):print(z0,z1,np.histogram(c[(c[:,2]>=z0)&(c[:,2]<z1)][:,0],bins=[-240,-180,-140,-100,-50,0,50,100,160,240])[0])
