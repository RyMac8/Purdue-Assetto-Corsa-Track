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
X0,X1,Y0,Y1=-1590,620,-1110,1030         # working rectangle (e,n)
P=json.load(open('data/phase1.json'))
BND0=ll(P['boundary'])                    # first part: the lap and the streets around it
CAMPUS=[(-1440,-640),(-1440,650),(-1390,700),(-1390,897),(-1100,897),(-1100,936),(-965,936),(-965,850),(-780,850),(-780,775),(-600,775),(-424,700),(-424,-200),(-424,-400),(-221,-560),(-330,-640)]   # second part: Purdue campus
def _outline():
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    g=unary_union([Polygon(BND0).buffer(0),Polygon(CAMPUS)]).buffer(6,join_style='mitre').buffer(-6,join_style='mitre');return np.array(Polygon(g.exterior).simplify(.5).exterior.coords)[:-1]
BND=_outline();LOOP=ll(P['loop'])
if os.path.exists('data/lap.json'): LOOP=np.array(json.load(open('data/lap.json'))['points'])   # the lap the driver drew (route.py)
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
    e,w=[json.load(open(f'data/ortho/{d}/meta.json')) for d in('strips','strips_w')];f='data/ortho/all_campus.npy'
    if not os.path.exists(f):
        r=[[np.asarray(Image.open(f'data/ortho/{d}/{i}.jpg')) for d in('strips_w','strips')] for i in range(e['n'])];H=sum(a[0].shape[0] for a in r);m=np.lib.format.open_memmap(f,'w+','u1',(H,r[0][0].shape[1]+r[0][1].shape[1],3));y=0
        for a,b in r: m[y:y+len(a),:a.shape[1]]=a;m[y:y+len(b),a.shape[1]:]=b;y+=len(a)
        m.flush();del m
    return np.load(f,mmap_mode='r'),dict(x0=w['x0'],y1=e['y1'],px=e['px'])
