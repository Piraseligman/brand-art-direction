"""Words as a grid of lamps, for lampboard().
python3 lamps.py out.npy font.ttf 196 121 "SMALL LINE" "16"     (columns, rows, small line on top, big line below)"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
out,font,W,H,small,big=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],sys.argv[6]; k=8
im=Image.new('L',(W*k,H*k),0); d=ImageDraw.Draw(im)
def put(s,cy,maxh,maxw):
    if not s: return
    size=maxh*k*2
    while True:
        f=ImageFont.truetype(font,int(size)); b=d.textbbox((0,0),s,font=f)
        if b[3]-b[1]<=maxh*k and b[2]-b[0]<=maxw*k: break
        size*=.97
    d.text((W*k/2-(b[0]+b[2])/2,cy*k-(b[1]+b[3])/2),s,fill=255,font=f)
put(small,H*.16,H*.20,W*.86); put(big,H*.62,H*.58,W*.86)
np.save(out,np.asarray(im.resize((W,H),Image.BOX))/255.)
