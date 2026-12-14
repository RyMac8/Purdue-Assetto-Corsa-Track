"""Can the lap be cheated? Finds the shortest way through the timing lines in order on every open street, either direction, U-turns allowed."""
from common import *
import sys,heapq;sys.path.insert(0,'scripts')
from shapely.geometry import LineString,Point
D=json.load(open('data/lap.json'));PT=np.array(D['points']);L=LineString(np.vstack([PT,PT[:1]]));LEN=L.length;ON={i for i,_ in D['ways']};mark=lambda q:L.project(Point(*q));S0=mark((175,-84))
def graph(closed=()):
    N={};G={}
    for w in ways():
        for a,b,p,q in zip(w['nodes'][:-1],w['nodes'][1:],w['g'][:-1],w['g'][1:]):
            N[a],N[b]=np.array(p),np.array(q);l=float(np.hypot(*(N[b]-N[a])));e=frozenset((a,b))
            if e in closed: continue
            G.setdefault(a,[]).append((b,l,w));G.setdefault(b,[]).append((a,l,w))
    return N,G
def nodeat(N,G,s):
    """route node closest to lap distance s"""
    p=np.array(L.interpolate((S0+s)%LEN).coords[0]);R=[n for n in G if any(w['id'] in ON for _,_,w in G[n])];return min(R,key=lambda n:np.hypot(*(N[n]-p)))
def short(G,a,b):
    d={a:0.};pr={};h=[(0.,a)]
    while h:
        c,n=heapq.heappop(h)
        if n==b: break
        if c>d[n]: continue
        for m,l,w in G.get(n,[]):
            if c+l<d.get(m,1e18): d[m]=c+l;pr[m]=(n,w);heapq.heappush(h,(c+l,m))
    p=[];n=b
    while n!=a and n in pr: p.append((pr[n][0],n,pr[n][1]));n=pr[n][0]
    return d.get(b,1e18),p[::-1]
def best(G,N,s1,s2):
    n=[nodeat(N,G,s) for s in(0,s1,s2)];r=[short(G,n[i],n[(i+1)%3]) for i in range(3)];return sum(q[0] for q in r),r
if __name__=='__main__':
    N,G=graph();route={frozenset((a,b)) for w in ways() for a,b in zip(w['nodes'][:-1],w['nodes'][1:]) if w['id'] in ON};allof={frozenset((a,m)) for a in G for m,_,w in G[a]}-route
    Nc,Gc=graph(allof);R=[]
    for s1 in range(700,2000,25):
        for s2 in range(2900,4000,25): R.append((best(Gc,Nc,s1,s2)[0],s1,s2))
    R.sort(reverse=True);print('lap',round(LEN),'| with every side street shut, best lines:',[(round(a),b,c) for a,b,c in R[:5]]);_,s1,s2=R[0]
    for g in(s1,s2): print('  line at',g,np.round(L.interpolate((S0+g)%LEN).coords[0]))
    closed=set()
    for k in range(60):
        N,G=graph(closed);t,r=best(G,N,s1,s2);used=[(w['name'],w['id'],a,b) for d,p in r for a,b,w in p if frozenset((a,b)) not in route];nm=[];[nm.append(u[0]) for u in used if not nm or nm[-1]!=u[0]];print(f'{k} shut: shortest {t:.0f} m ({t-LEN:+.0f})',[round(q[0]) for q in r],nm[:8])
        if not used or t>LEN-20: break
        u=used[0];closed.add(frozenset(u[2:4]));print('    shut',u[0],u[1],np.round(N[u[2]]),np.round(N[u[3]]))
