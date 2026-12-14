"""Step 2b: the 2018 laser scan caught building sites as open pits (Rise and hub, 4-9 m deep beside the sidewalk). Fill them: the ground there is bent smoothly between the edges around it. Keeps the scan as 'ground_scan'."""
import sys;sys.path.insert(0,'scripts')
from common import *
import ground as GR,pickle
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely import contains_xy,prepare
PITS=[((604071163,843163261,1424680532),8.),(((-1234,318),(-1215.5,318),(-1215.5,378),(-1234,378)),0),(((-1884,-474),(-1676,-474),(-1676,-372),(-1884,-372)),0),(((-1966,-476),(-1922,-476),(-1922,-430),(-1966,-430)),0)]                                             # building outlines that stand in one pit, metres around them; or a plain outline: the trench and dirt heaps of 2018 in Waldron Street, flat on the 2023 photo; the Aspire building site and a dirt heap by Convergence Center, south of State Street
t=dict(np.load('data/terrain.npz'));G=t.get('ground_scan',t['ground']).copy();t['ground_scan']=G.copy();gy,gx=np.mgrid[Y0+.5:Y1,X0+.5:X1];W={x['id']:x for x in GR.osm() if x['type']=='way'};road=pickle.load(open('data/road_precut.pkl' if os.path.exists('data/road_precut.pkl') else 'data/shapes.pkl','rb'));road=(road['road'] if isinstance(road,dict) else road).buffer(1.2)
for ids,r in PITS:
    g=Polygon(ids) if isinstance(ids[0],tuple) else unary_union([Polygon(ll([(p['lat'],p['lon']) for p in W[i]['geometry']])).buffer(r) for i in ids]).buffer(3).buffer(-3).difference(road);prepare(g);m=contains_xy(g,gx.ravel(),gy.ravel()).reshape(G.shape);r0,c0=[np.flatnonzero(m.any(a)) for a in(1,0)];s=np.s_[r0[0]-1:r0[-1]+2,c0[0]-1:c0[-1]+2];z=G[s].copy();k=m[s];o=z.copy();z[k]=np.median(z[~k])
    for _ in range(6000): z[1:-1,1:-1]=np.where(k[1:-1,1:-1],(z[2:,1:-1]+z[:-2,1:-1]+z[1:-1,2:]+z[1:-1,:-2])/4,z[1:-1,1:-1])
    G[s]=z;print(ids,'cells',int(k.sum()),'raised by up to %.1f m, lowered by up to %.1f m'%((z-o).max(),(o-z).max()))
# ---- Stadium Avenue and McCormick Road: rebuilt after the scan, which shows dirt heaps, trenches up to 3.9 m deep and the old straight road where the roundabout is now
from scipy.ndimage import gaussian_filter as GF,distance_transform_edt as EDT
from shapely.geometry import box
for k in('gsum','gcnt'): t.setdefault(k+'_scan',t[k].copy());t[k]=t[k+'_scan'].copy()
def film(m,n=6000):
    """bend the ground smoothly between the edges of a patch"""
    r,c=[np.flatnonzero(m.any(a)) for a in(1,0)];s=np.s_[max(r[0]-1,0):r[-1]+2,max(c[0]-1,0):c[-1]+2];z=G[s].copy();k=m[s];z[k]=np.median(z[~k])
    for _ in range(n): z[1:-1,1:-1]=np.where(k[1:-1,1:-1],(z[2:,1:-1]+z[:-2,1:-1]+z[1:-1,2:]+z[1:-1,:-2])/4,z[1:-1,1:-1])
    G[s]=z
def inside(g): prepare(g);return contains_xy(g,gx.ravel(),gy.ravel()).reshape(G.shape)
if X0<-2400:
    rd=pickle.load(open('data/road_precut.pkl' if os.path.exists('data/road_precut.pkl') else 'data/shapes.pkl','rb'));rd=rd['road'] if isinstance(rd,dict) else rd
    cut=rd.intersection(box(-2530,200,-1480,540));solid=unary_union([Polygon(p.exterior) for p in getattr(cut,'geoms',[cut]) if p.geom_type=='Polygon']);B0=G.copy()
    win=box(-2492,247,-2332,425);ring=solid.intersection(win).buffer(7).intersection(win);film(inside(ring))
    HEAPS=[(-2064,445,-2021,475),(-2037,435,-2002,447),(-1876,451,-1834,469),(-1788,429,-1712,447),(-1774,445,-1742,458),(-1718,429,-1688,442),(-1714,446,-1686,461),(-1592,439,-1548,467),(-1536,413,-1507,469)]
    HEAPS=[box(*h) for h in HEAPS]+[Polygon([(-2352,370),(-2234,417),(-2234,434),(-2300,414),(-2352,393)])]
    for h in HEAPS: film(inside(h))
    on=inside(rd);COR=[unary_union([box(-2340,368,-1498,478),box(-2530,240,-2330,540)]),box(-1912,-472,-1868,-372)]
    for q in COR:
        a,b,c,d=q.bounds;s=np.s_[max(int(b-Y0)-25,0):int(d-Y0)+25,max(int(a-X0)-25,0):int(c-X0)+25];z=G[s];m=on[s];w=m.astype(float);yy,xx=np.mgrid[:z.shape[0],:z.shape[1]].astype(float);zm=z[m].mean();zz=np.where(m,z-zm,0.)
        for it in range(9):                                                        # a plane through the street within about 12 m of every point; what sticks out of it is left out
            f=lambda v:GF(v*w,6.,truncate=3);f0=f(np.ones_like(xx));g_=np.maximum(f0,1e-9);mx,my,mz=f(xx)/g_,f(yy)/g_,f(zz)/g_;A,B,C2=f(xx*xx)/g_-mx*mx,f(xx*yy)/g_-mx*my,f(yy*yy)/g_-my*my;D1,D2=f(xx*zz)/g_-mx*mz,f(yy*zz)/g_-my*mz;A=A+.3;C2=C2+.3;det=A*C2-B*B;sx,sy=(D1*C2-D2*B)/det,(A*D2-B*D1)/det
            S=np.where(m&(f0>1e-4),mz+sx*(xx-mx)+sy*(yy-my)+zm,z);r=np.abs(np.where(m,z-S,0));w=(m&(r<max(.35-.04*it,.08))).astype(float)
        prepare(q);ins=contains_xy(q,gx[s].ravel(),gy[s].ravel()).reshape(z.shape);fd=np.clip(EDT(ins)/15,0,1);C=np.where(m,(S-z)*fd,0);D,(i,j)=EDT(~m,return_indices=True);out=C[i,j]*np.clip(1-D/7,0,1);G[s]=z+np.where(m,C,np.where(ins,out,0));print('street',[round(v) for v in q.bounds],'cells',int((m&ins).sum()),'moved more than 10 cm:',int((np.abs(C)>.1).sum()),'most %.2f m'%np.abs(C).max())
    G+=np.clip(1-((gx+2416.9)**2+(gy-348)**2)/13.5**2,0,1)*.5                  # the planted middle of the roundabout is slightly raised (height is a guess)
    ch=(np.abs(G-B0)>.005)&on;t['gcnt']=np.where(ch,4,t['gcnt']).astype(t['gcnt'].dtype);t['gsum']=np.where(ch,4*G,t['gsum']).astype(t['gsum'].dtype);print('street cells given new heights',int(ch.sum()))
# ---- walls between two streets: the scan's ground points stop 1-2 m short of the edge, so the height model slopes there. Both levels run on flat right up to the face
import scarp as WL
from scipy.spatial import cKDTree
for c,N,s in WL.faces():
    d,k=cKDTree(c).query(np.column_stack([gx.ravel(),gy.ravel()]),distance_upper_bound=7.);q=np.flatnonzero(np.isfinite(d));k=k[q];x,y=gx.ravel()[q],gy.ravel()[q];o=((np.column_stack([x,y])-c[k])*N[k]).sum(1);e_=np.sqrt(np.maximum(d[q]**2-o**2,0))<.7;q,k,o=q[e_],k[e_],o[e_];g=G.ravel()[q];m=t['gcnt'].ravel()[q]>0;al=s[k];ch=0;mx=0.;g0=g.copy()
    for z0,z1,sg,up in((2.4,5.,1,.15),(1.3,4.5,-1,0.)):                            # high side, low side: the level measured a little away from the wall, plus the curb of the sidewalk on top
        r=m&(o*sg>z0)&(o*sg<z1)
        for j in np.flatnonzero((o*sg>0)&(o*sg<3.3)):
            w=r&(np.abs(al-al[j])<2.6)
            if w.sum()<3: continue
            v=float(np.median(g0[w]))
            if not m[j] or abs(g0[j]-v)>.6: g[j]=v+(up if o[j]*sg<z0 else 0);ch+=1;mx=max(mx,abs(g[j]-g0[j]))
    G.ravel()[q]=g;print('wall',c[0].round().tolist(),c[-1].round().tolist(),'cells levelled',ch,'most %.2f m'%mx)
t['ground']=G;np.savez_compressed('data/terrain.npz',**t)
