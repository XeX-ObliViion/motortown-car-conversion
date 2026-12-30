"""python cmp3.py out.png tags views : one row per view, one column per tag"""
import sys,glob;from PIL import Image
o,T,V=sys.argv[1],sys.argv[2].split(','),sys.argv[3].split(',');R=[[Image.open(glob.glob(f'out/{v}_*_{t}.png')[0]).convert('RGB') for t in T] for v in V];w,h=R[0][0].size
S=Image.new('RGB',(w*len(T),h*len(V)))
for j,r in enumerate(R):
    for i,x in enumerate(r):S.paste(x,(i*w,j*h))
S.save(o)
