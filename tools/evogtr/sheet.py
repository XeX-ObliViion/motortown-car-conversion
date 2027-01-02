"""python sheet.py out.jpg dirA dirB ... -- cams : rows = cams; first column = photo when the cam is a photo"""
import sys
from PIL import Image
i=sys.argv.index('--');ds=sys.argv[2:i];R=[]
for k in sys.argv[i+1].split(','):
    im=[]
    if k.isdigit():im.append(Image.open(f'../snap_g9/photos/p{int(k):02d}.png'))
    for d in ds:im.append(Image.open(f"{d}/{'m'+k if k.isdigit() else k}.png"))
    R.append([x.convert('RGB').resize((991,int(x.height*991/x.width)),3) for x in im])
W=max(len(r) for r in R);o=Image.new('RGB',(991*W,sum(r[0].height for r in R)));y=0
for r in R:
    for j,x in enumerate(r):o.paste(x,(991*j,y))
    y+=r[0].height
o.save(sys.argv[1]);print(o.size)
