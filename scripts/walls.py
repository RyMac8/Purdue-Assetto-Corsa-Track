"""Continuous walls along both sides of the lap, as on a street circuit. Used by 13_layouts.py (lap layout only).

The distance from the lap line to the curb is measured every metre on both sides. Side streets, lots and driveways are narrower than
MOUTH, so an opening filter runs the wall straight across them. Round the outside of the turns the wall keeps the room of the corner
barriers (RUNOFF in 13_layouts.py); everywhere else it stands GAP behind the curb."""
from common import *
import pickle
from shapely import contains_xy,prepare
from shapely.geometry import LineString,Point,Polygon
from shapely.ops import unary_union
from scipy.ndimage import grey_opening,grey_closing,gaussian_filter1d
GAP=.85                                                                           # curb to the middle of the wall; 0.6 m thick, it swallows the signs that stand 0.6 to 0.9 m behind the curb
HALF=.3
MOUTH=31                                                                          # widest street mouth to run straight across, metres
CLOSE,OPEN=1/10,1/3                                                               # how fast a wall may come towards the road, and leave it, in the direction of travel
TRENCH=1.35                                                                       # a retaining wall this high right beside the curb does the job itself
def soft(P,k=8):
    """the lap line with its corners rounded, so that a ray to each side hits the wall once"""
    w=np.ones(2*k+1)/(2*k+1);f=lambda q:np.convolve(np.r_[q[-k:],q,q[:k]],w,'valid');return np.column_stack([f(f(P[:,j])) for j in(0,1)])
class Sides:
    def __init__(q,P,road,S):
        q.Q=soft(np.asarray(P));q.n=len(q.Q);f=np.roll(q.Q,-2,0)-np.roll(q.Q,2,0);q.f=f/np.linalg.norm(f,axis=1)[:,None];q.r=np.column_stack([q.f[:,1],-q.f[:,0]]);q.S=S;q.road=road;prepare(road);q.w={}
        D=np.arange(0,34,.05)
        for k in(-1,1):
            X=q.Q[:,None]+(q.r*k)[:,None]*D[None,:,None];I=contains_xy(road,X[...,0].ravel(),X[...,1].ravel()).reshape(q.n,-1);q.w[k]=np.where(I.all(1),34.,D[(~I).argmax(1)])
    def pt(q,i,k,b): return q.Q[i%q.n]+q.r[i%q.n]*k*b
    def hit(q,k,idx,lines):
        """how far the ray to side k goes before it meets one of the lines"""
        g=unary_union(lines);o=np.full(q.n,np.nan)
        for i in idx:
            x=LineString([q.Q[i%q.n],q.pt(i,k,34.)]).intersection(g)
            if not x.is_empty: o[i%q.n]=x.distance(Point(*q.Q[i%q.n]))
        return o
def fill(v,idx):
    """straight line across the gaps inside a run of indices"""
    a=v[idx];ok=np.isfinite(a)
    if ok.any(): m=np.where(ok)[0];j=np.arange(m[0],m[-1]+1);a[j]=np.interp(j,m,a[ok]);v[idx]=a
    return v
def funnel(b,zone,k):
    """never closer than the neighbours allow: the wall comes in no faster than CLOSE and leaves no faster than OPEN. Corner zones keep their own shape"""
    n=len(b);o=b.copy()
    for _ in range(2):
        for i in range(n):                                                        # leaving the road: limited by what came before
            j=(i+1)%n
            if not zone[j]: o[j]=min(o[j],o[i]+OPEN)
        for i in range(n-1,-1,-1):                                                # coming in: start early enough
            j=(i+1)%n
            if not zone[i]: o[i]=min(o[i],o[j]+CLOSE)
    return o
def distances(q,k,CO,CB,things,joins=(),log=None):
    """distance of the wall's middle from the lap line on side k for every metre of the lap. joins: (from, distance there, to) = a straight run from another wall"""
    n=q.n;w=q.w[k];b=grey_opening(w,size=MOUTH,mode='wrap');turning=np.zeros(n,bool)
    for c in CO: turning[np.arange(c['start']-12,c['end']+13)%n]=True
    b=np.where(turning,b,grey_closing(b,size=MOUTH,mode='wrap'))+GAP;b=gaussian_filter1d(b,2.,mode='wrap');zone=np.zeros(n,bool);red=np.zeros(n,bool)      # a short bump in the curb does not bend the wall, the inside of a turn does
    for c,lines in zip(CO,CB):
        if (1 if c['turn']>0 else -1)!=k or not lines: continue
        idx=np.arange(c['start']-24,c['end']+36)%n;h=q.hit(k,idx,lines);h=fill(h,idx);ok=idx[np.isfinite(h[idx])]
        if not len(ok): continue
        b[ok]=h[ok];zone[ok]=True;red[ok]=True
        for e,step in((ok[0],-1),(ok[-1],1)):                                     # run out to the normal distance at either end
            v=b[e]
            for m in range(1,60):
                i=(e+step*m)%n;t=v-m*CLOSE
                if zone[i] or t<=b[i]: break
                b[i]=t
    for i0,v0,i1 in joins: b[np.arange(i0,i1+1)%n]=np.linspace(v0,b[i1%n],i1-i0+1)
    lim=np.full(n,99.);near_=[]
    for x,y_,rad,hard in things:                                                  # posts, trees, columns and houses stay behind the wall or inside it
        d=(np.array([x,y_])-q.Q);a=(d*q.f).sum(1);l=(d*q.r).sum(1)*k;i=int(np.hypot(*d.T).argmin());c=[j%n for j in range(i-25,i+26) if abs(a[j%n])<1.2 and 0<l[j%n]<34]
        if not c: continue
        i=min(c,key=lambda j:l[j]);m=l[i]-rad+HALF-.03                             # the wall's face is flush with the front of the thing
        if l[i]-rad<w[i]-.35 or m>=b[i]: continue                                 # stands in the road itself, or is behind the wall anyway
        near_.append((x,y_,rad,i,float(l[i]-w[i])));flat,sl=(1,1/4) if zone[i] else (7,CLOSE)     # in a corner a small dent, on a straight a long gentle one
        for u in range(-60,61):
            j=(i+u)%n
            if zone[j]==zone[i] or not zone[j]: lim[j]=min(lim[j],m+max(0,abs(u)-flat)*sl)
            else: lim[j]=min(lim[j],m+max(0,abs(u)-2)/4)                          # just before a corner: flush past the thing, then ease back into the corner's room
    pulled=np.where(lim<b-.05)[0];b=np.minimum(b,lim);b=funnel(b,zone,k)
    for _ in range(2):                                                            # a corner zone meets the straight without a step
        for i in range(n): j=(i+1)%n;b[j]=min(b[j],b[i]+(1/4 if zone[j] else OPEN)) if not(zone[i] and zone[j]) else b[j]
        for i in range(n-1,-1,-1): j=(i+1)%n;b[i]=min(b[i],b[j]+(1/4 if zone[i] else CLOSE)) if not(zone[i] and zone[j]) else b[i]
    s3,s1=gaussian_filter1d(b,3.,mode='wrap'),gaussian_filter1d(b,.8,mode='wrap');z=gaussian_filter1d(zone.astype(float),3.,mode='wrap');b=np.minimum(s3*(1-z)+s1*z,lim+.02)
    if log is not None: log.append((k,len(pulled),near_))
    return b,red
def trench(q,k,i0,i1):
    """first and last metre between i0 and i1 where a retaining wall stands right beside the curb"""
    d=q.S(q.Q+q.r*k*(q.w[k]+.6)[:,None])-q.S(q.Q+q.r*k*(q.w[k]-.3)[:,None]);v=[i for i in range(i0,i1) if d[i%q.n]>TRENCH];return v[0],v[-1]
def polyline(q,k,b,i0,i1):
    """the wall from lap metre i0 to i1 (i1 may run past the start line), points about a metre apart, smoothed across the corners"""
    v=np.array([q.pt(i,k,b[i%q.n]) for i in range(i0,i1+1)]);l=LineString(v)
    if not l.is_simple: l=unloop(l)
    m=int(l.length)+1;v=np.array([l.interpolate(x).coords[0] for x in np.linspace(0,l.length,m)]);w=np.column_stack([gaussian_filter1d(v[:,j],1.6,mode='nearest') for j in(0,1)]);w[0],w[-1]=v[0],v[-1];return LineString(w)
def unloop(l):
    """cut out the small loops where rays cross on the inside of a tight corner"""
    c=list(l.coords);i=0;out=[c[0]]
    while i<len(c)-1:
        s=LineString([c[i],c[i+1]]);best=None
        for j in range(min(i+40,len(c)-2),i+1,-1):
            x=s.intersection(LineString([c[j],c[j+1]]))
            if not x.is_empty and x.geom_type=='Point': best=(j,x.coords[0]);break
        if best: out.append(best[1]);i=best[0]+1;out.append(c[i])
        else: i+=1;out.append(c[i])
    return LineString(out)
def things():
    """solid things beside the streets: x, y, radius as the game has them"""
    o=[(x,y_,max(r,.14),True) for x,y_,_,r in pickle.load(open('data/trunks.pkl','rb'))]+[(x,y_,r,True) for x,y_,_,r in pickle.load(open('data/posts.pkl','rb')) if r>.06]+[(c[0],c[1],.62,True) for c in json.load(open('data/columns.json'))]
    for h in pickle.load(open('data/houses.pkl','rb'))['polys']:
        h=h if hasattr(h,'geom_type') else Polygon(h);o+=[(*c,.25,True) for c in h.exterior.segmentize(1.).coords]
    return o
