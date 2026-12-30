from prep import *
import depth as D
D.xs=np.arange(-150,90,.5);D.zs=np.arange(0,80,.5);D_=D
s=D.side('CLIO_KIT00_BODY_A');k=D.side('CLIO_KIT05_BODY_A');d=k-s
for z in(76,74,72,70,68,66,64,62,58,54,50,40,30,28,27,26,25,24,23,22,21,20,18,16,14,12,10,8,6,5,4,3,2):
    r=d[int(z*2)];x=D.xs;b=(r<-.6);e=np.flatnonzero(np.diff(np.r_[0,b,0]));print(z,[(x[a],x[c-1]) for a,c in zip(e[::2],e[1::2])],'stock y',[round(float(s[int(z*2),i]),1) for i in(30,100,170,240)],'kit y',[round(float(k[int(z*2),i]),1) for i in(10,30,60,100,170,240)])
