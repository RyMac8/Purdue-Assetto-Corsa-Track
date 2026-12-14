"""How far is the aerial photo shifted from the laser scan, in different parts of the map? Compares edges (lawn/pavement) in both."""
from common import *
import sys;sys.path.insert(0,'scripts')
import ground as GR
from scipy.ndimage import gaussian_filter as GF
p=np.load('data/groundpts.npy');R=.5;H,W=int((Y1-Y0)/R),int((X1-X0)/R);p=p[(p[:,0]<X1-1)&(p[:,1]<Y1-1)];acc=np.zeros(H*W);cnt=np.zeros(H*W)
for l in np.unique(p[:,4]):
    q=p[p[:,4]==l]
    if len(q)<5e4: continue
    k=((q[:,1]-Y0)/R).astype(int)*W+((q[:,0]-X0)/R).astype(int);acc+=np.bincount(k,q[:,2]/np.median(q[:,2]),H*W);cnt+=np.bincount(k,minlength=H*W)
acc,cnt=acc.reshape(H,W),cnt.reshape(H,W);w=GF(cnt,1.);I=GF(acc,1.)/np.maximum(w,.02);G1=lambda z:np.hypot(*np.gradient(GF(z,1.)))
def norm(g): g=np.minimum(g,np.percentile(g,97));return (g-g.mean())/(g.std()+1e-9)
g=X0+(np.arange(W)+.5)*R;n=Y0+(np.arange(H)+.5)*R;ee,nn=np.meshgrid(g,n);m=merc(np.column_stack([ee.ravel(),nn.ravel()]));c=((m[:,0]-GR.M['x0'])/GR.M['px']).astype(int);r=((GR.M['y1']-m[:,1])/GR.M['px']).astype(int)
from scipy.ndimage import uniform_filter
ph=np.zeros((H*W,3));k0=0
for a in(-2,0,2):
    for b in(-2,0,2): ph+=GR.ort[np.clip(r+a,0,GR.ort.shape[0]-1),np.clip(c+b,0,GR.ort.shape[1]-1)]
ph=(ph/9).reshape(H,W,3);A=G1(I);B=G1(ph.mean(2))+2*G1(ph[...,0]-ph[...,2]);out=[];M=8
for cy in range(-1000,900,120):
    for cx in range(-650,560,120):
        i,j=int((cy-Y0)/R),int((cx-X0)/R);h=160
        if i-h-M<0 or j-h-M<0 or i+h+M>H or j+h+M>W: continue
        a=norm(A[i-h:i+h,j-h:j+h]);b=[((a*norm(B[i-h+y:i+h+y,j-h+x:j+h+x])).mean(),x*R,y*R) for y in range(-M,M+1) for x in range(-M,M+1)];s=np.array([q[0] for q in b]);z=max(b);out.append((cx,cy,*z,(z[0]-np.median(s))/s.std()))
o=np.array(out);k=(o[:,5]>2.3)&(o[:,2]>.13)&(np.abs(o[:,3:5]).max(1)<4);print('tiles',len(o),'clear',k.sum(),'| photo minus scan: east %.2f north %.2f'%tuple(np.median(o[k,3:5],0)),'spread',o[k,3:5].std(0).round(2));np.save('data/align.npy',o[k])
for a in o[k][::max(1,k.sum()//40)]: print('(%5d,%5d) corr %.2f  east %+.1f north %+.1f'%tuple(a[:5]))
