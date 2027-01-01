"""independent check of Dotty's v1 against the shells and the installed meshes"""
import json,glob,os,numpy as np
from collections import Counter,defaultdict
V='C:/Users/noust/mt-work/p993_kits_0101/build1/v1/'
def rd(f):
    j=json.load(open(f));assert set(j['normals'])==set(j['triangles']),f
    t=list(j['triangles'].items());return [k for k,_ in t],np.array([tuple(j['materials'][x[0]]) for _,x in t]),np.array([x[1] for _,x in t],float),np.array([x[2] for _,x in t],float),np.array([j['normals'][k] for k,_ in t],float)
ar=lambda T:np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2
def per(s,a):
    d=defaultdict(float)
    for x,y in zip(s,a):d[x]+=y
    return d
for k in range(6):
    S=json.load(open(f'snap_r1/shells/KIT0{k}.json'));a=per(S['slot'],ar(np.array(S['tri'])));F=rd(V+f'Aero_FrontBumper_KIT0{k}.json');R=rd(V+f'Aero_RearBumper_KIT0{k}.json')
    b=per(np.r_[F[1][:,0],R[1][:,0]],np.r_[ar(F[2]),ar(R[2])]);print('KIT0%d'%k,len(F[0]),len(R[0]),'max slot area diff',max(abs(a[x]-b.get(x,0)) for x in a|b),'cut',F[2][:,:,0].min().round(4),R[2][:,:,0].max().round(4),'finite',all(np.isfinite(x).all() for x in (*F[2:],*R[2:])),'zero',int((ar(F[2])<1e-6).sum()+(ar(R[2])<1e-6).sum()))
    if k:
        q=rd(V+f'Aero_SideSkirt_KIT0{k}.json');print('   skirt',len(q[0]),Counter(q[1][:,0]))
for n in('Body','Aero_Bonnet_KIT00'):
    O=rd(f'raw/{n}.json');N=rd(V+n+'.json');o={k:i for i,k in enumerate(O[0])};ix=np.array([o[k] for k in N[0]]);print(n,len(O[0]),'->',len(N[0]),'points/uv/normal changed',int((O[2][ix]!=N[2]).any((1,2)).sum()),int((O[3][ix]!=N[3]).any((1,2)).sum()),int((np.abs(O[4][ix]-N[4])>1e-5).any((1,2)).sum()))
    gone=np.ones(len(O[0]),bool);gone[ix]=False;print('  removed',Counter(O[1][gone][:,0]),'\n  slot changes',Counter((a[0],b[0]) for a,b in zip(O[1][ix],N[1]) if tuple(a)!=tuple(b)),'\n  kept',Counter(N[1][:,0]))
