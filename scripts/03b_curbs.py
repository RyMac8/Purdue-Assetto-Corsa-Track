"""Step 3b: follow both curbs along every street -> data/curbs_raw.pkl (per metre) .
Uses the laser scan: lawn is bright in infrared, pavement dark, and the curb is a small step up. Parked cars and tree shadows don't matter to it.
The 2023 photo is only used for drawing (strips.py) and for the streets corrected by hand in lanes.py."""
from common import *
import sys,pickle;sys.path.insert(0,'scripts')
import ground as GR
from scipy.spatial import cKDTree
from scipy.ndimage import uniform_filter1d as U1
from shapely.geometry import LineString,Polygon
area=Polygon(BND).buffer(45);DV=.25;EV=np.arange(1.75,12.01,DV)
def rows(g):
    l=LineString(g);d=np.arange(.5,l.length,1.);f=lambda o:np.array([l.interpolate(np.clip(q+o,0,l.length)).coords[0] for q in d]);a=f(0);t=f(1.5)-f(-1.5);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9
    return d,a,np.column_stack([-t[:,1],t[:,0]])
def px(p):
    m=merc(p);c=((m[:,0]-GR.M['x0'])/GR.M['px']).astype(int);r=((GR.M['y1']-m[:,1])/GR.M['px']).astype(int);return GR.ort[np.clip(r,0,GR.ort.shape[0]-1),np.clip(c,0,GR.ort.shape[1]-1)]
def typical(w):
    g=w['tags'];h=g.get('highway','');one=g.get('oneway')=='yes';n=int(g.get('lanes','0').split(';')[0] or 0)
    if 'link' in h: return 6.
    if h=='service': return 7.5
    if h in('primary','secondary','tertiary'): return max(3.5*n+1.2,7.5 if one else 10.5)
    return 7.5 if one else 9.
def path(Q,c,k=5.,cap=7.):
    P=np.minimum(np.abs(c[:,None]-c[None])*k,cap);V=Q[0];bk=[]
    for r in range(1,len(Q)): z=V[None]-P;j=z.argmax(1);bk.append(j);V=z[np.arange(len(c)),j]+Q[r]
    i=int(V.argmax());p=[i]
    for j in bk[::-1]: i=int(j[i]);p.append(i)
    return np.array(p[::-1])
if __name__=='__main__':
    pt=np.load('data/groundpts.npy');KD=cKDTree(pt[:,:2]);W=[w for w in ways() if LineString(w['g']).intersects(area) and w['tags'].get('bridge')!='yes'];cn={}
    for w in W:
        for i,q in enumerate(w['nodes']): cn.setdefault(q,[w['g'][i],0]);cn[q][1]+=1 if i in(0,len(w['nodes'])-1) else 2
    J=np.array([v[0] for v in cn.values() if v[1]>2]);R={}
    for w in W:
        d,a,n=rows(w['g'])
        if len(d)<4: continue
        ix=np.unique(np.concatenate([np.array(q,int) for q in KD.query_ball_point(a[::4],16.)]).astype(int));p=pt[ix];i=cKDTree(a).query(p[:,:2])[1];df=p[:,:2]-a[i];v=(df*n[i]).sum(1);u=df[:,0]*n[i][:,1]-df[:,1]*n[i][:,0];k=(np.abs(u)<1.)&(np.abs(v)<15.5);p,i,v=p[k],i[k],v[k]
        # brightness relative to this street's own middle, separately for each pass of the plane
        r=np.full(len(p),np.nan);mid=np.abs(v)<1.5
        for q in np.unique(p[:,4]):
            m=p[:,4]==q;mm=m&mid
            if mm.sum()<12: continue
            o=np.argsort(i[mm]);x=i[mm][o];y=p[mm][o,2];c=np.arange(0,len(d),5);lv=np.array([np.median(y[np.argsort(np.abs(x-z))[:25]]) for z in c]);r[m]=p[m,2]/np.interp(i[m],c,lv)
        ok=np.isfinite(r);p,i,v,r=p[ok],i[ok],v[ok],r[ok]
        if len(p)<40: continue
        s=np.clip((r-1.13)/.10,-1.5,1.5)                       # below 0 = pavement, above 0 = lawn
        dj=np.min(np.linalg.norm(a[:,None]-J[None],axis=2),1);jn=dj<12;out={}
        B=int(15.5/DV);T=typical(w);z0=np.zeros(len(d))
        for sg in(1,-1):
            h=v*sg;j=(h/DV).astype(int);g=(h>0)&(j<B);A=np.zeros((len(d),B));N=A.copy();Zs=A.copy();np.add.at(A,(i[g],j[g]),s[g]);np.add.at(N,(i[g],j[g]),1);np.add.at(Zs,(i[g],j[g]),p[g,3])
            f=lambda q:U1(q,9,axis=0,mode='constant')*9;A,N2,Zs=f(A),f(N),f(Zs);S=A/np.maximum(N2,1);S[N2<1]=0;Z=np.where(N2>0,Zs/np.maximum(N2,1),np.nan);cs=np.cumsum(S,1)*DV;Q=np.zeros((len(d),len(EV)))
            for x,e in enumerate(EV):
                b=int(e/DV);o=min(b+int(2.5/DV),B-1);i0=int(1./DV);ins=(cs[:,b-1]-cs[:,i0]);outs=(cs[:,o]-cs[:,b-1])
                with np.errstate(all='ignore'):
                    import warnings;warnings.simplefilter('ignore');st=np.nan_to_num(np.nanmean(Z[:,b+1:b+4],1)-np.nanmean(Z[:,max(b-4,0):b-1],1))
                Q[:,x]=-ins*1.1+outs+np.clip(st-.03,0,.12)*12-.06*max(abs(e-T/2)-1.2,0)**2
            out[sg]=(EV[path(np.where(jn[:,None],Q*.12,Q),EV)],Q)
        R[w['id']]=dict(d=d,l=out[1][0],r=-out[-1][0],jn=jn,ls=out[1][1].max(1),rs=out[-1][1].max(1))
    pickle.dump(R,open('data/curbs_raw.pkl','wb'));wd=json.load(open('data/widths.json'))
    for w in sorted(W,key=lambda w:(w['name'],w['id'])):
        if w['id'] not in R: continue
        q=R[w['id']];k=~q['jn']
        if k.sum()<6: continue
        x=(q['l']-q['r'])[k];o=wd.get(str(w['id']),{}).get('w');print('%-22s %-10d %4d m old %-5s new %.1f (%.1f-%.1f) off %.1f %s'%(w['name'],w['id'],len(q['d']),o,np.median(x),*np.percentile(x,[10,90]),np.median((q['l']+q['r'])[k]/2),'<<' if o and abs(o-np.median(x))>1.2 else ''))
