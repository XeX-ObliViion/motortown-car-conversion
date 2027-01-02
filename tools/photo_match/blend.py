"""photo | 50/50 overlay | model, per matched photo. python blend.py <match dir> <photo dir> <out dir>"""
import sys
from pathlib import Path
from PIL import Image
m,p,o=map(Path,sys.argv[1:4]);o.mkdir(exist_ok=True)
for f in sorted(m.glob('m*.png')):
    P=Image.open(p/f.name.replace('m','p')).convert('RGB');R=Image.open(f).convert('RGBA');G=P.copy();G.paste(R.convert('RGB'),(0,0),R.split()[3]);S=Image.new('RGB',(991*3,661))
    for i,q in enumerate((P,Image.blend(P,G,.5),G)):S.paste(q,(991*i,0))
    S.save(o/f.name.replace('.png','.jpg'),quality=90)
