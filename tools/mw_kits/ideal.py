from prep import *
sl={'BODY_DULL_PLASTIC':'Tex_CLIO_MISC','BODY_CHROME':'Tex_CLIO_MISC','BODY_ALUMINUM':'Tex_CLIO_MISC','BODY_MOLDING':'Tex_CLIO_MISC','WINDOW_TOP':'Window','DOORLINE':'Body_01','BODY_PLAINNOTHING':'Bottom','BODY_RIGHT':'Body_01','BODY_LEFT':'Body_01','BODY':'Body_01','BODY_REAR':'Body_01','BADGING':'Tex_CLIO_BADGING','BOTTOM':'Bottom','CARBONFIBRE_BODY':'Bottom','GRILL_01':'Tex_MWG_GRILL01','GRILL_02':'Tex_MWG_GRILL02','INTERCOOLER':'Tex_MWG_INTERCOOLER'}
names=sorted(set(sl.values()));mats=[[n,''] for n in names]
for k in('KIT00','KIT04','KIT05','KIT01','KIT02','KIT03'):
    M,T,U,N=shell(f'CLIO_{k}_BODY_A');g=M!='WINDOW_TOP';dump('K/shell_'+k,mats,[names.index(sl[a]) for a in M[g]],T[g],U[g],N[g])
M0,T0,U0,N0=shell('CLIO_KIT00_BODY_A');S=set(kk(t) for t in T0)
ml,m,Q,U,N=raw('Body');k=np.array([kk(t) in S and ml[a][0] in('Body_01','Bottom','Tex_CLIO_MISC','Tex_CLIO_BADGING') for t,a in zip(Q,m)])
print('body tris from shell',k.sum(),'x range',Q[k][:,:,0].min(),Q[k][:,:,0].max(),'paint left',sum(ml[a][0]=='Body_01' for a in m[~k]))
dump('K/BodyNoShell',ml,m[~k],Q[~k],U[~k],N[~k]);dump('K/BodyShell',ml,m[k],Q[k],U[k],N[k])
r=(~k)&(np.array([ml[a][0]=='Body_01' for a in m]));print('other paint bbox',Q[r].reshape(-1,3).min(0),Q[r].reshape(-1,3).max(0))
