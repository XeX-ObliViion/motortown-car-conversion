"""Remaster shells -> snap_z1/shells/KIT0k.json {tri,uv,normal,material,slot,common}; slot voted from the installed meshes"""
import json,re,numpy as np,mwgeo
from collections import Counter,defaultdict
P=mwgeo.load('K/geo_unpacked.bin','Z_KIT0._BODY_A$')
def key(t):return tuple(sorted(map(tuple,np.round(t*100).astype(int).tolist())))
def raw(n):
    j=json.load(open(f'raw/{n}.json'));t=list(j['triangles'].values());return np.array([j['materials'][x[0]][0] for x in t]),np.array([x[1] for x in t]),np.array([x[2] for x in t]),np.array([j['normals'][i] for i in j['triangles']])
def fn(P):n=-np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
S={}
for k in range(6):
    n=f'Z_KIT0{k}_BODY_A';L,i,v=P[n];nm,tx,_=mwgeo.info[n];tex=[x[1] for x in tx if x[0]=='0x134012'];tex=[h for h in tex[0] if h] if tex else []
    X=v[:,:3]*[100,-100,100];N=v[:,3:6]*[1,-1,1];U=v[:,7:9];T=[];M=[]
    for m,f in L:
        t=i[f[17]:f[17]+f[23]].reshape(-1,3);T.append(t);b=np.array(f,'<u4').tobytes();ti=b[24:40];M+=[(m,f[6:16])]*len(t)
    T=np.concatenate(T);S[k]=dict(T=X[T],U=U[T],N=N[T],M=[a for a,_ in M])
K={k:[key(t) for t in S[k]['T']] for k in S};com=set.intersection(*map(set,K.values()));print('common',len(com),{k:len(v) for k,v in K.items()})
for k in S:
    parts=['Body','Door_L','Door_R','Aero_FrontBumper_KIT00','Aero_RearBumper_KIT00'] if k==0 else ['Body','Door_L','Door_R']+[f'Aero_{p}_KIT0{k}' for p in('FrontBumper','RearBumper','SideSkirt')]
    D=defaultdict(list)
    for a in parts:
        s,Q,uv,nn=raw(a);
        for q,ss,u_,n_ in zip(Q,s,uv,nn):
            if not ss.startswith('Tex_ACZ'):D[key(q)].append((ss,q,u_,n_))
    V=defaultdict(Counter);un=Counter()
    EX={1:{'m11':'Tex_350Z_MISC'},2:{'m5':'Tex_350Z_BADGING','m7':'Tex_350Z_MISC'}}.get(k,{})
    T,U,N=S[k]['T'],S[k]['U'],S[k]['N'];F=fn(T);hit=[None]*len(T);du=[];dn=[];fl=Counter()
    for i,(m,h) in enumerate(zip(S[k]['M'],K[k])):
        for ss,q,u_,n_ in D.get(h,[]):
            g=fn(q[None])[0]@F[i]
            if abs(g)<.9:continue
            fl['same' if g>0 else 'rev']+=1
            if g<0:continue
            o=[np.linalg.norm(q-p,axis=1).argmin() for p in T[i]];du.append(np.abs(u_[o]-U[i]).max());dn.append((n_[o]*N[i]).sum(1).min());V[m][ss]+=1;hit[i]=ss;break
    sl=[];
    for i,m in enumerate(S[k]['M']):sl.append(str(hit[i] or EX.get(m) or V[m].most_common(1)[0][0]))
    print('KIT0%d'%k,'uv diff p50/p99/max',np.percentile(du,[50,99,100]).round(4),'normal dot min/p1/p50',np.percentile(dn,[0,1,50]).round(3),dict(fl),'normals against face',int(((F[:,None]*N).sum(2)<0).any(1).sum()),dict(Counter(sl)),'L/R signal y',[(s_,np.mean([T[i][:,1].mean() for i in range(len(T)) if sl[i]==s_]).round()) for s_ in('LeftSignalLight','RightSignalLight') if s_ in sl])
    json.dump(dict(tri=T.tolist(),uv=U.tolist(),normal=N.tolist(),material=S[k]['M'],slot=sl,common=[h in com for h in K[k]]),open(f'snap_z1/shells/KIT0{k}.json','w'))
