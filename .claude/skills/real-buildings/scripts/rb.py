"""Shared helpers of the real-buildings skill. Importing it finds the project, moves there and loads the project's own settings (scripts/common.py)."""
import sys,os,json,pickle
HERE=os.path.dirname(os.path.abspath(__file__));_r=HERE
while not os.path.exists(os.path.join(_r,'scripts','09_houses.py')):
    n=os.path.dirname(_r)
    if n==_r: sys.exit('project not found: no scripts/09_houses.py above '+HERE)
    _r=n
ROOT=_r;os.chdir(ROOT);sys.path.insert(0,os.path.join(ROOT,'scripts'));sys.path.insert(0,HERE)
from common import *                                                         # X0.., Z0, ll(), merc(), ways(), ortho(), BND ...
from shapely.geometry import Polygon,LineString,Point,MultiPolygon
from shapely.strtree import STRtree
DB='data/buildings';os.makedirs(DB,exist_ok=True)
def jload(p,d=None): return json.load(open(p,encoding='utf8')) if os.path.exists(p) else d
def jsave(p,o): s=json.dumps(o,indent=1,ensure_ascii=False,default=float);open(p+'.tmp','w',encoding='utf8').write(s);os.replace(p+'.tmp',p)      # a stopped run never leaves half a file
def osm():
    """building outlines: id -> (tags, polygon in metres east/north, not moved by the generator)"""
    d=jload('data/osm/area.json');o={}
    import ground as GR
    for x in GR.osm():
        t=x.get('tags',{})
        if 'building' in t and x['type']=='way' and len(x.get('geometry',[]))>3:
            g=Polygon(ll([(p['lat'],p['lon']) for p in x['geometry']])).buffer(0)
            if g.geom_type=='Polygon': o[x['id']]=(t,g)
    return o
def surf():
    from gl import Surf
    S=Surf(np.load('data/surface.npy',mmap_mode='r'));t=np.load('data/terrain.npz');G=t['ground']-Z0
    def gz(p):
        p=np.asarray(p,float).reshape(-1,2);z=S(p);i=np.clip((p[:,0]-X0).astype(int),0,G.shape[1]-1);j=np.clip((p[:,1]-Y0).astype(int),0,G.shape[0]-1);return np.where(np.isfinite(z),z,G[j,i])
    return gz
def sides(g):
    """outline sides counter-clockwise: index, start, end (left to right seen from outside), length, outward normal"""
    C=np.array(g.exterior.coords);C=C if g.exterior.is_ccw else C[::-1];o=[]
    for a,b in zip(C[:-1],C[1:]):
        l=np.linalg.norm(b-a)
        if l>.05: d=(b-a)/l;o.append(dict(i=len(o),a=a,b=b,l=float(l),n=np.array([d[1],-d[0]])))
    return o
def compass(n): return 'N NE E SE S SW W NW'.split()[int(round(np.degrees(np.arctan2(n[0],n[1]))/45))%8]
def photo_crop(cx,cy,half,px=900):
    """north-up cut of the 2023 aerial photo, resampled to px x px covering 2*half metres; returns PIL image and m->px function"""
    from PIL import Image
    O,M=ortho();x=np.linspace(cx-half,cx+half,px);y=np.linspace(cy+half,cy-half,px);X,Y=np.meshgrid(x,y);m=merc(np.column_stack([X.ravel(),Y.ravel()]));i=np.clip(((M['y1']-m[:,1])/M['px']).astype(int),0,O.shape[0]-1);j=np.clip(((m[:,0]-M['x0'])/M['px']).astype(int),0,O.shape[1]-1)
    return Image.fromarray(np.asarray(O[i,j]).reshape(px,px,3)),lambda p:((p[0]-cx+half)/(2*half)*px,(cy+half-p[1])/(2*half)*px)
def canopy():
    c=np.load('data/canopy.npz');return c['top']-Z0
def scan(top,g,inset=.6):
    """2018 scan heights (game height) of the 0.5 m cells inside an outline: x, y, h"""
    from shapely import contains_xy
    b=g.bounds;i0,i1=int((b[0]-X0)*2),int((b[2]-X0)*2)+1;j0,j1=int((b[1]-Y0)*2),int((b[3]-Y0)*2)+1;i0,j0=max(i0,0),max(j0,0);H=top[j0:j1,i0:i1];x=X0+(np.arange(i0,i0+H.shape[1])+.5)/2;y=Y0+(np.arange(j0,j0+H.shape[0])+.5)/2;X,Y=np.meshgrid(x,y);m=contains_xy(g.buffer(-inset),X,Y)&np.isfinite(H);return X[m],Y[m],H[m]
