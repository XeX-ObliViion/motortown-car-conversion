import numpy as np
from hmap import *
m=np.load('maps.npz');A=m['A'];cam=np.load('cams.npz')
def fill(M):
    M=M.copy()
    for _ in range(60):
        n=np.isnan(M)
        if not n.any():break
        P=np.pad(M,1,constant_values=np.nan);S=np.stack([P[1:-1,:-2],P[1:-1,2:],P[:-2,1:-1],P[2:,1:-1]]);c=(~np.isnan(S)).sum(0);v=np.nansum(S,0)/np.maximum(c,1);k=n&(c>0);M[k]=v[k]
    return M
Af=fill(A)
def samp(M,x,z):
    u=np.clip((np.asarray(x,float)-X0)/G-.5,0,M.shape[1]-1.001);v=np.clip((np.asarray(z,float)-Z0)/G-.5,0,M.shape[0]-1.001);i,j=u.astype(int),v.astype(int);f,g=u-i,v-j
    return (M[j,i]*(1-f)+M[j,i+1]*f)*(1-g)+(M[j+1,i]*(1-f)+M[j+1,i+1]*f)*g
def axes(c,t,r):
    f=t-c;f=f/np.linalg.norm(f);R=np.cross([0,0,1],f);R/=np.linalg.norm(R);U=np.cross(f,R);return f,R*np.cos(r)+U*np.sin(r),U*np.cos(r)-R*np.sin(r)
def un(k,uv,add=0):
    """photo pixel -> (x,z,|y|) on the original side surface pushed out by add"""
    p=cam[k];f,R,U=axes(p[:3],p[3:6],p[6]);o=[]
    for u,v in uv:
        d=f+R*(u-495.5)/p[7]+U*(330.5-v)/p[7];y=88.
        for _ in range(40):
            t=(-y-p[1])/d[1];q=p[:3]+t*d;y=.5*y+.5*(samp(Af,q[0],q[2])+add)
        o.append([round(float(q[0]),1),round(float(q[2]),1),round(float(y),1)])
    return o
def px(k,X):
    p=cam[k];f,R,U=axes(p[:3],p[3:6],p[6]);d=np.atleast_2d(X)-p[:3];w=d@f;return np.c_[495.5+p[7]*(d@R)/w,330.5-p[7]*(d@U)/w]
if __name__=='__main__':
    B=m['B']
    print('FRONT crease C p11',un('c11',[(296,108),(350,116),(400,120),(500,123),(600,123),(700,122),(850,121),(985,119)],4))
    print('crease C p4',un('c4',[(212,403),(230,402),(260,399),(300,399),(338,397)],3))
    print('front vent p4',un('c4',[(284,402),(340,401),(340,425),(312,426)],2),'p11',un('c11',[(815,142),(985,140),(985,233),(905,241)],2))
    print('front arch p11',un('c11',[(355,252),(430,200),(520,165),(620,155),(720,175),(800,220),(850,290)],5))
    print('louvre p11 TL TR BR BL');[print(un('c11',q,3)) for q in ([(450,20),(470,25),(437,78),(420,72)],[(548,15),(573,20),(540,78),(512,72)],[(655,5),(683,8),(650,78),(616,76)],[(765,-2),(818,0),(775,84),(722,80)])]
    print('REAR line p12',un('c12',[(75,445),(100,405),(175,308),(252,200),(300,182),(400,163),(500,158),(600,161),(700,167),(800,175),(925,185)],1))
    print('rear line p4',un('c4',[(590+0,490),(620,445)],1))
    print('rear edge p12',un('c12',[(925,185),(907,213),(903,300),(889,350),(882,400),(885,433)],5),'bottom p12',un('c12',[(885,433),(800,455),(700,475)],5))
    print('rear vent p12',un('c12',[(645,238),(907,213),(903,287),(735,318)],5),'inner lip',un('c12',[(685,238),(738,312)],3))
    print('door gap p12',un('c12',[(447,0),(415,140),(400,163),(345,250),(280,330),(225,410),(212,455)],3))
    print('rear arch p12',un('c12',[(262,410),(300,360),(350,310),(420,272),(500,262),(600,275),(660,318),(700,390),(700,470)],6))
    print('sill top p12',un('c12',[(75,447),(212,460)],2),'outlet p12',un('c12',[(187,518)],3))
    print('skirt p4',un('c4',[(205,498),(343,492),(372,498),(480,492),(400,510),(372,498),(590,490),(700,493),(200,520),(400,516),(710,518),(695,512)],3))
    g=lambda M,x,z:np.round(samp(fill(M),x,z),1)
    print('arch F y: orig, lead');[print(a,g(A,131.5+36*np.cos(np.radians(a)),29.3+36*np.sin(np.radians(a))),g(B,131.5+36*np.cos(np.radians(a)),29.3+36*np.sin(np.radians(a)))) for a in range(0,181,20)]
    print('arch R');[print(a,g(A,-131+37*np.cos(np.radians(a)),29.3+37*np.sin(np.radians(a))),g(B,-131+37*np.cos(np.radians(a)),29.3+37*np.sin(np.radians(a)))) for a in range(0,181,20)]
    for z in(25,35,45,55,62,70,76,82):print('z',z,'x 60..200 orig',g(A,np.arange(60,201,10),z),'lead',g(B,np.arange(60,201,10),z))
    for z in(22,30,40,50,60,70,76,82):print('z',z,'x -70..-210 orig',g(A,-np.arange(70,211,10),z),'lead',g(B,-np.arange(70,211,10),z))
