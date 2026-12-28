"""the bigger free roam map (Dec 2026): which streets are built outside the first map, and the border round them. Free roam only, the lap never loads any of it."""
from common import *
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
_D=None
def osm():
    global _D
    if _D is None: _D=json.load(open('data/expand/area.json',encoding='utf8'))['elements']
    return _D
def geo(x): return ll([(p['lat'],p['lon']) for p in x['geometry']])
def name(w): t=w['tags'];return t.get('name') or t.get('ref') or t['highway']
OLD=Polygon(BND)
# road name (or number) -> part of it that is built, as boxes in metres east, north of the origin
import shapely as _sh
def unary_union(g):
    """union that cannot swallow a hole: now and then the library returns a shape far larger than its parts together (it once turned 390 ha between US 231 and Northwestern Avenue into road); then again on a 0.1 mm grid"""
    g=[q for q in (list(g) if not hasattr(g,'geom_type') else list(getattr(g,'geoms',[g]))) if q is not None];u=_sh.union_all(g);m=sum(q.area for q in g)
    if u.area>m*1.0001+1.:
        v=_sh.union_all(g,grid_size=1e-4);print('   union: %.1f ha out of parts of %.1f ha, done again: %.1f ha'%(u.area/1e4,m/1e4,v.area/1e4),flush=True);u=v
        if u.area>m*1.0001+1.: raise RuntimeError('union larger than its parts')
    return u

SEL={'bypass':[(lambda t:'US 231' in t.get('ref',''),(-4700,-2760,-1200,4470)),(lambda t:t.get('name')=='Sagamore Parkway West',(-4250,4400,-3990,4480))],
 'country':[(lambda t:t.get('ref')=='SR 26' or t.get('name')=='West 200 North',(-12330,-250,-3040,2120)),(lambda t:t.get('name') in('State Street','Mitch Daniels Boulevard') or t.get('ref')=='SR 26',(-3300,-420,-2440,60)),
  (lambda t:t.get('name')=='Division Road',(-14420,-1500,-4900,-900)),(lambda t:t.get('name')=='South River Road',(-7400,-3400,-560,-1200)),(lambda t:t.get('name') in('Newman Road','South Newman Road'),(-5200,-2600,-3000,100)),
  (lambda t:t.get('name') in('North 575 West','550 West'),(-9500,-1300,-8800,900)),(lambda t:t.get('name')=='North 550 West',(-9100,800,-8800,2100)),(lambda t:t.get('name')=='Kerber Road',(-13400,-1200,-12300,800)),(lambda t:t.get('name')=='West 125 North',(-12470,600,-12000,800)),
  (lambda t:t.get('name')=='North 750 West',(-12200,600,-11900,2080)),(lambda t:t.get('name')=='Lindberg Road',(-6700,1950,-3150,2150)),(lambda t:t.get('name')=='McCormick Road',(-3500,300,-2350,2150))]}
# second step, north of campus up to the Walmart: added after the first ones, so the roads built before keep their numbers
SEL2={'bypass':[(lambda t:t.get('name')=='Sagamore Parkway West',(-3990,2500,-1090,4480))],
 'north':[(lambda t:t.get('junction')=='roundabout' and t['highway']=='primary',(-1850,2490,-1770,2580)),(lambda t:t.get('name')=='Northwestern Avenue',(-2400,900,-900,3400)),(lambda t:t.get('name')=='Cumberland Avenue',(-3480,3000,-2385,3720)),(lambda t:t.get('name')=='Lindberg Road',(-3150,1950,-1535,2150)),(lambda t:t.get('name')=='Cherry Lane',(-2990,1150,-1150,1400))]}
# third step, the loop back to campus: up the hill from River Road and along to the store
SEL3={'bypass':[(lambda t:t.get('name')=='Sagamore Parkway West',(-1090,2500,300,3000))],
 'north':[(lambda t:t.get('name')=='Happy Hollow Road',(-60,770,560,2760)),(lambda t:t.get('name')=='Soldiers Home Road',(-60,2700,120,3200)),(lambda t:t.get('name')=='North River Road',(440,700,720,2000))]}
NARROW={'Soldiers Home Road':120.,'North River Road':170.}                                   # less land on both sides here
REACH=box(478,836.2,506,858)                                                            # the old town ends at the creek, 20 m before its own border: River Road is led on from the end of the old pavement
def picked():
    return [*_pick(SEL),*_pick(SEL2),*_pick(SEL3)]
def _pick(SEL):
    o=[]
    for x in osm():
        t=x.get('tags',{})
        if x['type']!='way' or t.get('highway') not in OK: continue
        g=LineString(geo(x))
        for part,L in SEL.items():
            hit=[box(*b) for f,b in L if f(t) and g.intersects(box(*b))]
            if hit:
                c=g.intersection(unary_union(hit)).difference(OLD.difference(REACH))
                for q in getattr(c,'geoms',[c]):
                    if q.geom_type=='LineString' and q.length>1: o.append(dict(id=x['id'],part=part,name=name(x),tags=t,line=q))
                break
    return o
SOUTH=Polygon([(-2480,-440),(-1400,-440),(-1400,-600),(-150,-600),(-150,-1000),(-560,-1500),(-900,-1880),(-1330,-2140),(-1300,-1800),(-1340,-1640),(-1560,-1310),(-1760,-1130),(-1960,-1035),(-2480,-1020)]).difference(OLD.buffer(1))
def border(r=260.):
    g=unary_union([p['line'].buffer(NARROW.get(p['name'],r)) for p in picked()]+[SOUTH,OLD.buffer(-1)]);g=max(getattr(g,'geoms',[g]),key=lambda q:q.area);return Polygon(Polygon(g.exterior).buffer(150).buffer(-150).exterior).simplify(12)
if __name__=='__main__':
    P=picked();B=border();import collections;c=collections.Counter()
    for p in P: c[p['part'],p['name']]+=p['line'].length/1e3
    for k,v in sorted(c.items()): print(k,round(v,1),'km')
    print('border: new area %.1f km2 (old %.1f), south campus %.2f km2, bounds'%((B.area-OLD.area)/1e6,OLD.area/1e6,SOUTH.area/1e6),[round(v) for v in B.bounds])
