"""Aerial close-up with a metre grid, for tracing roofs by hand. Usage: grid.py out.jpg east north halfwidth [pixels per metre]"""
from common import *
import sys,pickle;sys.path.insert(0,'scripts')
import ground as GR
from PIL import Image,ImageDraw,ImageFont
out,x,y,h=sys.argv[1],*map(float,sys.argv[2:5]);k=float(sys.argv[5]) if len(sys.argv)>5 else 7.;n=int(2*h*k)
e,nn=np.meshgrid(x-h+(np.arange(n)+.5)/k,y+h-(np.arange(n)+.5)/k);q=merc(np.column_stack([e.ravel(),nn.ravel()]));c=((q[:,0]-GR.M['x0'])/GR.M['px']).astype(int).clip(0,GR.ort.shape[1]-1);r=((GR.M['y1']-q[:,1])/GR.M['px']).astype(int).clip(0,GR.ort.shape[0]-1)
im=Image.fromarray(np.clip(GR.ort[r,c].reshape(n,n,3)*1.15,0,255).astype('u1'));d=ImageDraw.Draw(im);P=lambda p:((p[0]-x+h)*k,(y+h-p[1])*k);F=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',13)
for x_ in osm if False else GR.osm():
    if 'building' in x_.get('tags',{}) and x_['type']=='way':
        g=ll([(p['lat'],p['lon']) for p in x_['geometry']])
        if abs(g[:,0].mean()-x)<h*1.4 and abs(g[:,1].mean()-y)<h*1.4: d.line([P(p) for p in g],fill=(0,230,255),width=2)
rd=pickle.load(open('data/shapes.pkl','rb'))['road']
for p in getattr(rd,'geoms',[rd]):
    for s in [p.exterior,*p.interiors]: d.line([P(q) for q in s.coords],fill=(255,70,60),width=2)
for v in range(int(np.ceil((x-h)/10))*10,int(x+h)+1,10): d.line([P((v,y-h)),P((v,y+h))],fill=(255,255,120) if v%50==0 else (235,235,235),width=1);d.text((P((v,y))[0]+2,2),str(v),fill=(255,255,0),font=F)
for v in range(int(np.ceil((y-h)/10))*10,int(y+h)+1,10): d.line([P((x-h,v)),P((x+h,v))],fill=(255,255,120) if v%50==0 else (235,235,235),width=1);d.text((2,P((x,v))[1]+1),str(v),fill=(255,255,0),font=F)
im.save(out,quality=88);print(im.size)
