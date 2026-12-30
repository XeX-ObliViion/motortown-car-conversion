import re
s=open('build.py').read()
s=s.replace("KIT=='KIT02'","KIT in('KIT01','KIT02')").replace("KIT!='KIT02'","KIT not in('KIT01','KIT02')").replace("KIT in('KIT05','KIT02')","KIT in('KIT05','KIT02','KIT01')")
s=s.replace("dump(f'N/Aero_","dump(f'{OUT}/Aero_").replace("KIT=sys.argv[1]","KIT=sys.argv[1];OUT=sys.argv[2];os.makedirs(OUT,exist_ok=True)",1)
def cut(s,a,b):
    i=s.index(a);i=s.rindex('\n',0,i)+1;j=s.index(b);j=s.rindex('\n',0,j)+1;return s[:i]+s[j:]
s=cut(s,'# vent slot between the front arch','# sill hollow: the stock sill bulges out')      # Kit 1 has no vent there
open('bB.py','w').write(s)
a=s
i=a.index("lg=(q[:,2]<np.where");a=a[:i]+"lg=np.zeros(len(q),bool)&"+a[i+3:]
a=a.replace("sr=reg&d2;sk=reg&~d2","reg=reg&False;sr=reg&d2;sk=reg&~d2")
a=cut(a,'# sill hollow: the stock sill bulges out','# finger hollow under the door handle')
open('bA.py','w').write(a)
# --- bD: Kit 2 rules only above the sill (z > 24); the plain rules below, which were already clean there
c=open('bC.py').read()
def r(a,b,n=1):
    global c
    assert c.count(a)==n,(a,c.count(a));c=c.replace(a,b)
r("&(own[i2]==1)&~dec[vi].all(1)&~door[i2]&~lg[vi].any(1)","&(own[i2]==1)&~dec[vi].all(1)&~door[i2]&~lg[vi].any(1);HZ=(P[:,:,2].min(1)>24)&((P[:,:,0].min(1)>-44)|(P[:,:,2].min(1)>30));cs=P.mean(1);same&=~((cs[:,0]>73)&(cs[:,0]<83)&(cs[:,2]>22)&(cs[:,2]<44));same=np.where(HZ,same,(abs(gap[vi]).max(1)<.03)&(own[i2]==1)&~dec[vi].all(1)&~door[i2]);hq=(q[:,2]>24)&((q[:,0]>-44)|(q[:,2]>30))")
r("tot.get(a,0)>(4 if KIT in('KIT01','KIT02') else 400) for a in ro","tot.get(a,0)>(4 if h_ else 400) for a,h_ in zip(ro,HZ)")
r("(.03-gap)*(abs(gap)<2) if KIT in('KIT01','KIT02') else np.minimum(ps,.03)","np.where(hq,(.03-gap)*(abs(gap)<2),np.minimum(ps,.03))")
r("(abs(G)<(.4 if KIT in('KIT01','KIT02') else .1))","(abs(G)<np.where(R_(hq),.4,.1))")
r("*(1-R_(lg*1.)) if KIT in('KIT01','KIT02') else w","if False else np.where(R_(hq),w*np.where(P2[:,:,0]>78,1,R_(ed*1.)),w)*(1-R_((q[:,2]<24)*1.))")
r("&~sr&(P[:,:,0].min(1)>-60)","&~sr&(P[:,:,0].min(1)>-60)&((P[:,:,2].min(1)>24)|(P[:,:,0].min(1)>72))&((P[:,:,0].max(1)>-46)|(P[:,:,2].max(1)>30))")
r("add(v,cn[...,:2],unit(cn[...,2:]),'Body_01',1);print('gap strips'","GS=len(P2);add(v,cn[...,:2],unit(cn[...,2:]),'Body_01',1);GS=(GS,len(P2));print('gap strips'")
c+="\n    k=(O2==1)&~drop;g=np.zeros(len(O2),bool);g[:len(d2)]=d2;g[GS[0]:GS[1]]=True;np.save(f'{OUT}/strips.npy',g[k])\n"
import re as _re      # the three clean-ups round the front hollow belong to Kit 2 only
L_=c.split('\n')
for i,l in enumerate(L_):
    if ('arch crown: same as stock' in l) or ('end face of the hollow behind the front wheel' in l) or ('sliver between that hollow and the door' in l):L_[i]=l[:len(l)-len(l.lstrip())]+'if KIT==\'KIT02\':\n'+l[:len(l)-len(l.lstrip())]+'    '+l.lstrip()
c='\n'.join(L_)
r_='(d2&(G<98).all(1)&(G.max(1)<(.8 if KIT==\'KIT04\' else .03)))'
assert c.count(r_)==1;c=c.replace(r_,'(d2&(G<98).all(1)&(G.max(1)<.03)&~((P[:,:,2].max(1)<24)&(P[:,:,2].min(1)>9)&(P[:,:,0].min(1)>-60)))')
r_='((G.max(1)<-1.4)&'
assert c.count(r_)==1;c=c.replace(r_,'((G.max(1)<-1.4)&~((P2[:,:,0].min(1)>4)&(P2[:,:,0].max(1)<74)&(P2[:,:,2].max(1)<6)&(P2[:,:,2].min(1)>-1))&')
open('bD.py','w').write(c)
