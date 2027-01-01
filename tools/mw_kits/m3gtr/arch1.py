# Kit 1 left rear arch: six source faces with two misplaced points -> the same six faces of the stock shell (both lie behind x=-10)
import json,numpy as np
a=json.load(open('snap_m1/shells/KIT01.json'));b=json.load(open('snap_m1/shells/KIT00.json'));f='in/Aero_RearBumper_KIT01.json';j=json.load(open(f))
R=lambda t:tuple(np.round(np.array(t),3).ravel()+0.)
def pick(s):
    T=np.array(s['tri']);c=T.mean(1);return {frozenset(tuple(np.round(p,1)+0.) for p in T[i]):i for i in np.flatnonzero((c[:,0]>-100)&(c[:,0]<-72)&(c[:,1]<-80)&(c[:,2]>36)&(c[:,2]<52)&(np.array(s['slot'])=='Body_01'))}
A,B=pick(a),pick(b);da=[A[k] for k in A if k not in B];db=[B[k] for k in B if k not in A];print('replace',len(da),'with',len(db));assert len(da)==len(db)==6
at={R(t[1]):i for i,t in j['triangles'].items()};ids=[at[R(a['tri'][i])] for i in da];m=j['triangles'][ids[0]][0]
for i,k in zip(ids,db):assert j['triangles'][i][0]==m;j['triangles'][i]=[m,b['tri'][k],b['uv'][k]];j['normals'][i]=b['normal'][k]
json.dump(j,open(f,'w'))
