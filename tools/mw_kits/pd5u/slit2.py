"""of the rays that newly reach the sky: through the window glass (normal) or beside it (a slit)?"""
import sys;a=open('slit.py').read()
a=a.replace("(s!='Window')","(s!='Window')").replace("seal=A[0]","gf=np.where(B[1]=='Window')[0];gt=BVHTree.FromPolygons(B[0][gf].reshape(-1,3).tolist(),np.arange(len(gf)*3).reshape(-1,3).tolist(),all_triangles=True)\nseal=A[0]")
a=a.replace("pos.append(x)","pos.append(x) if gt.ray_cast(Vector(e),d)[0] is None else c.update(['glass'])").replace("np.repeat(seal,10,0)","np.repeat(seal,6,0)")
a=a.replace("c.most_common(5))","'| sky through glass',c['glass'],'beside glass',len(pos))").replace("pos[:6]","pos[::max(1,len(pos)//8)]")
exec(a)
