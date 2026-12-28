"""One connected ground for the countryside: roads, shoulders, ditches, fields, ravines and the land up to 4 km beyond the border in a single triangulation, so there is no seam anywhere -> data/expand/land/mesh.npz"""
from land_roads import *
import land_over as OV
from scipy.spatial import Delaunay,cKDTree
from shapely.strtree import STRtree
import time
T0=time.time();say=lambda *a:print('%4.0f s'%(time.time()-T0),*a,flush=True)
smooth=lambda u:np.clip(u,0,1)**2*(3-2*np.clip(u,0,1));G1_=lambda g:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>.05]
FAR=4000.
def dens(ring,s):
    n=max(3,int(np.ceil(ring.length/s)));return shp.line_interpolate_point(ring,np.arange(n)/n,normalized=True)
import shapely as shp
def rings(g,s,least=0.):
    o=[]
    for p in G1_(g):
        for r in (p.exterior,*p.interiors):
            if r.length>least: o.append(shp.get_coordinates(dens(r,s)))
    return np.vstack(o) if o else np.zeros((0,2))
def fardem():
    from get_photo import FAR as F_,merc_box
    a=np.asarray(Image.open(f'{PH}/far_dem.tif')).astype('f4')-Z0;b=merc_box(*F_);return a,b
_f=None
def bare(p):
    """ground height without roads: 1 m model near, 10 m model beyond"""
    global _f
    p=np.asarray(p,float).reshape(-1,2);z=at('ground',p);g=grid('ground');i=((p[:,0]-W[0])).astype(int);j=((p[:,1]-W[2])).astype(int);ok=(i>1)&(j>1)&(i<NX-2)&(j<NY-2);ii,jj=np.clip(i,1,NX-2),np.clip(j,1,NY-2);ok&=(g[jj,ii]!=0)&(g[jj-1,ii-1]!=0)&(g[jj+1,ii+1]!=0)&(g[jj-1,ii+1]!=0)&(g[jj+1,ii-1]!=0)
    if (~ok).any():
        if _f is None: sys.path.insert(0,'data/expand');_f=fardem()
        a,b=_f;q=merc(p[~ok]);h,w=a.shape;z=z.astype(float);z[~ok]=MC(a,[(b[3]-q[:,1])/(b[3]-b[1])*h-.5,(q[:,0]-b[0])/(b[2]-b[0])*w-.5],order=1,mode='nearest')
    return z
def cross(k,u):
    """height across the road from the seven measured points"""
    x=np.clip((u+1)/2*6,0,5.999);j=x.astype(int);f=x-j;r=np.arange(len(k));return k[r,j]*(1-f)+k[r,j+1]*f
class Roads:
    """height of the road surfaces as one function: higher ranked roads keep their shape, lower ones run up to them"""
    def __init__(s,main,side):
        s.L=[]
        for r in sorted([r for r in side if r['group']=='minor' and len(r['P'])>3]+list(main),key=lambda r:(r['rank'],r['s'][-1])): s.L.append(s.pack([r],20))              # one by one, so two side streets also run up to each other
    @staticmethod
    def pack(R,k):
        f=lambda n:np.concatenate([r[n] for r in R]);o={n:f(n) for n in('P','t','n','h','z')};o['x']=f('k');o['end']=np.concatenate([np.r_[1,np.zeros(len(r['P'])-2),2] if not r['ring'] else np.zeros(len(r['P'])) for r in R]);o['kd']=cKDTree(o['P']);o['k']=k;return o
    def height(s,p,z,reach):
        """reach = how far (m) a road pulls the points beside it to its own height"""
        z=z.copy();reach=np.broadcast_to(reach,len(p));best=np.full(len(p),1e9)
        for r in s.L:
            m=float(r['h'].max()+reach.max()+2);lo,hi=r['P'].min(0)-m,r['P'].max(0)+m;k=np.where((p[:,0]>lo[0])&(p[:,0]<hi[0])&(p[:,1]>lo[1])&(p[:,1]<hi[1]))[0]
            if not len(k): continue
            d,i=r['kd'].query(p[k],distance_upper_bound=m);f=np.isfinite(d);k,i=k[f],i[f]
            if not len(k): continue
            v=p[k]-r['P'][i];a=(v*r['t'][i]).sum(1);o=(v*r['n'][i]).sum(1);dz=np.gradient(r['z'])[i]/ST;over=np.where(r['end'][i]==1,np.maximum(-a-ST,0),np.where(r['end'][i]==2,np.maximum(a-ST,0),0));h=r['h'][i];oo=np.clip(o,-h,h);b=np.hypot(np.maximum(abs(o)-h,0),over)
            zr=r['z'][i]+np.clip(a,-ST,ST)*np.clip(dz,-.2,.2)+cross(r['x'][i],oo/h)-.03*np.minimum(b,2.);w=1-smooth((b-.25)/reach[k]);z[k]=z[k]*(1-w)+zr*w;best[k]=np.minimum(best[k],b)
        return z,best
def corners(P,rank,free):
    """rounded inside corners where two roads meet; free(i,j) = pair without rounding (the two sides of a divided road)"""
    T=STRtree(P);a,b=T.query(P,predicate='intersects');out=collections.defaultdict(list)
    for i,j in zip(a,b):
        if i>=j or free(i,j): continue
        x=P[i].intersection(P[j])
        if x.area<1: continue
        r=8. if min(rank[i],rank[j])>20 else 5.5 if min(rank[i],rank[j])>10 else 2.5;z=x.buffer(r*2.2+3);u=P[i].union(P[j]).intersection(z);f=u.buffer(r).buffer(-r).difference(u).intersection(x.buffer(r*1.6+1))
        if f.area>.3: out[i if rank[i]<rank[j] else j].append(f)
    return out
CURBED=('Northwestern Avenue','Cumberland Avenue','Happy Hollow Road');LIFT_=.13
def lift(q,curb,allr,hard,UC,part=False):
    """share of the curb height (0..1) at points beside a curbed street"""
    on=[];off=[]
    for c,f in curb:
        e=np.roll(c,-1,0);g=np.roll(f,-1);m=np.maximum(np.ceil(np.linalg.norm(e-c,axis=1)/.25).astype(int),1);i=np.repeat(np.arange(len(c)),m);u=(np.arange(m.sum())-np.repeat(np.cumsum(m)-m,m))/m[i];p=c[i]+(e-c)[i]*u[:,None];b=f[i]&g[i];on.append(p[b]);off.append(c[f&~(np.roll(f,1)&g)])
    o=shp.segmentize(UC.boundary,.5);o=shp.get_coordinates(o);inr=allr.buffer(-.15);prepare(inr);off.append(o[contains_xy(inr,o[:,0],o[:,1])]);on,off=np.vstack(on),np.vstack(off);d=cKDTree(on).query(q,distance_upper_bound=7.,workers=-1)[0];r=np.where(np.isfinite(d),1-smooth((d-2.6)/3.4),0.);k=np.where(r>0)[0];r[k]*=smooth(cKDTree(off).query(q[k],workers=-1)[0]/2.);k=k[contains_xy(hard.buffer(.07),q[k,0],q[k,1])]           # the outline is simplified by up to 5 cm: its own points are the foot of the curb and stay down
    r[k]=0;return r
def notch(have,A):
    """the new road starts 1 m inside the old one, under its end, so neither a gap nor grass shows at a join"""
    old=unary_union([pickle.load(open(f,'rb'))['road'].buffer(0) for f in('data/shapes.pkl','x/south/data/shapes.pkl')]);n=unary_union([poly(r) for r in A if r['group'] in('main','minor') and r['h'].mean()>1.5]);w=n.intersection(have).intersection(have.boundary.buffer(1.1)).intersection(old.buffer(.8));w=unary_union([q for q in G1_(w) if q.area>1.]).buffer(.02);h=have.difference(w).buffer(0);h=max(G1_(h),key=lambda q:q.area);print('   roads that start under the old ones:',len(G1_(w)));return h
def off_decks(A,P):
    """what lies on a bridge (ramps that end there, a path on its side) is cut out of the ground, roads far below stay"""
    P=list(P)
    for r in A:
        if not r.get('deck'): continue
        g=OV.strip(r,.5);prepare(g);n=0
        for i,x in enumerate(A):
            if x is r: P[i]=P[i].difference(g);continue
            if not P[i].intersects(g): continue
            d=np.array([g.distance(Point(*v)) for v in x['P']]);m=d<=d.min()+.5
            if np.median(OV.zat(r,x['P'][m])-x['z'][m])>3.: continue                          # passes underneath
            P[i]=P[i].difference(g);n+=1
        print('   on the deck of',r['name'],':',n,'pieces cut')
    return P
def old_height(have):
    """height of what is already there, just inside its edge"""
    import land_check as LC
    A=[];e=have.boundary.buffer(12)
    for f in('build/final/west_lafayette/west_lafayette.kn5','x/south/build/final/west_lafayette/west_lafayette.kn5'):
        g,_=LC.tris([f])
        for t,n in g:
            q=t[:,:,[0,2]].mean(1);A.append(t[contains_xy(e,q[:,0],-q[:,1])])
    A=np.vstack(A);return lambda p:LC.drop(A,np.asarray(p,float))[0]
if __name__=='__main__':
    d=pickle.load(open(f'{D}/roads.pkl','rb'));main,side,R,have=d['main'],d['side'],d['region'],d['have'];B=border();have=notch(have,main+side);OW=box(X0,Y0,900,Y1).difference(R)          # the first map brings its own backdrop inside its window
    R=B.difference(have).buffer(0);R=unary_union([q for q in G1_(R) if q.area>200]);OW=OW.difference(R).buffer(0);prepare(R);prepare(have);dom=unary_union([B.buffer(FAR),box(X0-500,Y0-FAR,900+FAR,Y1+FAR)]).difference(unary_union([have,OW.buffer(.0)])).buffer(0);dom=max(G1_(dom),key=lambda q:q.area);prepare(dom);say('area %.1f km2, with the distance %.0f km2'%(R.area/1e6,dom.area/1e6))
    A=main+side;rk=np.array([r['rank'] for r in A]);P=[poly(r).difference(OV.strip(r,.5)) if r.get('deck') else poly(r) for r in A];pt=[r['part'] for r in A];F=corners(P,rk,lambda i,j:A[i]['one'] and A[j]['one'] and pt[i]==pt[j]=='bypass');P=[unary_union([p,*F[i]]) if i in F else p for i,p in enumerate(P)];P=[unary_union([p,*r['more']]).buffer(.02) if r.get('more') else p for r,p in zip(A,P)];P=off_decks(A,P);P=[p.difference(unary_union(r['isl']).buffer(0)) if r.get('isl') else p for r,p in zip(A,P)];say('corners rounded',len(F))
    grp=np.array([r['group'] for r in A]);U={g:unary_union([p for p,q in zip(P,grp) if q==g]).intersection(R.buffer(1.5)) for g in('main','minor','drive','path')};allr=unary_union(list(U.values())).simplify(.05);allr=unary_union([Polygon(p.exterior,[i for i in p.interiors if Polygon(i).area>3]) for p in G1_(allr)]).difference(have).buffer(0);prepare(allr);big=unary_union([U['main'],U['minor']]).difference(have);say('road polygons, area ha',round(allr.area/1e4,1))
    CU=[i for i,x in enumerate(A) if (i<len(main) and x['part']=='north' and x['name'] in CURBED and i not in(28,29,46)) or x['name'].startswith('Walmart') or (i<len(main) and x['part']=='north' and x['ring'])];P=[p if p.geom_type in('Polygon','MultiPolygon') else unary_union([q for q in getattr(p,'geoms',[]) if q.area>0]) for p in P];UC=unary_union([P[i] for i in CU]) if CU else Polygon();hard=unary_union([P[i] for i in range(len(A)) if grp[i] in('main','minor') or i in set(CU)]);prepare(hard)
    CB=UC.boundary.buffer(.4).union(UC.buffer(6.).intersection(hard.boundary.buffer(.4))) if CU else Polygon();CB=CB.difference(unary_union([OV.strip(r) for r in A if r.get('deck')]).buffer(25));prepare(CB);curb=[]          # edges with a raised curb: the town streets of the north and the Walmart car park, round the corners into the side streets
    seg=[];epts=[];ne=0;PG=[]
    for g_ in G1_(allr):                                                              # the outline is rebuilt from its sampled points, so triangles can follow it exactly
        rr=[]
        for r in (g_.exterior,*g_.interiors):
            c=shp.get_coordinates(dens(r,3.) if r.length>9 else dens(r,1.5))
            if r.intersects(CB): c=shp.get_coordinates(dens(r,1.));f_=contains_xy(CB,c[:,0],c[:,1]);c=c[f_|(np.arange(len(c))%3==0)]
            c=c[np.r_[True,np.linalg.norm(np.diff(c,axis=0),axis=1)>.4]]
            if len(c)<4: continue
            i=np.arange(len(c))+ne
            if r.intersects(CB): curb.append((c,contains_xy(CB,c[:,0],c[:,1])))
            seg.append(np.column_stack([i,np.roll(i,-1)]));epts.append(c);ne+=len(c);rr.append(c)
        if rr and Polygon(rr[0]).area>.5: PG.append(Polygon(rr[0],rr[1:]))
    allr=unary_union([g.buffer(0) for g in PG]);prepare(allr);edge=np.vstack(epts);sl=[]
    for r in A:                                                                       # edge of the paved shoulders on the bypass
        if not(r['part']=='bypass' and r['one']): continue
        inr_=r['h'][::2]>5.6;ot=unary_union([P[i] for i in range(len(A)) if A[i] is not r and grp[i] in('main','minor') and A[i]['P'].shape[0]>3 and P[i].distance(P[[a is r for a in A].index(True)])<1]).buffer(1.2)
        for f in(lambda h:h-3.05,lambda h:-h+1.2):
            c=r['P'][::2]+r['n'][::2]*f(r['h'][::2])[:,None];ok=inr_&contains_xy(allr.buffer(-.9),c[:,0],c[:,1])&~contains_xy(ot,c[:,0],c[:,1]);i=np.full(len(c),-1);i[ok]=np.arange(ok.sum())+ne;k_=np.where(ok[1:]&ok[:-1])[0];seg.append(np.column_stack([i[k_],i[k_+1]]));sl.append(c[ok]);ne+=int(ok.sum())
    seg=np.vstack(seg);fixed=np.vstack([edge]+sl);say('outline points',len(edge),'shoulder points',sum(map(len,sl)))
    pts=[];pri=[];mind=[]
    def add(q,k,m):
        if len(q): pts.append(np.asarray(q,float));pri.append(np.full(len(q),k));mind.append(np.full(len(q),m))
    add(fixed,1,.9);join_,js=[],[];nj=0;rb=R.buffer(2);prepare(rb)
    for g_ in G1_(have):                                                              # the rim of the old ground with all its corners
        for r in (g_.exterior,*g_.interiors):
            c=shp.get_coordinates(r.simplify(.06))[:-1];c=c[np.linalg.norm(c-np.roll(c,1,0),axis=1)>.3];e_=np.roll(c,-1,0);m_=np.maximum(np.ceil(np.linalg.norm(e_-c,axis=1)/2.4).astype(int),1);c=np.vstack([a+(b-a)*(np.arange(v)/v)[:,None] for a,b,v in zip(c,e_,m_)]);ok=contains_xy(rb,c[:,0],c[:,1]);i=np.where(ok,np.cumsum(ok)-1+nj,-1);s_=np.column_stack([i,np.roll(i,-1)]);js.append(s_[(s_>=0).all(1)]);join_.append(c[ok]);nj+=int(ok.sum())
    join_=np.vstack(join_);js=np.vstack(js);add(join_,0,.25);skirt=np.vstack([rings(have.buffer(-1.2),3.),rings(have.buffer(-3.6),4.)]);skirt=skirt[contains_xy(R.buffer(5),skirt[:,0],skirt[:,1])]                  # an apron tucked under the old ground, so no gap can show
    for r in A:                                                                       # points on the road itself
        k=2 if r['group']=='main' else 3;q=r['P'][::k if r['group']!='path' else 4];n=r['n'][::k if r['group']!='path' else 4];h=r['h'][::k if r['group']!='path' else 4]
        for f in((0,.36,-.36,.7,-.7) if r['h'].mean()>5.5 else (0,.55,-.55) if r['group']!='drive' and r['group']!='path' else (0,)): add(q+n*(h*f)[:,None],2,1.15)
    for w,s in((.75,3.),(2.,3.4),(3.6,4.),(5.4,4.6),(8.,6.),(12.,8.5),(18.,12.),(27.,17.)): add(rings(U['main'].buffer(w),s,40),3,.62 if w<1 else s*.42)
    for w,s in((.8,4.5),(3.,6.),(8.,9.)): add(rings(big.buffer(w),s,40),4,.7 if w<1 else s*.45)
    add(rings(B,8.),4,3.);st=22.
    def lattice(g,s,jit=.28):
        b=g.bounds;a=np.arange(b[0],b[2],s);c=np.arange(b[1],b[3],s*.866);rng=np.random.default_rng(int(s));X,Y=np.meshgrid(a,c);X=X+(np.arange(len(c))%2)[:,None]*s/2;q=np.column_stack([X.ravel(),Y.ravel()])+rng.uniform(-jit*s,jit*s,(X.size,2));return q[contains_xy(g,q[:,0],q[:,1])]
    add(lattice(R.buffer(-3),st),6,st*.5);n1=B.buffer(350);add(lattice(dom.intersection(n1).difference(B.buffer(4)),32.),7,14.);n2=B.buffer(1200);add(lattice(dom.intersection(n2).difference(n1),75.),7,30.);add(lattice(dom.difference(n2),170.),7,60.);add(rings(dom,60.),5,20.)
    q=np.vstack(pts);k=np.concatenate(pri);m=np.concatenate(mind);tag=np.full(len(q),-1);tag[k==1]=np.arange(len(fixed))
    out=~contains_xy(dom.buffer(.02),q[:,0],q[:,1])&(k!=0);q,k,m,tag=q[~out],k[~out],m[~out],tag[~out]
    def thin(q,k,m):
        """earlier kinds win; a point closer than its own distance to a kept one goes"""
        keep=np.zeros(len(q),bool);o=np.arange(len(q))
        for v in np.unique(k):
            i=np.where(k==v)[0]
            if keep.any(): d_=cKDTree(q[keep]).query(q[i],distance_upper_bound=float(m[i].max()))[0];i=i[~(d_<m[i])]
            if len(i)==0: continue
            c=np.floor(q[i]/(m[i][:,None]*.75)).astype(int);u=np.unique(np.column_stack([c,np.round(m[i]*100).astype(int)]),axis=0,return_index=True)[1];i=i[np.sort(u)];t=cKDTree(q[i]);pr=t.query_pairs(float(m[i].min()),output_type='ndarray');dead=np.zeros(len(i),bool)
            if len(pr): dead[pr.max(1)]=True
            keep[i[~dead]]=True
        return keep
    in_=contains_xy(allr,q[:,0],q[:,1]);ek=cKDTree(fixed);de=ek.query(q)[0];bad=((k==2)&(~in_|(de<1.15)))|((k>2)&(in_|(de<.5)));q,k,m,tag=q[~bad],k[~bad],m[~bad],tag[~bad];kp=thin(q,k,m)|(k==1);q,k,tag=q[kp],k[kp],tag[kp];say('points',len(q))
    # more points where the straight triangles miss the real ground
    N=cKDTree(np.vstack([r['P'] for r in main]));cand=lattice(R.buffer(-2),7.);dr=N.query(cand,workers=-1)[0];tol=np.interp(dr,[0,30,120,260,600],[.14,.18,.38,.7,1.3]);cz=bare(cand);from scipy.interpolate import LinearNDInterpolator as LI
    for it in range(4):
        t=Delaunay(q);e=abs(LI(t,bare(q))(cand)-cz);e=np.nan_to_num(e);b=np.where(e>tol)[0]
        if not len(b): break
        c=np.floor(cand[b]/np.interp(dr[b],[0,60,400],[7,9,16])[:,None]).astype(int);o=np.lexsort((-(e/tol)[b],c[:,1],c[:,0]));c=c[o];f=np.r_[True,(c[1:]!=c[:-1]).any(1)];new=cand[b[o[f]]];d_=cKDTree(q).query(new)[0];new=new[(d_>2.2)&~contains_xy(allr.buffer(.4),new[:,0],new[:,1])];say('round',it,'too far off',len(b),'added',len(new))
        if len(new)<200: break
        q=np.vstack([q,new]);k=np.r_[k,np.full(len(new),6)]
    # every piece of road edge must be a triangle side: split the ones that are not
    where=np.full(len(fixed),-1);i_=np.where(tag>=0)[0];where[tag[i_]]=i_;sg=where[seg];sg=sg[(sg>=0).all(1)];q=np.vstack([q,skirt]);k=np.r_[k,np.full(len(skirt),9)];cr_=[]
    for c,f in curb:                                                                  # the top of the curb: a row of points 16 cm outside the edge
        v=np.roll(c,-1,0)-np.roll(c,1,0);v/=np.linalg.norm(v,axis=1)[:,None]+1e-9;n_=np.column_stack([v[:,1],-v[:,0]]);g=c+n_*.16;w_=contains_xy(allr,g[:,0],g[:,1]);g[w_]=(c-n_*.16)[w_];f&=~contains_xy(allr,g[:,0],g[:,1])&contains_xy(R,g[:,0],g[:,1]);cr_.append(g[f])
    if curb: g=np.vstack(cr_);dq=cKDTree(q).query(g)[0];g=g[dq>.09];q=np.vstack([q,g]);k=np.r_[k,np.full(len(g),8)];say('curb points',len(g))
    i_=np.where(k==0)[0];sj=i_[cKDTree(q[i_]).query(join_)[1]][js];sj=sj[sj[:,0]!=sj[:,1]];sk_=np.r_[np.ones(len(sg),k.dtype),np.zeros(len(sj),k.dtype)];sg=np.vstack([sg,sj]);say('rim points',len(join_),'kept',len(i_))
    for it in range(9):
        t=Delaunay(q).simplices;n_=len(q);key=lambda a,b:np.minimum(a,b).astype('i8')*n_+np.maximum(a,b);E_=np.unique(np.concatenate([key(t[:,a],t[:,b]) for a,b in((0,1),(1,2),(2,0))]));miss=~np.isin(key(sg[:,0],sg[:,1]),E_);ln=np.linalg.norm(q[sg[:,0]]-q[sg[:,1]],axis=1);miss&=ln>.16
        say('road edges not followed yet:',int(miss.sum()),'of',len(sg))
        if not miss.any(): break
        b_=sg[miss];md=(q[b_[:,0]]+q[b_[:,1]])/2;i_=np.arange(len(md))+len(q);q=np.vstack([q,md]);k=np.r_[k,sk_[miss]];sk_=np.r_[sk_[~miss],sk_[miss],sk_[miss]];sg=np.vstack([sg[~miss],np.column_stack([b_[:,0],i_]),np.column_stack([i_,b_[:,1]])])
    # heights
    Z=Roads([q for r in main for q in OV.cut(r)],side);z0=bare(q);inr=contains_xy(allr.buffer(.05),q[:,0],q[:,1]);z,near_=Z.height(q,z0,np.where(inr,11.,4.2));v=(~inr)&(near_<1.3);rng=np.random.default_rng(3);z[v]-=(.035+.03*rng.random(v.sum()))*smooth(near_[v]/.5)
    H=old_height(have);i0=np.where(k==0)[0];jn=q[i0];c=np.array([shp.get_coordinates(have.buffer(-.12).boundary.interpolate(have.buffer(-.12).boundary.project(shp.points(p))))[0] for p in jn[:0]]) if 0 else None
    inn=have.buffer(-.15);bd=inn.boundary;in0=contains_xy(d['have'].buffer(-.2),jn[:,0],jn[:,1]);pp=shp.get_coordinates(shp.shortest_line(shp.points(jn),bd))[1::2];pp[in0]=jn[in0];hz=H(pp);ok=np.isfinite(hz)&(abs(np.nan_to_num(hz,nan=1e4)-bare(jn))<2.5);say('join points',len(jn),'without old ground',int((~ok).sum()));hz=np.where(ok,hz,hz[ok][cKDTree(jn[ok]).query(jn)[1]]);dl=hz-z[i0];say('step to the old ground before blending: median %.2f, 95%% %.2f, most %.2f m'%(np.median(abs(dl)),np.percentile(abs(dl),95),abs(dl).max()))
    jt=cKDTree(jn);dj,ij=jt.query(q,k=4,distance_upper_bound=30.);w=1/np.maximum(dj,.05)**2*np.isfinite(dj);ij=np.minimum(ij,len(jn)-1);cor=(dl[ij]*w).sum(1)/np.maximum(w.sum(1),1e-12)
    for i,x in enumerate(A):                                                              # a bridge that starts in the old town: its border runs through the creek below, the road beyond the bridge keeps its own height
        if x.get('old_end'):
            m=np.where(np.hypot(*(q-x['P'][x['deck'][0][1]]).T)<60)[0];cor[m]*=smooth(np.clip(shp.distance(shp.points(q[m]),P[i])/8.,0,1))
    z=z+np.where(np.isfinite(dj[:,0]),cor*(1-smooth(np.where(np.isfinite(dj[:,0]),dj[:,0],30)/28.)),0);z[i0]=hz-.004-.008*contains_xy(d['have'].buffer(-.2),jn[:,0],jn[:,1]);sk=k==9;z[sk]=H(q[sk])-.14;ns_=cKDTree(jn).query(q[sk])[1];z[sk]=np.where(np.isfinite(z[sk]),z[sk],hz[ns_]-.03)
    if curb:                                                                          # ground behind a curb lies 13 cm higher, down to nothing at driveways and where the curb ends
        z=z+LIFT_*lift(q,curb,allr,hard,UC)
    for r in A:                                                                       # ground under a bridge deck stays clear of it
        if r.get('deck'):
            g=OV.strip(r,.9);en=unary_union([LineString([r['P'][e]-r['n'][e]*9,r['P'][e]+r['n'][e]*9]) for ab in r['deck'] for e in ab]).buffer(.12);i=np.where(contains_xy(g,q[:,0],q[:,1])&~contains_xy(en,q[:,0],q[:,1])&~contains_xy(allr.buffer(.03),q[:,0],q[:,1]))[0];zd=OV.zat(r,q[i])-.75;say('ground under the deck of',r['name'],'points',len(i),'lowered',int((z[i]>zd).sum()));z[i]=np.minimum(z[i],zd)
    # water lies a little deeper than its surface
    wt=[]
    for x in osm():
        t=x.get('tags',{})
        if t.get('natural')=='water' or t.get('waterway')=='riverbank' or t.get('golf') in('water_hazard','lateral_water_hazard'):
            rs=[geo(x)] if x['type']=='way' and len(x['geometry'])>3 else [np.array(r.coords) for r in shp.get_parts(shp.line_merge(shp.multilinestrings([LineString(ll([(a['lat'],a['lon']) for a in mm['geometry']])) for mm in x.get('members',[]) if mm.get('role')=='outer' and mm.get('geometry')])))] if x['type']=='relation' else []
            for r in rs:
                if len(r)>3:
                    g=Polygon(r).buffer(0).intersection(dom)
                    if g.area>60: wt.append(g)
    WT=[]
    for g in wt:
        for p in G1_(g):
            i=np.where(contains_xy(p.buffer(-1.),q[:,0],q[:,1]))[0];lv=float(np.percentile(bare(lattice(p,max(3.,np.sqrt(p.area)/25))),30)) if p.area>60 else None
            if lv is None: continue
            WT.append((p,lv));dd=shp.distance(shp.points(q[i]),p.boundary);z[i]=np.minimum(z[i],lv-np.minimum(.15+.25*dd,1.6))
    say('water',len(WT),'ha',round(sum(p.area for p,_ in WT)/1e4,1))
    t=Delaunay(q);tri=t.simplices;cen=q[tri].mean(1);ar=shp.area(shp.polygons(q[tri]));keep=(contains_xy(dom,cen[:,0],cen[:,1])&(ar>1e-3))|((k[tri]==9).any(1)&(np.isin(k[tri],(0,9)).all(1))&(np.linalg.norm(q[tri]-q[tri][:,[1,2,0]],axis=2).max(1)<8.))
    tri=tri[keep];cen=cen[keep];lab=np.zeros(len(tri),'i4')
    for n,g in((4,U['path']),(3,U['drive']),(2,U['minor']),(1,U['main'])): prepare(g);lab[contains_xy(g.buffer(.01),cen[:,0],cen[:,1])&contains_xy(allr,cen[:,0],cen[:,1])]=n
    lab[contains_xy(allr,cen[:,0],cen[:,1])&(lab==0)]=2;far=~contains_xy(B,cen[:,0],cen[:,1])&~contains_xy(have.buffer(3),cen[:,0],cen[:,1]);lab[far]=-1
    a_,b_,c_=q[tri[:,0]],q[tri[:,1]],q[tri[:,2]];cr=(b_[:,0]-a_[:,0])*(c_[:,1]-a_[:,1])-(b_[:,1]-a_[:,1])*(c_[:,0]-a_[:,0]);tri[cr<0]=tri[cr<0][:,::-1]
    ar=abs(cr)/2;say('triangles',len(tri),'| road by label ha',{int(n):round(ar[lab==n].sum()/1e4,1) for n in(1,2,3,4)},'polygons ha',{g:round(U[g].intersection(R).area/1e4,1) for g in U},'| ground km2 %.1f, distance %.0f'%(ar[lab==0].sum()/1e6,ar[lab==-1].sum()/1e6))
    np.savez(f'{D}/mesh.npz',q=q.astype('f8'),z=z,k=k.astype('i1'),tri=tri.astype('i4'),lab=lab);pickle.dump(dict(U=U,allr=allr,B=B,have=have,R=R,dom=dom,OW=OW,water=WT,P=P,curb=curb,hard=hard,UC=UC,deck=unary_union([OV.strip(r) for r in A if r.get('deck')])),open(f'{D}/shapes.pkl','wb'));say('done')
