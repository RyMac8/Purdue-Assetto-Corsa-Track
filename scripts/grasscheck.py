"""Does grass lie on real pavement? Compares the built surfaces with the measured paved map and with a driven line."""
import sys;sys.path.insert(0,'scripts')
from common import *
import pickle,pave as PV
from shapely import contains_xy,prepare
from scipy.ndimage import label,distance_transform_edt as EDT
from PIL import Image
s=pickle.load(open('data/shapes.pkl','rb'));road=s['road'];prepare(road);Q=PV.Q;H,W=PV.paved().shape;x=X0+(np.arange(W)+.5)*Q;y=Y0+(np.arange(H)+.5)*Q
R=np.zeros((H,W),bool)
for p in getattr(road,'geoms',[road]):
    R|=PV.ras([np.array(p.exterior.coords)])&~PV.ras([np.array(r.coords) for r in p.interiors])
from scipy.ndimage import gaussian_filter as GF
P=GF(PV.paved(),1.2);A=PV.ras(PV.polys(s['area']));near=(EDT(~R)*Q<8)&A;bad=near&~R&(GF(PV.paved(),.6/Q)<=.5)&(P>.62);over=R&(P<.12)
print('within 8 m of a street: real pavement shown as grass %.0f m2 (of %.0f m2 paved verge)'%(bad.sum()*Q*Q,(near&~R&(P>.62)).sum()*Q*Q));print('road surface where the survey saw lawn: %.1f%% of road'%(over.sum()/R.sum()*100))
l,n=label(over);z=np.bincount(l.ravel());z[0]=0
from scipy.ndimage import center_of_mass as CM
for k in np.argsort(-z)[:14]: r,c=CM(l==k);print('   road on lawn? %.0f m2 at (%.0f,%.0f)'%(z[k]*Q*Q,x[int(c)],y[int(r)]))
for f in('data/drive2.npy','data/drive3.npy'):
    if not os.path.exists(f): continue
    d=np.load(f);e,nn=d[:,1],d[:,3];i=((nn-Y0)/Q).astype(int).clip(0,H-1);j=((e-X0)/Q).astype(int).clip(0,W-1);on=R[i,j];pv=GF(PV.paved(),1.2)[i,j]>.5;print(f,'line on street %.1f%%, on other pavement %.1f%%, on grass %.1f%%'%(on.mean()*100,(~on&pv).mean()*100,(~on&~pv).mean()*100))
    g=~on&~pv;l,n=label(g);z=np.bincount(l);z[0]=0
    for k in np.argsort(-z)[:8]:
        if z[k]>8: m=l==k;print('   grass: %d samples round (%.0f,%.0f)'%(z[k],e[m].mean(),nn[m].mean()))
im=np.zeros((H,W,3),'u1');im[A]=(70,110,60);im[A&(P>.5)]=(150,150,150);im[R]=(60,60,70);im[bad]=(255,0,0);im[over]=(255,170,0)
for f,c in(('data/drive2.npy',(80,200,255)),('data/drive3.npy',(255,255,0))):
    if os.path.exists(f): d=np.load(f);im[((d[:,3]-Y0)/Q).astype(int).clip(0,H-1),((d[:,1]-X0)/Q).astype(int).clip(0,W-1)]=c
Image.fromarray(im[::-1]).save('data/grass.png')
