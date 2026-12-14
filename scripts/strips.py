"""Straightened aerial photo of every street inside the map, with the curb lines drawn on. Usage: strips.py <out prefix> [name filter]
red = edge of the road polygon in the last build, green = traced curbs, yellow = last drive"""
from common import *
import sys,pickle;sys.path.insert(0,'scripts')
import ground as GR
from PIL import Image,ImageDraw,ImageFont
from shapely.geometry import LineString,Polygon
from shapely import contains_xy,prepare
import importlib;CB=importlib.import_module('03b_curbs')
K=5;HW=12.;F=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',12);ROW=1500
area=Polygon(BND).buffer(5);road=pickle.load(open('data/shapes.pkl','rb'))['road'];prepare(road);R=pickle.load(open('data/curbs_raw.pkl','rb'));flt=sys.argv[2] if len(sys.argv)>2 else ''
CF=json.load(open('data/curbs.json')) if os.path.exists('data/curbs.json') else {}
P=[]
for w in sorted(ways(),key=lambda w:(w['name'],w['id'])):
    l=LineString(w['g'])
    if not l.intersects(area) or l.length<12 or (flt and not any(f in w['name'] or f==str(w['id']) for f in flt.split(','))): continue
    n=int(l.length*K);s=(np.arange(n)+.5)/K;off=HW-(np.arange(int(2*HW*K))+.5)/K;a=np.array([l.interpolate(q).coords[0] for q in s]);b=np.array([l.interpolate(min(q+1.5,l.length)).coords[0] for q in s])-np.array([l.interpolate(max(q-1.5,0)).coords[0] for q in s]);b/=np.linalg.norm(b,axis=1)[:,None]+1e-9;nn=np.column_stack([-b[:,1],b[:,0]])
    q=(a[None]+nn[None]*off[:,None,None]).reshape(-1,2);im=np.clip(CB.px(q).reshape(len(off),n,3)*1.15,0,255).astype('u1').copy();m=contains_xy(road,q[:,0],q[:,1]).reshape(len(off),n);e=np.zeros_like(m);e[1:]=m[1:]!=m[:-1];im[e]=(255,40,40);ins=contains_xy(area,a[:,0],a[:,1]);im[:,~ins]=im[:,~ins]//3
    y=lambda v:np.clip(((HW-np.asarray(v))*K).astype(int),0,len(off)-1)
    if str(w['id']) in CF: c=np.array(CF[str(w['id'])]);[im.__setitem__((y(np.interp(s,c[:,0],c[:,j])),np.arange(n)),(0,255,255)) for j in(1,2)]
    elif w['id'] in R: r=R[w['id']];[im.__setitem__((y(np.interp(s,r['d'],r[j])),np.arange(n)),(60,255,60)) for j in('l','r')]
    im=Image.fromarray(im)
    for i in range(0,n,ROW):
        z=im.crop((i,0,min(i+ROW,n),len(off)));d=ImageDraw.Draw(z)
        for t in range(int(np.ceil(i/K/10))*10,int((i+z.width)/K)+1,10): x=t*K-i;d.line((x,0,x,4 if t%50 else 9),fill=(255,255,255));(t%50==0) and d.text((x+2,0),str(t),(255,255,255),F)
        for v in(-10,-5,0,5,10): d.line((0,y(v),5,y(v)),fill=(255,255,0))
        d.text((8,int(2*HW*K)-14),f"{w['name']} {w['id']} {'1way' if w['tags'].get('oneway')=='yes' else ''}L{w['tags'].get('lanes','?')}",(255,255,0),F,stroke_width=1,stroke_fill=(0,0,0));P.append(z)
rows=[];P.sort(key=lambda z:0)
for z in P:
    for r in rows:
        if sum(q.width+8 for q in r)+z.width<=ROW: r.append(z);break
    else: rows.append([z])
h=int(2*HW*K)+5;N=13
for i in range(0,len(rows),N):
    S=Image.new('RGB',(ROW,h*len(rows[i:i+N])))
    for j,r in enumerate(rows[i:i+N]):
        x=0
        for z in r: S.paste(z,(x,j*h));x+=z.width+8
    S.save(f'{sys.argv[1]}{i//N+1}.jpg',quality=90)
print(len(P),'pieces',len(rows),'rows',-(-len(rows)//N),'sheets')
