"""Can the lap be cheated? Shortest way for a car over every paved surface of the built track, from timing line to timing line, in either direction, with barriers, walls, houses, trees and posts solid.
cheat.py <track folder> <closures.json> [gap] [surfaces]    surfaces = ROAD or ROAD,PAVED (which ones count as track); gap = grass strip in metres a car may hop over without all wheels leaving the pavement"""
from common import *
import sys,pickle,warnings;sys.path.insert(0,'scripts');warnings.filterwarnings('ignore')
import kn5
from gl import heights
from shapely.geometry import LineString,Point,Polygon
from shapely.ops import unary_union
from shapely import contains_xy,prepare
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.ndimage import binary_dilation,binary_erosion
CAR=1.0                                                                           # half the width of a car
def run(folder,closures,gap=2.,keys=('1ROAD','1PAVED')):
    f=f'{folder}/west_lafayette.kn5';f=f if os.path.exists(f) else 'build/final/west_lafayette/west_lafayette.kn5'
    h=heights(f);ok=np.isfinite(heights(f,lambda n:n.startswith(tuple(keys))));k=4;H,W=h.shape[0]//k,h.shape[1]//k      # 1 m cells
    z=np.nanmedian(h[:H*k,:W*k].reshape(H,k,W,k).transpose(0,2,1,3).reshape(H,W,-1),2);m=ok[:H*k,:W*k].reshape(H,k,W,k).mean((1,3))>.5
    if gap: y_,x_=np.mgrid[-2:3,-2:3];r=gap/2;disc=np.hypot(*np.mgrid[-int(r+.9):int(r+.9)+1,-int(r+.9):int(r+.9)+1])<=r+.01;m=binary_erosion(binary_dilation(m,disc),disc)|m
    gx,gy=np.meshgrid(X0+np.arange(W)+.5,Y0+np.arange(H)+.5);cl=[LineString(c) for c in json.load(open(closures))];blk=np.zeros((H,W),bool)
    def cut(g):
        x0,y0,x1,y1=g.bounds;i0,i1,j0,j1=max(int(x0-X0)-1,0),min(int(x1-X0)+2,W),max(int(y0-Y0)-1,0),min(int(y1-Y0)+2,H)
        if i1>i0 and j1>j0: prepare(g);blk[j0:j1,i0:i1]|=contains_xy(g,gx[j0:j1,i0:i1],gy[j0:j1,i0:i1])
    for l in cl:
        for s in np.arange(0,l.length,40.): cut(__import__('shapely.ops',fromlist=['x']).substring(l,s,min(s+40.,l.length)).buffer(CAR+.3))
    for p in pickle.load(open('data/houses.pkl','rb'))['polys']: cut((p if hasattr(p,'geom_type') else Polygon(p)).buffer(CAR))
    for n in('trunks','posts'):
        for a,b,_,r in pickle.load(open(f'data/{n}.pkl','rb')): cut(Point(a,b).buffer(CAR+r))
    for c in json.load(open('data/columns.json')): cut(Point(c[0],c[1]).buffer(CAR+.5))
    m&=~blk&np.isfinite(z);ID=-np.ones((H,W),int);ID[m]=np.arange(m.sum());n=int(m.sum());A,B,C=[],[],[]
    for dj,di in((0,1),(1,0),(1,1),(1,-1),(1,2),(2,1),(1,-2),(2,-1)):
        a=ID[:H-dj,max(0,-di):W-max(0,di)];b=ID[dj:,max(0,di):W-max(0,-di)];za,zb=z[:H-dj,max(0,-di):W-max(0,di)],z[dj:,max(0,di):W-max(0,-di)];l=float(np.hypot(dj,di));q=(a>=0)&(b>=0)&(np.abs(za-zb)<.45*l);A.append(a[q]);B.append(b[q]);C.append(np.full(q.sum(),l))
    A,B,C=map(np.concatenate,(A,B,C));G={n_['name']:(n_['m'][12],-n_['m'][14]) for n_ in kn5.read(f'{folder}/lap.kn5')['nodes'] if n_['name'].startswith('AC_TIME')};xy=np.column_stack([gx[m],gy[m]]);gate=[]
    for i in range(3):
        g=LineString([G[f'AC_TIME_{i}_L'],G[f'AC_TIME_{i}_R']]);d=g.distance([Point(p) for p in []]) if False else None;x0,y0,x1,y1=g.buffer(2).bounds;k_=np.where((xy[:,0]>x0)&(xy[:,0]<x1)&(xy[:,1]>y0)&(xy[:,1]<y1))[0];gate.append(k_[[g.distance(Point(p))<.8 for p in xy[k_]]])
    cost=np.zeros(len(gate[0]));src=gate[0];legs=[]
    for i in(1,2,0):                                                               # an extra node feeds every cell of the line just crossed with the distance so far
        M=csr_matrix((np.r_[C,cost+1e-3],(np.r_[A,np.full(len(src),n)],np.r_[B,src])),shape=(n+1,n+1));M2=csr_matrix((C,(B,A)),shape=(n+1,n+1));d,pr=dijkstra(M+M2,directed=True,indices=n,return_predecessors=True);legs.append(pr);src=gate[i];cost=d[src]
    best=int(np.argmin(cost));L_=float(cost[best]);path=[];t=src[best]
    if np.isfinite(L_):
        for pr in legs[::-1]:
            q=[]
            while t!=n and t>=0: q.append(t);t=pr[t]
            path=q[::-1]+path;t=q[-1]
    return L_,xy[path],gate,xy
if __name__=='__main__':
    L_,P,*_=run(sys.argv[1],sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else 2.,['1'+k for k in (sys.argv[4] if len(sys.argv)>4 else 'ROAD,PAVED').split(',')]);D=json.load(open('data/lap.json'));Q=np.array(D['points']);LP=LineString(np.vstack([Q,Q[:1]]));S0=LP.project(Point(175,-84))
    if not len(P): print('no way round at all');sys.exit()
    from scipy.spatial import cKDTree
    T=cKDTree(Q);d=np.diff(P[::6],axis=0);q=P[::6][:-1];fw=np.roll(Q,-2,0)-np.roll(Q,2,0);s=[];last=0.                        # progress along the lap: nearest lap point travelled in the same direction
    for p,v in zip(q,d):
        c=[j for j in T.query_ball_point(p,16) if fw[j]@v>0];s.append(min(c,key=lambda j:np.hypot(*(Q[j]-p))) if c else None)
    off=sum(a is None for a in s);g=[None if a is None else round((a-S0)%len(Q)) for a in s];seen=np.zeros(len(Q)//50+1,bool)
    for a in g:
        if a is not None: seen[min(a//50,len(seen)-1)]=True
    print(f'shortest way through all three lines: {L_:.0f} m over paved ground (the lap line itself is {LP.length:.0f} m) | travelled along {seen.mean()*100:.0f}% of the lap in the right direction, {off/len(g)*100:.0f}% of the way is off the lap or against it')
    miss=[i*50 for i in range(len(seen)) if not seen[i]];print('   parts of the lap it skips (m after the start line):',miss or 'none');np.save('data/cheat_path.npy',P)
