import sys,os;sys.path.insert(0,os.getcwd());sys.dont_write_bytecode=True
from common import *
assert W==Path('C:/Users/noust/mt-work/p993_kits_0101/build1')
def pairs(A,v,ix,tol):
 ii=list(ix);b=kd(v[ii].mean(1));m=fn(v);n=fn(A);H=[]
 for i,q in enumerate(A):
  for _,l,d in b.find_range(q.mean(0).tolist(),tol+.0001):
   j=ii[l]
   if tol==.06 and n[i]@m[j]<=.9:continue
   D=norm(q[:,None,:]-v[j][None,:,:]);dist=min(max(D[r,c] for r,c in enumerate(p)) for p in itertools.permutations(range(3)))
   if dist<=tol:H.append((float(dist),i,int(j)))
 sel={};seen=set()
 for d,i,j in sorted(H):
  if i not in sel and j not in seen:sel[i]=j;seen.add(j)
 return sel
def prep(name,src):
 J=read(name,R);M=mesh(J);v,u,N,s=M;ids=list(J['triangles'])
 A=np.array(read(src,S)['tri']);F=fn(v);C=v.mean(1)
 keep=np.ones(len(v),bool);dec=s=='Tex_993_DECALS'
 if name=='Body':
  can=np.flatnonzero(~(dec|cabin(s)|np.isin(s,['HeadLight','TailLight','Windows','Tex_993_ENGINE'])))
  kill=can[nearby(v[can],t)>=0];keep[kill]=False
  dk=np.flatnonzero(dec);keep[dk[nearby(v[dk],t,tol=.12)>=0]]=False
 pm=pairs(A,v,np.flatnonzero(s=='Body'),.06);dm=pairs(A,v,np.flatnonzero(dec),.12)
 pp={i:j for i,j in pm.items() if keep[j]};dd={i:j for i,j in dm.items() if keep[j]}
 z=stats[name]=dict(input=summary(s),removed=summary(s[~keep]),black=len(A),paint=len(pp),decal=len(dd),stockpaint=len(pm)-len(pp),stockdecal=len(dm)-len(dd),missingPaint=len(A)-len(pm),missingDecal=len(A)-len(dm))
 out=keep.copy();out[list(dd.values())]=False
 z['lowDotDecals']=[(int(i),ids[j],float(fn(A[i:i+1])[0]@F[j])) for i,j in dd.items() if fn(A[i:i+1])[0]@F[j]<=.9]
 z['remain']=int(sum(out&dec));z['orphanPaint']=len(pp.keys()-dd.keys());z['orphanDec']=len(dd.keys()-pp.keys())
 z['badN']=summary(s[np.where((N*F[:,None]).sum(2)<0)[0]])
 print(name,z,flush=True)
 miss=[]
 bv=tree(v[out]);ii=np.flatnonzero(out)
 for i,q in enumerate(A):
  if i not in pp or i not in dd:
   _,_,l,d=bv.find_nearest(q.mean(0).tolist());j=ii[l]
   miss.append(dict(source=i,center=q.mean(0),area=areas(q[None])[0],paint=ids[pm[i]] if i in pm else None,decal=ids[dm[i]] if i in dm else None,nearest=s[j],distance=d,keptPaint=i in pp,keptDecal=i in dd))
 z['miss']=miss
 z['decalsKept']=[ids[i] for i in np.flatnonzero(out&dec)]
 z['survivingPaintBacks']=len(pairs(v[out&dec],v,np.flatnonzero(out&(s=='Body')&~np.isin(np.arange(len(v)),list(pp.values()))),.12))
 print('decal backs',z['survivingPaintBacks'],'miss',len(miss),miss[:2])
 if '--probe' in sys.argv:return
 mat=['Bottom',path_for(name,'Bottom')]
 if mat not in J['materials']:J['materials'].append(mat)
 for i in pp.values():J['triangles'][ids[i]][0]=J['materials'].index(mat)
 for i in np.flatnonzero(~out):
  h=ids[i];del J['triangles'][h],J['normals'][h]
 return J
def shared():
 for n,a in [('Body','base_black'),('Aero_Bonnet_KIT00','hood_black')]:
  J=prep(n,a)
  if J is not None:write_shared(n,J)

def write_shared(n,J):
 M=mesh(J);s=M[3];ids=list(J['triangles']);orig=read(n,R)
 prot=cabin(s)|(s=='Tex_993_DECALS');ot=orig['triangles'];on=orig['normals']
 out,num=correct(M);u=out[2];chg=(M[2]!=u).any(2)
 for i in np.flatnonzero(chg.any(1)&~prot):J['normals'][ids[i]]=u[i].tolist()
 assert all(safe(J['triangles'][ids[i]])==safe(ot[ids[i]]) and safe(J['normals'][ids[i]])==safe(on[ids[i]]) for i in np.flatnonzero(prot))
 assert J['materials'][:len(orig['materials'])]==orig['materials']
 for i,h in enumerate(ids):
  assert J['triangles'][h][1:]==ot[h][1:]
  if J['triangles'][h][0]!=ot[h][0]:assert s[i]=='Bottom' and orig['materials'][ot[h][0]][0]=='Body'
 stats['turn'][n]=[len(s),int(chg[~prot].sum()),int(chg[prot].sum())]
 (V/(n+'.json')).write_text(safe(J),encoding='utf8')
 if n=='Body':
  for i in np.flatnonzero(cabin(s)):
   h=ids[i];del J['triangles'][h],J['normals'][h]
  (W/'previewBody.json').write_text(safe(J))
def checks():
 stats['check']={}
 for p in sorted(V.glob('*.json')):
  J=read(p.stem);M=mesh(J);v,u,N,s=M
  assert J['triangles'].keys()==J['normals'].keys() and v.shape==N.shape==(len(s),3,3) and u.shape==(len(s),3,2)
  assert all(np.isfinite(a).all() for a in M[:3])
  assert all(0<=r[0]<len(J['materials']) for r in J['triangles'].values())
  if p.stem not in ('Body','Aero_Bonnet_KIT00'):assert all(path_for(p.stem,a)==b for a,b in J['materials'])
  dec=v[s=='Tex_993_DECALS'];black=v[s=='Bottom']
  over=int((nearby(dec,black,tol=.12)>=0).sum()) if len(dec) and len(black) else 0
  stats['check'][p.stem]=[int(sum(areas(v)<1e-8)),over,int(((N*fn(v)[:,None]).sum(2)<0).sum())]
 assert len(stats['check'])==19
def emit(n,orig,corrected):
 a=corrected;turn=int((a[2]!=orig[2]).any(2).sum())
 stats['turn'][n]=[len(a[0]),turn,0];write(n,a)
 assert all(np.array_equal(p,q) for p,q in zip(a,mesh(read(n))))
def kits():
 Body=read('Body');v,u,N,s=mesh(Body);ids=list(Body['triangles']);non=np.flatnonzero(~cabin(s))
 for k,expected in enumerate([5975,6823,5975,6143,6991,20696]):
  M=shell(k);T,U,H,A=M;assert len(T)==expected
  Q,turn=correct(M)
  front,fi=split(Q,1);rear,ri=split(Q,-1)
  fr,re,*side=names(k)
  emit(fr,split(M,1)[0],front);emit(re,split(M,-1)[0],rear)
  F=mesh(read(fr));B=mesh(read(re));fb=cat(F,B)
  ar=areas(fb[0]);ref=areas(T);counts=np.bincount(np.r_[fi,ri],minlength=len(T))
  dif={a:float(ar[fb[3]==a].sum()-ref[A==a].sum()) for a in sorted(set(A))}
  stats[str(k)]=z=dict(shell=len(T),front=len(fi),rear=len(ri),cut=len(set(fi)&set(ri)),used=int((counts>0).sum()),turn=turn,area=ref.sum(),out=ar.sum(),errors=dif,seam=seam(F,B),skirt=0)
  if k:
   cc=T.mean(1);jj=np.flatnonzero((cc[:,0]>-70)&(cc[:,0]<80)&(cc[:,2]<24)&(abs(cc[:,1])>60)&np.isin(A,['Body','Bottom']))
   assert len(jj);sk=get(Q,jj);emit(side[0],get(M,jj),sk)
   z.update(skirt=len(jj),skirtSlots=summary(sk[3]))
  g=non[nearby(v[non],fb[0])>=0]
  z['overlap']=[[ids[i],s[i],v[i].mean(0),areas(v[i:i+1])[0]] for i in g]
  print(k,len(g),summary(s[g]),z['seam'],max(map(abs,dif.values())),z['skirt'],flush=True)
if __name__=='__main__':
 if '--probe' in sys.argv:shared()
 else:
  V.mkdir();stats['turn']={};shared();kits();checks()
  (W/'build.json').write_text(safe(stats))
  print(stats['turn'],stats['check'])

