"""Is the lap walled in without a gap? Floods the ground from the racing line at bumper height, stopped only by what is solid in the game.
05i_enclosed.py <track folder> [widest gap in metres that still counts as closed]"""
from common import *
import sys,pickle;sys.path.insert(0,'scripts');import kn5
from gl import Surf
from scipy.ndimage import label,distance_transform_edt
from scipy.spatial import cKDTree
F=sys.argv[1];GAPS=[float(v) for v in sys.argv[2:]] or [0.,.5,1.,1.5];S=Surf(np.load('data/surface.npy'));R=.2;W,H=int((X1-X0)/R),int((Y1-Y0)/R);B=np.zeros((H,W),bool)
rl=pickle.load(open('data/racing_line.pkl','rb'))['P'];P=np.array([(x,-z) for x,_,z in rl]);tr=cKDTree(P);T=[]
for f in('west_lafayette.kn5','lap.kn5'):
    k=kn5.read(f'{F}/{f}')
    for q in k['nodes']:
        if q['cls']!=2 or not q['name'].startswith('1WALL'): continue
        v=np.frombuffer(k['raw'],'<f4',q['nv']*11,q['v']).reshape(-1,11)[:,:3].astype(float);t=np.frombuffer(k['raw'],'<u2',q['ni'],q['i']).reshape(-1,3).astype(int);z=v[t];c=z.mean(1);T.append(z[tr.query(np.column_stack([c[:,0],-c[:,2]]))[0]<45])
T=np.vstack(T);print('solid triangles near the lap',len(T));st=.12
e=np.stack([np.linalg.norm(T[:,a]-T[:,b],axis=1) for a,b in((0,1),(1,2),(2,0))]).max(0);m=np.clip(np.ceil(e/st).astype(int),2,400)
for u in np.unique(m):
    Z=T[m==u];i,j=np.mgrid[0:u+1,0:u+1];o=i+j<=u;a,b=i[o]/u,j[o]/u
    for s in range(0,len(Z),max(1,int(4e6/len(a)))):
        z=Z[s:s+max(1,int(4e6/len(a)))];p=(z[:,None,0]*(1-a-b)[:,None]+z[:,None,1]*a[:,None]+z[:,None,2]*b[:,None]).reshape(-1,3)
        g=np.full(len(p),np.inf)
        for dx,dy in((0,0),(.7,0),(-.7,0),(0,.7),(0,-.7)): h=S(np.column_stack([p[:,0]+dx,-p[:,2]+dy]));g=np.fmin(g,h)                 # the lowest ground beside it: what a car stands on
        k_=(p[:,1]>g+.2)&(p[:,1]<g+.75);p=p[k_];x=((p[:,0]-X0)/R).astype(int);y=((-p[:,2]-Y0)/R).astype(int);o_=(x>=0)&(x<W)&(y>=0)&(y<H);B[y[o_],x[o_]]=True
np.save('data/solid_raster.npy',np.packbits(B))
def flood(B):
    """only the strip within 60 m of the line, in 8-bit and 32-bit numbers: small enough to run beside the game"""
    from scipy.ndimage import label,distance_transform_edt as edt
    from PIL import Image,ImageDraw
    lo=((P.min(0)-70-[X0,Y0])/R).astype(int);hi=((P.max(0)+70-[X0,Y0])/R).astype(int);B=B[lo[1]:hi[1],lo[0]:hi[0]];ij=((P-[X0,Y0])/R).astype(int)-lo
    line=Image.new('L',B.shape[::-1],1);ImageDraw.Draw(line).line([tuple(int(v) for v in q) for q in np.vstack([ij,ij[:1]])],0,1);near=(edt(np.asarray(line))*R).astype('f4');D=(edt(~B)*R).astype('f4')
    for gap in GAPS:
        L,n=label((D>max(gap/2,.01))&(near<60));v=L[ij[:,1],ij[:,0]];A=np.isin(L,np.unique(v[v>0]))
        print(f'gaps up to {gap} m count as closed: the line runs through {len(np.unique(v[v>0]))} area(s), {int((v==0).sum())} line points blocked | reachable {A.sum()*R*R:.0f} m2 | farthest from the line {near[A].max():.1f} m',flush=True)
        np.savez_compressed(f'data/reach_{gap}.npz',A=A,lo=lo)
flood(B)
