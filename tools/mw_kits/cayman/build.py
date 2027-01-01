import sys,os;sys.path.insert(0,os.getcwd());sys.dont_write_bytecode=True
from common import *
V.mkdir()
J=read('Body',R);M=mesh(J);v,u,N,s=M;ids=list(J['triangles'])
C=v.mean(1);A=areas(v);F=fn(v);b=tree(t);sf=fn(t)
can=np.flatnonzero(~(cabin(s)|np.isin(s,['LeftSignalLight','RightSignalLight','ReverseLight','HeadLight'])))
kill=can[nearby(v[can],t,s[can],stock[3])>=0]
print('tail',C[kill[s[kill]=='TailLight']],flush=True)
assert sum(s[kill]=='TailLight')==2
keep=np.ones(len(v),bool);keep[kill]=False
hits=[]
for i in np.flatnonzero(keep&((s=='Body')|np.char.startswith(s,'Tex_CAYMAN_'))):
 cand=[(d,j) for _,_,j,d in b.find_nearest_range(C[i].tolist(),.3) if F[i]@sf[j]>.9 and d<.3]
 if cand:
  dist,j=min(cand);hits.append((i,dist,j))
g=np.array([i for i,_,_ in hits],int)
extra=g[nearby(v[g],t,s[g],stock[3],.15,.9)>=0];keep[extra]=False
stats['Body']=dict(raw=summary(s),removed=summary(s[~keep]),kept=summary(s[keep]),extra=summary(s[extra]),near=len(g))
print(stats['Body'],flush=True)
(W/'near.json').write_text(safe([dict(id=ids[i],slot=s[i],center=C[i],area=A[i],distance=d,face=j,removed=bool(not keep[i]) ) for i,d,j in hits]))
groups={}
for slot in sorted(set(s[keep&~cabin(s)])):
 ix=np.flatnonzero(keep&(s==slot));p={i:i for i in ix};seen={}
 def root(i):
  while p[i]!=i:p[i]=p[p[i]];i=p[i]
  return i
 for i in ix:
  for q in v[i]:p[root(i)]=root(seen.setdefault(tuple(q),i))
 clusters=defaultdict(list)
 for i in ix:clusters[root(i)].append(i)
 groups[slot]=[dict(count=len(j),area=A[j].sum(),box=[C[j].min(0),C[j].max(0)],ids=[ids[i] for i in j]) for j in clusters.values()]
(W/'kept_outer.json').write_text(safe(groups))
for i in np.flatnonzero(~keep):
 h=ids[i];del J['triangles'][h],J['normals'][h]
(V/'Body.json').write_text(safe(J))
for k,expected in enumerate([12060,15168,8112,12792,12090,12484]):
 M,turn=correct(shell(k));T,U,N,A=M;assert len(T)==expected
 front,fi=split(M,1);rear,ri=split(M,-1)
 fr,re,*side=names(k);write(fr,front);write(re,rear)
 F=mesh(read(fr));B=mesh(read(re));fb=cat(F,B)
 assert all(np.array_equal(x,y) for x,y in zip(fb,cat(front,rear)))
 ar=areas(fb[0]);ref=areas(T);counts=np.bincount(np.r_[fi,ri],minlength=len(T))
 stats[str(k)]=z=dict(shell=len(T),front=len(fi),rear=len(ri),cut=len(set(fi)&set(ri)),used=int((counts>0).sum()),turn=turn,area=ref.sum(),out=ar.sum(),error=abs(ref.sum()-ar.sum()),maxError=abs(np.bincount(np.r_[fi,ri],weights=ar,minlength=len(T))-ref).max(),seam=seam(F,B),skirt=0)
 if k>=2:
  cc=T.mean(1)
  for limit in (24,40):
   ii=np.flatnonzero((cc[:,0]>-95)&(cc[:,0]<65)&(cc[:,2]<limit))
   jj=ii[nearby(T[ii],t)<0]
   if len(jj):break
  sk=get(M,jj);write(side[0],sk)
  assert all(np.array_equal(x,y) for x,y in zip(sk,mesh(read(side[0]))))
  z.update(skirt=len(jj),eligible=len(ii),limit=limit,skirtSplit=len(set(jj)&set(fi)&set(ri)),skirtSlots=summary(sk[3]))
 print(k,safe(z),flush=True)
for p in R.glob('Aero_Bonnet_*.json'):
 shutil.copyfile(p,V/p.name)
 assert p.read_bytes()==(V/p.name).read_bytes()
(W/'build.json').write_text(safe(stats))


