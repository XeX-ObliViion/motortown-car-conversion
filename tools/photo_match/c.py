"""camera match: listing photo <-> our car (3D), then read features off the surface"""
import numpy as np
def least_squares(g,x,loss=None,f_scale=4,x_scale=None):
    # robust Levenberg-Marquardt
    x=np.array(x,float);l=1e-2;rob=lambda r:np.sqrt(1/np.sqrt(1+(r/f_scale)**2));cost=lambda r:(2*f_scale**2*(np.sqrt(1+(r/f_scale)**2)-1)).sum()
    for _ in range(300):
        r=g(x);J=np.stack([(g(x+np.eye(len(x))[i]*x_scale[i]*1e-5)-r)/(x_scale[i]*1e-5) for i in range(len(x))],1)*x_scale;w=rob(r)**2;A_=J.T@(J*w[:,None]);b=J.T@(w*r)
        for _ in range(12):
            d=-np.linalg.solve(A_+l*np.diag(np.diag(A_)+1e-9),b)*x_scale
            if cost(g(x+d))<cost(r):x=x+d;l=max(l/5,1e-9);break
            l*=4
        else:break
    return type('R',(),{'x':x})
from m import A,B,pts
z=np.load(__import__('sys').argv[1] if len(__import__('sys').argv)>1 else 'C:/mt-work/evogtr_work_0101/phase2_body/meshes.npz');S=[str(s) for s in z['slots']]
T=np.concatenate([z[k+'_pos'].astype(float) for k in('Body','Bonnet','FrontBumper','RearBumper','SideSkirts')]);e1,e2=T[:,1]-T[:,0],T[:,2]-T[:,0]
def ray(o,d):
    h=np.cross(d,e2);a=(e1*h).sum(1);ok=abs(a)>1e-9;f=np.where(ok,1/np.where(ok,a,1),0);s=o-T[:,0];u=f*(s*h).sum(1);q=np.cross(s,e1);v=f*(q@d);t=f*(e2*q).sum(1);k=ok&(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)&(t>1);return o+d*t[k].min() if k.any() else np.full(3,np.nan)
def axes(c,t,r):
    f=t-c;f/=np.linalg.norm(f);R=np.cross([0,0,1],f);R/=np.linalg.norm(R);U=np.cross(f,R);return f,R*np.cos(r)+U*np.sin(r),U*np.cos(r)-R*np.sin(r)   # left handed: right = up x forward
def proj(p,X):
    f,R,U=axes(p[:3],p[3:6],p[6]);d=np.atleast_2d(X)-p[:3];w=d@f;return np.c_[495.5+p[7]*(d@R)/w,330.5-p[7]*(d@U)/w]
def fit(c,t,f0,P):
    X=np.array([p[1] for p in P.values()],float);I=np.array([p[0] for p in P.values()],float);t=np.array(t,float)
    g=lambda q:np.r_[(proj(np.r_[q[:3],q[3],t[1],q[4],q[5],q[6]] if abs(c[1])>abs(c[0]) else np.r_[q[:3],t[0],q[3],q[4],q[5],q[6]],X)-I).ravel()]
    s=least_squares(g,np.r_[c,(t[0] if abs(c[1])>abs(c[0]) else t[1]),t[2],0,f0],loss='soft_l1',f_scale=4,x_scale=np.r_[100,100,50,50,50,.05,500]);q=s.x
    p=np.r_[q[:3],q[3],t[1],q[4],q[5],q[6]] if abs(c[1])>abs(c[0]) else np.r_[q[:3],t[0],q[3],q[4],q[5],q[6]];e=proj(p,X)-I;print('camera',p[:3].round(),'f',round(p[7]),'pixel errors',{k:tuple(v.round().astype(int)) for k,v in zip(P,e)});return p
def un(p,uv):
    f,R,U=axes(p[:3],p[3:6],p[6]);return np.array([ray(p[:3],(lambda d:d/np.linalg.norm(d))(f+R*(u-495.5)/p[7]+U*(330.5-v)/p[7])) for u,v in uv]).round(1)
V=lambda x,y:(210+x*575/1500,205+y*140/400);W=lambda x,y:(140+x*520/1500,235+(y-400)*125/400)   # crops in vents.png
L={};
for s,n in((1,'R'),(-1,'L')):     # +y = viewer's left in photo 1
    i=lambda u,v:(495.5-s*(495.5-u),v)
    L.update({'jet'+n:((383,229) if s>0 else (606,228),(130.5,33*s,86.5)),'inB'+n:((316,388) if s>0 else (677,388),(210.9,42.4*s,50.1)),'inT'+n:((318,345) if s>0 else (677,346),(203.6,44.9*s,60.8)),'outB'+n:((164,387) if s>0 else (832,380),(175.3,83.5*s,50.5)),'scr'+n:((322,90) if s>0 else (668,90),(29.6,54*s,128.6))})
P2={'jetR':((312,259),(130.5,33,86.5)),'jetL':((454,267),(130.5,-33,86.5)),'inB':((343,411),(210.9,-42.4,50.1)),'outT':((534,363),(167.3,-83.4,64.5)),'outB':((520,410),(175.3,-83.5,50.5)),'quart':((868,208),(-119.1,-73.8,93.4)),'scrL':((663,134),(29.6,-54,128.6)),'scrR':((437,130),(29.6,54,128.6)),'doorB':((778,237),(-17.6,-75.2,88.7))}
P4={k:(a,(b[0],ray(np.array([b[0],-400.,b[1]]),np.array([0,1.,0]))[1],b[1])) for k,(a,b) in pts.items()}
if __name__=='__main__':
    c1=fit((900,0,120),(100,0,75),1400,L);c2=fit((650,-420,150),(60,0,70),1300,P2);c4=fit((0,-900,110),(0,0,75),1900,P4);np.savez('cams.npz',c1=c1,c2=c2,c4=c4)
    sh=lambda t,p,uv:print(t,un(p,uv).tolist())
    o=[('outer col, rear>front',[(95,105),(140,105),(185,235),(100,240)]),('inner col',[(150,98),(235,98),(298,218),(195,218)]),('latch ends',[(282,275),(415,250)]),('slot L end, mid, fin top, mid low',[(370,165),(740,155),(745,115),(740,178)])]
    print('PHOTO 1, car right side (+y)');[sh(t,c1,[V(*q) for q in u]) for t,u in o]
    print('car left (-y)');[sh(t,c1,[V(*q) for q in u]) for t,u in [('outer col',[(1352,92),(1395,92),(1390,220),(1305,215)]),('inner col',[(1260,85),(1348,85),(1285,203),(1190,203)]),('latch',[(1085,245),(1215,272)]),('slot end',[(1120,155)])]]
    print('PHOTO 2, car left (-y)');[sh(t,c2,[W(*q) for q in u]) for t,u in [('inner col rearL rearR frontR frontL',[(1050,540),(1125,548),(820,672),(755,665)]),('outer col',[(1120,548),(1170,560),(920,695),(848,680)]),('cells inner centres',[(1075,552),(1000,575),(915,610),(810,655)]),('cells outer centres',[(1130,565),(1060,595),(985,628),(900,670)]),('latch',[(585,715),(690,725)]),('slot: R end, R corner low, centre, fin tip, L end',[(250,570),(262,605),(480,600),(605,535),(735,602)]),('louvres 1-4 top/bottom',[(1190,680),(1212,730),(1242,650),(1270,710),(1300,620),(1328,692),(1360,590),(1395,670)]),('front panel TL',[(1455,712)])]]
    print('PHOTO 4');[sh(t,c4,u) for t,u in [('louvre1',[A(445,472),A(418,495)]),('louvre2',[A(515,456),A(480,492)]),('louvre3',[A(587,448),A(550,488)]),('louvre4 TL TR BR BL',[A(655,440),A(683,437),A(655,483),A(622,487)]),('front panel TL TR BR BL',[A(680,517),A(840,515),A(848,585),A(757,588)]),('rear vent TL TR BR BL',[B(880,542),B(1128,533),B(1130,597),B(985,612)]),('inner edge',[B(960,540),B(1030,608)]),('flare',[B(440,748),B(500,620),B(550,525),B(590,512),B(690,487),B(780,483),B(870,488),B(1000,500),B(1135,517)]),('recess',[A(930,772),A(1265,765),A(1250,795),A(1090,820)]),('outlet',[B(525,812)]),('pipe',[A(262,750)]),('badge',[B(705,228)])]]
