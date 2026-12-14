"""Purdue campus buildings: how each one is put together. Heights, steps and roof shapes come from the laser scan (2018), roof colour from the 2023 aerial photo, looks from street photos (Mapillary, looked at only).
LOOK[id] = facade for fronts.Fronts.tower, with extras: style 'classic' | 'modern' | 'mid' | 'garage' | 'glass' ..., name = letters over the door, roof = 'tile' | 'flat' | 'scan'"""
import numpy as np
from common import *
from shapely.geometry import Polygon,box
from shapely.affinity import rotate
from shapely.ops import unary_union
from shapely import contains_xy
from scipy.ndimage import median_filter,label,binary_opening
B4='st_lime'
def classic(b='brk_red',w=3.3,ww=1.55,c=(0,1),**k): return {**dict(mat=b,bmat=B4,bh=1.5,base='wall',band=B4,cornice=B4,cyc=[('win',b,w,ww,c,B4),('win',b,w,ww,c,B4),('win',b,w+.5,ww,c,B4)]),**k}
def modern(b='brk_brown',**k): return {**dict(mat=b,bmat=b,bh=4.2,band=B4,cornice=B4,cyc=[('pier',b,1.5),('bay','st_dark',5.2,3),('pier',b,1.5),('bay','st_dark',5.2,3),('win',b,3.4,1.6,(3,1),B4)]),**k}
def mid(b='brk_red',**k): return {**dict(mat=b,bmat=B4,bh=1.2,base='wall',band=B4,cornice=B4,cyc=[('win',b,3.,1.9,(3,1),B4),('win',b,3.,1.9,(3,1),B4),('pier',B4,.5)]),**k}
def garage(m='st_beige',c='brk_red',**k): return {**dict(garage=1,mat=m,col=c),**k}
LOOK={
117396623:dict(mat='st_beige',bmat='st_taupe',bh=4.4,band='st_beige',cornice='st_beige',cyc=[('pier','st_beige',1.5),('bay','st_dark',1.5,1)],name='KRANNERT BUILDING'),            # concrete fins, narrow dark windows
117396581:dict(mat='st_grey',bmat='st_dark',bh=4.2,band='st_grey',cornice='st_grey',cyc=[('bay','st_grey',6.,4),('pier','st_lightgrey',.35)],name='YOUNG HALL'),                       # glass curtain wall
117396585:mid('brk_tan',name='HAWKINS HALL'),117396593:modern('st_lime',name='RAWLS HALL'),
117146490:classic('brk_red',name='PURDUE MEMORIAL UNION'),117146483:classic('brk_red',name='UNION CLUB HOTEL'),117146484:classic('brk_red',name='STEWART CENTER'),117147178:classic('brk_red',3.1,1.8),75498146:classic('brk_red',3.6,1.9,(3,1),name='HOVDE HALL'),
74151922:dict(mat='brk_dark',bmat=B4,bh=4.,base='wall',band=B4,cornice=B4,cyc=[('pier',B4,.7),('win','brk_dark',5.5,1.6,(0,1),B4),('win','brk_dark',5.5,1.6,(0,1),B4)],name='ELLIOTT HALL OF MUSIC'),
117146481:modern('brk_brown',name='NEIL ARMSTRONG HALL'),301932787:modern('brk_brown',name='WANG HALL'),508846031:modern('brk_red',name='WILMETH ACTIVE LEARNING CENTER'),117146492:modern('brk_red'),
117146480:mid('brk_red'),117146489:classic('brk_red'),158307862:classic('brk_red'),158307860:classic('brk_red'),74340895:classic('brk_red'),158307858:classic('brk_dark'),117146497:modern('brk_red'),117146495:modern('brk_brown'),
117147176:mid('brk_tan',name='BEERING HALL'),117147177:dict(mat=B4,bmat='st_taupe',bh=5.,band=B4,cornice=B4,cyc=[('pier',B4,1.),('bay','st_dark',2.,1)]),117147170:mid('brk_dark'),117146487:mid('brk_dark'),
158307997:garage(),111471105:garage('st_beige','st_beige'),283275025:garage('st_beige','brk_tan'),75498205:garage('st_beige','brk_red'),
256639574:dict(mat='brk_dark',bmat='st_dark',bh=4.4,band=B4,cornice='st_dark',cyc=[('win','brk_dark',3.4,1.9,(3,1),B4),('bay','st_grey',3.2,2),('balc','st_offwhite',3.8)],name='FUSE'),
1193765873:dict(mat='st_dark',bmat='brk_brown',bh=20.,base='wall',band='st_dark',cornice='st_lightgrey',cyc=[('bay','st_dark',6.,4),('pier','st_lightgrey',.5)]),587549840:dict(mat='st_lightgrey',bmat='st_lightgrey',bh=.7,base='wall',band='st_offwhite',cornice='st_offwhite',cyc=[('bay','st_lightgrey',3.,2)]),
886359911:modern('brk_brown',bh=4.4),
117396614:mid('brk_red',name='LILLY HALL'),117147171:classic('brk_red',4.2,2.2,(3,1),name='ARMORY'),
}
SKIP={117396615}                                                        # field house, service sheds: left plain
DROP={301837711,74144839,1122575972,1122575971}                                              # Mackey Arena is modelled in campus_marks.py; the south stand was a building site in 2023
LEVEL={860822250:19.,866802210:16.5,886353320:22.,960201468:17.}                   # built after the 2018 scan: floors x 4.2 m from OpenStreetMap or counted on photos
CB=Polygon(CAMPUS)
def mine(id,t,g): return (id in LOOK or (CB.contains(g.centroid) and g.area>260 and t.get('building') in('university','school','dormitory','yes','parking','hotel','public','church','office','commercial','retail','residential','apartments')))
def red(rgb):
    """share of red tile in the photo of a roof"""
    v=rgb.astype(float);s=v.sum(1)+1;return float(((v[:,0]/s>.395)&(v[:,0]-v[:,2]>28)).mean())
def rim(g):
    """share of red tile in a band 1-4.5 m inside the roof edge: most campus roofs are a tile skirt round a flat middle"""
    import ground as GR
    if g.area<90: return 0.
    b=g.bounds;s=max(b[2]-b[0],b[3]-b[1])+2;p,e,n=GR.photo(b[0]-1,b[1]-1,240,s);r=contains_xy(g.buffer(-.8).difference(g.buffer(-4.5)),e.ravel(),n.ravel()).reshape(e.shape);q=p[r].astype(float)
    return 0. if len(q)<20 else float(((q[:,0]-q[:,2]>15)&(q[:,0]-q[:,1]>11)&(q[:,0]/np.maximum(q[:,2],1)>1.15)).mean())
def look(id,t,g,tile,yr=None):
    if id in LOOK: return dict(LOOK[id])
    r=np.random.default_rng(id%99991);k=t.get('building');n=t.get('name','');nm={'name':n.split('(')[0].strip().upper()} if n and len(n)<44 and g.area>500 else {}
    if k=='parking' or 'Garage' in n: return garage()
    b=str(r.choice(['brk_red','brk_red','brk_dark','brk_brown']))
    if tile: return {**classic(b,float(r.uniform(3.,3.6)),float(r.uniform(1.4,1.9)),[(0,1),(0,0),(3,1)][int(r.integers(3))]),**nm}
    if k in('dormitory','apartments','residential'): return {**mid(b),**nm}
    return {**(modern(b) if r.random()<.45 else mid(b)),**nm}
def masses(g,top,y0,id=0):
    """split an outline into blocks of one height each: [(polygon, edge height, middle height, spread)], heights above y0"""
    R=g.minimum_rotated_rectangle;c=np.array(R.exterior.coords);e=c[1]-c[0];th=np.degrees(np.arctan2(e[1],e[0]));o=g.centroid;q=rotate(g,-th,origin=o);b=q.bounds;st=.5;nx,ny=int((b[2]-b[0])/st)+3,int((b[3]-b[1])/st)+3;xs=b[0]-st+np.arange(nx)*st+st/2;ys=b[1]-st+np.arange(ny)*st+st/2;XX,YY=np.meshgrid(xs,ys)
    a=np.radians(th);ox,oy=o.x,o.y;X=ox+(XX-ox)*np.cos(a)-(YY-oy)*np.sin(a);Y=oy+(XX-ox)*np.sin(a)+(YY-oy)*np.cos(a);i=((X-X0)/.5).astype(int);j=((Y-Y0)/.5).astype(int);ok=(i>=0)&(j>=0)&(i<top.shape[1])&(j<top.shape[0]);H=np.full(X.shape,np.nan);H[ok]=top[j[ok],i[ok]]-y0;m=contains_xy(q,XX.ravel(),YY.ravel()).reshape(X.shape);H[~m]=np.nan
    v=H[np.isfinite(H)&(H>1.8)]
    if len(v)<40: return None
    H=np.where(np.isfinite(H)&(H>1.5),H,np.nan);F=np.where(np.isfinite(H),H,np.median(v));F=median_filter(F,9);hist,ed=np.histogram(F[m],np.arange(0,70,.5));s=np.convolve(hist,[1,2,3,2,1],'same')/9.;pk=[k for k in range(1,len(s)-1) if s[k]>=s[k-1] and s[k]>s[k+1] and s[max(k-3,0):k+4].sum()>.10*m.sum()];pk.sort(key=lambda k:-s[k]);P=[]
    for k in pk:
        if all(abs(ed[k]-z)>=3.2 for z in P): P.append(ed[k]+.25)
    if not P: P=[float(np.median(v))]
    P=np.array(P[:5]);L=np.abs(F[...,None]-P).argmin(-1);out=[];done=np.zeros(m.shape,bool);n0=13
    if len(P)>1:
        for k in np.argsort(-P)[:-1]:                                                       # tall blocks first; what is left over belongs to the lowest
            z=binary_opening((L==k)&m&~done,np.ones((9,9)));l,n=label(z)
            for w in range(1,n+1):
                y=l==w
                if y.sum()*.25<60: continue
                cells=[box(xs[a0]-.26,ys[r]-.26,xs[b0]+.26,ys[r]+.26) for r in np.flatnonzero(y.any(1)) for a0,b0 in runs(y[r])];p=unary_union(cells).buffer(1.2,join_style='mitre').buffer(-1.2,join_style='mitre').simplify(1.1).intersection(q)
                p=max(getattr(p,'geoms',[p]),key=lambda s:s.area)
                if p.geom_type!='Polygon' or p.area<60: continue
                p=Polygon(p.exterior);out.append((rotate(p,th,origin=o),float(np.nanpercentile(F[y],50)),F[y]));done|=y
        rest=m&~done
    else: rest=m
    lv=LEVEL.get(id)
    if lv: return [(g,lv,lv-1.5)]
    low=float(np.median(F[rest])) if rest.sum()>80 else float(P.min());ring=contains_xy(q.buffer(-1.),XX.ravel(),YY.ravel()).reshape(X.shape)&~contains_xy(q.buffer(-2.6),XX.ravel(),YY.ravel()).reshape(X.shape)&rest&np.isfinite(H);eave=float(np.median(H[ring])) if ring.sum()>20 else low
    return [(g,low,eave)]+[(p,h,None) for p,h,_ in out]
def runs(a): d=np.flatnonzero(np.diff(np.r_[0,a.astype(int),0]));return [(i,j-1) for i,j in zip(d[::2],d[1::2])]
def hiproof(face,g,ye,mat,slope=.55,cap=7.,over=.55,flat='gravel',step=2.2):
    """tile roof over any outline: rises from the eaves inwards; wide buildings get a flat middle. Returns the ridge height"""
    from scipy.spatial import Delaunay
    o=g.buffer(over,join_style='mitre').simplify(.05);o=max(getattr(o,'geoms',[o]),key=lambda q:q.area);rin=0.
    for d in np.arange(.5,40,.5):
        if o.buffer(-d).is_empty: break
        rin=d
    cap=min(cap,rin);P=[];D=sorted({0.,*np.arange(1.6,cap-.5,1.8),cap-.05 if cap<rin else max(cap-.1,.3)})
    for d in D:
        z=o.buffer(-d,join_style='mitre') if d else o
        for p in getattr(z,'geoms',[z]):
            if p.is_empty: continue
            for r in [p.exterior,*p.interiors]: c=np.array(r.coords)[:-1];P+=[(*q,d) for q in c];l=r.length;n=int(l/step);P+=[(*r.interpolate(l*k/n).coords[0],d) for k in range(n)] if n>2 else []
    P=np.array(P);_,u=np.unique(np.round(P[:,:2],2),axis=0,return_index=True);P=P[u];t=Delaunay(P[:,:2]).simplices;ce=P[t][:,:,:2].mean(1);t=t[contains_xy(o.buffer(.02),ce[:,0],ce[:,1])];y=ye-slope*over+P[:,2]*slope;ctr=o.centroid;at=np.array([ctr.x,ye,-ctr.y])
    for a in t:
        V=np.column_stack([P[a,0],y[a],-P[a,1]]);top_=(P[a,2]>=cap-.11).all() and cap<rin-.6;n=np.cross(V[1]-V[0],V[2]-V[0])
        if abs(n[1])<1e-4: continue
        face(flat if top_ else mat,V.tolist(),[0,1,0],at=at)
    c=np.array(o.exterior.coords);c=c if o.exterior.is_ccw else c[::-1]
    for a,b in zip(c[:-1],c[1:]):
        d=b-a;l=np.linalg.norm(d)
        if l<.05: continue
        n=[d[1]/l,0,d[0]/l];y0=ye-slope*over;face('st_lime',[[a[0],y0-.28,-a[1]],[b[0],y0-.28,-b[1]],[b[0],y0+.02,-b[1]],[a[0],y0+.02,-a[1]]],n,at=at)
    return ye+cap*slope
