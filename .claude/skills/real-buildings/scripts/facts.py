"""What the data already says about one building: facts.py <osm id>  ->  data/buildings/<id>/facts.json + top.jpg (aerial photo with the outline and side numbers)"""
from rb import *
from PIL import ImageDraw
id=int(sys.argv[1]);B=osm();t,g=B[id];gz=surf();top=canopy();D=f'{DB}/{id}';os.makedirs(D,exist_ok=True)
S=sides(g);z=gz([s['a'] for s in S]);y0=float(np.percentile(z,20));X,Y,H=scan(top,g);h=H-y0;k=h>1.5
W=[LineString(w['g']) for w in ways()];road=pickle.load(open('data/shapes.pkl','rb'))['road']
F=dict(id=id,area=round(g.area,1),tags={k:v for k,v in t.items() if not k.startswith('addr')},centroid=np.round(g.centroid.coords[0],2).tolist(),ground=dict(reference=round(y0,2),lowest=round(float(z.min()),2),highest=round(float(z.max()),2)),
 scan2018=dict(cells=int(k.sum()),share=round(float(k.mean()) if len(k) else 0,2),percentiles={p:round(float(np.percentile(h[k],p)),2) for p in(5,25,50,75,90,95,99)} if k.sum()>8 else None),
 road_distance=round(float(road.distance(g)),1),sides=[dict(i=s['i'],a=np.round(s['a'],2).tolist(),b=np.round(s['b'],2).tolist(),length=round(s['l'],2),faces=compass(s['n']),azimuth=round(float(np.degrees(np.arctan2(s['n'][0],s['n'][1]))%360),1),ground=[round(float(q),2) for q in gz([s['a']+s['n'],s['b']+s['n']])],to_road=round(float(road.distance(LineString([s['a'],s['b']]))),1)) for s in S])
jsave(f'{D}/facts.json',F);b=g.bounds;hf=max(b[2]-b[0],b[3]-b[1])/2+8;im,f=photo_crop((b[0]+b[2])/2,(b[1]+b[3])/2,hf,1100);d=ImageDraw.Draw(im)
for s in S:
    d.line([f(s['a']),f(s['b'])],fill=(255,255,0),width=1)
    if s['l']>1.5: m=(s['a']+s['b'])/2+s['n']*hf*.04;d.text(f(m),f"{s['i']}:{s['l']:.1f}",fill=(0,255,255),anchor='mm',stroke_width=2,stroke_fill=(0,0,0))
im.save(f'{D}/top.jpg',quality=90)
print(json.dumps({k:v for k,v in F.items() if k!='sides'},default=float)[:900]);[print(s['i'],s['length'],s['faces'],s['azimuth'],'road',s['to_road'],'ground',s['ground'],s['a']) for s in F['sides'] if s['length']>1]
