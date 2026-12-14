"""Step 2: LiDAR -> 1 m ground grid (bare earth) and a separate bridge-deck grid."""
from common import *
import laspy,glob
from scipy.ndimage import gaussian_filter as G
W,H=X1-X0,Y1-Y0
acc={k:[np.zeros((H,W)),np.zeros((H,W))] for k in('ground','deck','high')};classes={}
for f in sorted(glob.glob('data/lidar/*.laz')):
    with laspy.open(f) as r:
        crs=r.header.parse_crs();h=(crs.sub_crs_list[0] if crs and crs.is_compound else crs) or CRS.from_epsg(2966)
        T0=Transformer.from_crs(h,LOCAL,always_xy=True);T=type("T",(),dict(transform=staticmethod(lambda a,b:tuple(q+s for q,s in zip(T0.transform(a,b),SHIFT)))));uf=h.axis_info[0].unit_conversion_factor
        vu=crs.sub_crs_list[1].axis_info[0].unit_conversion_factor if crs and crs.is_compound else uf
        print(f,h.name,'horiz unit',uf,'vert unit',vu,r.header.creation_date,r.header.point_count)
        for c in r.chunk_iterator(2_000_000):
            x,y=T.transform(np.asarray(c.x),np.asarray(c.y));z=np.asarray(c.z)*vu;k=np.asarray(c.classification)
            for a,b in zip(*np.unique(k,return_counts=True)): classes[int(a)]=classes.get(int(a),0)+int(b)
            m=(x>=X0)&(x<X1)&(y>=Y0)&(y<Y1)
            ix=(x-X0).astype(int);iy=(y-Y0).astype(int)
            for n,q in(('ground',k==2),('deck',k==17)):
                s=m&q;np.add.at(acc[n][0],(iy[s],ix[s]),z[s]);np.add.at(acc[n][1],(iy[s],ix[s]),1)
            s=m&(k!=2)&(k!=7)&(k!=18)&(k!=9)&(k!=17);np.add.at(acc['high'][0],(iy[s],ix[s]),z[s]);np.add.at(acc['high'][1],(iy[s],ix[s]),1)
print('classes',classes)
S,C=acc['ground'];print('cells with ground points %.1f%%'%(100*(C>0).mean()))
out=np.where(C>0,S/np.maximum(C,1),np.nan)
for sg in(1,2,4,8,16,40,100):
    w=G((C>0).astype(float),sg);v=G(np.where(C>0,S/np.maximum(C,1),0),sg);f=np.isnan(out)&(w>.02);out[f]=(v[f]/w[f])
print('unfilled',np.isnan(out).sum(),'range',np.nanmin(out),np.nanmax(out))
np.savez_compressed('data/terrain.npz',ground=out,gsum=S,gcnt=C,dsum=acc['deck'][0],dcnt=acc['deck'][1],hsum=acc['high'][0],hcnt=acc['high'][1])
