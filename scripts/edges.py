"""Road edges from data/curbs.json: left/right curb along every street, used by every later step."""
from common import *
from shapely.geometry import LineString,Polygon,Point
from shapely.ops import unary_union
_C=None
def curbs():
    global _C
    if _C is None: _C={int(k):np.array(v) for k,v in json.load(open('data/curbs.json')).items()}
    return _C
def has(i): return i in curbs()
def lr(i,s):
    c=curbs()[i];return np.interp(s,c[:,0],c[:,1]),np.interp(s,c[:,0],c[:,2])
def along(g,s,h=1.5):
    """points and left-pointing unit normals at distances s, normals averaged over +-h m so corners don't fold"""
    l=LineString(g);L=l.length;f=lambda q:np.array([l.interpolate(float(np.clip(v,0,L))).coords[0] for v in q]);p=f(s);t=f(s+h)-f(s-h);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;return p,np.column_stack([-t[:,1],t[:,0]])
def stations(g,i,step=3.):
    l=LineString(g);cum=np.r_[0,np.cumsum(np.linalg.norm(np.diff(g,axis=0),axis=1))];s=np.unique(np.r_[cum,np.arange(0,l.length,step),curbs()[i][:,0].clip(0,l.length)]);return s[np.r_[True,np.diff(s)>.2]]
def poly(w,grow=0.):
    """outline of one street between its curbs"""
    g=np.asarray(w['g']);s=stations(g,w['id']);p,n=along(g,s);l,r=lr(w['id'],s);A=p+n*(l+grow)[:,None];B=p+n*(r-grow)[:,None]
    return unary_union([Polygon([A[k],A[k+1],B[k+1],B[k]]).convex_hull.buffer(.02) for k in range(len(s)-1)])
