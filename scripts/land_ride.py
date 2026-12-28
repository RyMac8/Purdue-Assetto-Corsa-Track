"""Ride along the new roads in every lane with the lap's own bump measure (lapride.py): how hard the wheels are pushed up or down at speed.
land_ride.py <folder with town, south, bypass, country .kn5>
jolt  = wheel-path vertical acceleration, heights smoothed over about a tyre footprint (sigma 0.5 m), at the speed the bend allows (1 g sideways), capped at 100 km/h
crest = whole-car scale (sigma 2 m): below -1 g a car at 100 km/h leaves the road
The lap has at most 0.54 g, 0.05-0.06 g rms and about 4 m per lane over 0.4 g."""
import sys,json;sys.path.insert(0,'scripts')
import numpy as np,land_check as LC
from scipy.ndimage import gaussian_filter1d as G1
DX=.25
def ride(A,kd,L,top=100.):
    """L = lines as for land_check; returns one entry per lane"""
    R=[]
    for l in L:
        q=np.array(l['pts'],float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
        if s[-1]<25: continue
        t=np.arange(0,s[-1],DX);c=np.column_stack([np.interp(t,s,q[:,0]),np.interp(t,s,q[:,1])]);m=min(int(16/DX),len(c)-1);pad=np.concatenate([2*c[0]-c[m:0:-1],c,2*c[-1]-c[-2:-m-2:-1]])
        c=G1(pad,4/DX,axis=0)[m:m+len(c)];d=np.gradient(c,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]+1e-9;r=np.column_stack([d[:,1],-d[:,0]]);k=np.linalg.norm(np.gradient(G1(d,3/DX,axis=0,mode='nearest'),DX,axis=0),axis=1);v=np.minimum(np.sqrt(9.81/np.maximum(k,1e-6)),top/3.6)
        for e,x in zip(l.get('stop',(0,0)),(t,t[-1]-t)):                                        # 30 km/h where the road ends at another one, braking 0.8 g
            if e: v=np.minimum(v,np.sqrt(8.3**2+2*.8*9.81*x))
        for o in l.get('off',[0.]): R.append(dict(name=l['name'],up=bool(l.get('deck')),off=o,s=t,p=c+r*o,v=v))
    p=np.vstack([e['p'] for e in R]);z,w=LC.ground(A,kd,p,np.concatenate([np.full(len(e['s']),e['up']) for e in R]));kd=np.array([n[:5] for n in np.unique(kd)])[np.unique(kd,return_inverse=True)[1]];i=0
    for e in R:
        n=len(e['s']);h=z[i:i+n];sf=np.where(w[i:i+n]>=0,kd[w[i:i+n]],'-');i+=n;ok=np.isfinite(h)&np.isin(sf,('1ROAD','1PAVE'));e['ok']=ok
        if ok.sum()<40: e['g']=np.zeros(n);e['crest']=np.zeros(n);e['h']=h;continue
        h=np.interp(e['s'],e['s'][ok],h[ok]);bad=G1((~ok).astype(float),1/DX,mode='nearest')>.02;cv=lambda sg:np.gradient(np.gradient(G1(h,sg/DX,mode='nearest'),DX),DX);e['h']=h
        e['g']=np.where(bad,0,cv(.5)*e['v']**2/9.81);e['crest']=np.where(bad,0,cv(2.)*(100/3.6)**2/9.81);b=int(2/DX);e['g'][:b]=e['g'][-b:]=0;e['crest'][:2*b]=e['crest'][-2*b:]=0
    return R
def total(R,label):
    g=np.concatenate([e['g'] for e in R]);c=np.concatenate([e['crest'] for e in R]);km=len(g)*DX/1e3
    print(f'{label:34s} {km:6.1f} km | rms {np.sqrt((g**2).mean()):.3f} g | over 0.4 g: {(abs(g)>.4).sum()*DX/km:6.1f} m per km | 99.9% {np.percentile(abs(g),99.9):.2f} g, peak {abs(g).max():.2f} g | worst crest {c.min():+.2f} g, take-off {(c<-1).sum()*DX:.0f} m')
def spots(R,lim=.4):
    o=[]
    for e in R:
        b=np.where(abs(e['g'])>lim)[0]
        for q in np.split(b,np.where(np.diff(b)>8/DX)[0]+1) if len(b) else []: j=q[abs(e['g'][q]).argmax()];o.append((float(e['g'][j]),e['name'],e['off'],round(float(e['s'][j])),[round(float(x),1) for x in e['p'][j]],round(e['v'][j]*3.6),len(q)*DX))
    return sorted(o,key=lambda a:-abs(a[0]))
def ground(files):
    G,_=LC.tris(files);return np.vstack([a for a,_ in G]),np.repeat([n[:5]+('deck' if 'deck' in n else '') for _,n in G],[len(a) for a,_ in G])
if __name__=='__main__':
    # land_ride.py <folder with town, south, bypass, country .kn5>: all new roads by kind, with stops at junctions as on the lap's speed estimate
    import land_smooth as S;from scipy.spatial import cKDTree
    d=sys.argv[1];A,kd=ground([f'{d}/{f}.kn5' for f in('town','south','bypass','country')]);tw,k_=ground([f'{d}/town.kn5']);tr=cKDTree(tw[np.isin(k_,('1ROAD','1PAVE'))][:,:,[0,2]].reshape(-1,2));W=json.load(open('data/expand/land/lines.json'));Z=json.load(open('x/south/data/lines.json'));L=W+Z;R0,_=S.lines();S.stops(R0,lambda p:tr.query([p[0],-p[1]])[0]<9);st={l['name']:l['stop'] for l in R0}
    for l in L: n=l['name'];l['stop']=st.get(n.rsplit(' ',1)[0] if l in W[:0] or n.rsplit(' ',1)[0] in st else n,(0,0))
    import pickle as pk;RR=pk.load(open('data/expand/land/roads.pkl','rb'));by=lambda l:l['name'][0]=='m' and l['name'][1].isdigit() and RR['main'][int(l['name'][1:].split()[0])]['part']=='bypass';mn=lambda l:l['name'][0]=='m' and l['name'][1].isdigit();sd=lambda l:l['name'][0]=='s' and l['name'][1].isdigit();out={}
    for nm,Q,top in(('bypass, 100 km/h',[l for l in W if by(l)],100.),('bypass, 130 km/h',[l for l in W if by(l)],130.),('country main roads, 100 km/h',[l for l in W if mn(l) and not by(l)],100.),('side streets, 70 km/h',[l for l in W if sd(l)],70.),('South campus streets, 80 km/h',Z,80.)): out[nm]=ride(A,kd,Q,top);total(out[nm],nm)
    for nm in out:
        if '130' in nm: continue
        q=spots(out[nm]);print(nm,'| spots over 0.4 g:',len(q))
        for a in q[:int(__import__('os').environ.get('N',8))]: print('    %+.2f g'%a[0],*a[1:])
