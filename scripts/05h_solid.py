"""Is anything solid standing in a street? Measures every trunk, post, column and building outline against the road surface."""
from common import *
import pickle
from shapely.geometry import Point,Polygon,LineString
from shapely import prepare
road=pickle.load(open('data/shapes.pkl','rb'))['road'];core=road.buffer(-.3);prepare(road);prepare(core);bad=0
def rep(k,L):
    global bad
    print(f'{k}: {len(L)} on the road');bad+=len(L)
    for q in L[:12]: print('   ',q)
def depth(x,y): return round(road.boundary.distance(Point(x,y)),2)
T=pickle.load(open('data/trunks.pkl','rb'));rep('trunks',[(round(x,1),round(y,1),'r %.2f'%r,'%.2f m in'%depth(x,y)) for x,y,g,r in T if road.intersects(Point(x,y).buffer(r))])
P=pickle.load(open('data/posts.pkl','rb'));rep('posts',[(round(x,1),round(y,1),'%.2f m in'%depth(x,y)) for x,y,g,r in P if road.intersects(Point(x,y).buffer(r))])
C=json.load(open('data/columns.json'));rep('bridge columns',[(round(x,1),round(y,1),'%.2f m in'%depth(x,y)) for x,y in C if road.intersects(Point(x,y).buffer(.62))])
H=pickle.load(open('data/houses.pkl','rb'));L=[]
for c,y0,y1 in H['walls']:
    g=Polygon(c) if len(c)>3 else LineString(c);g=g if g.is_valid else g.buffer(0)
    if core.intersects(g): a=core.intersection(g);L.append((np.round(np.mean(c,0),1).tolist(),'overlap %.1f m2'%a.area,'height',round(float(y0),1),round(float(y1),1)))
rep('buildings',L);rep('canopy posts, pumps and bollards',[(round(float(x),1),round(float(y),1)) for x,y,g,r in H.get('posts',[]) if road.intersects(Point(x,y).buffer(r))]);print('TOTAL on the road:',bad)
