"""Render the model through the real photo's camera. blender -b -P match.py -- <meshes.npz> <out dir> Wing|Parachute|none 1,2,4"""
import sys,mathutils as mu,numpy as np
from pathlib import Path
here=Path(__file__).resolve().parent;s=open(here/'lead_render.py').read().split('\nfor n in(a[3]')[0];exec(s)
Cm=np.load(here/'cams.npz');sc.render.resolution_x,sc.render.resolution_y=991,661;sc.render.film_transparent=True;bpy.data.objects['Plane'].hide_render=True;cam.sensor_width=36;cam.clip_end=10000
for k in a[3].split(','):
    p=Cm['c'+k];c,t=p[:3],p[3:6];f=t-c;f/=np.linalg.norm(f);R=np.cross([0,0,1],f);R/=np.linalg.norm(R);U=np.cross(f,R);r=p[6];R,U=R*np.cos(r)+U*np.sin(r),U*np.cos(r)-R*np.sin(r)
    g=lambda v:mu.Vector((v[0],-v[1],v[2]));M=mu.Matrix((g(R),g(U),-g(f))).transposed().to_4x4();M.translation=g(c);co.matrix_world=M;cam.lens=p[7]*36/991;sc.render.filepath=str(out/f'm{int(k):02d}.png');b.render.render(write_still=True)
