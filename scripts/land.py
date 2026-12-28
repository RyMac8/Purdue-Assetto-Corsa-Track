"""Shared part of the countryside builder (bypass and country roads, Dec 2026): grids of the whole new area and samplers.
W = window in metres (east, north). ground 1 m = USGS 3DEP height model made from the 2017 laser scan; top / roof = highest point and building points of the same scan; photo = Indiana 2023 aerial photo (CC0)."""
from region import *
import glob,sys
from shapely import prepare,contains_xy
from scipy.ndimage import map_coordinates as MC,gaussian_filter as GF,gaussian_filter1d as GF1
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
W=(-15060,900,-3420,5090);NX,NY=W[1]-W[0],W[3]-W[2];D='data/expand/land';PH='data/expand/photo'
_c={}
def grid(n):
    """a 1 m grid of the area as it lies on disk"""
    if n not in _c: _c[n]=np.load({'top':'data/expand/top.npy','roof':'data/expand/roof.npy'}.get(n,f'{D}/{n}.npy'),mmap_mode='r')
    return _c[n]
def at(n,p,cell=1.):
    """bilinear value of a grid at points"""
    g=grid(n);p=np.asarray(p,float).reshape(-1,2);x=(p[:,0]-W[0])/cell-.5;y=(p[:,1]-W[2])/cell-.5;i=np.clip(np.floor(x).astype(int),0,g.shape[1]-2);j=np.clip(np.floor(y).astype(int),0,g.shape[0]-2);a,b=np.clip(x-i,0,1),np.clip(y-j,0,1)
    if g.ndim==3: a,b=a[:,None],b[:,None]
    return g[j,i]*(1-a)*(1-b)+g[j,i+1]*a*(1-b)+g[j+1,i]*(1-a)*b+g[j+1,i+1]*a*b
def near(n,p,cell=1.):
    g=grid(n);p=np.asarray(p,float).reshape(-1,2);return g[np.clip(((p[:,1]-W[2])/cell).astype(int),0,g.shape[0]-1),np.clip(((p[:,0]-W[0])/cell).astype(int),0,g.shape[1]-1)]
def tiles(kind,ext):
    o=[]
    for f in sorted(glob.glob(f'{PH}/{kind}_*.{ext}')): o.append((f,json.load(open(f+'.json'))['b']))
    return o
def lift(p,kind='dem',ext='tif'):
    """values of the downloaded squares (Web Mercator) at points; heights already minus Z0"""
    p=np.asarray(p,float).reshape(-1,2);q=merc(p);o=None
    for f,b in tiles(kind,ext):
        i=(q[:,0]>=b[0])&(q[:,0]<=b[2])&(q[:,1]>=b[1])&(q[:,1]<=b[3])
        if not i.any(): continue
        if f not in _c:
            if sum(k.startswith(PH) for k in _c if isinstance(k,str))>5: [_c.pop(k) for k in [k for k in _c if k.startswith(PH)][:3]]
            _c[f]=np.asarray(Image.open(f)).astype('f4') if ext=='tif' else np.asarray(Image.open(f).convert('RGB'))
        a=_c[f];h,w=a.shape[:2];y=(b[3]-q[i,1])/(b[3]-b[1])*h-.5;x=(q[i,0]-b[0])/(b[2]-b[0])*w-.5
        if a.ndim==2:
            if o is None: o=np.full(len(p),np.nan,'f4')
            o[i]=MC(a,[y,x],order=1,mode='nearest')-Z0
        else:
            if o is None: o=np.full((len(p),3),np.nan,'f4')
            o[i]=np.column_stack([MC(a[...,k],[y,x],order=1,mode='nearest',output='f4') for k in range(3)])
    return o
def _block(a):
    x0,y0,n=a;xs=np.arange(x0,min(x0+n,W[1]))+.5;ys=np.arange(y0,min(y0+n,W[3]))+.5;X,Y=np.meshgrid(xs,ys);p=np.column_stack([X.ravel(),Y.ravel()]);h=lift(p);c=lift(p,'mid','jpg')
    z=lambda v,d:np.zeros((len(p),*d),'f4') if v is None else v
    return x0,y0,z(h,()).reshape(X.shape),np.nan_to_num(z(c,(3,))).reshape(*X.shape,3).round().astype('u1')
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor as PP
    R=border().buffer(330);prepare(R);n=500;todo=[(x,y,n) for x in range(W[0],W[1],n) for y in range(W[2],W[3],n) if R.intersects(box(x,y,x+n,y+n))];print(len(todo),'blocks')
    os.makedirs(D,exist_ok=True);g=np.lib.format.open_memmap(f'{D}/ground.npy','w+','f4',(NY,NX));c=np.lib.format.open_memmap(f'{D}/photo.npy','w+','u1',(NY,NX,3));miss=0
    with PP(int(os.environ.get('JOBS',4))) as ex:
        for x,y,h,q in ex.map(_block,todo): miss+=int(np.isnan(h).sum());g[y-W[2]:y-W[2]+h.shape[0],x-W[0]:x-W[0]+h.shape[1]]=np.nan_to_num(h);c[y-W[2]:y-W[2]+h.shape[0],x-W[0]:x-W[0]+h.shape[1]]=q
    g.flush();c.flush();v=g[::7,::7];v=v[v!=0];print('cells without height',miss,'heights',round(float(v.min()),1),'to',round(float(v.max()),1))
def golf():
    '''holes, car park and drive of the golf course at the end of the map, read off the aerial photo (data/expand/ravines.py)'''
    p=f'{D}/golf.json';return json.load(open(p)) if os.path.exists(p) else {}
