"""v1 -> v2: lining of the stock bumper panels and the stock rear wheel-well tops go from Body into the stock halves"""
import sys,shutil;sys.argv=['x'];import build;from build import *
V=Path('../pd5u_kits_0101/build1/v1');build.OUT=Path('v2');build.OUT.mkdir(exist_ok=True)
for p in V.glob('*KIT0[1-4].json'):shutil.copy2(p,'v2/'+p.name)
I,T,U,N,S=L(V/'Body.json');m=np.load('rev2.npy');s=np.array([x[0] for x in S]);lo,hi=T.min(1),T.max(1);ay=abs(T[:,:,1])
w=(s=='Tex_CORVETTE_MISC')&(lo[:,0]>-169)&(hi[:,0]<-108)&(ay.min(1)>48.5)&(ay.max(1)>91)&(lo[:,2]>51.5)&(hi[:,2]<60)&~m;print('lining',m.sum(),'wheel well',w.sum());assert m.sum()==41 and w.sum()==12
m|=w;k=np.where(~m)[0];build.write('Body',T[k],U[k],N[k],[S[i] for i in k]);k=np.where(m)[0];M=(T[k],U[k],N[k],[S[i] for i in k])
for a,fr in(('Front',1),('Rear',0)):
    n=f'Aero_{a}Bumper_KIT00';r=L(V/(n+'.json'));c=cut(*M,fr)
    if len(c[0]):build.write(n,*[np.concatenate([x,y]) for x,y in zip(r[1:4],c[:3])],list(r[4])+list(c[3]))
    else:shutil.copy2(V/(n+'.json'),'v2/');print(n,'unchanged')
