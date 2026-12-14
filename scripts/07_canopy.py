"""Step 7: LiDAR points above ground -> 0.5 m grid of the highest return and 1 m grid of the lowest above-ground return (roofs, treetops)."""
from common import *
import laspy,glob
R=.5;W,H=int((X1-X0)/R),int((Y1-Y0)/R);top=np.full(H*W,-1e9);n=np.zeros(H*W,np.int32);multi=np.zeros(H*W,np.int32)
for f in sorted(glob.glob('data/lidar/*.laz')):
    with laspy.open(f) as r:
        crs=r.header.parse_crs();h=(crs.sub_crs_list[0] if crs and crs.is_compound else crs) or CRS.from_epsg(2966);T0=Transformer.from_crs(h,LOCAL,always_xy=True);T=type("T",(),dict(transform=staticmethod(lambda a,b:tuple(q+s for q,s in zip(T0.transform(a,b),SHIFT)))))
        vu=crs.sub_crs_list[1].axis_info[0].unit_conversion_factor if crs and crs.is_compound else h.axis_info[0].unit_conversion_factor
        for c in r.chunk_iterator(2_000_000):
            x,y=T.transform(np.asarray(c.x),np.asarray(c.y));z=np.asarray(c.z)*vu;k=np.asarray(c.classification);m=(x>=X0)&(x<X1)&(y>=Y0)&(y<Y1)&~np.isin(k,(7,18,9,17))
            i=((y[m]-Y0)/R).astype(int)*W+((x[m]-X0)/R).astype(int);np.maximum.at(top,i,z[m]);np.add.at(n,i,1);q=np.asarray(c.number_of_returns)[m]>1;np.add.at(multi,i[q],1)
top=np.where(n>0,top,np.nan).reshape(H,W).astype('f4');np.savez_compressed('data/canopy.npz',top=top,n=n.reshape(H,W),multi=multi.reshape(H,W));print('cells with a return %.0f%%'%((n>0).mean()*100),'| share with several returns (leaves and branches) %.0f%%'%((multi>0).mean()*100),'| height range',np.nanmin(top),np.nanmax(top))
