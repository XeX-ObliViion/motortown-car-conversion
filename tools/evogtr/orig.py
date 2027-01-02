"""the untouched Evo VIII panels in game coordinates -> orig.npz (same layout as meshes.npz)"""
import numpy as np,json,xml.etree.ElementTree as ET
from pathlib import Path
s=Path.home()/'mt-work/evogtr_0101/snap_g1';spec=json.load(open(s/'ac_evo8.json'));geo=s/'evo/geo'
def dae(key):
    r=ET.parse(geo/('AC_EVO8_'+key+'_A.dae'));mats=[x.attrib['name'] for x in r.findall('.//{*}material')]
    for i,m in enumerate(r.findall('.//{*}mesh')):
        arr=[np.array(e.text.split(),float) for e in m.findall('{*}source/{*}float_array')];a=m.find('{*}triangles')
        q=np.array(a.find('{*}p').text.split(),int).reshape(-1,3);v,n,uv=[z.reshape(-1,d)[q] for z,d in zip(arr,[3,3,2])]
        yield i,spec['texture_slots'].get(mats[int(a.attrib['material'][8:])],'MatteBlack'),np.concatenate([v*[100,-100,100],n*[1,-1,1],uv],2)
o={};sl=[]
for k in('BODY','BODY_SUB5','F_BUMP','HOOD','HOOD_SUB0','HOOD_SUB2','R_BUMP','LIGHTS','MIRROR','WINDOW_STICKERS_INT'):
    for i,m,t in dae(k):
        if m not in sl:sl.append(m)
        n=f'{k}.{i}';o[n+'_pos']=t[...,:3];o[n+'_normal']=t[...,3:6];o[n+'_uv']=t[...,6:];o[n+'_slot']=np.full((len(t),3),sl.index(m));p=t[...,:3].reshape(-1,3);print(n,m,len(t),p.min(0).round(),p.max(0).round())
np.savez('orig.npz',slots=np.array(sl),**o)
