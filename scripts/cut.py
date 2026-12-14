"""The sunken lane from Wiggins Street down to River Road (way 52040055): wall faces and road height measured from the laser points -> data/cut.json"""
from common import *
import sys;sys.path.insert(0,'scripts')
import edges as ED
from scipy.ndimage import gaussian_filter1d as G1,median_filter as MF
LINK=52040055;STEP=2.
def measure(show=False):
    g=np.asarray(next(w for w in ways() if w['id']==LINK)['g']);L=float(np.hypot(*np.diff(g,axis=0).T).sum());s=np.arange(0,L+.1,STEP);p,n=ED.along(g,s,6.);G=np.load('data/groundpts.npy');G=G[(G[:,0]>g[:,0].min()-30)&(G[:,0]<g[:,0].max()+30)&(G[:,1]>g[:,1].min()-30)&(G[:,1]<g[:,1].max()+30)]
    f=np.column_stack([n[:,1],-n[:,0]]);o=[]
    for k in range(len(s)):
        d=G[:,:2]-p[k];m=np.abs(d@f[k])<3.;a=d[m]@n[k];z=G[m,3]+Z0;c=np.abs(a)<3.;A=np.column_stack([np.ones(c.sum()),a[c]]);q=np.linalg.lstsq(A,z[c],rcond=None)[0];r=z-(q[0]+q[1]*a);e=[]
        for sg in(1,-1):
            x=a*sg;hi=x[(r>.45)&(x>2.5)&(x<14)];hi=np.sort(hi);face=next((v for v in hi if ((hi>=v)&(hi<v+.6)).sum()>=3),np.nan);t=r[(x>face+.8)&(x<face+2.2)] if np.isfinite(face) else [];e+=[face,np.median(t) if len(t) else 0.]
        o.append([s[k],q[0],q[1],*e])
    return g,s,p,n,np.array(o)
def _smooth(q,sg=4.): return np.column_stack([G1(q[:,k],sg,mode='nearest') for k in(0,1)])
def shape():
    """smooth edges of the lane, the curb line of Wiggins Street above it, wall tops and road height"""
    from shapely.geometry import LineString,Polygon
    g,s,p,n,o=measure();l,r=ED.lr(LINK,s);fill=lambda f,alt,a:np.where((s>=a)&(s<=336)&np.isfinite(f)&(f<8),f-.35,alt)
    L=MF(fill(o[:,3],l,93),5,mode='nearest');R=MF(fill(o[:,5],-r,80),5,mode='nearest');A=_smooth(p+n*L[:,None]);B=_smooth(p-n*R[:,None]);tl=G1(MF(np.where(s>84,o[:,4],0),5),2);tr=G1(MF(np.where(s>58,o[:,6],0),5),2);c0,k0=G1(MF(o[:,1],5),2),G1(MF(o[:,2],7),4)
    W={w['id']:w for w in ways()};U=[]
    for i in(99181508,860911636):
        q=np.asarray(W[i]['g']);m=float(np.hypot(*np.diff(q,axis=0).T).sum());t=np.arange(0,m,2.);a,b=ED.along(q,t,6.);U.append(a+b*ED.lr(i,t)[1][:,None])
    return dict(s=s,p=p,n=n,A=A,B=B,tl=tl,tr=tr,c=c0,k=k0,U=_smooth(np.vstack(U),3.),upper=[ED.poly(W[i]) for i in(99181508,860911636)])
def outline(road,C):
    """put the straight edges into the road outline"""
    from shapely.geometry import Polygon,LineString
    from shapely.ops import unary_union
    s=C['s'];m=(s>=44)&(s<=336);lane=Polygon(np.vstack([C['A'][m],C['B'][m][::-1]])).buffer(0)
    a=C['A'][(s>=80)&(s<=334)];u=C['U'];x0=max(a[0,0],-150.);u=u[(u[:,0]>x0)&(u[:,0]<88.5)];a=a[(a[:,0]>x0)&(a[:,0]<88.5)]
    u=u[[i for i in range(len(u)) if np.hypot(*(a-u[i]).T).min()>.7 and LineString(a).distance(__import__('shapely').geometry.Point(*u[i]))>.7 and not lane.contains(__import__('shapely').geometry.Point(*u[i]))]];band=Polygon(np.vstack([a,u[::-1]])).buffer(0)
    b=C['B'][(s>=72)&(s<=318)];d=np.gradient(b,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];side=Polygon(np.vstack([b,(b+np.column_stack([d[:,1],-d[:,0]])*3.5)[::-1]])).buffer(0)
    r=unary_union([road.difference(side),*C['upper']]).difference(band);r=unary_union([r,lane]).buffer(.15).buffer(-.3).buffer(.15);return unary_union([q for q in getattr(r,'geoms',[r]) if q.area>60]),lane
def level(R,gx,gy,C):
    """road height near the walls: the plane measured across the lane, not the bank beside it"""
    from shapely.geometry import LineString
    from scipy.spatial import cKDTree
    s,p,n=C['s'],C['p'],C['n'];t=np.arange(0,s[-1],.25);P=np.column_stack([np.interp(t,s,p[:,k]) for k in(0,1)]);N=np.column_stack([np.interp(t,s,n[:,k]) for k in(0,1)]);q=np.column_stack([gx.ravel(),gy.ravel()]);d,i=cKDTree(P).query(q);o=((q-P[i])*N[i]).sum(1);e=np.where(o>0,np.interp(t[i],s,((C['A']-p)*n).sum(1)),np.interp(t[i],s,-((C['B']-p)*n).sum(1)))
    z=np.interp(t[i],s,C['c'])+np.interp(t[i],s,C['k'])*o;w=np.clip((np.abs(o)-e+2.6)/1.2,0,1);w=w*w*(3-2*w);w*=np.clip((t[i]-60)/20,0,1)*np.clip((334-t[i])/12,0,1)*((np.abs(o)<e+.9)&(d<9));w=w.reshape(gx.shape);return R*(1-w)+z.reshape(gx.shape)*w
def walls(C,zroad,space):
    """points along the top of both walls, just outside the road edge"""
    o=[];h=[]
    for E,top,sg in((C['A'],C['tl'],1.),(C['B'],C['tr'],-1.)):
        d=np.gradient(E,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];nn=np.column_stack([-d[:,1],d[:,0]])*sg;t=np.arange(0,C['s'][-1],.8);f=lambda a:np.interp(t,C['s'],a);e=np.column_stack([f(E[:,0]),f(E[:,1])]);m=np.column_stack([f(nn[:,0]),f(nn[:,1])]);z=f(top)
        for off in(.35,1.3):
            q=e+m*off;k=(z>.3)&(t<337)&space(q,.3 if off<1 else .6);o.append(q[k]);h.append(zroad(e[k])+z[k])
    return np.vstack(o),np.concatenate(h)
if __name__=='__main__':
    g,s,p,n,o=measure();np.set_printoptions(precision=2,suppress=True,linewidth=200)
    print('   s   height  cross%  left face, wall top | right face, wall top')
    for r in o[::3]: print('%5.0f %7.2f %6.1f   %5.2f %5.2f   |  %5.2f %5.2f'%(r[0],r[1]-Z0,r[2]*100,*r[3:]))
