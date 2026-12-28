"""Shared settings and coordinates. Game axes: x = east, y = up, z = south, metres, 1:1 scale."""
import json,math,os
import numpy as np
from pyproj import Transformer,CRS
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(ROOT)
LAT0,LON0,Z0=40.4275,-86.9035,150.0      # local origin; game height = metres above sea level - Z0
LOCAL=CRS.from_proj4(f'+proj=tmerc +lat_0={LAT0} +lon_0={LON0} +k=1 +x_0=0 +y_0=0 +datum=NAD83 +units=m')
_f=Transformer.from_crs(4326,LOCAL,always_xy=True);_m=Transformer.from_crs(LOCAL,3857,always_xy=True)
def ll(p): p=np.asarray(p,float).reshape(-1,2);return np.column_stack(_f.transform(p[:,1],p[:,0]))   # (lat,lon)->(e,n)
def merc(p): p=np.asarray(p,float);return np.column_stack(_m.transform(p[:,0],p[:,1]))
SHIFT=(-.60,1.12)                         # laser scan (NAD83) onto the map and photo (WGS84), measured by align.py
X0,X1,Y0,Y1=-2590,620,-1110,1030         # working rectangle (e,n)
P=json.load(open('data/phase1.json'))
AREA=json.load(open('data/area.json')) if os.path.exists('data/area.json') else None      # a neighbouring area built in its own working copy: its window, border and photo strips
if AREA: X0,X1,Y0,Y1=AREA['window']
OUTLINE='data/outline.json' if AREA else 'scripts/outline.json'      # hand-corrected street edges
BND0=ll(P['boundary'])                    # first part: the lap and the streets around it
CAMPUS=[(-1440,-640),(-1440,650),(-1390,700),(-1390,897),(-1100,897),(-1100,936),(-965,936),(-965,850),(-780,850),(-780,775),(-600,775),(-424,700),(-424,-200),(-424,-400),(-221,-560),(-330,-640)]   # second part: Purdue campus
WEST=[(-2368,-470),(-1430,-470),(-1430,640),(-1380,690),(-1380,936),(-1960,930),(-2095,760),(-2095,500),(-2330,500),(-2520,525),(-2520,330),(-2368,180)]   # third part: campus west, the loop State St - McCormick Rd - Stadium Ave
def campus_area():
    from shapely.geometry import Polygon
    if AREA: return Polygon(AREA['border']).buffer(60) if AREA.get('campus') else Polygon()
    return Polygon(CAMPUS).union(Polygon(WEST)).buffer(1).buffer(-1)
def _outline():
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    g=unary_union([Polygon(BND0).buffer(0),Polygon(CAMPUS),Polygon(WEST)]).buffer(6,join_style='mitre').buffer(-6,join_style='mitre');return np.array(Polygon(g.exterior).simplify(.5).exterior.coords)[:-1]
BND=np.array(AREA['border']) if AREA else _outline();LOOP=ll(P['loop'])
if AREA: LOOP=np.array(AREA['loop'])
def area_shape(r=70.,m=5):
    """ground that is built: the border plus r metres, inside the window, without what the first map already covers"""
    from shapely.geometry import Polygon,box
    g=Polygon(BND).buffer(r).intersection(box(X0+m,Y0+m,X1-m,Y1-m))
    if not AREA: return g
    g=g.difference(Polygon(AREA['old']))
    if 'cut' in AREA: g=max(getattr(g:=g.difference(Polygon(AREA['cut'])),'geoms',[g]),key=lambda q:q.area)          # ground another builder covers (the bypass)
    return g
if os.path.exists('data/lap.json') and not AREA: LOOP=np.array(json.load(open('data/lap.json'))['points'])   # the lap the driver drew (route.py)
PLAZA={283273597,283273596,779491569,283273614,860684558}
OK='motorway trunk primary secondary tertiary residential unclassified living_street'.split();OK+=[o+'_link' for o in OK[:5]]
def ways():
    d=json.load(open('data/osm/area.json',encoding='utf8'));s=set();out=[]
    for x in d['elements']:
        t=x.get('tags',{})
        if x['type']!='way' or x['id'] in s: continue
        if t.get('highway') not in OK and x['id'] not in PLAZA: continue
        s.add(x['id']);out.append(dict(id=x['id'],name='Plaza access road' if x['id'] in PLAZA else t.get('name',t['highway']),tags=t,nodes=x['nodes'],g=ll([(p['lat'],p['lon']) for p in x['geometry']])))
    return out

def ortho():
    """the 2023 aerial photo of the whole area, read from disk as needed, and where it lies (x0, y1, px in Web Mercator)"""
    from PIL import Image;Image.MAX_IMAGE_PIXELS=None
    if AREA:
        q=json.load(open('data/ortho/meta.json'));f='data/ortho/all.npy'
        if not os.path.exists(f):
            r=[np.asarray(Image.open(f'data/ortho/{i}.jpg')) for i in range(q['n'])];np.save(f,np.vstack(r))
        return np.load(f,mmap_mode='r'),dict(x0=q['x0'],y1=q['y1'],px=q['px'])
    S=('strips_ww','strips_w','strips');w,_,e=[json.load(open(f'data/ortho/{d}/meta.json')) for d in S];f='data/ortho/all_west.npy'
    if not os.path.exists(f):
        r=[[np.asarray(Image.open(f'data/ortho/{d}/{i}.jpg')) for d in S] for i in range(e['n'])];H=sum(a[0].shape[0] for a in r);m=np.lib.format.open_memmap(f,'w+','u1',(H,sum(a.shape[1] for a in r[0]),3));y=0
        for q in r:
            x=0
            for a in q: m[y:y+len(a),x:x+a.shape[1]]=a;x+=a.shape[1]
            y+=len(q[0])
        m.flush();del m
    return np.load(f,mmap_mode='r'),dict(x0=w['x0'],y1=e['y1'],px=e['px'])

def taken():
    """for a neighbouring area: the ground and the buildings the first map already has"""
    import pickle
    from shapely.geometry import Polygon
    m=AREA.get('main','../..');return pickle.load(open(f'{m}/data/shapes.pkl','rb'))['area'].buffer(0),set(pickle.load(open(f'{m}/data/houses.pkl','rb'))['feet'])
