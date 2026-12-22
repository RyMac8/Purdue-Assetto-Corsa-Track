"""geo.py with finer windows for the detailed buildings: sash windows whose upper sash stands in front of the lower one, and glass that shows a tile of the shared sheet."""
import geo,numpy as np
class Geo(geo.Geo):
    def sash(s,W,o,rc,fr,fw,st):
        if st!='hung': return super().sash(W,o,rc,fr,fw,st)
        p=W['pt'];x0,x1,y0,y1=o['r'];n=np.array([*W['n'],0]);gl=o.get('glass','glass0');g=-rc;m=fw*.85;cy=(y0+y1)/2+o.get('rail',0.);t=int(gl[5:] or 0) if gl.startswith('glass') else None
        for a,b,z,lo in((cy-m/2,y1,g+.032,0),(y0,cy+m/2,g,1)):                                     # upper sash outside, lower sash inside
            f=z+.034;bt=(o.get('bottom') or fw*1.25) if lo else m
            for r,q in zip(([x0,x0+fw,a,b],[x1-fw,x1,a,b],[x0+fw,x1-fw,b-(m if lo else fw),b],[x0+fw,x1-fw,a,a+bt]),('fr','fl','fb','ftb' if not lo else 'ft')): s.slab(W,r,z,f,fr,1,q)
            gx0,gx1,gy0,gy1=x0+fw,x1-fw,a+bt,b-(m if lo else fw);P=[p(gx0,gy0,z+.006),p(gx1,gy0,z+.006),p(gx1,gy1,z+.006),p(gx0,gy1,z+.006)];v=lambda y:(y-y0)/(y1-y0);k=len(s.F);s.poly(P,gl,0,n,fit=True);s.F[k]['uv']=np.array([[.0,v(gy0)],[1.,v(gy0)],[1.,v(gy1)],[.0,v(gy1)]])
            if o.get('grid') and (not lo or not o.get('top_only')):
                nx,ny=o['grid'];w=o.get('muntin',.02)
                for i in range(1,nx): x=gx0+(gx1-gx0)*i/nx;s.slab(W,[x-w/2,x+w/2,gy0,gy1],z,z+.02,fr,2,'f')
                for j in range(1,ny): y=gy0+(gy1-gy0)*j/ny;s.slab(W,[gx0,gx1,y-w/2,y+w/2],z,z+.021,fr,2,'f')
