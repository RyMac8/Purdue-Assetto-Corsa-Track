"""Pit lane of the lap layout (owner's request, 17 Dec 2026: grid and pit boxes for at least 10 cars, AI racing).
The pit lane is the empty southbound half of River Road beside the start straight. It is a dead end that the lap's left wall
already keeps apart from the straight. The start line does not move.
 - entry: the paved gap in the grass median about 95 m before the start line; the lap's left wall opens there. Owner's request
   (17 Dec, later): wider. The grass island with its curb and two trees at the south end of the gap is paved (lap only, in
   13b_lapcut.py) and the wall opens from t=12 (clear of the bridge columns) to t=30; the wall after the opening starts with an
   8 m taper (0.8 m), so its end does not face the cars square on
 - exit: north of the median tip the lap's left wall runs diagonally across the road; that diagonal opens, and pit cars
   merge onto the lap 30 to 55 m after the start line
 - a new concrete wall along the outer (west) edge of the pit lane, from the closure of the median crossing at turn 7
   to where the lap's left wall meets that edge again
 - pit boxes in a row along the outer wall; the pit lane's own driving lane next to them
Positions in metres (east, north). t = metres along the pit lane's axis from its south end, o = metres across, + to the west."""
import numpy as np
from shapely.geometry import LineString,Point,Polygon
from shapely.ops import substring
A=np.array([112.,-188.]);B=np.array([168.,-55.])                  # axis of the pit lane, south to north
U=(B-A)/np.linalg.norm(B-A);N=np.array([-U[1],U[0]])
ENTRY=(12.,30.)           # t: the opening in the lap's left wall (was 22.5-30, the gap in the median)
ISLAND=(21.3,-3.8)        # t,o: a point on the grass island at the entry, paved for the lap
TAPER=(8.,.8)             # the wall after the opening: first 8 m angled 0.8 m towards the pit lane
EXIT=(150.,175.)          # t: the diagonal of the lap's left wall north of the median tip
BOX0,BOXSTEP,NBOX=46.,8.,12
LANE=0.                   # o of the pit lane's driving lane
SPEED=60/3.6              # pit lane speed of the AI, m/s
def at(t,o): return A+U*t+N*o
def tof(p): d=np.asarray(p,float)-A;return float(d@U),float(d@N)
def edge(road,t):
    """o of the outer road edge of the pit lane at t"""
    p=at(t,1.);x=LineString([p,at(t,16.)]).intersection(road);g=[q for q in getattr(x,'geoms',[x]) if not q.is_empty and q.distance(Point(p))<1e-6]
    return 1.+g[0].length if g else None
def outer(road,v_end):
    """the outer wall's centre line: 0.3 m beyond the road edge (the face of the blocks on the edge), from the west end of the
    turn-7 closure (v_end) north to t=178"""
    ts=np.arange(-6.,178.1,2.);e=np.array([edge(road,t) for t in ts],float);ok=np.isfinite(e);e=np.interp(ts,ts[ok],e[ok])
    e=np.convolve(np.r_[e[:2],e,e[-2:]],np.ones(5)/5,'valid')
    return LineString([tuple(v_end)]+[tuple(at(t,o+.3)) for t,o in zip(ts,e) if tof(at(t,o+.3))[0]>tof(v_end)[0]+1.])
def zone(t0,t1,o0=-9.,o1=9.): return Polygon([at(t0,o0),at(t1,o0),at(t1,o1),at(t0,o1)])
def open_wall(l,red,zones):
    """the wall (l, red per metre) without the parts inside the zones: list of (piece, red)"""
    out=[];g=l
    for z in zones: g=g.difference(z)
    for q in getattr(g,'geoms',[g]):
        if q.is_empty or q.length<1.: continue
        a=l.project(Point(q.coords[0]));out.append((q,red if isinstance(red,bool) else red[int(a):int(a)+int(np.ceil(q.length))+1]))
    return out
def walls(SIDE,road,v_end):
    """SIDE: the lap's side walls [(line, red)]; the left wall of the start straight is the one that passes the pit lane"""
    k=min(range(len(SIDE)),key=lambda i:SIDE[i][0].distance(Point(at(90,-5.8))));l,red=SIDE[k]
    pieces=open_wall(l,red,[zone(*ENTRY),zone(*EXIT)]);ow=outer(road,v_end)
    k2=min(range(len(pieces)),key=lambda i:min(Point(pieces[i][0].coords[e]).distance(Point(at(ENTRY[1],-5.8))) for e in(0,-1)))
    q,rq=pieces[k2];c=list(q.coords)
    if tof(c[0])[0]>tof(c[-1])[0]: c=c[::-1]
    t0=tof(c[0])[0];keep=[x for x in c if tof(x)[0]>=t0+TAPER[0]];nose=at(t0,tof(c[0])[1]+TAPER[1])          # angled start
    nq=LineString([tuple(nose)]+keep);nr=rq if isinstance(rq,bool) else np.r_[rq,np.full(max(0,int(np.ceil(nq.length))+1-len(rq)),rq[-1] if len(rq) else 0)][:int(np.ceil(nq.length))+1]
    pieces[k2]=(nq,nr)
    end=l.interpolate(l.project(Point(ow.coords[-1])));ow=LineString(list(ow.coords)+[end.coords[0]])
    return SIDE[:k]+pieces+SIDE[k+1:]+[(ow,False)],ow,l
def pocket(left,ow):
    """the pit lane's area, kept out of the racing line: between the lap's original left wall and the outer wall"""
    a=substring(left,left.project(Point(at(-12,0))),left.project(Point(ow.coords[-1])))
    return Polygon(list(a.coords)+list(ow.coords)[::-1]).buffer(0)
def boxes(road):
    """pit boxes: (point, forward); car centre 2.3 m in from the outer road edge"""
    return [(at(t,edge(road,t)-2.3),U.copy()) for t in BOX0+BOXSTEP*np.arange(NBOX)]
def path(line,ss,road):
    """pit lane spline: from the racing line about 200 m before the entry, through the gap, past the boxes, out over the
    opened diagonal, back onto the racing line. line: (n,2) racing line from the start line on; ss: its metres"""
    n=len(line);L=ss[-1]+np.hypot(*(line[0]-line[-1]))
    tA=[tof(p)[0] for p in line];i_in=int(np.argmin(np.abs(np.array(tA)-(-127.5))+np.where(ss>L/2,0,1e6)))      # on the straight, before the entry
    i_out=int(np.argmin(np.abs(ss-100.)))                                                                               # 100 m after the start line
    ctrl=[line[(i_in-6+j)%n] for j in range(0,7,3)]
    ctrl+=[at(-3.5,-9.),at(4.,-8.9),at(10.,-8.7),at(14.,-8.),at(18.,-6.2),at(22.,-4.),at(26.,-2.),at(30.,-.7),at(35.,-.1),at(40.,LANE)]   # a long diagonal through the wide opening
    ctrl+=[at(t,LANE) for t in np.arange(50.,EXIT[0]-4,10.)]+[at(EXIT[0]+2,LANE-1.),at(EXIT[0]+12,LANE-4.)]
    ctrl+=[line[(i_out+j)%n] for j in range(0,9,4)]
    from scipy.interpolate import splprep,splev
    c=np.array(ctrl);d=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))];tck,_=splprep([c[:,0],c[:,1]],u=d/d[-1],s=len(c)*.004,k=3)
    q=np.column_stack(splev(np.linspace(0,1,4000),tck));l=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];m=int(l[-1]/1.5)
    t=np.linspace(0,l[-1],m+1);P=np.column_stack([np.interp(t,l,q[:,0]),np.interp(t,l,q[:,1])])
    return P,i_in,i_out
