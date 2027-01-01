"""fill.py IN Body.json -> in/Body.new.json + _norm : dark panels in the 3 dash openings the AC cabin closed only with dial glass"""
import json,sys,numpy as np
exec(open('src.py').read().split("H={")[0])
j=json.load(open(sys.argv[1]));mt=[m[0] for m in j['materials']];S=mt.index('Tex_ACVIP_BLACK')
Q=np.array([[c[0] for c in q] for q in g[44][1]],float)*100;Q[:,:,1]*=-1;Q+=[-9,0,-11]
H=[('left lamp',(-48.5,-43),(72,77)),('right lamp',(-35,-29),(72,77)),('round',(-54.5,-48.5),(61.5,67))]
nid=max(map(int,j['triangles']))+1;add=[]
for h,(a,b),(c,d) in H:
    k=(Q[:,:,1]>a).all(1)&(Q[:,:,1]<b).all(1)&(Q[:,:,2]>c).all(1)&(Q[:,:,2]<d).all(1);assert k.sum()==2,(h,k.sum())
    R=Q[k];n=-np.cross(R[0][1]-R[0][0],R[0][2]-R[0][0]);n/=np.linalg.norm(n);n*=-np.sign(n[0]);m=R.reshape(-1,3).mean(0)
    for q in R:
        q=m+(q-m)*(1. if h=='round' else 1.12)-n*.45                       # a little larger, .45 cm behind the glass so the icons stay in front
        if -np.cross(q[1]-q[0],q[2]-q[0])@n<0:q=q[[0,2,1]]
        j['triangles'][str(nid)]=[S,q.tolist(),[[.5,.5]]*3];j['normals'][str(nid)]=[n.tolist()]*3;add.append([q.tolist(),h]);nid+=1
    print(h,'panel',m.round(1),'normal',n.round(2))
json.dump([a[0] for a in add],open('mw_viper_dash_panels.json','w'))
json.dump(j,open('Body_new.json','w'));print('faces',len(j['triangles']))
# the vent back plate (x 5, y -54..-78, z 53..67) cut through the dash beside the cluster: trim it to the vent
b={'-54':-57.2,'53':float(sys.argv[2])}
for i in map(str,range(9036,9040)):
    for q in j['triangles'][i][1]:
        assert abs(q[0]-5)<.01
        if abs(q[1]+54)<.01:q[1]=b['-54']
        if abs(q[2]-53)<.01:q[2]=b['53']
json.dump(j,open('Body_new.json','w'));print('plate trimmed')
