"""Roads of the countryside: centre lines from OpenStreetMap laid onto the aerial photo, measured widths, heights, bank and crown from the scan -> data/expand/land/roads.pkl"""
from land import *
import pickle,collections
ST=2.                                                    # metres between stations
NOM={'motorway':11.6,'trunk':11.6,'primary':7.4,'secondary':7.0,'tertiary':6.4,'unclassified':5.9,'residential':6.2,'living_street':5.5}
def resample(P,st=ST):
    P=np.asarray(P,float);P=P[np.r_[True,np.linalg.norm(np.diff(P,axis=0),axis=1)>1e-6]];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];n=max(int(round(s[-1]/st)),2);t=np.linspace(0,s[-1],n+1);return np.column_stack([np.interp(t,s,P[:,0]),np.interp(t,s,P[:,1])])
def soft(v,sig):
    """smooth along the line; the ends stay where they are"""
    v=np.asarray(v,float);n=len(v);k=min(int(4*sig)+1,n-1);a=2*v[0]-v[k:0:-1];b=2*v[-1]-v[-2:-k-2:-1];return GF1(np.concatenate([a,v,b]),sig,axis=0)[k:k+n]
def frame(P):
    t=np.gradient(P,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];return t,np.column_stack([t[:,1],-t[:,0]])          # along, to the right
def chains(pieces):
    """join pieces that simply follow each other: [(points, [(first station share, tags, id)], ends)]"""
    key=lambda p:(round(p[0],1),round(p[1],1));E=collections.defaultdict(list);L=[]
    for i,p in enumerate(pieces):
        c=np.array(p['line'].coords);L.append(c);E[key(c[0])].append((i,0));E[key(c[-1])].append((i,1))
    one=lambda i:pieces[i]['tags'].get('oneway')=='yes' or pieces[i]['tags'].get('junction')=='roundabout';used=set();out=[]
    def nxt(i,e):
        q=[a for a in E[key(L[i][-1 if e else 0])] if a!=(i,e)]
        if len(q)!=1 or q[0][0]==i: return None
        j,f=q[0]
        if one(i)!=one(j) or (one(i) and f==e): return None
        return j,f
    for i in range(len(L)):
        if i in used: continue
        seq=[(i,1)];used.add(i)                                              # (piece, end we leave by)
        for back in(0,1):
            while True:
                a,e=seq[-1] if not back else seq[0];q=nxt(a,e if not back else 1-e)
                if q is None or q[0] in used: break
                j,f=q;used.add(j)
                if not back: seq.append((j,1-f))
                else: seq.insert(0,(j,f))
        P=[];T=[]
        for j,e in seq:
            c=L[j] if e else L[j][::-1];T.append((len(P),pieces[j]['tags'],pieces[j]['id'],e));P+=[tuple(v) for v in c[(1 if P else 0):]]
        out.append(dict(P=np.array(P),tags=T,one=one(i),part=pieces[i]['part'],name=pieces[i]['name']))
    return out
def profile(P,n,reach=15.,dq=.25,sig=6.):
    """mean colour across the road: stations x offsets x 3, averaged along the road"""
    d=np.arange(-reach,reach+1e-6,dq);q=(P[:,None]+n[:,None]*d[None,:,None]).reshape(-1,2);c=at('photo',q).reshape(len(P),len(d),3);return d,GF1(c,sig,axis=0,mode='nearest')
def edges(P,n,w0,reach=None,out=(3.2,6.5)):
    """measured left and right pavement edge (offset from the line, nan where the colours do not tell)"""
    d,c=profile(P,n,reach or w0/2+out[1]+1.);C0=c[:,abs(d)<w0*.22].mean(1);o=[]
    for s in(-1,1):
        z=(d*s>w0/2+out[0])&(d*s<w0/2+out[1]);Cs=np.median(c[:,z],1);v=C0-Cs;l=(v*v).sum(1);t=((c-Cs[:,None])*v[:,None]).sum(2)/np.maximum(l,1e-6)[:,None];k=np.where(d*s>w0*.22)[0];k=k if s>0 else k[::-1];low=t[:,k]<.5;f=low.argmax(1);e=np.where(low.any(1),abs(d[k])[f],np.nan)
        e[l<8.**2]=np.nan;o.append(e*s)
    return o
RANK=dict(motorway=10,trunk=9,primary=8,secondary=7,tertiary=6,unclassified=5,residential=4,living_street=3);LANE=3.66
kind=lambda t:t['highway'].replace('_link','')
def through(pieces):
    """like chains(), but the straightest pair of ends also runs on across a junction, so the through road has one smooth profile"""
    key=lambda p:(round(p[0],1),round(p[1],1));E=collections.defaultdict(list);L=[np.array(p['line'].coords) for p in pieces]
    one=[p['tags'].get('oneway')=='yes' or p['tags'].get('junction') in('roundabout','circular') for p in pieces];ring=[p['tags'].get('junction') in('roundabout','circular') for p in pieces]
    for i,c in enumerate(L): E[key(c[0])].append((i,0));E[key(c[-1])].append((i,1))
    def leave(a):                                                                      # direction in which the piece leaves the node
        c=L[a[0]] if a[1]==0 else L[a[0]][::-1];g=LineString(c);q=np.array(g.interpolate(min(12.,g.length)).coords[0])-c[0];return q/max(np.linalg.norm(q),1e-9)
    mate={}
    for k,ends in E.items():
        C=[]
        for a in range(len(ends)):
            for b in range(a+1,len(ends)):
                x,y=ends[a],ends[b]
                if x[0]==y[0] or one[x[0]]!=one[y[0]] or ring[x[0]]!=ring[y[0]] or (one[x[0]] and x[1]==y[1]): continue
                c=-float(leave(x)@leave(y))
                if c>.80 or (len(ends)==2 and c>-.2): C.append((c+.3*(pieces[x[0]]['name']==pieces[y[0]]['name'])+.2*(kind(pieces[x[0]]['tags'])==kind(pieces[y[0]]['tags'])),x,y))
        for c,x,y in sorted(C,reverse=True):
            if x not in mate and y not in mate: mate[x]=y;mate[y]=x
    used=set();out=[]
    for i in range(len(L)):
        if i in used: continue
        a=(i,0);seen={i}
        while a in mate and mate[a][0] not in seen: b=mate[a];seen.add(b[0]);a=(b[0],1-b[1])          # walk back to the beginning
        if one[a[0]] and a[1]==1: a=(a[0],1)
        P=[];T=[];j,e=a
        while True:
            used.add(j);c=L[j] if e==0 else L[j][::-1];T.append((len(P) and len(P)-1,pieces[j]['tags'],pieces[j]['id'],e==0));P+=[tuple(v) for v in c[(1 if P else 0):]];n=mate.get((j,1-e))
            if n is None or n[0] in used: break
            j,e=n
        P=np.array(P)
        if one[j] and T[0][3] is False: P=P[::-1];T=None
        q=pieces[i];out.append(dict(P=P,tags=T or [(0,q['tags'],q['id'],True)],one=one[i],ring=ring[i],part=q['part'],name=q['name'],group=q.get('group','main')))
    return out
def fill(v,w=None):
    """gaps closed along the line"""
    k=np.isfinite(v);return np.interp(np.arange(len(v)),np.where(k)[0],v[k]) if k.any() else np.full(len(v),w)
from scipy.ndimage import median_filter as MF,percentile_filter as PF,grey_closing as GC,label as LB
def build(c):
    """one road: stations with centre, half width, height, cross slope and crown"""
    raw=c['P'];s0=np.r_[0,np.cumsum(np.linalg.norm(np.diff(raw,axis=0),axis=1))];P=resample(raw);n0=len(P);tags=[None]*n0;ss=np.linspace(0,s0[-1],n0);st=[s0[t[0]] for t in c['tags']]+[1e12]
    ix=np.clip(np.searchsorted(st,ss+1e-6,side='right')-1,0,len(c['tags'])-1);tg=[c['tags'][i][1] for i in ix];hw=[kind(t) for t in tg];P=soft(P,3. if c['ring'] else 5.);t,n=frame(P);by=c['part']=='bypass' and c['one'];num=lambda t:int(str(t.get('lanes','0')).split(';')[0] or 0)
    ln=np.array([num(a) for a in tg]);nom=np.array([(max(l,2)*LANE+4.2 if by else l*3.5+.6 if l>2 else NOM.get(h,3.4)) for l,h in zip(ln,hw)],float)
    if c['ring']: nom[:]=6.6
    if c['one'] and not by and not c['ring']: nom=np.where(ln>1,ln*3.6+1.,5.6)
    got=0.;l=-nom/2;r=nom/2
    if c['group']=='main' and not c['ring'] and len(P)>30:
        a,b=edges(P,n,float(np.median(nom)));a[abs(a)>nom*.5+4.5]=np.nan;b[abs(b)>nom*.5+4.5]=np.nan;ok=np.isfinite(a)&np.isfinite(b);got=float(ok.mean())
        if got>.35:
            W_=b-a;m=float(np.median(W_[ok]));lo,hi=(m*.86,m*1.16) if not by and ln.max()<=2 else (min(9.8,m*.8),m*1.9);bad=~ok|(W_<lo)|(W_>hi)
            a[bad]=np.nan;b[bad]=np.nan
            if np.isfinite(a).mean()>.2:
                k=61 if not by and ln.max()<=2 else 21;a=MF(fill(a),k,mode='nearest');b=MF(fill(b),k,mode='nearest');l,r=GF1(a,k/4,mode='nearest'),GF1(b,k/4,mode='nearest')
    mid=(l+r)/2;mid=GF1(mid,20 if not by else 10,mode='nearest');P=P+n*mid[:,None];t,n=frame(P);h=np.maximum((r-l)/2,1.4)
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];ea=np.clip(h*.62,1.,5.);g=lambda d:at('ground',P+n*np.asarray(d)[...,None]*np.ones((len(P),1)))
    z0=np.median([g(np.full(len(P),v)) for v in(-.8,0.,.8)],0);zl,zr=[np.mean([g(sg*(ea+v)) for v in(-.4,0,.4)],0) for sg in(-1,1)];br=np.array(['bridge' in a and a['bridge']!='no' for a in tg]);spans=[]
    raw=z0.copy();wd=min(40,len(P)//3)                                                     # decks are missing in the height model: a sharp-edged gap in the road that closes again within 80 m is a bridge or culvert
    if c['group']=='main' and wd>8:
        x_=np.arange(len(P));tr=GF1(raw,40,mode='nearest');f=GC(raw-tr,wd,mode='nearest')-(raw-tr);l_,n_=LB(f>.35);G_=abs(np.gradient(raw,ST))
        for k in range(1,n_+1):
            q=np.where(l_==k)[0];w=slice(max(q[0]-2,0),q[-1]+3)
            if f[q].max()>.8 and G_[w][:len(q)//2+2].max()>.20 and G_[w][len(q)//2:].max()>.20 and q[0]>3 and q[-1]<len(P)-4: br[max(q[0]-1,0):q[-1]+2]=True
    if br.any():
        e=np.where(np.diff(np.r_[0,br.astype(int),0]))[0].reshape(-1,2)
        for a,b in e:
            a_,b_=max(a-4,0),min(b+4,len(P)-1);w=np.linspace(0,1,b_-a_+1);w=w*w*(3-2*w)
            for v in(z0,zl,zr): v[a_:b_+1]=v[a_]*(1-w)+v[b_]*w
            spans.append((int(a),int(b)))
    sg=2.2 if c['group']=='main' else 3.5;z=GF1(z0,sg,mode='nearest');zl,zr=GF1(zl,sg*2.5,mode='nearest'),GF1(zr,sg*2.5,mode='nearest');zz=GF1(z0,sg*2.5,mode='nearest');e=np.clip((zr-zl)/(2*ea),-.09,.09);cr=np.clip((zz-(zl+zr)/2)/ea,.004,.032)
    if by: cr=np.clip(cr,.0,.022)
    return dict(c,P=P,s=s,t=t,n=n,h=GF1(h,3,mode='nearest'),z=z,e=GF1(e,3,mode='nearest'),c=GF1(cr,6,mode='nearest'),tags=tg,lanes=ln,ids=[c['tags'][i][2] for i in ix],hw=hw[len(hw)//2],bridge=spans,got=got,rank=RANK.get(hw[len(hw)//2],1)+(20 if c['group']=='main' else 10 if c['group']=='minor' else 0)+(3 if c['part']=='bypass' and c['group']=='main' else 0)-(.5 if c['ring'] else 0))
def poly(r,more=0.): a=r['P']-r['n']*(r['h']+more)[:,None];b=r['P']+r['n']*(r['h']+more)[:,None];return Polygon(np.vstack([a,b[::-1]])).buffer(0)
def others(R):
    """the remaining public streets inside the border (minor) and the first metres of drives and lots (drive)"""
    ids={p['id'] for p in picked()};net=unary_union([p['line'] for p in picked()]);N=net.buffer(75);prepare(R);o=[]
    for x in osm():
        t=x.get('tags',{})
        if x['type']!='way' or 'highway' not in t or x['id'] in ids or len(x['geometry'])<2: continue
        h=t['highway'];g=LineString(geo(x))
        if h.replace('_link','') in RANK: q=g.intersection(R);gr='minor'
        elif h=='service' or h=='track': q=g.intersection(N).intersection(R) if g.distance(net)<1.5 or t.get('service')!='driveway' else g.intersection(N.intersection(R));gr='drive'
        elif h in('cycleway',) or (h in('path','footway') and t.get('bicycle') in('designated','yes')): q=g.intersection(R);gr='path'
        else: continue
        for v in getattr(q,'geoms',[q]):
            if v.geom_type=='LineString' and v.length>4: o.append(dict(id=x['id'],part='side',name=name(x),tags=t if gr!='path' else {**t,'highway':'path'},line=v,group=gr))
    return o
def region():
    """what the countryside builder has to cover: inside the new border, outside the ground that the town and South campus already have"""
    a=pickle.load(open('data/shapes.pkl','rb'))['area'];b=pickle.load(open('x/south/data/shapes.pkl','rb'))['area'];h=unary_union([a.buffer(0),b.buffer(0)]).buffer(.6).buffer(-.6);R=border().difference(h);R=max(getattr(R,'geoms',[R]),key=lambda q:q.area) if R.geom_type!='Polygon' else R;return R,h
if __name__=='__main__':
    R,have=region();print('to build %.1f km2'%(R.area/1e6));main=[build(c) for c in through(picked())];S=others(R)
    NOM.update(service=4.2,track=3.2,path=2.8);side=[build(c) for g in('minor','drive','path') for c in through([p for p in S if p['group']==g])]
    pickle.dump(dict(main=main,side=side,region=R,have=have),open(f'{D}/roads.pkl','wb'))
    for r in sorted(main,key=lambda r:-r['s'][-1])[:24]: g=np.degrees(np.arctan(np.gradient(r['z'],r['s'])));print(r['name'][:22],r['hw'],'one' if r['one'] else 'ring' if r['ring'] else '',round(r['s'][-1]),'m, seen %.0f%%'%(100*r['got']),'width',np.round(np.percentile(2*r['h'],[5,50,95]),1),'steepest %.1f%%'%(100*np.tan(np.radians(abs(g).max()))),'bank up to %.1f%%'%(100*abs(r['e']).max()),'crown %.1f%%'%(100*np.median(r['c'])),'bridges',[(round(float(r['P'][(a+b)//2][0])),round(float(r['P'][(a+b)//2][1])),round((b-a)*ST)) for a,b in r['bridge']])
    print(len(main),'main roads',round(sum(r['s'][-1] for r in main)/1e3,1),'km |',{g:(sum(r['group']==g for r in side),round(sum(r['s'][-1] for r in side if r['group']==g)/1e3,1)) for g in('minor','drive','path')})
