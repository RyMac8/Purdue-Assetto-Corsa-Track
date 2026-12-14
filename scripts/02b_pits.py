"""Step 2b: the 2018 laser scan caught building sites as open pits (Rise and hub, 4-9 m deep beside the sidewalk). Fill them: the ground there is bent smoothly between the edges around it. Keeps the scan as 'ground_scan'."""
import sys;sys.path.insert(0,'scripts')
from common import *
import ground as GR,pickle
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely import contains_xy,prepare
PITS=[((604071163,843163261),8.),(((-1234,318),(-1215.5,318),(-1215.5,378),(-1234,378)),0)]                                             # building outlines that stand in one pit, metres around them; or a plain outline: the trench and dirt heaps of 2018 in Waldron Street, flat on the 2023 photo
t=dict(np.load('data/terrain.npz'));G=t.get('ground_scan',t['ground']).copy();t['ground_scan']=G.copy();gy,gx=np.mgrid[Y0+.5:Y1,X0+.5:X1];W={x['id']:x for x in GR.osm() if x['type']=='way'};road=pickle.load(open('data/shapes.pkl','rb'))['road'].buffer(1.2)
for ids,r in PITS:
    g=Polygon(ids) if isinstance(ids[0],tuple) else unary_union([Polygon(ll([(p['lat'],p['lon']) for p in W[i]['geometry']])).buffer(r) for i in ids]).buffer(3).buffer(-3).difference(road);prepare(g);m=contains_xy(g,gx.ravel(),gy.ravel()).reshape(G.shape);r0,c0=[np.flatnonzero(m.any(a)) for a in(1,0)];s=np.s_[r0[0]-1:r0[-1]+2,c0[0]-1:c0[-1]+2];z=G[s].copy();k=m[s];o=z.copy();z[k]=np.median(z[~k])
    for _ in range(6000): z[1:-1,1:-1]=np.where(k[1:-1,1:-1],(z[2:,1:-1]+z[:-2,1:-1]+z[1:-1,2:]+z[1:-1,:-2])/4,z[1:-1,1:-1])
    G[s]=z;print(ids,'cells',int(k.sum()),'raised by up to %.1f m, lowered by up to %.1f m'%((z-o).max(),(o-z).max()))
t['ground']=G;np.savez_compressed('data/terrain.npz',**t)
