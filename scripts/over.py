"""Aerial photo with my roads, buildings and (optionally) the driven path on top. Usage: over.py out.jpg east north half_width [east north half_width ...]"""
from common import *
import sys,pickle;sys.path.insert(0,'scripts')
import ground as GR
from PIL import Image,ImageDraw,ImageFont
from shapely.geometry import Polygon,box
import os
road=pickle.load(open('data/shapes.pkl','rb'))['road'];E=GR.osm();F=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',15)
def pic(cx,cy,h,n=900,lines=True):
    g=np.linspace(-h,h,n);xx,yy=np.meshgrid(cx+g,cy-g);m=merc(np.column_stack([xx.ravel(),yy.ravel()]));M=GR.M;a=GR.ort[np.clip(((M['y1']-m[:,1])/M['px']).astype(int),0,GR.ort.shape[0]-1),np.clip(((m[:,0]-M['x0'])/M['px']).astype(int),0,GR.ort.shape[1]-1)].reshape(n,n,3);im=Image.fromarray(a[...,:3].astype('uint8'));d=ImageDraw.Draw(im);k=n/2/h;P=lambda c:[(float((x-cx)*k+n/2),float((cy-y)*k+n/2)) for x,y in np.asarray(c)[:,:2]];B=box(cx-h,cy-h,cx+h,cy+h)
    if not lines: return im
    r=road.intersection(B.buffer(5))
    for q in getattr(r,'geoms',[r]):
        if q.geom_type=='Polygon':
            for z in [q.exterior,*q.interiors]: d.line(P(z.coords),fill=(255,60,60),width=2)
    for x in E:
        t=x.get('tags',{})
        if x['type']=='way' and 'building' in t and len(x['geometry'])>3:
            c=ll([(p['lat'],p['lon']) for p in x['geometry']])
            if Polygon(c).intersects(B): d.line(P(c),fill=(0,255,255),width=2);q=P([np.mean(c,0)])[0];d.text(q,str(x['id'])+' '+t.get('name',''),(0,255,255),F,anchor='mm')
        elif x['type']=='node' and any(q in t for q in('shop','amenity','name')) :
            q=ll([(x['lat'],x['lon'])])[0]
            if abs(q[0]-cx)<h and abs(q[1]-cy)<h: q=P([q])[0];d.ellipse((q[0]-4,q[1]-4,q[0]+4,q[1]+4),fill=(255,0,255));d.text((q[0]+7,q[1]),t.get('name',t.get('amenity',t.get('shop','')))[:26],(255,160,255),F,anchor='lm')
    for w in ways():
        c=np.asarray(w['g']);q=P(c);d.line(q,fill=(255,230,0),width=1)
        for a,b in zip(q[:-1],q[1:]):
            if max(abs(a[0]-b[0]),abs(a[1]-b[1]))>110: m=((a[0]+b[0])/2,(a[1]+b[1])/2);d.text(m,f"{w['name'][:18]} {w['id']} {'1way' if w['tags'].get('oneway')=='yes' else ''} L{w['tags'].get('lanes','?')}",(255,255,0),F,anchor='mm') if 0<m[0]<n and 0<m[1]<n else None
    if os.path.exists(DR:=os.environ.get('DRIVE','data/drive3.npy')): D=np.load(DR)[::2];D=D[(abs(D[:,1]-cx)<h)&(abs(D[:,3]-cy)<h)];[d.point(q,fill=(120,255,120)) for q in P(D[:,[1,3]])] if len(D) else None
    return im
if __name__=='__main__':
    v=[float(q) for q in sys.argv[2:]];L=[pic(*v[i:i+3]) for i in range(0,len(v),3)];n=L[0].size[0];c=min(2,len(L));S=Image.new('RGB',(n*c,n*((len(L)+c-1)//c)));[S.paste(q,((i%c)*n,(i//c)*n)) for i,q in enumerate(L)];S.save(sys.argv[1],quality=88)
