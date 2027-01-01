"""preview meshes: cabin-free Body without the inward linings (slot Bottom), and the kit halves"""
import json,os
D=os.path.expanduser('~/mt-work/cayman_kits_0101/build1/v1/')
j=json.load(open(D+'Body.json'))
for h in list(j['triangles']):
    s=j['materials'][j['triangles'][h][0]][0]
    if s.startswith('Tex_ACCAY') or s in('Gauges','Bottom'):del j['triangles'][h],j['normals'][h]
json.dump(j,open('view/BodyN.json','w'))
