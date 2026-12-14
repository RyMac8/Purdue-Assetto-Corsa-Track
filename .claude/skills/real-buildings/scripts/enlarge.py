"""Enlarge a part of a screen view or photo with a pixel ruler, to read points exactly: enlarge.py <picture> <out.jpg> x0 y0 x1 y1 [factor]. The ruler shows the pixels of the original picture."""
import sys
from PIL import Image,ImageDraw
p,o=sys.argv[1:3];x0,y0,x1,y1=map(int,sys.argv[3:7]);k=int(sys.argv[7]) if len(sys.argv)>7 else 4;im=Image.open(p).convert('RGB').crop((x0,y0,x1,y1));im=im.resize((im.width*k,im.height*k),Image.LANCZOS);S=Image.new('RGB',(im.width+34,im.height+16),(0,0,0));S.paste(im,(34,16));d=ImageDraw.Draw(S)
for x in range(-(-x0//10)*10,x1,10): X=34+(x-x0)*k;d.line((X,16,X,S.height),fill=(0,255,255) if x%50==0 else (90,90,90),width=1);d.text((X+1,2),str(x),fill=(255,255,0)) if k>=4 or x%20==0 else None
for y in range(-(-y0//10)*10,y1,10): Y=16+(y-y0)*k;d.line((34,Y,S.width,Y),fill=(0,255,255) if y%50==0 else (90,90,90),width=1);d.text((2,Y-5),str(y),fill=(255,255,0))
S.save(o,quality=92)
