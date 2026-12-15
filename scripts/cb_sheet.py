"""Picture sheets for the colour-blind options: each option, as normal eyes, a protan and a deutan person would see it.
Usage: cb_sheet.py <out folder> <picture.png> [...]   (pictures: track renders from look.py, or F8 screenshots from the game)
All of it is a MODEL (see cb_model.py): the filter maths and the colour-blind simulation, not the game and not her eyes."""
import sys,os,numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,os.path.dirname(__file__));from cb_model import *
OUT=sys.argv[1];PICS=sys.argv[2:];W,H=480,270
O={'off':dict(name='Off (now)',hue=0,sat=.98,bri=1,con=1)};O.update(options())
COLS=[('normal',1,'normal eyes'),('protan',1,'protan, full'),('deutan',1,'deutan, full'),('protan',.6,'protan, weak'),('deutan',.6,'deutan, weak')]
def look(a,o,kind,sev): return simulate(apply_filter(a,**{k:o[k] for k in ('hue','sat','bri','con')}),kind,sev)
def sheet(rows,name,w,h):
    S=Image.new('RGB',(150+w*len(COLS),26+h*len(O)),(24,24,24));d=ImageDraw.Draw(S)
    for j,(_,_,t) in enumerate(COLS): d.text((150+j*w+6,6),t,fill=(255,255,255))
    for i,(k,o) in enumerate(O.items()):
        d.text((6,26+i*h+6),f'{list(O).index(k)}  {o["name"]}',fill=(255,255,0))
        for j,(kind,sev,_) in enumerate(COLS): S.paste(rows(o,kind,sev),(150+j*w,26+i*h))
    S.save(os.path.join(OUT,name),quality=90);print(name,S.size)
for p in PICS:
    im=Image.open(p).convert('RGB');im=im.resize((W,int(im.height*W/im.width)),Image.LANCZOS);a=np.asarray(im)/255.
    sheet(lambda o,kind,sev:Image.fromarray((look(a,o,kind,sev)*255+.5).astype('u1')),'cb_'+os.path.splitext(os.path.basename(p))[0]+'.jpg',W,im.height)
# colour pairs that matter for driving, as swatches: each pair side by side
def swatches(o,kind,sev):
    im=Image.new('RGB',(W,150),(40,40,40));d=ImageDraw.Draw(im);n=len(PAIRS);cw=W//6
    for i,(a,b) in enumerate(PAIRS):
        x,y=(i%6)*cw,(i//6)*75
        for k,c in enumerate((a,b)): d.rectangle((x+4,y+4+k*30,x+cw-4,y+32+k*30),fill=tuple((look(C[c],o,kind,sev)*255+.5).astype(int)))
    return im
sheet(swatches,'cb_swatches.jpg',W,150)
with open(os.path.join(OUT,'cb_swatch_key.txt'),'w') as f: f.write('swatch pairs, left to right, top row then bottom row (upper colour / lower colour):\n'+'\n'.join(f'{a} / {b}' for a,b in PAIRS)+'\n')
