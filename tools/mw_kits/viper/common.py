from prep import *
from collections import Counter
raws={}
KS=['KIT00','KIT01','KIT02','KIT03','KIT04'];Sh={k:shell(f'VIPER_{k}_BODY_A') for k in KS}
key=lambda t:tuple(sorted(tuple(np.round(p,2)+0.) for p in t))
Ky={k:[key(t) for t in Sh[k][1]] for k in KS};com=set.intersection(*[set(v) for v in Ky.values()])
if __name__=='__main__':
    print('common',len(com))
    ml,m,Q,U,N=raw('Body');kb=[key(t) for t in Q];slot=np.array([a[0] for a in ml])[m]
    for k in KS:
        M,T,_,_=Sh[k];nc=np.array([a not in com for a in Ky[k]]);print('\n',k,'tris',len(T),'own',nc.sum(),dict(Counter(M[nc])))
        q=T[nc].reshape(-1,3);print('   own bbox',q.min(0).round(),q.max(0).round())
        S=set(Ky[k])
        for part in('FrontBumper','SideSkirt','RearBumper'):
            try:a=raw(f'Aero_{part}_{k}')
            except FileNotFoundError:print('   no',part);continue
            ka=[key(t) for t in a[2]];s2=np.array([x[0] for x in a[0]])[a[1]];ins=np.array([x in S for x in ka]);print('   ',part,len(ka),'from shell',ins.sum(),'other',dict(Counter(s2[~ins])),'slots',dict(Counter(s2)))
    B=set(kb);k0=set(Ky['KIT00']);nb=[a for a in Ky['KIT00'] if a not in B];print('\nKIT00 tris not in Body',len(nb))
    own=np.array([a in k0 and a not in com for a in kb]);print('Body tris to move out',own.sum(),dict(Counter(slot[own])))
    # MW material -> what texture / uv
    M,T,U,N=Sh['KIT02']
    for a in sorted(set(M)):
        q=T[M==a].reshape(-1,3);u=U[M==a].reshape(-1,2);print(a,(M==a).sum(),q.min(0).round(),q.max(0).round(),'uv',u.min(0).round(2),u.max(0).round(2))
