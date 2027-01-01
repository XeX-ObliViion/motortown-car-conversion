import sys
from PIL import Image,ImageDraw
# sheet.py OUT TAG views kits
o,g,V,K=sys.argv[1],sys.argv[2],sys.argv[3].split(','),sys.argv[4].split(',')
import glob
b=Image.new('RGB',(len(V)*560,387*len(K)))
for r,k in enumerate(K):
    for c,v in enumerate(V):b.paste(Image.open(glob.glob(f'out/{v}_*_{g}{k}.png')[0]).resize((560,387)),(560*c,387*r))
    ImageDraw.Draw(b).text((8,387*r+8),f'KIT {k}',fill=(255,255,0))
b.save(o)
