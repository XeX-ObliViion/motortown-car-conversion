import json,numpy as np,sys
from mwgeo import load,P0
P=load(P0,'CLIO_KIT0[0-5]_BODY_A')
def tris(n):
    L,i,v=P[n];T=[];M=[]
    for m,f in L:
        # start index and count
        st,ct=f[17],f[17];
    return L,i,v
def raw(n):
    j=json.load(open('raw/'+n+'.json'));K=list(j['triangles']);return j['materials'],np.array([j['triangles'][k][0] for k in K]),np.array([j['triangles'][k][1] for k in K]),np.array([j['triangles'][k][2] for k in K]),np.array([j['normals'][k] for k in K])
if __name__=='__main__':
    ml,m,Q,U,N=raw('Aero_FrontBumper_KIT04');L,i,v=P['CLIO_KIT04_BODY_A'];print(ml)
    V=v[:,:3]*100
    q=Q.reshape(-1,3)
    for sg in((1,1,1),(1,-1,1)):
        w=V*sg;d=np.array([np.linalg.norm(w-p,axis=1).min() for p in q[::9]]);print(sg,np.percentile(d,[50,95,100]).round(3))
    for m_,f in L:print(m_,f[6:],)
    n='Body';ml,m,Q,U,N=raw(n);print([ (a[0],int((m==k).sum())) for k,a in enumerate(ml)])
    print(U[:2],v[:2,6:])
