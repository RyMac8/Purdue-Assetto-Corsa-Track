"""Is anything standing or hanging in the drivable part of the new roads? Samples every visible and solid piece above the road surface.
land_clear.py folder [height from, to]     folder = finished track folder; roads from data/expand/land/shapes.pkl (new land) and x/south"""
import sys,re,pickle,collections;sys.path.insert(0,'scripts')
import numpy as np,kn5,land_check as LC
from shapely import contains_xy,prepare
from shapely.ops import unary_union
O=sys.argv[1];lo,hi=(float(sys.argv[2]),float(sys.argv[3])) if len(sys.argv)>3 else (.25,3.4)
S=pickle.load(open('data/expand/land/shapes.pkl','rb'));mm=unary_union([S['U']['main'],S['U']['minor']]);RD=[('street',mm.buffer(-.45)),('drive or path',S['allr'].difference(mm.buffer(.5)).buffer(-.45)),('south',pickle.load(open('x/south/data/shapes.pkl','rb'))['road'].buffer(-.45))]
F=['town','buildings','south','bypass','country','freeroam'];G=[g for f in F if f!='buildings' for g in LC.tris([f'{O}/{f}.kn5'])[0]];A=np.vstack([a for a,_ in G]);tot=0
def sample(t,s=.7):
    """points on every triangle, closer than s"""
    e=np.linalg.norm(t-np.roll(t,1,1),axis=2).max(1);out=[]
    for n in(1,2,4,8,16,32):
        k=(e>s*n/2 if n>1 else e>0)&(e<=s*n if n<32 else True)
        if not k.any(): continue
        i,j=np.meshgrid(np.arange(n+1),np.arange(n+1));m=i+j<=n;u,v=i[m]/n,j[m]/n;q=t[k];out.append((q[:,None,0]*(1-u-v)[None,:,None]+q[:,None,1]*u[None,:,None]+q[:,None,2]*v[None,:,None]).reshape(-1,3))
    return np.vstack(out) if out else np.zeros((0,3))
for w,R in RD:
    prepare(R);x0,y0,x1,y1=[int(np.floor(v)) for v in R.bounds];nx,ny=x1-x0+2,y1-y0+2;C=collections.defaultdict(list);XX,YY=np.meshgrid(x0+np.arange(nx)+.5,y0+np.arange(ny)+.5);im=contains_xy(R.buffer(.7),XX.ravel(),YY.ravel());HT=np.full(nx*ny,np.nan,'f4');HT[im]=LC.drop(A,np.c_[XX.ravel()[im],YY.ravel()[im]])[0];HT=HT.reshape(ny,nx);cell=lambda x,y:(np.clip((y-y0).astype(int),0,ny-1),np.clip((x-x0).astype(int),0,nx-1));del XX,YY     # height of the road on a 1 m grid
    for f in F:
        k=kn5.read(f'{O}/{f}.kn5');raw=k['raw']
        for n in k['nodes']:
            if n['cls']!=2: continue
            nm=n['name'];solid=nm[:1]=='1'
            if solid and 'WALL' not in nm: continue
            if re.match('gfar|treefar2|treelod|town_far(?!_town)',nm): continue                          # only drawn far away
            cx,cy,r=n['sph'][0],-n['sph'][2],n['sph'][3]
            if cx+r<x0 or cx-r>x1 or cy+r<y0 or cy-r>y1: continue
            V=np.frombuffer(raw,'<f4',11*n['nv'],n['v']).reshape(-1,11)[:,:3].astype('f8');T=np.frombuffer(raw,'<u2',n['ni'],n['i']).reshape(-1,3);t=V[T];c=t.mean(1);rr=np.linalg.norm(t-c[:,None],axis=2).max(1)
            ii=cell(c[:,0],-c[:,2]);hh=HT[ii];near=np.where(rr>1.,True,np.isfinite(hh)&(t[:,:,1].min(1)<np.nan_to_num(hh,nan=-1e3)+hi+.4)&(t[:,:,1].max(1)>np.nan_to_num(hh,nan=1e3)+lo-.4));t=t[near]
            if not len(t): continue
            p=sample(t);ii=cell(p[:,0],-p[:,2]);h_=p[:,1]-HT[ii];p=p[np.isfinite(h_)&(h_>lo-.2)&(h_<hi+.2)];p=p[contains_xy(R,p[:,0],-p[:,2])] if len(p) else p
            if len(p): C[f+' '+re.sub(r'_-?m?\d.*$','',nm)+' / '+k['mats'][n['mat']][0]].append(p)
    for nm,L in sorted(C.items()):
        p=np.vstack(L);z=HT[cell(p[:,0],-p[:,2])];h=p[:,1]-z;m=(h>lo)&(h<hi)
        if m.any():
            q=p[m];g=np.unique(np.round(np.c_[q[:,0],-q[:,2]]/6).astype(int),axis=0);tot+=len(g);wide=re.match('tree|bush|town_far',nm);print(f'{w}: {nm}: {len(g)} spots, lowest {h[m].min():.2f} m, e.g.',(g[:: max(1,len(g)//6) if wide else 1]*6)[:None if not wide else 7].tolist())
print('TOTAL spots with something between %.2f and %.2f m over a road: %d'%(lo,hi,tot))
