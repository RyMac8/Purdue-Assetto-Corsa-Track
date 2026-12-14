"""Look for any wall a car would hit within 1.5 m of a street centre line. Usage: 05e_walls.py <track folder>"""
from common import *
import sys;sys.path.insert(0,'scripts');import kn5
from shapely.geometry import LineString,Polygon
from shapely.strtree import STRtree
from scipy.spatial import cKDTree
F=sys.argv[1];k=kn5.read(f'{F}/{os.path.basename(F)}.kn5');raw=k['raw'];G=[];I=[];P=[];names=set()
def both():                                                          # the track and the file with the modelled buildings
    for f in(f'{F}/{os.path.basename(F)}.kn5',f'{F}/buildings.kn5'):
        if os.path.exists(f): q=kn5.read(f);yield from((n,q['raw']) for n in q['nodes'])
for n,raw in both():
    if n['cls']!=2: continue
    v=np.frombuffer(raw,'<f4',n['nv']*11,n['v']).reshape(-1,11)[:,:3].astype(float);t=np.frombuffer(raw,'<u2',n['ni'],n['i']).reshape(-1,3).astype(int)
    if n['name'].startswith('1WALL'):
        names.add(n['name'])
        for q in v[t]:
            p=q[:,[0,2]]*[1,-1];a,b=max(((p[i],p[j]) for i,j in((0,1),(1,2),(0,2))),key=lambda s:np.hypot(*(s[0]-s[1])));G.append(LineString([a,b]));I.append((n['name'],q[:,1].min(),q[:,1].max()))
    elif n['name'].startswith('1ROAD'): P.append(v)
P=np.vstack(P);K=cKDTree(P[:,[0,2]]);T=STRtree(G);bp=Polygon(BND).buffer(-6);hits={}
def test(nm,pts,bridge):
    l0=LineString(pts);l=l0.intersection(bp)
    for g in getattr(l,'geoms',[l]):
        if g.geom_type!='LineString' or g.length<3: continue
        for i in T.query(g.buffer(1.5,cap_style='flat'),predicate='intersects'):
            c=G[i].interpolate(G[i].project(g.interpolate(g.project(G[i].centroid))));q=P[K.query_ball_point([c.x,-c.y],3.)][:,1]
            if not len(q): continue
            if bridge: e=[P[K.query_ball_point([z[0],-z[1]],2.)][:,1] for z in(pts[0],pts[-1])];f=l0.project(c,normalized=True);y=e[0].max()*(1-f)+e[1].max()*f if len(e[0]) and len(e[1]) else q.max()   # a deck has few points along its middle: use the road height at its two ends
            else:                                                       # which level is this street on here? follow its own surface in from its nearer clear stretch
                s_=l0.project(c);r=[]
                for e in np.arange(0,60,2.):
                    for z in(s_-e,s_+e):
                        if 0<=z<=l0.length:
                            m=l0.interpolate(z);h=P[K.query_ball_point([m.x,-m.y],1.5)][:,1]
                            if len(h) and h.max()-h.min()<1.: r.append(float(h.mean()))
                    if r: break
                y=q[np.abs(q-r[0])<2.].min() if r and (np.abs(q-r[0])<2.).any() else q.min()
            if I[i][1]<y+1.3 and I[i][2]>y+.15: hits.setdefault((nm,I[i][0]),(round(c.x),round(c.y)))
test('LAP',LOOP,False)
for w in ways(): test(w['name']+' '+str(w['id']),w['g'],w['tags'].get('bridge')=='yes')
print('walls',len(names),'| walls in a driving line:',len(hits))
for a,b in hits.items(): print(' ',*a,b)
