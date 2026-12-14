"""Ground and road textures made from the real aerial photo, plus close-up grass and pavement detail."""
from common import *
from common import _f
import sys;sys.path.insert(0,'scripts')
from PIL import Image
from scipy.ndimage import gaussian_filter as GF,median_filter
Image.MAX_IMAGE_PIXELS=None
ort,M=ortho()                                                      # shared by all processes instead of one copy each
CH=208.;TX=1024            # each picture reaches 4 m past its 200 m square, so nothing wraps round at the seams
def photo(x,y,n=TX,size=CH):
    g=(np.arange(n)+.5)/n*size;e,nn=np.meshgrid(x+g,y+size-g);m=merc(np.column_stack([e.ravel(),nn.ravel()]));c=(m[:,0]-M['x0'])/M['px']-.5;r=(M['y1']-m[:,1])/M['px']-.5
    c0=np.clip(np.floor(c).astype(int),0,ort.shape[1]-2);r0=np.clip(np.floor(r).astype(int),0,ort.shape[0]-2);a=np.clip(c-c0,0,1)[:,None];b=np.clip(r-r0,0,1)[:,None]
    return ((ort[r0,c0]*(1-a)+ort[r0,c0+1]*a)*(1-b)+(ort[r0+1,c0]*(1-a)+ort[r0+1,c0+1]*a)*b).reshape(n,n,3),e,nn
from PIL import ImageDraw
_O=None
def courts(E):
    """buildings mapped as an outer ring with courtyards: one outline, opened to the courtyard by a 20 cm slit. The stadium has its own model (campus_marks.py)"""
    from shapely.geometry import Polygon,LineString
    from shapely.ops import linemerge,polygonize,unary_union
    b={e['id'] for e in E if e['type']=='way' and 'building' in e.get('tags',{})};out=[]
    have=[Polygon(ll([(p['lat'],p['lon']) for p in e['geometry']])).buffer(0) for e in E if e['id'] in b and e['type']=='way' and len(e.get('geometry') or [])>3]
    for e in E:
        t=e.get('tags',{})
        if e['type']!='relation' or t.get('building') in(None,'stadium') or any(m['role']=='outer' and m['ref'] in b for m in e.get('members',[])): continue
        R={k:[LineString(ll([(p['lat'],p['lon']) for p in m['geometry'] if p])) for m in e['members'] if m['role']==k and len(m.get('geometry') or [])>1] for k in('outer','inner')}
        O=list(polygonize(unary_union(R['outer']))) if R['outer'] else [];I=list(polygonize(unary_union(R['inner']))) if R['inner'] else []
        for j,o in enumerate(O):
            if sum(o.intersection(h).area for h in have if h.intersects(o))>.5*o.area: continue          # already there as single buildings, like the shops of Wabash Landing
            for q in I:
                if not o.buffer(.1).contains(q) or q.area<12: continue
                a,b_=q.centroid,o.exterior;s=b_.interpolate(b_.project(a));o=o.difference(q);cut=LineString([a,(s.x+(s.x-a.x)*.05,s.y+(s.y-a.y)*.05)]).buffer(.1,cap_style=2);o=o.difference(cut);o=max(getattr(o,'geoms',[o]),key=lambda z:z.area)
            p=np.array(Polygon(o.exterior).simplify(.05).exterior.coords);lo,la=_f.transform(p[:,0],p[:,1],direction='INVERSE');out.append(dict(type='way',id=2000000000+e['id']+j,tags=dict(t,court='yes'),nodes=[],geometry=[dict(lat=float(u),lon=float(v)) for u,v in zip(la,lo)]))
    return out
def osm():
    """map data plus the buildings traced from the photo, as if they were mapped"""
    global _O
    if _O is None:
        from extra_buildings import EXTRA
        _O=json.load(open('data/osm/area.json',encoding='utf8'))['elements']
        for i,(t,p) in EXTRA.items():
            lo,la=_f.transform([q[0] for q in p]+[p[0][0]],[q[1] for q in p]+[p[0][1]],direction='INVERSE');_O.append(dict(type='way',id=i,tags=t,nodes=[],geometry=[dict(lat=float(u),lon=float(v)) for u,v in zip(la,lo)]))
        _O+=courts(_O)
    return _O
_E=None
def shapes():
    """mapped buildings, driveways/lanes, paths and parking lots, as coordinates"""
    global _E
    if _E is None:
        _E=dict(bld=[],svc=[],path=[],park=[])
        for x in osm():
            t=x.get('tags',{})
            if x['type']!='way' or 'geometry' not in x: continue
            g=ll([(p['lat'],p['lon']) for p in x['geometry']]);h=t.get('highway')
            if 'building' in t: _E['bld'].append(g)
            elif t.get('amenity')=='parking': _E['park'].append(g)
            elif h=='service': _E['svc'].append((g,5.2 if t.get('service')!='driveway' else 3.4))
            elif h in('footway','cycleway','path','pedestrian'): _E['path'].append((g,2.6 if h=='cycleway' else 1.5))
    return _E
def mask(x,y,what,n=TX,size=CH):
    im=Image.new('L',(n,n));d=ImageDraw.Draw(im);k=n/size;f=lambda g:[((p[0]-x)*k,(y+size-p[1])*k) for p in g];E=shapes()
    for g in E[what]:
        q,w=g if isinstance(g,tuple) else(g,0)
        if q[:,0].max()<x-8 or q[:,0].min()>x+size+8 or q[:,1].max()<y-8 or q[:,1].min()>y+size+8: continue
        if w: d.line(f(q),fill=255,width=max(1,round(w*k)),joint='curve')
        elif len(q)>2: d.polygon(f(q),fill=255)
    return np.asarray(im)/255.
_N=None
def noise(e,n):
    '''soft light and dark patches in the grass, repeating every 200 m so neighbouring pictures join'''
    global _N
    if _N is None:
        r=np.random.default_rng(11);N=lambda s:(lambda a:(a-a.mean())/a.std())(GF(r.normal(size=(1000,1000)),s,mode='wrap'));_N=N(4)*.5+N(14)*.8+N(45)
    return _N[(n*5).astype(int)%1000,(e*5).astype(int)%1000]
def ground(x,y):
    """aerial photo with lawns turned from winter brown to summer green; returns picture and grass share (0-1)"""
    import pave as PV
    p,e,n=photo(x,y);L=p.mean(2);mx,mn=p.max(2),p.min(2);warm=p[...,0]-p[...,2]
    walk=mask(x,y,'path');bl=np.clip(GF(mask(x,y,'bld'),5)*3,0,1);pv=PV.at(e,n,.35)                 # measured paved/lawn map
    pave=np.maximum(np.clip((GF(pv,1.)-.38)/.24,0,1),GF(walk,.8)*.9);g=1-np.clip(pave,0,1)
    Lm=GF(L,14);v=np.clip(L/np.maximum(Lm,25),.80,1.18);big=np.clip(Lm/112,.90,1.06)
    m=noise(e,n)
    green=np.stack([80*(1+.05*m),98*(1+.04*m),55*(1+.04*m)],2)*(v**.8*big)[...,None]
    q=np.clip(np.maximum(GF(L,3),86)*.55+np.clip(L,84,190)*.45,0,190);grey=q[...,None]*(1+(p/np.maximum(L,1)[...,None]-1)*.6)          # dark shadows on pavement lifted
    return Image.fromarray(np.clip(green*g[...,None]+grey*(1-g[...,None]),0,255).astype('uint8')),g
def roadpic(x,y,inside):
    """real pavement colour and patches from the photo, with cars, shadows and old paint evened out"""
    p,e,n=photo(x,y);L=p.mean(2);w=inside(e.ravel(),n.ravel()).reshape(L.shape).astype(float);ok=w*(L>78)*(L<190);m=GF(L*ok,14)/np.maximum(GF(ok,14),1e-3);m=np.where(GF(ok,14)>.004,m,130)
    for _ in range(2): ok=w*(np.abs(L-m)<24);q=GF(ok,10);m=np.where(q>.01,GF(L*ok,10)/np.maximum(q,1e-3),m)
    m=128+(np.clip(GF(m,5),96,168)-128)*.5;f=np.clip(L-GF(L*w,3)/np.maximum(GF(w,3),.05),-9,8)*.8*w;o=m+f
    return Image.fromarray(np.clip(o[...,None]*np.array([1.0,.99,.965]),0,255).astype('uint8'))
def detail(kind,n=512,seed=3):
    """neutral close-up texture (average 128), multiplied over the photo"""
    r=np.random.default_rng(seed);N=lambda s:(lambda a:(a-a.mean())/a.std())(GF(r.normal(size=(n,n)),s,mode='wrap'))
    if kind=='grass':
        a=np.zeros((n,n))
        for an,ln in((0.2,5),(1.2,6),(1.9,5),(2.7,6)):                # short blades in several directions
            z=r.normal(size=(n,n));b=np.zeros_like(z)
            for t in np.linspace(-ln,ln,2*ln+1): b+=np.roll(z,(int(round(t*np.sin(an))),int(round(t*np.cos(an)))),(0,1))
            a=np.maximum(a,b/b.std())
        a=(a-a.mean())/a.std();v=128+21*a+8*N(4);c=np.stack([v*1.01,v,v*.93],2)
    else:
        z=r.random((n,n));v=128+9*N(.5)+6*N(1.4)+(z>.985)*GF(r.normal(size=(n,n)),.7)*55-(z<.012)*26
        c=np.stack([v,v,v*.99],2)
    return Image.fromarray(np.clip(c,0,255).astype('uint8'))
