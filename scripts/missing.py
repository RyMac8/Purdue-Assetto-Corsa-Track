"""Find roofs in the laser scan that have no mapped building, and show them on the 2023 photo."""
from common import *
import sys,pickle;sys.path.insert(0,'scripts')
import ground as GR
from scipy.ndimage import label,binary_opening,binary_closing,uniform_filter,find_objects
from shapely.geometry import Polygon,MultiPoint,Point
from shapely import contains_xy,prepare
from shapely.ops import unary_union,polygonize
from over import pic
from PIL import Image,ImageDraw
z=np.load('data/canopy.npz');top,multi=z['top'],z['multi'];G=np.load('data/terrain.npz')['ground'];H,W=top.shape;g=np.repeat(np.repeat(G,2,0),2,1)[:H,:W];h=top-g;hv=np.where(np.isfinite(h),h,0.);ok=np.isfinite(h)
n=uniform_filter(ok.astype(float),5);m=uniform_filter(hv,5)/np.maximum(n,.04);sd=np.sqrt(np.maximum(uniform_filter(hv**2,5)/np.maximum(n,.04)-m**2,0))
mu=uniform_filter((multi>0).astype(float),7);roof=(m>2.3)&(m<40)&(sd<.75)&(mu<.12)&(n>.12);roof=binary_opening(binary_closing(roof,iterations=1),iterations=3)
E=GR.osm();B=[]
for x in E:
    if 'building' in x.get('tags',{}) and x['type']=='way' and len(x['geometry'])>3: B.append(Polygon(ll([(p['lat'],p['lon']) for p in x['geometry']])).buffer(0))
sh=pickle.load(open('data/shapes.pkl','rb'));brd=[np.asarray(b[2]) for b in sh['brs']];from shapely.geometry import LineString
mask=unary_union([b.buffer(2.5) for b in B]+[LineString(c).buffer(14) for c in brd]);prepare(mask);jj,ii=np.nonzero(roof);x=X0+ii*.5+.25;y=Y0+jj*.5+.25;area=sh['area'];prepare(area);keep=contains_xy(area,x,y)&~contains_xy(mask,x,y);r2=np.zeros_like(roof);r2[jj[keep],ii[keep]]=1;r2=binary_opening(r2,iterations=2);lb,k=label(r2);out=[]
for i,s in enumerate(find_objects(lb),1):
    q=lb[s]==i;a=q.sum()*.25
    if a<35: continue
    j,i2=np.nonzero(q);p=np.column_stack([X0+(i2+s[1].start)*.5+.25,Y0+(j+s[0].start)*.5+.25]);mr=MultiPoint(p[::3]).minimum_rotated_rectangle;out.append((a,p.mean(0),float(np.median(m[s][q])),a/max(mr.area,1),mr))
out.sort(key=lambda t:-t[0]);print(len(out));pickle.dump(out,open('data/missing.pkl','wb'))
for a in out: print('%5.0f m2 at (%.0f,%.0f) height %.1f fill %.2f'%(a[0],*a[1],a[2],a[3]))
