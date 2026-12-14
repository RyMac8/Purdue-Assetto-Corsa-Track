"""Plain street map of the drivable area, for drawing a route on by hand -> previews/route-map.png (and .json with its scale, to read the drawing back)"""
from common import *
import sys,pickle;sys.path.insert(0,'scripts')
import river as RV
from PIL import Image,ImageDraw,ImageFont
from shapely.geometry import LineString,Polygon,Point,box
from shapely.ops import linemerge
K=1.3;SS=2;sh=pickle.load(open('data/shapes.pkl','rb'));road,area=sh['road'],sh['area'];b=area.bounds;M=45;x0,y0,x1,y1=b[0]-M,b[1]-M,b[2]+M,b[3]+M;W,H=int((x1-x0)*K),int((y1-y0)*K);k=K*SS
im=Image.new('RGB',(W*SS,H*SS),(236,236,232));d=ImageDraw.Draw(im);P=lambda c:[((x-x0)*k,(y1-y)*k) for x,y in np.asarray(c)[:,:2]];F=lambda z,bo=0:ImageFont.truetype('C:/Windows/Fonts/'+('arialbd.ttf' if bo else 'arial.ttf'),int(z*SS))
def poly(g,fill,hole):
    for p in getattr(g,'geoms',[g]):
        if p.geom_type!='Polygon' or p.is_empty: continue
        d.polygon(P(p.exterior.coords),fill=fill);[d.polygon(P(i.coords),fill=hole) for i in p.interiors]
poly(area,(250,250,247),(236,236,232))
for g,_ in RV.water(): poly(g.intersection(box(x0,y0,x1,y1)),(176,208,232),(236,236,232))
for p in pickle.load(open('data/houses.pkl','rb'))['polys']: poly(p,(222,220,214),(250,250,247))
poly(road.buffer(1.2),(120,120,120),(250,250,247))
# redraw what lies inside street loops, then the street surface on top
for p in getattr(road,'geoms',[road]):
    for i in p.interiors:
        q=Polygon(i).buffer(-1.2);poly(q,(250,250,247),(250,250,247)) if not q.is_empty else None
for p in pickle.load(open('data/houses.pkl','rb'))['polys']: poly(p,(222,220,214),(250,250,247))
for p in getattr(road,'geoms',[road]):
    t=Image.new('1',im.size);e=ImageDraw.Draw(t);e.polygon(P(p.exterior.coords),fill=1);[e.polygon(P(i.coords),fill=0) for i in p.interiors];im.paste((255,255,255),mask=t)
d=ImageDraw.Draw(im);d.line(P(area.exterior.coords),fill=(170,120,120),width=2*SS)
# street names
ab=lambda n:n.replace('North ','N ').replace('South ','S ').replace('East ','E ').replace('West ','W ').replace(' Street',' St').replace(' Avenue',' Ave').replace(' Drive',' Dr').replace(' Road',' Rd').replace(' Lane',' Ln').replace(' Court',' Ct').replace(' Place',' Pl');L={};put=[]
for w in ways():
    n=w['name']
    if n[:1].isupper() and not n.startswith('Plaza access'): L.setdefault(ab(n),[]).append(LineString(w['g']).intersection(area))
G=json.load(open('scripts/gates.json'));put+=[(ll([tuple(G[a]['at'])])[0],150) for a in sorted(G) if a!='boathouse']
def label(n,c,ang,z):
    f=F(z,1);tw,th=d.textlength(n,font=f),z*SS*1.25;t=Image.new('RGBA',(int(tw)+12*SS,int(th)+4*SS),(0,0,0,0));e=ImageDraw.Draw(t);e.text((t.width/2,t.height/2),n,font=f,fill=(30,60,110,255),anchor='mm',stroke_width=3*SS,stroke_fill=(255,255,255,235));t=t.rotate(ang,expand=True,resample=Image.BICUBIC);im.paste(t,(int(c[0]-t.width/2),int(c[1]-t.height/2)),t)
for n,g in sorted(L.items(),key=lambda q:-sum(x.length for x in q[1])):
    g=[q for x in g for q in getattr(x,'geoms',[x]) if q.geom_type=='LineString' and q.length>1]
    if not g: continue
    m=linemerge(g) if len(g)>1 else g[0];m=sorted(getattr(m,'geoms',[m]),key=lambda q:-q.length);z=13;need=len(n)*z*.62/K;done=0
    for q in m:
        for fr in((.5,) if q.length<520 else (.25,.75)):
            for da in(0,.08,-.08,.16,-.16,.24,-.24):
                s=(fr+da)*q.length;a,c,b_=[np.array(q.interpolate(v).coords[0]) for v in(s-need/2,s,s+need/2)]
                if q.length<need*.75 or any(Point(*c).distance(Point(*o))<(r+need)/2*.9 for o,r in put): continue
                v=b_-a;ang=math.degrees(math.atan2(v[1],v[0]));ang=ang-180 if ang>90 else ang+180 if ang<-90 else ang;label(n,P([c])[0],ang,z);put.append((c,need));done+=1;break
        if done>1: break
for c,n in(((262,430),'N River Rd'),((395,820),'N River Rd')):
    q=min((x for x in L['N River Rd'] for x in getattr(x,'geoms',[x]) if x.length>1),key=lambda x:x.distance(Point(*c)));z=q.project(Point(*c));z=min(max(z,12),q.length-12);a,m_,b_=[np.array(q.interpolate(v).coords[0]) for v in(z-10,z,z+10)];v=b_-a;v=v if v[0]>0 else -v;label(n,P([m_])[0],math.degrees(math.atan2(v[1],v[0])),13)
# key places
def place(p,t,col,dx=1,dy=0):
    x,y=P([p])[0];r=9*SS;d.ellipse((x-r,y-r,x+r,y+r),fill=col,outline='white',width=3*SS);d.text((x+dx*15*SS,y+dy*SS),t,font=F(17,1),fill=col,anchor='lm' if dx>0 else 'rm',stroke_width=4*SS,stroke_fill='white')
place((463,-489),'Boathouse',(190,30,40),-1);g=json.load(open('scripts/gates.json'))
for a,t in((a,G[a].get('label','finish')) for a in sorted(G) if a!='boathouse'): place(ll([tuple(g[a]['at'])])[0],t,(190,30,40))
for p,t in(((112,-727),'Speedway'),((-105,-547),"McDonald's"),((432,-575),'Better World'),((346,-575),'JL Records')): x,y=P([p])[0];d.text((x,y),t,font=F(13,1),fill=(110,70,20),anchor='mm',stroke_width=3*SS,stroke_fill='white')
x,y=P([(570,-300)])[0];d.text((min(x,im.width-70*SS),y),'Wabash River',font=F(16,1),fill=(40,90,140),anchor='mm')
# scale and north
X,Y=30*SS,im.height-34*SS;q=402.3*k;d.line((X,Y,X+q,Y),fill=(20,20,20),width=4*SS);[d.line((v,Y-7*SS,v,Y+7*SS),fill=(20,20,20),width=4*SS) for v in(X,X+q)];d.text((X+q/2,Y-16*SS),'1/4 mile',font=F(16,1),fill=(20,20,20),anchor='mm');x,y=im.width-45*SS,70*SS;d.polygon([(x,y-38*SS),(x-13*SS,y),(x+13*SS,y)],fill=(20,20,20));d.text((x,y+16*SS),'N',font=F(22,1),fill=(20,20,20),anchor='mm')
im=im.resize((W,H),Image.LANCZOS);os.makedirs('previews',exist_ok=True);im.save('previews/route-map.png');json.dump(dict(x0=x0,y1=y1,px_per_m=K,w=W,h=H),open('previews/route-map.json','w'));print(im.size,os.path.getsize('previews/route-map.png')>>10,'KB')
