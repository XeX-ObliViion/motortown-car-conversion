import numpy as np
def H(a,b):
    a,b=np.array(a,float),np.array(b,float);N=lambda p:(lambda c,s:(np.array([[s,0,-s*c[0]],[0,s,-s*c[1]],[0,0,1]])))(p.mean(0),1.4/np.linalg.norm(p-p.mean(0),axis=1).mean());Ta,Tb=N(a),N(b)
    h=lambda T,p:(np.c_[p,np.ones(len(p))]@T.T);p,q=h(Ta,a),h(Tb,b);M=[]
    for (x,y,_),(u,v,_) in zip(p,q):M+=[[x,y,1,0,0,0,-u*x,-u*y,-u],[0,0,0,x,y,1,-v*x,-v*y,-v]]
    return np.linalg.inv(Tb)@np.linalg.svd(np.array(M))[2][-1].reshape(3,3)@Ta
ap=lambda h,p:(lambda q:q[:,:2]/q[:,2:])(np.c_[np.atleast_2d(np.array(p,float)),np.ones(len(np.atleast_2d(p)))]@h.T)
A=lambda x,y:(60+x/3,230+y/3);B=lambda x,y:(520+x/3,230+y/3);S1=lambda x,y:((820-x)/4,140-y/4);S2=lambda x,y:(-(x+40)/4,140-y/4)
pts=dict(lampRT=(A(325,530),S1(142,293)),doorFbot=(A(868,748),S1(500,455)),doorMbot=(B(136,744),S2(60,450)),doorMtop=(B(133,372),S2(50,207)),winR=(B(697,350),S2(447,188)),fuel1=(B(868,410),S2(556,212)),fuel2=(B(970,480),S2(620,262)),tailB=(B(1150,523),S2(748,297)),tailT=(B(1155,455),S2(748,250)),boot=(B(1183,347),S2(802,180)),h1=(B(525,415),S2(318,232)),h2=(B(662,412),S2(411,220)))
if __name__=='__main__':
    a=[p[0] for p in pts.values()];b=[p[1] for p in pts.values()];h=H(a,b);r=ap(h,a)-b
    print('fit error cm',{k:tuple(e.round(1)) for k,e in zip(pts,r)},'rms %.1f'%np.sqrt((r**2).sum(1).mean()))
    for k,p in dict(hubF=[A(553,742)],hubR=[B(760,752)],tyreF_top_bottom=[A(545,555),A(545,940)],tyreR=[B(780,575),B(780,945)],archF=[A(360,625),A(430,560),A(545,527),A(660,560),A(740,640),A(775,750)],archR=[B(575,720),B(620,620),B(690,570),B(780,558),B(870,590),B(940,660),B(975,800)],
      louvre1=[A(445,472),A(418,495)],louvre2=[A(515,456),A(480,492)],louvre3=[A(587,448),A(550,488)],louvre4=[A(680,437),A(622,485)],frontpanel_TL_TR_BR_BL=[A(680,517),A(842,515),A(850,585),A(757,588)],
      rearvent_TL_TR_BR_BL=[B(880,542),B(1128,533),B(1130,597),B(985,612)],rearvent_inner_edge=[B(960,540),B(1030,608)],flare_line=[B(440,748),B(500,620),B(550,525),B(590,512),B(690,487),B(780,483),B(870,488),B(1000,500),B(1135,517)],
      sill_recess=[A(930,772),A(1265,765),A(1250,795),A(1090,820)],sill_outlet_centre_edge=[B(525,812),B(553,812)],front_pipe=[A(262,750),A(290,750)],pillar_badge=[B(705,228),B(730,228)],sill_bottom=[A(785,852),B(300,850),B(560,860)],wing=[B(880,275),B(1370,245)]).items():print(k,ap(h,p).round(1).tolist())
    T=lambda x,y:(130+(400-y)/4,(x-400)/4)
    q=dict(rearL=((237,213),T(107,515)),rearR=((757,218),T(695,520)),lampiL=((318,345),T(235,80)),lampiR=((677,345),T(567,80)),seamL=((207,322),T(123,172)),seamR=((785,320),T(677,172)),jetL=((383,229),T(267,398)),jetR=((606,227),T(531,398)))
    a=[p[0] for p in q.values()];b=[p[1] for p in q.values()];g=H(a,b);print('bonnet fit',{k:tuple(e.round(1)) for k,e in zip(q,ap(g,a)-b)})
    for k,p in dict(outerL=[(247,240),(275,240),(275,290),(247,290)],innerL=[(282,240),(308,238),(326,284),(290,286)],innerR=[(672,238),(715,238),(700,278),(668,280)],outerR=[(722,238),(747,238),(742,283),(710,283)],latch=[(343,297),(318,297),(368,297),(650,295)],slot=[(365,262),(495,245),(495,268),(620,262)]).items():print('bonnet x,y',k,ap(g,p).round(1).tolist())
