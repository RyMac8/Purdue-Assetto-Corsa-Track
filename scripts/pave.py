"""What is paved and what is lawn, 0.5 m grid -> data/pave.npz (0 = lawn, 1 = paved).
A small model learns it from the laser brightness (lawn bright, asphalt dark) and the photo's colour, using known streets and lots against known back yards."""
from common import *
import sys;sys.path.insert(0,'scripts')
import edges as ED
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter as GF,distance_transform_edt as EDT,median_filter,uniform_filter as UF
Q=.5;W_,H_=int((X1-X0)/Q),int((Y1-Y0)/Q)                     # row 0 = south
def ras(polys,lines=()):
    im=Image.new('1',(W_,H_));d=ImageDraw.Draw(im);f=lambda g:[((x-X0)/Q,(y-Y0)/Q) for x,y in np.asarray(g)[:,:2]]
    for p in polys:
        if len(p)>2: d.polygon(f(p),fill=1)
    for g,w in lines: d.line(f(g),fill=1,width=max(1,round(w/Q)),joint='curve')
    return np.asarray(im).copy()
def polys(g): return [np.array(p.exterior.coords) for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon']
if __name__=='__main__':
    import ground as GR
    road=np.zeros((H_,W_),bool);Wy=[w for w in ways() if ED.has(w['id']) and w['tags'].get('bridge')!='yes']
    for w in Wy: road|=ras(polys(ED.poly(w,-1.)))
    S=GR.shapes();bl=ras(S['bld']);lot=ras(S['park'],S['svc']);walk=ras([],S['path'])
    p=np.load('data/groundpts.npy');k=((p[:,1]-Y0)/Q).astype(int).clip(0,H_-1)*W_+((p[:,0]-X0)/Q).astype(int).clip(0,W_-1);num=np.zeros(H_*W_);den=np.zeros(H_*W_)
    for fl in np.unique(p[:,4]):                                      # each flight line gets its own brightness scale, set by the street surface nearby
        m=p[:,4]==fl;on=road.ravel()[k[m]]
        if on.sum()<2000: continue
        a=np.bincount(k[m][on],np.clip(p[m,2][on],0,np.percentile(p[m,2][on],90)),H_*W_).reshape(H_,W_);c=np.bincount(k[m][on],minlength=H_*W_).reshape(H_,W_).astype(float);z=lambda q:q.reshape(H_//20,20,W_//20,20).sum((1,3));A,C=GF(z(a),5),GF(z(c),5);r=np.kron(np.where(C>.02,A/np.maximum(C,1e-6),np.median(p[m,2][on])),np.ones((20,20))).ravel();v=np.clip(p[m,2]/r[k[m]],.3,3);num+=np.bincount(k[m],v,H_*W_);den+=np.bincount(k[m],minlength=H_*W_)
    n=num.reshape(H_,W_);d=den.reshape(H_,W_);f=lambda s:GF(n,s)/np.maximum(GF(d,s),1e-4);l1,l3,have=f(1.1),f(4),GF(d,1.1)
    P=np.zeros((H_,W_,3),'f4');N=int(200/Q)
    for y in np.arange(Y0,Y1,200):
        for x in np.arange(X0,X1,200):
            q,_,_=GR.photo(x,y,N*2,200.);q=q[::-1].reshape(N,2,N,2,3).mean((1,3));r,c=int((y-Y0)/Q),int((x-X0)/Q);h=min(N,H_-r);w=min(N,W_-c);P[r:r+h,c:c+w]=q[:h,:w]
    L=P.mean(2);warm=(P[...,0]-P[...,2])/np.maximum(L,20);gr=(2*P[...,1]-P[...,0]-P[...,2])/np.maximum(L,20);sd=np.sqrt(np.maximum(UF(L*L,5)-UF(L,5)**2,0))
    F=np.stack([l1,l3,have,GF(L,1.),GF(L,12),GF(warm,1.),GF(warm,4),GF(gr,1.),GF(gr,4),sd],-1).astype('f4')
    far=EDT(~road)*Q;yard=(far>14)&(EDT(~bl)*Q<45)&(EDT(~(bl|lot|walk))*Q>2.5);np.save('data/feat.npy',F)
    mu,sg=F.reshape(-1,F.shape[-1])[::97].mean(0),F.reshape(-1,F.shape[-1])[::97].std(0)+1e-6;iu=np.triu_indices(F.shape[-1])
    def ex(z): z=np.clip((z-mu)/sg,-3,3);return np.hstack([np.ones((len(z),1)),z,(z[:,iu[0]]*z[:,iu[1]]),np.tanh(3*z),np.tanh(3*z+2),np.tanh(3*z-2)]).astype('f8')
    class G:                                                              # plain logistic regression on the features, their products and soft steps
        def fit(s,X,t):
            A=ex(X);w=np.zeros(A.shape[1])
            for _ in range(12): q=1/(1+np.exp(-np.clip(A@w,-30,30)));h=np.maximum(q*(1-q),1e-4);w+=np.linalg.solve((A*h[:,None]).T@A+3*np.eye(len(w)),A.T@(t-q)-3*w)
            s.w=w;return s
        def p(s,X): return 1/(1+np.exp(-np.clip(ex(X)@s.w,-30,30)))
    rng=np.random.default_rng(0);pos=np.argwhere(road|(lot&(EDT(lot)*Q>1)));neg=np.argwhere(yard);i=np.vstack([pos[rng.choice(len(pos),200000)],neg[rng.choice(len(neg),200000)]]);t=np.r_[np.ones(200000),np.zeros(200000)];te=(i[:,0]//200+i[:,1]//200)%4==0;X=F[i[:,0],i[:,1]];g=G().fit(X[~te],t[~te]);q=g.p(X[te]);print('held-out blocks: streets and lots called paved %.1f%%, yards called lawn %.1f%%'%((q[t[te]==1]>.5).mean()*100,(q[t[te]==0]<.5).mean()*100))
    o=np.zeros(H_*W_,'f4');Z=F.reshape(-1,F.shape[-1])
    for a in range(0,len(o),500_000): o[a:a+500_000]=g.p(Z[a:a+500_000])
    np.savez_compressed('data/pave.npz',p=(o.reshape(H_,W_)*255).astype('u1'),road=road)
_P=None
def paved():
    """the grid with the hand-drawn paved places added and water taken out"""
    global _P
    if _P is None:
        from lanes import PAVED
        import river as RV
        _P=np.load('data/pave.npz')['p'].astype('f4')/255;_P[ras(PAVED)]=1
        for g,_ in RV.water(): _P[ras(polys(g))]=0
        from scipy.ndimage import label                                # specks of 'pavement' in back yards (roofs, sheds, bare soil) are lawn
        l,n=label(GF(_P,.8)>.5);z=np.bincount(l.ravel());rd=np.load('data/pave.npz')['road'];nr=np.zeros(n+1,bool);nr[np.unique(l[EDT(~rd)*Q<7])]=1;_P=np.where((l>0)&(z[l]*Q*Q<45)&~nr[l],_P*.3,_P)
        import ground as GR;from scipy.ndimage import binary_opening as BO   # parked cars and their shadows are not lawn: inside lots only real islands stay green
        S=GR.shapes();pk=ras(S['park']);yy,xx=np.mgrid[-5:6,-5:6];F=np.load('data/feat.npy',mmap_mode='r');isl=BO((_P<.5)&(np.asarray(F[...,0])>1.18)&(np.asarray(F[...,2])>.25),xx*xx+yy*yy<=6);isl=GF(isl.astype('f4'),1.5)>.3;_P=np.where(pk&~isl,np.maximum(_P,.9),_P);_P=np.maximum(_P,ras([],S['svc'])*.9)
        l,n=label(_P<.5);z=np.bincount(l.ravel());_P=np.where((l>0)&(z[l]*Q*Q<30),.8,_P)
    return _P
def at(x,y,s=0.):
    from scipy.ndimage import map_coordinates
    P=paved() if not s else GF(paved(),s/Q);return map_coordinates(P,[(np.asarray(y)-Y0)/Q-.5,(np.asarray(x)-X0)/Q-.5],order=1,mode='nearest')
