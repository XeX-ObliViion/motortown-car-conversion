"""which leftover door-skin faces (slot Body, AC door islands) are ever seen: seats, heads, outside, on the installed stock car. Plus picks."""
import bpy,json,sys,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree;from collections import Counter
part=int(sys.argv[-1]);bv=lambda X:BVHTree.FromPolygons(X.reshape(-1,3).tolist(),np.arange(len(X)*3).reshape(-1,3).tolist(),all_triangles=True)
def car(fs):
    T=[];s=[];I=[]
    for tag,p in fs:
        j=json.load(open(p))
        for i,t in j['triangles'].items():T.append(t[1]);s.append(tag+':'+j['materials'][t[0]][0]);I.append(i)
    T=np.array(T,float);return T,np.array(s),np.array(I),-np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
if part<4:
    T,s,I,N=car([('B','raw/Body.json'),('F','raw/Aero_FrontBumper_KIT00.json'),('R','raw/Aero_RearBumper_KIT00.json'),('H','raw/Aero_Bonnet_KIT00.json')]);cl=np.load('K/cls.npy');c=T.mean(1)
    nb=len(cl);cand=np.zeros(len(T),bool);cand[:nb]=(s[:nb]=='B:Body')&(cl!='shell')&(cl!='base')&(c[:nb,0]>-71)&(c[:nb,0]<70)&(abs(c[:nb,1])>70)
    P=[(-35,34,87),(-35,-34,87),(-28,34,80),(-45,-34,92),(-35,0,90),(-90,30,85),(-90,-30,85),(10,0,85)]+[(x,y,z) for x in(-320,-110,-10,90,320) for y in(-330,330) for z in(20,70,150,240)]+[(x,y,z) for x in(-40,30) for y in(-120,120) for z in(95,120)]
    seen=set();tg=np.where(cand)[0]
    for e in P[part::4]:
        e=np.array(e,float);f=np.where((((e-T[:,0])*N).sum(1)>0)&~np.array(['Window' in x for x in s]))[0];t=bv(T[f]);ix={a:b for b,a in enumerate(f)}
        for i in tg:
            if i not in ix or i in seen:continue
            for w in((1/3,1/3,1/3),(.8,.1,.1),(.1,.8,.1),(.1,.1,.8),(.45,.45,.1),(.45,.1,.45),(.1,.45,.45)):
                p=np.array(w)@T[i];d=Vector(p-e);L=d.length;h=t.ray_cast(Vector(e),d.normalized())
                if h[0] is not None and h[3]>L-.03:seen.add(i);break
    json.dump([I[i] for i in seen],open(f'K/seen{part}.json','w'));json.dump([I[i] for i in tg],open('K/door_cand.json','w'));print('RAY part',part,'candidates',len(tg),'seen',len(seen))
else:
    for k,px in((0,(346,161)),(3,(245,158)),(4,(197,153)),(4,(197,165))):
        T,s,I,N=car([('B','b1/Body.json'),('F',f'b1/Aero_FrontBumper_KIT0{k}.json'),('R',f'b1/Aero_RearBumper_KIT0{k}.json')]);e=np.array((-430,-330,130.));a=np.array((-60,-20,40.));d=a-e;d/=np.linalg.norm(d);r=np.cross(d,[0,0,1]);r/=np.linalg.norm(r)
        f=np.where(((e-T[:,0])*N).sum(1)>0)[0];t=bv(T[f]);z=np.tan(np.radians(21))
        for sg in(1,-1):
            u=np.cross(r,d);R=r*sg;C=Counter();ex=None
            for dx in range(-6,7):
                for dy in range(-6,7):
                    v=d+R*((px[0]+dx)/520*2-1)*z+u*(1-(px[1]+dy)/358*2)*z*358/520;h=t.ray_cast(Vector(e),Vector(v).normalized())
                    if h[0]:C[s[f[h[2]]]]+=1;ex=[round(q) for q in h[0]];C[I[f[h[2]]]]+=1
            print('RAY pick kit',k,px,sg,ex,C.most_common(7))
