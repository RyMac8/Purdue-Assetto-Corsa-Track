"""Step 3e: the street edges in data/curbs.json and data/widths.json follow the corrected outline in scripts/outline.json (curbs followed on the 2023 aerial photo, then corrected by hand).
Run after 03c; keeps the values from before in *_before_outline.json. Nothing changes near the lap."""
import sys,json,os,shutil;sys.path.insert(0,'scripts')
import numpy as np,shapely
from collections import Counter
from common import *
import edges as ED,scarp as WL
from lanes import SECT,FIX
from shapely.geometry import LineString,Point,Polygon
from shapely.ops import unary_union
from scipy.ndimage import median_filter,gaussian_filter1d
R=unary_union([Polygon(r[0],r[1:]).buffer(0) for r in json.load(open('scripts/outline.json'))])
for n in('curbs','widths'):
    if not os.path.exists(f'data/{n}_before_outline.json'): shutil.copy(f'data/{n}.json',f'data/{n}_before_outline.json')
C=json.load(open('data/curbs_before_outline.json'));WI=json.load(open('data/widths_before_outline.json'));ED._C={int(k):np.array(v) for k,v in C.items()}
Z=unary_union([LineString(np.vstack([LOOP,LOOP[:1]])).buffer(20),WL.zone(10.)]);shapely.prepare(Z);shapely.prepare(R);W=[w for w in ways() if ED.has(w['id'])];deg=Counter(n for w in ways() if w['tags'].get('highway')!='service' for n in w['nodes'][:1]+w['nodes'][1:-1]*2+w['nodes'][-1:])
WIDE={'Waldron Street','MacArthur Drive','Foundry Drive','John R. Wooden Drive','Oval Drive','North Russell Street','2nd Street','Memorial Mall Drive'};log=[]
for w in W:
    if w['id'] in SECT or w['id'] in FIX or w['tags'].get('bridge','no')!='no': continue
    l=LineString(w['g']);s=np.unique(np.round(np.r_[0,np.arange(1.5,l.length,3.),l.length,np.array(C[str(w['id'])])[:,0].clip(0,l.length)],2));s=s[np.r_[True,np.diff(s)>.4]];P,N=ED.along(w['g'],s,3.);L0,R0=ED.lr(w['id'],s);c=P+N*((L0+R0)/2)[:,None];lim=5.4 if w['name'] in WIDE else 1.6 if w['name']=='Andrew Place' else 2.6
    js=[l.project(Point(*g)) for n,g in zip(w['nodes'],w['g']) if deg[n]>=3];ok=np.ones(len(s),bool)
    for j in js: ok&=np.abs(s-j)>13
    ok&=shapely.contains_xy(R,c[:,0],c[:,1]);zn=shapely.contains_xy(Z,c[:,0],c[:,1]);d=np.full((2,len(s)),np.nan)
    if w['name']=='Andrew Place': lim=.9
    for i in np.where(ok)[0]:
        for k,o in((0,L0[i]),(1,R0[i])):
            q=LineString([c[i],c[i]+N[i]*np.sign(o-(L0[i]+R0[i])/2)*14]).intersection(R);q=next((g for g in getattr(q,'geoms',[q]) if g.distance(Point(*c[i]))<.01),None)
            if q is not None and q.geom_type=='LineString':
                v=q.length-abs(o-(L0[i]+R0[i])/2)
                if abs(v)<lim: d[k,i]=v*(1 if k==0 else -1)
    for k in(0,1):
        g=np.isfinite(d[k])
        if g.sum()<2: d[k]=0;continue
        d[k]=gaussian_filter1d(median_filter(np.interp(s,s[g],d[k][g]),3,mode='nearest'),.7,mode='nearest')
    d[:,zn]=0
    if np.abs(d).max()<.08: continue
    L,Q=L0+d[0],R0+d[1];C[str(w['id'])]=[[round(float(a),2),round(float(b),3),round(float(e),3)] for a,b,e in zip(s,L,Q)];WI[str(w['id'])]=dict(w=round(float((L-Q).mean()),2),off=round(float((L+Q).mean()/2),2));log.append((np.abs(d).mean(),w['name'],w['id'],round(float(L0.mean()-R0.mean()),1),round(float(L.mean()-Q.mean()),1),float((L-Q).min())))
json.dump(C,open('data/curbs.json','w'));json.dump(WI,open('data/widths.json','w'));log.sort(reverse=True);print('streets changed',len(log));[print('%.2f %s %d %s -> %s min %.1f'%x) for x in log[:22]]
print('narrowest:',sorted((round(x[5],1),x[1],x[2]) for x in log)[:8])
