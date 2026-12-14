"""Drive a virtual wheel down every street and the lap, 0.25 m at a time, and report steps, holes and kinks in the collision surface."""
from common import *
import sys;sys.path.insert(0,'scripts');import kn5
from scipy.spatial import cKDTree
from shapely.geometry import Polygon,LineString
F=sys.argv[1];k=kn5.read(f'{F}/{os.path.basename(F)}.kn5');raw=k['raw'];T=[];K=[]
for n in k['nodes']:
    if n['cls']==2 and n['name'].startswith(('1ROAD','1GRASS','1PAVED')):
        v=np.frombuffer(raw,'<f4',n['nv']*11,n['v']).reshape(-1,11)[:,:3].astype(float);t=np.frombuffer(raw,'<u2',n['ni'],n['i']).reshape(-1,3).astype(int);T.append(v[t]);K+=[n['name'][1:5]+('b' if 'bridge' in n['name'] else '')]*len(t)
T=np.concatenate(T);K=np.array(K);C=cKDTree(np.column_stack([T[:,:,0].mean(1),T[:,:,2].mean(1)]))
A,B,D=T[:,0],T[:,1],T[:,2];det=(B[:,2]-D[:,2])*(A[:,0]-D[:,0])+(D[:,0]-B[:,0])*(A[:,2]-D[:,2])
def trace(p,h0=None):
    """heights along points p (e,n); stays on the surface nearest the previous height, like a wheel"""
    q=np.column_stack([p[:,0],-p[:,1]]);_,I=C.query(q,k=160);H=[];S=[];h=h0
    for (x,z),i in zip(q,I):
        a=((B[i,2]-D[i,2])*(x-D[i,0])+(D[i,0]-B[i,0])*(z-D[i,2]))/det[i];b=((D[i,2]-A[i,2])*(x-D[i,0])+(A[i,0]-D[i,0])*(z-D[i,2]))/det[i];c=1-a-b
        m=(a>-1e-3)&(b>-1e-3)&(c>-1e-3)
        if not m.any(): H.append(np.nan);S.append('hole');continue
        y=(a*A[i,1]+b*B[i,1]+c*D[i,1])[m];s=K[i][m];j=int(np.argmin(np.abs(y-h))) if h is not None else int(np.argmax(y));h=y[j];H.append(h);S.append(s[j])
    return np.array(H),np.array(S)
bp=Polygon(BND).buffer(-2);rows=[];tot=0
def test(name,pts):
    global tot
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    if d[-1]<3: return
    s=np.arange(0,d[-1],.25);p=np.column_stack([np.interp(s,d,pts[:,0]),np.interp(s,d,pts[:,1])]);H,S=trace(p);tot+=d[-1]
    if np.isnan(H).any(): rows.append((9,name,'hole',int(np.isnan(H).sum()),*np.round(p[np.isnan(H)][0])))
    H=np.interp(s,s[~np.isnan(H)],H[~np.isnan(H)]);dz=np.abs(np.diff(H))
    if dz.max()>.07: i=dz.argmax();rows.append((dz.max(),name,'step %.0f cm in 25 cm'%(dz.max()*100),S[i]+'>'+S[i+1],*np.round(p[i])))
    if len(H)>16:
        g1=(H[8:]-H[:-8])/2;kk=np.abs(g1[8:]-g1[:-8]) if len(g1)>8 else np.zeros(1)
        if kk.max()>.12: i=kk.argmax()+8;rows.append((kk.max(),name,'kink %.0f%% grade change in 2 m'%(kk.max()*100),S[i],*np.round(p[i])))
    off=np.mean(np.char.startswith(S.astype(str),'GRAS'))
    if off>.03: rows.append((.01,name,'centre line off the road %.0f%%'%(off*100),'',*np.round(p[np.char.startswith(S.astype(str),'GRAS')][0])))
test('LAP',LOOP)
for w in ways():
    g=LineString(w['g']).intersection(bp)
    for l in getattr(g,'geoms',[g]):
        if l.geom_type=='LineString' and l.length>3: test(w['name']+' '+str(w['id']),np.array(l.coords))
print('tested %.1f km; %d findings'%(tot/1000,len(rows)))
for r in sorted(rows,reverse=True,key=lambda r:r[0])[:45]: print(*r[1:])
