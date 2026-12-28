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
from scipy.ndimage import median_filter as MED,median_filter as MF,percentile_filter as PF,grey_closing as GC,label as LB
def build(c):
    """one road: stations with centre, half width, height, cross slope and crown"""
    raw=c['P'];s0=np.r_[0,np.cumsum(np.linalg.norm(np.diff(raw,axis=0),axis=1))];P=resample(raw);n0=len(P);tags=[None]*n0;ss=np.linspace(0,s0[-1],n0);st=[s0[t[0]] for t in c['tags']]+[1e12]
    ix=np.clip(np.searchsorted(st,ss+1e-6,side='right')-1,0,len(c['tags'])-1);tg=[c['tags'][i][1] for i in ix];hw=[kind(t) for t in tg];P=soft(P,3. if c['ring'] else 5.);t,n=frame(P);by=c['part']=='bypass' and c['one'];num=lambda t:int(str(t.get('lanes','0')).split(';')[0] or 0)
    ln=np.array([num(a) for a in tg]);nom=np.array([(max(l,2)*LANE+4.2 if by else l*3.5+.6 if l>2 else NOM.get(h,3.4)) for l,h in zip(ln,hw)],float)
    if c['ring']: nom[:]=6.6
    if c['one'] and not by and not c['ring']: nom=np.where(ln>1,ln*3.6+1.,5.6)
    if tg[0].get('half'): nom[:]=2*tg[0]['half']
    got=0.;l=-nom/2;r=nom/2
    if c['group']=='main' and not c['ring'] and len(P)>30:
        a,b=edges(P,n,float(np.median(nom)));a[abs(a)>nom*.5+4.5]=np.nan;b[abs(b)>nom*.5+4.5]=np.nan;ok=np.isfinite(a)&np.isfinite(b);got=float(ok.mean())
        if got>.35:
            W_=b-a;m=float(np.median(W_[ok]));lo,hi=(m*.86,m*1.16) if not by and ln.max()<=2 else (min(9.8,m*.8),m*1.9);bad=~ok|(W_<lo)|(W_>hi)
            a[bad]=np.nan;b[bad]=np.nan
            if np.isfinite(a).mean()>.2:
                k=61 if not by and ln.max()<=2 else 21;a=MF(fill(a),k,mode='nearest');b=MF(fill(b),k,mode='nearest');l,r=GF1(a,k/4,mode='nearest'),GF1(b,k/4,mode='nearest')
    mid=(l+r)/2;mid=GF1(mid,20 if not by else 10,mode='nearest');return finish(c,P+n*mid[:,None],np.maximum((r-l)/2,1.4),tg,ln,hw,[c['tags'][i][2] for i in ix],by,got)
KN=np.array([-1.,-.66,-.33,0.,.33,.66,1.])                                         # where the cross-section is measured, share of the half width
def finish(c,P,h,tg,ln,hw,ids,by,got):
    """heights along and across the road from the scan"""
    t,n=frame(P)
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];ea=np.clip(h*.62,1.,5.);g=lambda d:at('ground',P+n*np.asarray(d)[...,None]*np.ones((len(P),1)))
    z0=np.median([g(np.full(len(P),v)) for v in(-.8,0.,.8)],0);zl,zr=[np.mean([g(sg*(ea+v)) for v in(-.4,0,.4)],0) for sg in(-1,1)];zk=[np.median([g(q*(h-.35)+v) for v in(-.3,0,.3)],0) for q in KN];br=np.array(['bridge' in a and a['bridge']!='no' for a in tg]);spans=[]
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
            for v in(z0,zl,zr,*zk): v[a_:b_+1]=v[a_]*(1-w)+v[b_]*w
            spans.append((int(a),int(b)))
    sg=2.2 if c['group']=='main' else 3.5;z=GF1(z0,sg,mode='nearest');zl,zr=GF1(zl,sg*2.5,mode='nearest'),GF1(zr,sg*2.5,mode='nearest');zz=GF1(z0,sg*2.5,mode='nearest');e=np.clip((zr-zl)/(2*ea),-.09,.09);cr=np.clip((zz-(zl+zr)/2)/ea,.004,.032)
    if by: cr=np.clip(cr,.0,.022)
    nk=5. if c['group']=='main' else 6.;zk=np.array(zk).T;dk=GF1(MED(zk-z0[:,None],(9,1),mode='nearest'),nk,axis=0,mode='nearest');lin=np.clip(np.gradient(dk,axis=1)/(np.maximum(h,1)[:,None]*.33),-.10,.10);dk=np.cumsum(np.column_stack([np.zeros(len(P)),(lin[:,1:]+lin[:,:-1])/2*h[:,None]*.333]),1);dk-=dk[:,[3]]                   # slope across never above 10 %
    return dict(c,P=P,s=s,k=dk,t=t,n=n,h=GF1(h,3,mode='nearest'),z=z,e=GF1(e,3,mode='nearest'),c=GF1(cr,6,mode='nearest'),tags=tg,lanes=ln,ids=ids,hw=hw[len(hw)//2],bridge=spans,got=got,rank=RANK.get(hw[len(hw)//2],1)+(20 if c['group']=='main' else 10 if c['group']=='minor' else 0)+(3 if c['part']=='bypass' and c['group']=='main' else 0)-(.5 if c['ring'] else 0))
# what was read by eye on the unrolled aerial photos stays with the other traces in data/expand/land/hand.json (not in the repository):
# hand = lane edges (metres along, left, right), two = divided streets: through lanes and the whole pavement with its turn lanes, deck = bridges (metres along), open = paved junction middles
_H=json.load(open(f'{D}/hand.json')) if os.path.exists(f'{D}/hand.json') else {};HAND,TWO,DECK=({int(k):v for k,v in _H.get(q,{}).items()} for q in('hand','two','deck'))
def two(k,r):
    B,F=(np.array(q,float) for q in TWO[k]);s=r['s'];f=lambda q,i:GF1(np.interp(s,q[:,0],q[:,i]),4,mode='nearest');bl,br=f(B,1),f(B,2);g=np.arange(0,s[-1],1.);fl,fr=np.interp(g,F[:,0],F[:,1]),np.interp(g,F[:,0],F[:,2]);il,ir=np.interp(g,s,bl),np.interp(g,s,br);more=[]
    for a,b in((np.minimum(fl,il),il+.6),(ir-.6,np.maximum(fr,ir))):
        q=Polygon(np.vstack([at_line(r,g,a),at_line(r,g,b)[::-1]])).buffer(0).buffer(-.02);more.append(q)
    base={q:v for q,v in r.items() if q not in('P','s','t','n','h','z','e','c','k','tags','lanes','ids','hw','bridge','got','rank')};o=finish(base,r['P']+r['n']*((bl+br)/2)[:,None],(br-bl)/2,r['tags'],r['lanes'],[r['hw']]*len(s),r['ids'],False,r['got']);o['more']=more;o['two']=dict(s=g,bl=il,br=ir,fl=np.minimum(fl,il),fr=np.maximum(fr,ir));o['edge']='0.15 m photo';return o
def refine(k,r,E,opp):
    """second pass: pavement edges measured on the 0.15 m photo (land_marks.py)"""
    if k in TWO: return two(k,r)
    if k==35: r['h'][:]=4.15                                                      # two lanes round the roundabout
    e=E.get(k)
    if e is None or r['ring'] or (r['one'] and r['part']!='bypass' and k not in(28,29)): return r
    by=r['part']=='bypass' and r['one'];l,b,ql,qr=e['l'].copy(),e['r'].copy(),e['ql'],e['qr'];S_=e['s'];L=e.get('L')
    if L:                                                                          # the white lines are the surer guide where trees cover the edge
        w=L['w'];g=float(np.median(np.clip(b-w,.1,4.)[qr>.35])) if (qr>.35).any() else .4;b=np.where(qr>.22,np.maximum(b,w+.15),w+g)
        if 'a' in L: w=L['a'];g=float(np.median(np.clip(w-l,.1,4.)[ql>.35])) if (ql>.35).any() else .4;l=np.where(ql>.22,np.minimum(l,w-.15),w-g)
        elif 'y' in L: l=np.minimum(l,L['d']-3.75-.9)
    elif k in(28,29): l,b=(GF1(MED(v,21,mode='nearest'),4,mode='nearest') for v in(l,b))
    else:
        for v,q in((l,ql),(b,qr)): m=np.median(v[q>.35]);bad=(q<.2)|(abs(v-m)>max(1.1,.3*abs(m)));v[bad]=np.nan;v[:]=fill(v,m)
        l,b=GF1(l,2.,mode='nearest'),GF1(b,2.,mode='nearest')
    if by:                                                                         # median: paved right through to the other direction, or grass
        P=np.column_stack([np.interp(S_,r['s'],r['P'][:,i]) for i in(0,1)]);N=np.column_stack([np.interp(S_,r['s'],r['n'][:,i]) for i in(0,1)]);D_=np.full(len(S_),99.)
        for o in opp:
            d,i=cKD(o['P']).query(P);v=o['P'][i]-P;lat=(v*N).sum(1);f=(lat<-8)&(lat>-45)&(d<45)&((o['t'][i]*np.column_stack([-N[:,1],N[:,0]])).sum(1)<-.7);D_=np.where(f,np.minimum(D_,-lat),D_)
        o_=np.arange(e['T'].shape[1])*.1-e['T'].shape[1]*.05+.05;pv=np.array([np.mean(t[(o_>-max(min(dd/2+1,19),8))&(o_<-5.8)]>.5) if dd<90 else 0 for t,dd in zip(e['T'],D_)]);pv=MED(pv,9)>.62;l=np.where(pv,-D_/2-.6,np.maximum(l,-np.minimum(D_/2-.5,13.)));l=np.minimum(l,-4.6);l=GF1(MED(l,5,mode='nearest'),1.5,mode='nearest');r['paved_median']=pv
    for q in HAND.get(k,[]): q=np.array(q,float);m=(S_>=q[0,0])&(S_<=q[-1,0]);l[m]=np.interp(S_[m],q[:,0],q[:,1]);b[m]=np.interp(S_[m],q[:,0],q[:,2])
    l,b=np.interp(r['s'],S_,l),np.interp(r['s'],S_,b);mid=GF1((l+b)/2,4,mode='nearest');P=r['P']+r['n']*mid[:,None];P=np.column_stack([soft(P[:,i],2.) for i in(0,1)]);h=GF1((b-l)/2,1.5,mode='nearest');base={q:v for q,v in r.items() if q not in('P','s','t','n','h','z','e','c','k','tags','lanes','ids','hw','bridge','got','rank')};o=finish(base,P,np.maximum(h,1.4),r['tags'],r['lanes'],[r['hw']]*len(P),r['ids'],by,r['got']);o['edge']='0.15 m photo'
    if k in(13,15): o['isl']=[Polygon(np.vstack([at_line(r,g['s'],g['a']),at_line(r,g['s'],g['b'])[::-1]])).buffer(0).buffer(-.05) for g in e['isl'] if np.ptp(g['s'])>25 and not(k==15 and g['s'][0]>1250)]
    return o
def at_line(r,s,o):
    """offsets from a road's line -> map points"""
    return np.column_stack([np.interp(s,r['s'],r['P'][:,i])+np.interp(s,r['s'],r['n'][:,i])*o for i in(0,1)])
def reach_in(r,have,far=4.,by=5.):
    """a road that stops just short of the old ground is led on into it"""
    if r['ring']: return r
    for e in(0,-1):
        p=r['P'][e];q=p+r['t'][e]*(by+far)*(-1 if e==0 else 1)
        if have.contains(Point(*p)) or have.distance(Point(*p))>far or not have.contains(Point(*q)): continue
        m=int(np.ceil((by+far)/ST));N=len(r['P']);r=dict(r);a=np.arange(m,0,-1) if e==0 else np.arange(1,m+1);ext=p+r['t'][e]*(a[:,None]*ST*(-1 if e==0 else 1));put=(lambda x,y:np.concatenate([y,x])) if e==0 else (lambda x,y:np.concatenate([x,y]))
        for k in('t','n','h','z','e','c','k'): v=np.asarray(r[k]);r[k]=put(v,np.repeat(v[[e]],m,0))
        for k in('lanes','ids','tags'):
            v=r[k]
            if isinstance(v,np.ndarray): r[k]=put(v,np.repeat(v[[e]],m,0))
            elif len(v)==N: r[k]=[v[e]]*m+list(v) if e==0 else list(v)+[v[e]]*m
        r['P']=put(r['P'],ext);r['s']=np.r_[0,np.cumsum(np.linalg.norm(np.diff(r['P'],axis=0),axis=1))]
        if e==0: r['bridge']=[(x+m,y+m) for x,y in r['bridge']]
        print('led into the old ground:',r['name'][:24],r['group'],np.round(p,1),'by',m*ST,'m')
    return r
def fit_join(r,old,have,reach=45.):
    """where a road runs into the ground that is already built, its edges run into the edges of the old road"""
    P,n,h=r['P'],r['n'],r['h'];i_=contains_xy(have,P[:,0],P[:,1]);x=np.where(i_[1:]!=i_[:-1])[0]
    if not len(x) or r['ring']: return r,[]
    l,b=-h.copy(),h.copy();done=[]
    for j in x:
        inn,sg=(j,1) if i_[j] else (j+1,-1);best=None
        for e in(inn-sg,inn-2*sg,inn):
            if not 0<=e<len(P): continue
            g=LineString([P[e]-n[e]*16,P[e]+n[e]*16]).intersection(old)
            for q in getattr(g,'geoms',[g]):
                if q.geom_type!='LineString' or q.length<3: continue
                c=np.sort((np.array(q.coords)-P[e])@n[e]);c=(c[0],c[-1])
                if c[0]<1.5 and c[1]>-1.5: best=c;break
            if best: break
        if not best: done.append(None);continue
        k=inn;o=inn+sg*np.arange(int(reach/ST)+1);o=o[(o>=0)&(o<len(P))];u=1-np.arange(len(o))*ST/reach;u=u*u*(3-2*u);dl,db=best[0]-l[o[0]],best[1]-b[o[0]];
        if r['group']!='main': dl,db=np.clip([dl,db],-3.,3.);best=(l[o[0]]+dl,b[o[0]]+db)                        # side streets: never a wide flare where the cut runs along a junction
        l[o]+=dl*u;b[o]+=db*u;z=inn-sg*np.arange(1,8);z=z[(z>=0)&(z<len(P))];l[z],b[z]=best;done.append((round(float(dl),2),round(float(db),2),tuple(P[inn].round())))
    mid=(l+b)/2;base={q:v for q,v in r.items() if q not in('P','s','t','n','h','z','e','c','k','tags','lanes','ids','hw','bridge','got','rank')};P2=P+n*mid[:,None];return finish(base,P2,np.maximum((b-l)/2,1.2),r['tags'],r['lanes'],[r['hw']]*len(P),r['ids'],r['part']=='bypass' and r['one'],r['got']),done
from scipy.spatial import cKDTree as cKD
def poly(r,more=0.): a=r['P']-r['n']*(r['h']+more)[:,None];b=r['P']+r['n']*(r['h']+more)[:,None];return Polygon(np.vstack([a,b[::-1]])).buffer(0)
def others(R):
    """the remaining public streets inside the border (minor) and the first metres of drives and lots (drive)"""
    ids={p['id'] for p in picked()};net=unary_union([p['line'] for p in picked()]);G=golf();N=unary_union([net.buffer(75),*[box(*q) for q in G.get('whole',[])]]);prepare(R);NW=unary_union([p['line'] for p in picked() if p['part']=='north'] or [Point(0,0)]).buffer(22);o=[dict(id=-1-i,part='side',name=l['name'],tags=dict(highway='service',surface=l['surface'],half=l['half']),line=LineString(l['line']),group='drive') for i,l in enumerate(G.get('lots',[]))]
    for x in osm():
        t=x.get('tags',{})
        if x['type']!='way' or 'highway' not in t or x['id'] in ids or len(x['geometry'])<2: continue
        h=t['highway'];g=LineString(geo(x))
        if h.replace('_link','') in RANK: q=g.intersection(R);gr='minor'
        elif h=='service' or h=='track': q=g.intersection(N).intersection(R) if g.distance(net)<1.5 or t.get('service')!='driveway' else g.intersection(N.intersection(R));gr='drive'
        elif h in('cycleway',) or (h in('path','footway') and t.get('bicycle') in('designated','yes')): q=g.intersection(R);gr='path'
        elif h=='footway' and t.get('footway')=='sidewalk' and g.intersects(NW): q=g.intersection(NW).intersection(R);gr='path'     # sidewalks along the town streets of the north
        else: continue
        for v in getattr(q,'geoms',[q]):
            if v.geom_type=='LineString' and v.length>4 and x['id'] not in G.get('drop',[]): o.append(dict(id=x['id'],part='side',name=name(x),tags=t if gr!='path' else {**t,'highway':'path'},line=v,group=gr))
    return o
def region():
    """what the countryside builder has to cover: inside the new border, outside the ground that the town and South campus already have"""
    a=pickle.load(open('data/shapes.pkl','rb'))['area'];b=pickle.load(open('x/south/data/shapes.pkl','rb'))['area'];h=unary_union([a.buffer(0),b.buffer(0)]).buffer(.6).buffer(-.6);R=border().difference(h);R=max(getattr(R,'geoms',[R]),key=lambda q:q.area) if R.geom_type!='Polygon' else R;return R,h
if __name__=='__main__':
    R,have=region();print('to build %.1f km2'%(R.area/1e6));main=[build(c) for c in through(picked())];S=others(R)
    NOM.update(service=4.2,track=3.2,path=2.8);side=[build(c) for g in('minor','drive','path') for c in [q for p in S if p['id']<0 and p['group']==g for q in through([p])]+through([p for p in S if p['group']==g and p['id']>=0])]
    for r in side:
        if r['tags'][0].get('half'): r['h'][:]=r['tags'][0]['half'];r['c'][:]=0                                # car parks: as wide as on the photo, flat across
    pickle.dump(dict(main=main,side=side,region=R,have=have),open(f'{D}/roads_a.pkl','wb'))
    if os.path.exists(f'{D}/edges.pkl'): E=pickle.load(open(f'{D}/edges.pkl','rb'));by=[r for r in main if r['part']=='bypass' and r['one']];main=[refine(k,r,E,[o for o in by if o is not r]) for k,r in enumerate(main)]
    old=unary_union([pickle.load(open(f,'rb'))['road'].buffer(0) for f in('data/shapes.pkl','x/south/data/shapes.pkl')])
    for L in(main,side):
        for k,r in enumerate(L):
            if r['ring'] or any(t.get('junction') in('roundabout','circular') for t in r['tags'][:1]): r['rank']=40.                       # a roundabout keeps its shape, the approaches run up to it
            if r['group'] in('main','minor'):
                r=L[k]=reach_in(r,have)
                L[k],j=fit_join(r,old,have)
                if j: print('join',r['name'][:24],r['group'],'left/right edge moved by',j)
    import land_over as OV
    for k,(s0,s1) in DECK.items():                                                              # bridges over another road: heights from the scan again, the gap in the ground
        if k<len(main): r=main[k];a,b=np.searchsorted(r['s'],[s0,s1]);OV.heights(r,a,b,low=0. if str(k) in _H.get('oldend',{}) else .04);r['deck']=[(int(a),int(b))];r['bridge']=[];str(k) in _H.get('oldend',{}) and OV.start_on_old(r)
    for k,q in _H.get('open',{}).items():
        if int(k)<len(main): main[int(k)]['more']=[Polygon(v) for v in q]                          # the open middle of a junction, paved all over on the photo
    IS=[Polygon(q).buffer(0) for q in golf().get('islands',[])]                                 # grass islands of the car parks
    for r in side:
        if r['tags'][0].get('half') and IS: g=poly(r);r['isl']=[q for q in IS if q.intersects(g)]
    pickle.dump(dict(main=main,side=side,region=R,have=have),open(f'{D}/roads.pkl','wb'))
    for r in sorted(main,key=lambda r:-r['s'][-1])[:24]: g=np.degrees(np.arctan(np.gradient(r['z'],r['s'])));print(r['name'][:22],r['hw'],'one' if r['one'] else 'ring' if r['ring'] else '',round(r['s'][-1]),'m, seen %.0f%%'%(100*r['got']),'width',np.round(np.percentile(2*r['h'],[5,50,95]),1),'steepest %.1f%%'%(100*np.tan(np.radians(abs(g).max()))),'bank up to %.1f%%'%(100*abs(r['e']).max()),'crown %.1f%%'%(100*np.median(r['c'])),'bridges',[(round(float(r['P'][(a+b)//2][0])),round(float(r['P'][(a+b)//2][1])),round((b-a)*ST)) for a,b in r['bridge']])
    print(len(main),'main roads',round(sum(r['s'][-1] for r in main)/1e3,1),'km |',{g:(sum(r['group']==g for r in side),round(sum(r['s'][-1] for r in side if r['group']==g)/1e3,1)) for g in('minor','drive','path')})
