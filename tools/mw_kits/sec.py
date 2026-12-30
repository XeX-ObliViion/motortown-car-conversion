"""python sec.py out.png x,x,.. [part folder] : slices at x, right side: stock paint red, stock other dark, kit green, built part blue"""
import sys,json,numpy as np;from PIL import Image,ImageDraw
def L(f):
    j=json.load(open(f+'.json'));K=list(j['triangles']);return np.array([j['triangles'][k][1] for k in K]),np.array([j['materials'][j['triangles'][k][0]][0] for k in K])
S=[];bt,bm=L('raw/Body');kt,km=L('K/shell_KIT01')
S+=[(bt[(bm!='Body_01')&~np.char.startswith(bm.astype(str),'Tex_AC')],(90,90,90)),(bt[bm=='Body_01'],(230,40,40)),(kt[km!='Body_01'],(240,200,60)),(kt[km=='Body_01'],(60,220,60))]
if len(sys.argv)>3:t,m=L(sys.argv[3]+'/Aero_SideSkirt_KIT01');S.append((t[m=='Body_01'],(90,150,255)))
xs=[float(a) for a in sys.argv[2].split(',')];Y0,Y1,Z0,Z1=66,92,-8,36;s=18;W,H=(Y1-Y0)*s,(Z1-Z0)*s;C=4;im=Image.new('RGB',(W*C,H*-(-len(xs)//C)),(15,15,20));d=ImageDraw.Draw(im)
for n,x in enumerate(xs):
    ox,oy=n%C*W,n//C*H
    for T,c in S:
        T=T[(T[:,:,0].min(1)<x)&(T[:,:,0].max(1)>x)&(T[:,:,1].max(1)>60)]
        for t in T:
            p=[]
            for i in range(3):
                a,b=t[i],t[(i+1)%3]
                if (a[0]-x)*(b[0]-x)<0:p.append(a+(b-a)*(x-a[0])/(b[0]-a[0]))
            if len(p)==2 and all(Y0<q[1]<Y1 and Z0<q[2]<Z1 for q in p):
                n_=-np.cross(t[1]-t[0],t[2]-t[0]);m=(p[0]+p[1])/2;n_=n_/np.linalg.norm(n_)
                d.line([(ox+(q[1]-Y0)*s,oy+(Z1-q[2])*s) for q in p],fill=c,width=2);d.line([(ox+(q[1]-Y0)*s,oy+(Z1-q[2])*s) for q in(m,m+n_*.5)],fill=c)
    d.text((ox+6,oy+6),f'x={x}',fill=(255,255,255));d.rectangle([ox,oy,ox+W-1,oy+H-1],outline=(70,70,70))
im.save(sys.argv[1])
