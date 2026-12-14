"""Step 3a: laser brightness of the ground (lawn bright, asphalt dark, concrete between) -> data/intensity.npz, 0.5 m grid of sums and counts, plus the raw low points"""
from common import *
import laspy,glob
X,Y,I,Z,Q=[],[],[],[],[]
for f in sorted(glob.glob('data/lidar/*.laz')):
    with laspy.open(f) as r:
        crs=r.header.parse_crs();h=(crs.sub_crs_list[0] if crs and crs.is_compound else crs) or CRS.from_epsg(2966);T0=Transformer.from_crs(h,LOCAL,always_xy=True);T=type("T",(),dict(transform=staticmethod(lambda a,b:tuple(q+s for q,s in zip(T0.transform(a,b),SHIFT)))));vu=crs.sub_crs_list[1].axis_info[0].unit_conversion_factor if crs and crs.is_compound else h.axis_info[0].unit_conversion_factor
        for c in r.chunk_iterator(2_000_000):
            k=np.asarray(c.classification)==2;x,y=T.transform(np.asarray(c.x)[k],np.asarray(c.y)[k]);m=(x>X0)&(x<X1)&(y>Y0)&(y<Y1);X.append(x[m].astype('f4'));Y.append(y[m].astype('f4'));I.append(np.asarray(c.intensity)[k][m].astype('f4')/1000);Z.append((np.asarray(c.z)[k][m]*vu-Z0).astype('f4'));Q.append(np.asarray(c.point_source_id)[k][m].astype("f4"))
p=np.column_stack([np.concatenate(q) for q in(X,Y,I,Z,Q)]);np.save('data/groundpts.npy',p);print(p.shape,'per m2 %.1f'%(len(p)/((X1-X0)*(Y1-Y0))))
