"""lead build: stock shell out of Body, one complete source shell per kit cut at x=-10 -> b1/"""
import sys;from build import *
import build;build.OUT=Path('b3');build.OUT.mkdir(exist_ok=True)
D='/Game/Cars/Models/MW_SUPRA/'
I,T,U,N,S=L('raw/Body.json');cl=np.load('K/cls.npy');sl=np.array([s[0] for s in S]);out=(cl=='shell')&np.isin(sl,['Body','Bottom','Tex_SUPRA_MISC'])
path={}
for p in Path('raw').glob('*.json'):
    for a,b in json.load(open(p))['materials']:path.setdefault(a,Counter())[b]+=1
print({a:list(c) for a,c in path.items() if len(c)>1});path={a:c.most_common(1)[0][0] for a,c in path.items()}
for m in('GRILL01','GRILL02','CARBONFIBRE','INTERCOOLER'):path['Tex_MWG_'+m]=D+f'MI_MWG_{m}.MI_MWG_{m}'
SLOT=dict(DOORLINE='Body',BODY='Body',BODY_LEFT='Body',BODY_RIGHT='Body',BODY_REAR='Body',BODY_MOLDING='Tex_SUPRA_MISC',BODY_ALUMINUM='Tex_SUPRA_MISC',BODY_RUBBER='Tex_SUPRA_MISC',BODY_DULL_PLASTIC='Tex_SUPRA_MISC',BODY_CHROME='Tex_SUPRA_MISC',BODY_PLAINNOTHING='Bottom',BOTTOM='Bottom',LICENSE_PLATE='Bottom',CENTRE_BRAKELIGHT='TailLight',GRILL_01='Tex_MWG_GRILL01',GRILL_02='Tex_MWG_GRILL02',INTERCOOLER='Tex_MWG_INTERCOOLER',CARBONFIBRE_BODY='Tex_MWG_CARBONFIBRE')
seen=set(sum([json.load(open(f'K/seen{i}.json')) for i in range(4)],[]));hid=set(json.load(open('K/door_cand.json')))-seen;h=np.array([i in hid for i in I]);print('door skins never seen',h.sum(),'seen, kept',len(seen));assert not (h&out).any();out_=out|h
k=np.where(~out_)[0];write('Body',T[k],U[k],N[k],[S[i] for i in k]);print('out of Body',out.sum(),Counter(sl[out]))
for q in range(6):
    z=np.load(f'K/src_KIT0{q}.npz');t,u,n=z['T'].astype(float),z['U'].astype(float),z['N'].astype(float);assert (np.einsum('ij,ij->i',fn(t),n.mean(1))>0).mean()>.97
    old=[L(f'raw/Aero_{a}Bumper_KIT0{q}.json') for a in('Front','Rear')];ot=np.concatenate([o[1] for o in old]).mean(1);os_=sum([o[4] for o in old],[])
    b=[i for i,s in enumerate(os_) if 'Signal' in s[0] or 'BADG' in s[0]];s=[];new=[]
    for m,c in zip(z['M'],t.mean(1)):
        if m=='BADGING':
            d=np.linalg.norm(ot[b]-c,axis=1);j=d.argmin();s.append(os_[b[j]] if d[j]<.15 else ('Tex_SUPRA_BADGING',path['Tex_SUPRA_BADGING']));new+=[c.round().tolist()]*int(d[j]>=.15)
        else:s.append((SLOT[m],path[SLOT[m]]))
    st=s;s=[x[0] for x in st];print('KIT',q,'badge faces not installed before',len(new),new[:12])
    for a,f in(('Front',1),('Rear',0)):write(f'Aero_{a}Bumper_KIT0{q}',*cut(t,u,n,st,f))
    if q:
        c=t.mean(1);g=np.where(np.isin(s,['Body','Bottom'])&(abs(c[:,0])<70)&(abs(c[:,1])>55)&(c[:,2]<26))[0];write(f'Aero_SideSkirt_KIT0{q}',t[g],u[g],n[g],[st[i] for i in g])
# Dotty's dark backings behind the open mesh (made on the mirrored build: y and winding turned back)
V='../supra_kits_0101/build1/v1/'
for a,q in(('Front',3),('Rear',4),('Front',5),('Rear',5)):
    n=f'Aero_{a}Bumper_KIT0{q}';r=L(V+n+'.json');old=len(L(f'b2/{n}.json')[1]);g=range(old,len(r[1]));assert all(r[4][i][0]=='Bottom' for i in g)
    c=L(f'b3/{n}.json');f=lambda x:(x[list(g)]*[1,-1,1])[:,::-1]
    write(n,np.concatenate([c[1],f(r[1])]),np.concatenate([c[2],r[2][list(g)][:,::-1]]),np.concatenate([c[3],f(r[3])]),c[4]+[r[4][i] for i in g]);print('backing',n,len(g))
