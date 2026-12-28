"""Streets that are newer than the 2017/18 laser scan, or hidden from it by a bridge: the ground gets an even profile between good scan heights on both sides, and heaps of the building site beside it are taken down.
Heights below are read from the scan itself (metres above sea level - 150) at places it saw properly; everything between them is a guess."""
from common import *
import shutil
from shapely.geometry import LineString,Point
from scipy.ndimage import gaussian_filter1d as G1
# middle line (map ways averaged by hand from their nodes), (metres along, height), half width kept flat, blend width, how far heaps are cut
FIX=[dict(name='Williams Street, rebuilt after the scan',line=[(-572,-1000.5),(-588,-999.5),(-610,-998.5),(-627,-995.5),(-644,-989),(-659,-978),(-670,-965),(-694,-934.5),(-717,-905),(-749,-863),(-778,-828)],z=[(0,28.35),(48,28.8),(72,29.65),(205,33.6),(245,34.3),(275,34.65)],w=15.,b=10.,cut=75.),
 dict(name='South River Road under the railway',line=[(-308.8,-1110),(-334.7,-1150),(-358.2,-1186.7),(-370.8,-1206.7)],z=None,w=12.6,b=1.2,cut=0.)]
if AREA:
    t=dict(np.load('data/terrain.npz'))
    if not os.path.exists('data/terrain_scan.npz'): shutil.copy('data/terrain.npz','data/terrain_scan.npz')
    G=np.load('data/terrain_scan.npz')['ground'].astype(float);G0=G.copy();H,W_=G.shape
    for f in FIX:
        l=LineString(f['line']);r=f['w']+f['b']+f['cut']+4;b=l.bounds;x0,x1,y0,y1=[int(v) for v in(max(b[0]-r,X0),min(b[2]+r,X1),max(b[1]-r,Y0),min(b[3]+r,Y1))];xs,ys=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5);P=np.array(f['line'],float);d=np.full(xs.shape,1e9);s=np.zeros(xs.shape);q0=0.;end=np.zeros(xs.shape)
        for a,b_ in zip(P[:-1],P[1:]):
            v=b_-a;L=np.hypot(*v);u=((xs-a[0])*v[0]+(ys-a[1])*v[1])/L;c=np.clip(u,0,L);e=np.hypot(xs-a[0]-v[0]*c/L,ys-a[1]-v[1]*c/L);k=e<d;d=np.where(k,e,d);s=np.where(k,q0+c,s);end=np.where(k,np.abs(u-c),end);q0+=L
        g=G[y0-Y0:y1-Y0,x0-X0:x1-X0]
        if f['z'] is None:                                                          # the ends of the line give the heights
            hh=[np.median(g[(np.abs(s-v)<3)&(d<4)]) for v in(4,q0-4)];z=lambda v:np.interp(v,[4,q0-4],hh)
        else: a_=np.arange(0,q0+1);zz=G1(np.interp(a_,*np.array(f['z']).T)+Z0,10,mode='nearest');z=lambda v:np.interp(v,a_,zz)
        t_=z(s);w=np.clip((f['w']+f['b']-d)/f['b'],0,1);w=w*w*(3-2*w)*np.clip(np.minimum(s,q0-s)/12,0,1)*(end<.5);n=g*(1-w)+t_*w
        if f['cut']: cap=t_+.6+.02*np.clip(d-f['w'],0,None);k=np.clip((f['w']+f['b']+f['cut']-d)/30,0,1)*np.clip(np.minimum(s,q0-s)/20,0,1)*(end<.5);n=np.where(n>cap,n*(1-k)+cap*k,n)
        print(f['name'],'| changed over 10 cm:',int((abs(n-g)>.1).sum()),'m2, most %.1f m'%abs(n-g).max());G[y0-Y0:y1-Y0,x0-X0:x1-X0]=n
    t['ground']=G.astype(t['ground'].dtype);np.savez_compressed('data/terrain.npz',**t)
