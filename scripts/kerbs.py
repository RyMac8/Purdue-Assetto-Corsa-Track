"""Racing kerbs at the corners of the lap, as on a street circuit: low red and white kerbs laid over the gutter where the city curb was.
Where: the inside of every lap corner (from a little before it starts to a little after it ends) and the outside from the apex to past the exit.
Shape across, from the road side: starts 1 m inside the road edge at road level, rises gently to 6 cm at the edge, then follows the ground
for 0.55 m beyond the edge. A wheel rolls over it instead of hitting a step. Surface KERB, with the grip, sound, force feedback and rumble
of the kerbs on the game's own circuits (Magione). Used by 08_streets.py (the kerbs) and 04_build.py (the surface)."""
from common import *
import sys;sys.path.insert(0,'scripts')
from shapely.geometry import LineString,Point
from shapely.ops import unary_union,linemerge
from shapely import contains_xy,prepare
ROADSIDE=[(-1.0,.004),(-.65,.016),(-.3,.036),(0.,.06)]      # (metres from the road edge, height above the road)
BEYOND=[.15,.3,.45,.55]                                      # metres past the edge: the kerb follows the ground there, 1.5 cm above it
TAPER=2.5                                                    # metres at each end where it rises from road level
SURFACE='[SURFACE_{i}]\nKEY=KERB\nFRICTION=0.92\nDAMPING=0\nWAV=kerb.wav\nWAV_PITCH=1.3\nFF_EFFECT=1\nDIRT_ADDITIVE=0\nBLACK_FLAG_TIME=0\nIS_VALID_TRACK=1\nSIN_HEIGHT=0\nSIN_LENGTH=0\nIS_PITLANE=0\nVIBRATION_GAIN=0.2\nVIBRATION_LENGTH=1.0\n\n'
def surface(f):
    """add the KERB surface to a surfaces.ini once"""
    t=open(f).read()
    if 'KEY=KERB' in t: return
    open(f,'w').write(t+SURFACE.format(i=t.count('[SURFACE_')))
def spans():
    """(corner number, side, first, last) in metres from the start line; side +1 = right of the direction of travel"""
    import corners as CN
    r=CN.lap();CO=CN.corners(*r);o=[]
    for i,q in enumerate(CO):
        ins=-1 if q['turn']>0 else 1                                             # a left turn has its inside on the left
        o+=[(i+1,ins,q['start']-6,q['end']+6),(i+1,-ins,q['apex'],q['end']+18)]
    return r,o
def lines(road,most=12.):
    """kerb lines along the road edge, and the area they cover"""
    import common as _C
    if _C.AREA: from shapely.geometry import Polygon as _P;return [],_P()                 # a neighbouring area has no lap
    prepare(road);(s,P,h,c,v),sp=spans();n=len(s);E=[]
    for k,side,a,b in sp:
        for i in range(a,b+1):
            p=P[i%n];f=np.array([np.cos(h[i%n]),np.sin(h[i%n])]);r=np.array([f[1],-f[0]])
            d=next((d for d in np.arange(0,most,.1) if not contains_xy(road,*(p+r*side*d))),None)
            if d is not None and d>.5: E.append(p+r*side*d)
    zone=unary_union([Point(*e).buffer(1.3) for e in E]);rings=unary_union([g.exterior for g in getattr(road,'geoms',[road])]+[r for g in getattr(road,'geoms',[road]) for r in g.interiors])
    q=rings.intersection(zone);q=linemerge(q) if q.geom_type=='MultiLineString' else q
    route=LineString(np.vstack([P,P[:1]]))
    near=lambda g:np.median([route.distance(Point(c)) for c in g.segmentize(1.).coords])<14.          # pieces across a junction mouth, away from the lap, are left out
    L=[g for g in getattr(q,'geoms',[q]) if g.geom_type=='LineString' and g.length>=10. and near(g)]
    return L,unary_union(L).buffer(.35) if L else Point(0,0).buffer(0)
def texture():
    """red and white blocks of 1 m along the kerb, a thin dark joint between them, a little wear"""
    from PIL import Image
    g=np.random.default_rng(11);W,H=256,64;im=np.zeros((H,W,3))
    im[:,:W//2]=(196,34,36);im[:,W//2:]=(232,231,226)
    im*=1+g.normal(0,.025,(H,W))[...,None];im[:,[0,1,W//2,W//2+1]]*=.62
    im*=np.linspace(.9,1.,H)[:,None,None]                                       # tyre marks darken the road side a little
    return Image.fromarray(np.clip(im,0,255).astype('u1'))
def profile(S,a,o,u):
    """rows of 3D points across the kerb, from the road side out; None where the ground is unknown or a wall stands"""
    e=np.clip(np.minimum(u-u[0],u[-1]-u)/TAPER,0,1)
    zr=[S(a+o*x) for x,_ in ROADSIDE];zb=[S(a+o*x) for x in BEYOND]
    if not all(np.isfinite(z).all() for z in zr+zb): return None
    rows=[];top=None
    for (x,dz),z in zip(ROADSIDE,zr): top=z+.004+(dz-.004)*e;rows.append((a+o*x,top))
    for x,z in zip(BEYOND,zb): top=np.maximum(z+.015,top);rows.append((a+o*x,top))
    return rows
