"""The Wabash and the ponds: outlines from OpenStreetMap, water levels, carved beds, and the far bank the laser scan doesn't reach."""
from common import *
from shapely.geometry import LineString,Polygon,Point,box
from shapely.ops import unary_union,polygonize
from shapely import contains_xy,distance,points,prepare
from scipy.ndimage import distance_transform_edt as EDT
XE=1000                                     # the background is extended east to here so the river has a far bank
LEVEL=6.35                                  # river surface, local metres: just under the lowest bank ground in the scan
_w=None
def water():
    """[(outline, level or None)]; the river comes first, ponds take their level from the ground round them"""
    global _w
    if _w is None:
        E=json.load(open('data/osm/area.json',encoding='utf8'))['elements'];f=lambda g:ll([(p['lat'],p['lon']) for p in g]);R=[];P=[]
        for x in E:
            t=x.get('tags',{})
            if not(t.get('natural')=='water' or t.get('water')=='river'): continue
            if x['type']=='relation':
                o=[LineString(f(m['geometry'])) for m in x.get('members',[]) if m.get('role')=='outer' and m.get('geometry') and len(m['geometry'])>1];R+=list(polygonize(unary_union(o))) if o else []
            elif x['type']=='way' and len(x['geometry'])>3: P.append(Polygon(f(x['geometry'])).buffer(0))
        fr=box(X0,Y0-600,XE,Y1+600);R=unary_union(R).intersection(fr);_w=[(R,LEVEL)]+[(p,None) for p in P if p.area>120 and p.intersects(box(X0,Y0,X1,Y1)) and p.difference(R).area>.5*p.area]
    return _w
def carve(T):
    """lower the 1 m ground grid (metres above sea level) into beds under the water; returns new grid and the levels used"""
    T=T.copy();gy,gx=np.mgrid[Y0+.5:Y1,X0+.5:X1];L=[]
    for p,lv in water():
        prepare(p);m=contains_xy(p,gx.ravel(),gy.ravel()).reshape(T.shape)
        if not m.any(): L.append(lv);continue
        if lv is None: rim=(EDT(~m)<2.)&~m;lv=float(np.percentile(T[rim],12))-Z0-.05
        d=EDT(m);T[m]=np.minimum(T[m],lv+Z0-np.clip(.16*d[m],.12,2.2));o=EDT(~m);b=(o>0)&(o<5);T[b]=np.maximum(T[b],lv+Z0+.06*o[b]);L.append(lv)
    return T,L
def beyond(p,edge):
    """ground height east of the scanned area: river bed, then a bank rising to a wooded flood plain. edge = height at the scan's east side"""
    p=np.asarray(p,float);R=water()[0][0];d=distance(R.boundary,points(p));m=contains_xy(R,p[:,0],p[:,1]);h=np.where(m,LEVEL-np.clip(.16*d,.12,2.2),LEVEL+np.minimum(.22*d,3.6)+.6*np.sin(p[:,1]/37)*np.clip(d/30,0,1));k=np.clip((p[:,0]-X1)/50,0,1);return np.where(m,h,edge*(1-k)+h*k)
if __name__=='__main__':
    G=np.load('data/terrain.npz')['ground'];T,L=carve(G);print([(round(p.area),None if l is None else round(l,2),np.round(p.bounds).tolist()) for (p,_),l in zip(water(),L)],'cells carved',(np.abs(T-G)>.01).sum())
