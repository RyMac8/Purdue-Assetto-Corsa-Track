"""Step 3c: clean up the traced curbs -> data/curbs.json {way: [[s, left, right], ...]} and data/widths.json (one width per street, for lane paint and posts).
Order of trust: hand measurements (lanes.py), then the laser trace with driveway and tree jumps removed, then the old photo width, then a typical width."""
from common import *
import sys,pickle,importlib;sys.path.insert(0,'scripts')
from lanes import SECT,FIX
from scipy.ndimage import median_filter,gaussian_filter1d
CB=importlib.import_module('03b_curbs');R=pickle.load(open('data/curbs_raw.pkl','rb'));OW=json.load(open('data/widths_photo.json')) if os.path.exists('data/widths_photo.json') else json.load(open('data/widths.json'))
if not os.path.exists('data/widths_photo.json'): json.dump(OW,open('data/widths_photo.json','w'))
out={};src={};weak=[];OUTW=.15                                         # the trace finds where lawn starts; the curb face is drawn just outside the pavement
for w in ways():
    i=w['id'];L=float(np.linalg.norm(np.diff(w['g'],axis=0),axis=1).sum());T=CB.typical(w)
    if i in SECT: out[i]=[list(map(float,q)) for q in SECT[i]];src[i]='hand';continue
    if i in FIX: out[i]=[[0.,*FIX[i]],[L,*FIX[i]]];src[i]='hand';continue
    q=R.get(i);o=OW.get(str(i))
    if q is not None and (~q['jn']).sum()>=14:
        k=~q['jn'];d=q['d'];e={};bad=0
        for s in('l','r'):
            v=np.abs(q[s]);x=v[k]
            m=np.median(x) if np.percentile(x,75)-np.percentile(x,25)<1.5 else np.percentile(x,35)          # driveways and lots only ever push the edge outwards
            bad+=np.mean(np.abs(x-m)>1.);y=np.clip(x,m-.9,m+.9);y=median_filter(y,min(61,len(y)//2*2-1),mode='nearest') if len(y)>5 else y;y=gaussian_filter1d(y,5,mode='nearest');e[s]=np.interp(d,d[k],y)+OUTW
        W_=float(np.median(e['l']+e['r']));ok=bad<1.1 and T*.62<W_<T*1.65
        if ok: n=np.unique(np.r_[0,np.arange(0,len(d),6),len(d)-1]);out[i]=[[float(d[j]) if 0<j<len(d)-1 else (0. if j==0 else L),float(e['l'][j]),-float(e['r'][j])] for j in n];src[i]='laser';weak.append((bad,w['name'],i,round(W_,1),round(L))) if bad>.6 else None;continue
        weak.append((9+bad,w['name'],i,round(W_,1),round(L)))
    if o: wd=max(o['w'],T*.85);out[i]=[[0.,o['off']+wd/2,o['off']-wd/2],[L,o['off']+wd/2,o['off']-wd/2]];src[i]='photo'
    else: src[i]='typical';out[i]=[[0.,T/2,-T/2],[L,T/2,-T/2]]
# short pieces and unmeasured ones take over the neighbour they continue
W={w['id']:w for w in ways()};ends={}
for w in W.values():
    for z in(0,-1): ends.setdefault(w['nodes'][z],[]).append((w['id'],z))
for _ in range(3):
    for i,s in list(src.items()):
        if s!='typical': continue
        w=W[i]
        for z in(0,-1):
            c=[(j,zz) for j,zz in ends[w['nodes'][z]] if j!=i and src[j]!='typical' and W[j]['name']==w['name'] and (W[j]['tags'].get('oneway')=='yes')==(w['tags'].get('oneway')=='yes')]
            if c:
                j,zz=c[0];l,r=out[j][0 if zz==0 else -1][1:];l,r=(l,r) if (zz==0)!=(z==0) else (-r,-l);L=float(np.linalg.norm(np.diff(w['g'],axis=0),axis=1).sum());T=CB.typical(w);out[i]=[[0.,l,r],[L,l,r]];src[i]='neighbour';break
# where two pieces of a street meet end to end, fade both to the same edges over 14 m
for n,e in ends.items():
    if len(e)!=2: continue
    (a,za),(b,zb)=e
    if a==b or W[a]['name']!=W[b]['name']: continue
    g=lambda i,z:np.array(out[i][0 if z==0 else -1][1:]);ea,eb=g(a,za),g(b,zb);same=(za==0)!=(zb==0);m=(ea+(eb if same else -eb[::-1]))/2
    if np.abs(ea-m).max()>3: continue
    for i,z,t in((a,za,m),(b,zb,m if same else -m[::-1])):
        L=out[i][-1][0];s=np.array([q[0] for q in out[i]]);s=np.unique(np.r_[s,min(14,L/2) if z==0 else max(L-14,L/2)]);E=np.array(out[i]);l,r=np.interp(s,E[:,0],E[:,1]),np.interp(s,E[:,0],E[:,2]);k=np.clip(1-(s if z==0 else L-s)/14,0,1);k=k*k*(3-2*k);e0=g(i,z);out[i]=[[float(q),float(x+(t[0]-e0[0])*f),float(y+(t[1]-e0[1])*f)] for q,x,y,f in zip(s,l,r,k)]
# the driver's marks: south edge of Tapawingo Drive and of Wiggins Street
import edges as ED,marks as MK
from shapely.geometry import LineString,Point
def marked(nm,i,lim=None):
    p=np.vstack([MK.world(q,xy) for q,n,xy in MK.M if n==nm]);l=LineString(W[i]['g']);s=np.array([l.project(Point(*q)) for q in p]);c,n=ED.along(W[i]['g'],s);v=((p-c)*n).sum(1);k=np.argsort(s);k=k[(s[k]>.5)&(s[k]<l.length-.5)];s,v=s[k],v[k];E=np.array(out[i]);t=np.unique(np.r_[E[:,0],s]);L_=np.interp(t,E[:,0],E[:,1]);R_=np.interp(t,E[:,0],E[:,2]);d=np.interp(t,s,v-np.interp(s,E[:,0],E[:,2]));R_=R_+d*np.clip(np.minimum(t,l.length-t)/10,0,1)
    if lim: R_=np.where((t>lim[0])&(t<lim[1]),np.minimum(R_,lim[2]),R_)
    out[i]=[[float(a),float(b),float(c)] for a,b,c in zip(t,L_,R_)];print('from the marks:',nm,np.round(v,1))
marked('Tapawingo south',470281362);marked('Wiggins south',5332650,(44,80,-6.9))
json.dump({str(k):v for k,v in out.items()},open('data/curbs.json','w'));json.dump({str(k):dict(w=round(float(np.mean([a-b for _,a,b in v])),2),off=round(float(np.mean([(a+b)/2 for _,a,b in v])),2)) for k,v in out.items()},open('data/widths.json','w'))
from collections import Counter
print(Counter(src.values()));print('look at these:');[print(' %.1f %s %d width %.1f, %d m'%a) for a in sorted(weak,reverse=True)]
