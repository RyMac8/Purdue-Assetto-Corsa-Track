"""Retaining walls between two streets that lie at different heights: where the face stands, measured on all raw points of the 2018 USGS laser scan (data/wallface.py).
Used by 02b_pits (both levels run flat up to the wall), 04_build (upright step in the ground) and 08c_ramp (stone face, coping, railing)."""
from common import *
import sys;sys.path.insert(0,'scripts')
import edges as ED
from scipy.ndimage import gaussian_filter1d as _G
# map line the wall is measured from, then (metres along it, metres left + / right -) of the wall face
FACE=[(327252066,[(3,-4.4),(6,-4.1),(10,-3.8),(14,-3.7),(22,-3.6),(30,-3.52),(38,-3.6),(46,-3.85),(54,-3.82),(62,-3.55),(70,-3.5),(78,-3.46),(86,-3.4),(94,-3.35),(102,-3.33),(110,-3.36),(118,-3.3),(126,-3.22),(134,-3.14),(142,-3.1),(156,-3.1)])]      # North Steven Beering Drive below Ross Ade Drive at the stadium: up to 5.5 m high, a sidewalk and a railing on top
def faces(step=.8):
    """for every wall: points along the face, unit normals towards the high side, distance along"""
    W={w['id']:w for w in ways()};o=[]
    for i,q in FACE:
        if i not in W: continue
        q=np.array(q,float);s=np.arange(q[0,0],q[-1,0]+.01,step);p,n=ED.along(W[i]['g'],s,3.);d=np.interp(s,q[:,0],q[:,1]);c=_G(p+n*d[:,None],2.5,axis=0,mode='nearest');t=np.gradient(c,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]
        o.append((c,np.column_stack([-t[:,1],t[:,0]])*np.sign(d.mean()),np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]))
    return o
def strip():
    """the ground between the two streets beside a wall (sidewalk on top, gutter below): never part of the road outline"""
    from shapely.geometry import LineString
    from shapely.ops import unary_union
    W=[w for w in ways() if not w['tags'].get('bridge')];z=zone(5.5);return z.difference(unary_union([ED.poly(w) for w in W if LineString(w['g']).distance(z)<12])).buffer(-.12).buffer(.12)
def zone(r=3.4):
    from shapely.geometry import LineString
    from shapely.ops import unary_union
    return unary_union([LineString(c).buffer(r,cap_style='flat') for c,_,_ in faces()])
