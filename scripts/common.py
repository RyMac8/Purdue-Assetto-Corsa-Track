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
X0,X1,Y0,Y1=-790,620,-1110,1030          # working rectangle (e,n)
P=json.load(open('data/phase1.json'))
BND=ll(P['boundary']);LOOP=ll(P['loop'])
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
