"""Compare the built road surface with the raw LiDAR ground heights. Usage: 05g_truth.py <track folder>"""
from common import *
import sys,io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/05b_bumps.py',encoding='utf8').read().split("bp=Polygon(BND)")[0])
from shapely.geometry import Polygon,LineString
t=np.load('data/terrain.npz');g,cn=t['gsum'],t['gcnt'];src=open('scripts/04_build.py',encoding='utf8').read();Z=150.
bp=Polygon(BND).buffer(-3)
def cmp(pts):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    if d[-1]<4: return np.zeros((0,4))
    s=np.arange(0,d[-1],1.);p=np.column_stack([np.interp(s,d,pts[:,k]) for k in(0,1)]);h,_=trace(p);x0,y0=GX0,GY0;c=np.floor(p[:,0]-x0).astype(int);r=np.floor(p[:,1]-y0).astype(int)
    ok=(r>=0)&(c>=0)&(r<g.shape[0])&(c<g.shape[1]);r,c=np.clip(r,0,g.shape[0]-1),np.clip(c,0,g.shape[1]-1);ok&=(cn[r,c]>=2)&~np.isnan(h);return np.column_stack([p,h+Z,g[r,c]/np.maximum(cn[r,c],1)])[ok]
import re
GX0,GY0=(float(t[k]) for k in('X0','Y0')) if 'X0' in t.files else (X0,Y0)
def rep(nm,a):
    e=a[:,2]-a[:,3];i=np.abs(e).argmax();print('%-16s %6d scan points | average offset %+.1f cm | typical difference %.1f cm | 95%% within %.1f cm | over 15 cm: %.2f%% | largest %.0f cm at (%d,%d)'%(nm,len(a),e.mean()*100,np.median(np.abs(e))*100,np.percentile(np.abs(e),95)*100,(np.abs(e)>.15).mean()*100,e[i]*100,*a[i,:2]))
W=[w for w in ways() if w['tags'].get('bridge')!='yes'];BB={}
for w in W:
    l=LineString(w['g']).intersection(bp)
    for q in getattr(l,'geoms',[l]):
        if q.geom_type=='LineString': BB.setdefault(w['name'],[]).append(cmp(np.array(q.coords)))
rep('all streets',np.vstack([x for v in BB.values() for x in v]));rep('timed lap',cmp(LOOP))
for n in('Dehart Street','Vine Street','North River Road','Brown Street'): rep(n,np.vstack(BB[n]))
