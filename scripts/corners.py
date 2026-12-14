"""Where the lap turns, and how fast a quick car arrives there. Used for the corner barriers and the brake boards of the lap layout."""
from common import *
from shapely.geometry import LineString,Point
G=9.81
def profile(pts,S0,win=9.,lat=1.05,brk=.95,top=62.):
    """(s from the start line, x/y, heading, curve per metre, speed) every metre; speed = what grip, braking and a ~300 hp car allow"""
    L=LineString(np.vstack([pts,pts[:1]]));n=int(L.length);s=np.arange(n)*L.length/n;P=np.array([L.interpolate((S0+v)%L.length).coords[0] for v in s])
    k=int(win);w=np.ones(2*k+1)/(2*k+1);f=lambda q:np.convolve(np.r_[q[-k:],q,q[:k]],w,'valid');Q=np.column_stack([f(f(P[:,0])),f(f(P[:,1]))])   # the line a car takes: corners rounded off
    d=np.roll(Q,-1,0)-Q;h=np.unwrap(np.arctan2(d[:,1],d[:,0]));c=np.diff(np.r_[h,h[0]+round((h[-1]-h[0])/(2*np.pi))*2*np.pi]);c=f(c)
    v=np.minimum(np.sqrt(lat*G/np.maximum(np.abs(c),1e-4)),top)
    for _ in range(2):
        for i in range(n): a=min(.75*G,170/max(v[i-1],5))-.0004*v[i-1]**2;v[i]=min(v[i],np.sqrt(v[i-1]**2+2*max(a,0)))
        for i in range(n-1,-1,-1): j=(i+1)%n;v[i]=min(v[i],np.sqrt(v[j]**2+2*brk*G*1.))
    return s,P,h,c,v
def corners(s,P,h,c,v,least=24):
    """runs of one-way turning that add up to at least `least` degrees"""
    n=len(s);on=np.abs(c)>1/95;r=[];i=0
    while i<n:
        if on[i]:
            j=i
            while j+1<n and on[j+1] and np.sign(c[j+1])==np.sign(c[i]): j+=1
            r.append([i,j]);i=j+1
        else: i+=1
    m=[]
    for a,b in r:                                                                  # two close bends the same way are one corner
        if m and a-m[-1][1]<12 and np.sign(c[a])==np.sign(c[m[-1][1]]): m[-1][1]=b
        else: m.append([a,b])
    o=[]
    for a,b in m:
        t=np.degrees(c[a:b+1].sum())
        if abs(t)<least: continue
        ap=a+int(np.argmin(v[a:b+1]));z=a;
        while z>0 and v[z-1]>v[z]: z-=1                                            # back to where braking starts
        o.append(dict(start=a,apex=ap,end=b,turn=float(t),slow=float(v[ap]*3.6),fast=float(v[z]*3.6),brake=int(ap-z)))
    return o
def lap():
    D=json.load(open('data/lap.json'));pts=np.array(D['points']);S0=LineString(np.vstack([pts,pts[:1]])).project(Point(175,-84));return profile(pts,S0)
if __name__=='__main__':
    r=lap();print('lap time of this estimate %.0f s, top %.0f km/h'%((1/r[4]).sum(),r[4].max()*3.6))
    for i,q in enumerate(corners(*r)): print(i+1,'at %d-%d m'%(q['start'],q['end']),np.round(r[1][q['apex']]),'turns %.0f deg %s'%(abs(q['turn']),'left' if q['turn']>0 else 'right'),'| %.0f -> %.0f km/h, brakes over %d m'%(q['fast'],q['slow'],q['brake']))
