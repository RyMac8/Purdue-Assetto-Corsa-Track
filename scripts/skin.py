"""Step 11b: the look of everything. Repaints ground, streets, walks, walls and buildings with CC0 photo textures (see TEXTURES.md) and real photo colours.
Reads build/west_lafayette/*.kn5, writes build/skin/*.kn5. Meshes are kept byte for byte, so driving is not affected.   skin.py [ground] [streets] [houses] [trees] [props]"""
from common import *
import sys,io,pickle,zlib;sys.path.insert(0,'scripts')
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter as GF,distance_transform_edt as EDT,zoom
import kn5edit
from kn5write import dds
SRC,OUT='build/west_lafayette','build/skin';TX=2048;CH=208.;PX=TX/CH
def cc(a,kind='Color',n=1024,tile=1):
    """a CC0 photo texture as an array 0-255, optionally repeated tile x tile inside"""
    im=Image.open(f'data/cc0/{a}/'+next(f for f in os.listdir(f'data/cc0/{a}') if f.endswith(f'_{kind}.jpg'))).convert('RGB').resize((n//tile,n//tile),Image.LANCZOS);v=np.asarray(im).astype('f4');return np.tile(v,(tile,tile,1)) if tile>1 else v
def wrapblur(a,s): return np.dstack([GF(a[...,k],s,mode='wrap') for k in range(a.shape[2])]) if a.ndim==3 else GF(a,s,mode='wrap')
def neutral(a,k=1.,hp=.09,col=1.):
    """photo texture -> multiplier around 1: large light and dark patches taken out so that the repeat does not show. col = how much of its own colour variation stays"""
    L=a.mean(2);n=len(L);r=L/np.maximum(wrapblur(L,n*hp),1);r/=r.mean();c=a/np.maximum(L,1)[...,None];c/=c.mean((0,1));return (1+(r-1)*k)[...,None]*(1+(c-1)*col)
img=lambda a:Image.fromarray(np.clip(a,0,255).astype('u1'))
def noise(shape,s,seed):
    """smooth noise, mean 0, deviation 1; s in pixels"""
    r=np.random.default_rng(seed)
    if s<6: a=GF(r.normal(size=shape).astype('f4'),s,mode='wrap')
    else: q=s/4;k=(int(np.ceil(shape[0]/q))+3,int(np.ceil(shape[1]/q))+3);a=zoom(GF(r.normal(size=k).astype('f4'),4,mode='wrap'),q,order=1)[:shape[0],:shape[1]]
    return (a-a.mean())/a.std()
_W={}
def world(x,y,s,seed,n=TX):
    """noise fixed to the map, the same in neighbouring pictures; s in metres"""
    k=(s,seed)
    if k not in _W: g=max(s/5,.1);m=int((1600 if s>=2.5 else 80)/g);q=noise((m,m),s/g,seed) if s<2.5 else noise((m,m),s/g,seed);_W[k]=(g,q)
    g,a=_W[k];t=(np.arange(n)+.5)/n*CH;i=((y+CH-t-Y0+900)/g)%(len(a)-1);j=((x+t-X0+900)/g)%(len(a)-1);i0,j0=i.astype(int),j.astype(int);fi,fj=(i-i0)[:,None].astype('f4'),(j-j0)[None].astype('f4')
    return (a[i0][:,j0]*(1-fj)+a[i0][:,j0+1]*fj)*(1-fi)+(a[i0+1][:,j0]*(1-fj)+a[i0+1][:,j0+1]*fj)*fi
def polys(g): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and not q.is_empty]
def raster(gs,x,y,n=TX,w=None):
    """shapes -> mask 0/1, at n pixels per picture"""
    im=Image.new('L',(n,n));d=ImageDraw.Draw(im);k=n/CH;f=lambda c:[((a-x)*k,(y+CH-b)*k) for a,b in np.asarray(c)[:,:2]]
    for g in gs:
        if w is None:
            d.polygon(f(g.exterior.coords),fill=1)
            for h in g.interiors: d.polygon(f(h.coords),fill=0)
        else: d.line(f(g),fill=1,width=max(1,round(w*k)),joint='curve')
    return np.asarray(im).astype(bool)
C={}
def ctx():
    """everything the painters need, loaded once per process"""
    if C: return C
    from shapely.strtree import STRtree
    from shapely.geometry import LineString,Polygon,box,Point
    import ground as GR,pave as PV,edges as ED
    sh=pickle.load(open('data/shapes.pkl','rb'));C.update(GR=GR,PV=PV,ED=ED,road=polys(sh['road']));C['rt']=STRtree(C['road']);hp=polys_list(pickle.load(open('data/houses.pkl','rb'))['polys'])
    E=GR.shapes();C['bld']=hp;C['bt']=STRtree(hp);C['park']=[Polygon(g) for g in E['park'] if len(g)>3];C['svc']=[(LineString(g),w) for g,w in E['svc'] if len(g)>1];C['trunk']=np.array(pickle.load(open('data/trunks.pkl','rb')));C['ways']=[w for w in ways() if ED.has(w['id'])];C['cls']=np.load('data/padclass.npy',mmap_mode='r');C['pv']=np.load('data/pave_at.npy',mmap_mode='r')
    C['aisle']=[LineString(ll([(p['lat'],p['lon']) for p in x['geometry']])) for x in GR.osm() if x['type']=='way' and len(x.get('geometry',[]))>1 and x.get('tags',{}).get('service')=='parking_aisle']
    tags={x['id']:x.get('tags',{}) for x in GR.osm() if x['type']=='way'};C['gravelways']=[LineString(ll([(p['lat'],p['lon']) for p in x['geometry']])) for x in GR.osm() if x['type']=='way' and len(x.get('geometry',[]))>1 and x.get('tags',{}).get('highway') in('service','track') and x['tags'].get('surface') in('gravel','unpaved','dirt','compacted')]
    return C
def grid(a,x,y,n=1024,q=.5):
    """part of a map-wide half-metre grid, smoothly enlarged"""
    t=(np.arange(n)+.5)/n*CH;i=(y+CH-t-Y0)/q-.5;j=(x+t-X0)/q-.5;i=np.clip(i,0,a.shape[0]-1.001);j=np.clip(j,0,a.shape[1]-1.001);i0,j0=i.astype(int),j.astype(int);fi,fj=(i-i0)[:,None].astype('f4'),(j-j0)[None].astype('f4');s=np.asarray(a[i0.min():i0.max()+2,j0.min():j0.max()+2]).astype('f4');i0-=i0.min();j0-=j0.min()
    return (s[i0][:,j0]*(1-fj)+s[i0][:,j0+1]*fj)*(1-fi)+(s[i0+1][:,j0]*(1-fj)+s[i0+1][:,j0+1]*fj)*fi
def classes():
    """which unmapped pavement is a gravel pad (small, warm in colour, off the lanes) -> data/padclass.npy; paved share -> data/pave_at.npy; half-metre grids, row 0 = south"""
    import pave as PV,ground as GR
    from scipy.ndimage import label,binary_opening
    H,W=PV.H_,PV.W_;xs=X0+(np.arange(W)+.5)*.5;ys=Y0+(np.arange(H)+.5)*.5;P=np.vstack([PV.at(*np.meshgrid(xs,ys[i:i+400]),.35).astype('f4') for i in range(0,H,400)]);np.save('data/pave_at.npy',P)
    L=[];G=[]
    for x in GR.osm():
        t=x.get('tags',{})
        if x['type']!='way' or len(x.get('geometry',[]))<2 or t.get('highway') not in('service','track'): continue
        g=ll([(p['lat'],p['lon']) for p in x['geometry']]);(G if t.get('surface') in('gravel','unpaved','dirt','compacted') else L).append((g,{'alley':6.,'driveway':4.2}.get(t.get('service'),17.)))
    lane=PV.ras([],L);gr=PV.ras([],[(g,5.) for g,_ in G]);rd=PV.ras([np.array(q.exterior.coords) for q in polys(pickle.load(open('data/shapes.pkl','rb'))['road'].buffer(2.2))]);hole=PV.ras([np.array(h.coords) for q in polys(pickle.load(open('data/shapes.pkl','rb'))['road'].buffer(2.2)) for h in q.interiors]);rd&=~hole
    walk=PV.ras([],[(g,w+1.2) for g,w in GR.shapes()['path']]);pad=(P>.5)&~lane&~rd&~walk;l,n=label(pad);A=np.bincount(l.ravel())*.25;f=ort_warm(xs,ys);wm=np.bincount(l.ravel(),f.ravel())/np.maximum(A*4,1);ok=(A<700)&(A>12)&(wm>.028);ok[0]=False;yy,xx=np.mgrid[-3:4,-3:4];g=(binary_opening(ok[l],xx*xx+yy*yy<=9)|gr).astype('u1')
    aisle=PV.ras([],[(ll([(p['lat'],p['lon']) for p in x['geometry']]),19.) for x in GR.osm() if x['type']=='way' and x.get('tags',{}).get('service')=='parking_aisle' and len(x.get('geometry',[]))>1])
    l2,n2=label(P<.5);A2=np.bincount(l2.ravel())*.25;sh_=np.bincount(l2.ravel(),aisle.ravel())*.25/np.maximum(A2,1);isl=(A2<380)&(sh_>.55);isl[0]=False;g=np.where(isl[l2]&(l2>0),2,g).astype('u1');print('false lawn inside parking lots: %d spots, %.0f m2'%(isl.sum(),A2[isl].sum()))
    pk=PV.ras([np.array(q) for q in GR.shapes()['park'] if len(q)>3],[]);cg=pad&~pk&(xs[None]<-430)&~gr.astype(bool);g[cg]=3;print('concrete plazas on campus %.0f m2'%(cg.sum()*.25))   # Purdue's unmapped paving is concrete, not gravel
    np.save('data/padclass.npy',g);print('gravel pads %d, %.0f m2; left as asphalt %.0f m2'%(ok.sum(),A[ok].sum(),A[1:][~ok[1:]].sum()))
def ort_warm(xs,ys):
    """how warm (red over blue) the photo is at every half metre"""
    import ground as GR
    o=np.zeros((len(ys),len(xs)),'f4')
    for i in range(0,len(ys),400):
        e,n=np.meshgrid(xs,ys[i:i+400]);m=merc(np.column_stack([e.ravel(),n.ravel()]));c=np.clip(((m[:,0]-GR.M['x0'])/GR.M['px']).astype(int),0,GR.ort.shape[1]-1);r=np.clip(((GR.M['y1']-m[:,1])/GR.M['px']).astype(int),0,GR.ort.shape[0]-1);p=GR.ort[r,c].astype('f4');o[i:i+400]=((p[:,0]-p[:,2])/np.maximum(p.mean(1),25)).reshape(e.shape)
    return GF(o,2)
def polys_list(L): return [q for g in L for q in polys(g)]
def near(tree,items,x,y):
    from shapely.geometry import box
    return [items[i] for i in tree.query(box(x-2,y-2,x+CH+2,y+CH+2))]
def up(a,n=TX): return zoom(a,n/a.shape[0],order=1) if a.shape[0]!=n else a
def even(L,w,s):
    """typical brightness of a surface round each point, with cars, paint and shadows left out. Works on a quarter-size picture"""
    q=L[::4,::4];k=w[::4,::4].astype('f4');ok=k*(q>70)*(q<200);b=s/4;m=GF(q*ok,b*1.5)/np.maximum(GF(ok,b*1.5),1e-3);m=np.where(GF(ok,b*1.5)>.004,m,130)
    for _ in range(2): ok=k*(np.abs(q-m)<26);d=GF(ok,b);m=np.where(d>.01,GF(q*ok,b)/np.maximum(d,1e-3),m)
    return np.clip(up(GF(m,b*.5)),80,190)
LAWN,LOT,GRAVEL,WALK,SOIL=[np.array(c,'f4') for c in((76,95,50),(99,99,98),(158,150,133),(176,171,160),(96,80,60))]
def ground(x,y):
    """lawn, old asphalt lots and alleys, gravel pads, concrete walks, soil; light taken away under trees and beside buildings. Returns picture and layer mask"""
    c=ctx();GR,PV=c['GR'],c['PV'];p,e,n=GR.photo(x,y,1024);L=p.mean(2);pv=grid(c['pv'],x,y);walk=np.maximum(GR.mask(x,y,'path',1024).astype('f4'),np.clip(GF(grid(np.asarray(c['cls'])==3,x,y),1.2)*4.-1.5,0,1).astype('f4'));real=up(GF(GR.mask(x,y,'path',1024).astype('f4'),.5));sc=lambda a,s:up(GF(a,s))
    pave=np.maximum(np.clip((GF(pv,.8)-.40)/.2,0,1),GF(walk,.6)*.95)
    nr=lambda L:[g for g in L if g.bounds[0]<x+CH+9 and g.bounds[2]>x-9 and g.bounds[1]<y+CH+9 and g.bounds[3]>y-9];ln=lambda L,w:raster([np.array(g.coords) for g in nr(L)],x,y,1024,w).astype('f4') if nr(L) else np.zeros((1024,1024),'f4')
    lane_=GF(np.maximum(ln(c['aisle'],5.4),ln([g for g,w in c['svc'] if w>4],3.6)),1.);lotz=GF(ln(c['aisle'],15.),3.);pave=np.maximum(pave,np.clip((GF(pv,1.2)-.14)/.22,0,1)*np.clip(lotz*1.4,0,1));pave=np.maximum(pave,lane_*np.clip(GF(pv,3.)*3,0,1))          # driving lanes and stalls are paved: no green smudges where a tree or car hid the asphalt
    rd=raster([b for q in near(c['rt'],c['road'],x,y) for b in polys(q.buffer(2.2))],x,y,1024);gr=np.clip(GF(grid(np.asarray(c['cls'])==1,x,y),2.)*2.2-.6,0,1);fill=np.clip(GF(grid(np.asarray(c['cls'])==2,x,y),1.2)*3.-.3,0,1);pave=np.maximum(pave,fill)
    from scipy.ndimage import label as LB_
    lb,_n=LB_(pave<.93);ar=np.bincount(lb.ravel());sm=(ar<18*k_*k_ if (k_:=1024/CH) else 0);sm[0]=False;pave=np.maximum(pave,GF((sm[lb]&(lotz>.25)).astype('f4'),1.6)*1.7).clip(0,1)                      # no scraps of lawn smaller than 18 m2 inside a lot
    g,gr,w_=1-up(pave),up(gr),sc(walk,.5);e1,e2=world(x,y,.35,1),world(x,y,1.1,2);ed=lambda q:np.clip(q*(1-q)*9,0,1);g=np.clip((g-.5+ed(g)*(.13*e1+.1*e2))*4.6+.5,0,1);gr=np.clip((gr-.5+ed(gr)*.16*e1)*3+.5,0,1)*(1-g)          # ragged edges only where there is an edge: no specks of lawn or gravel in the middle of a lot
    w_=w_*(1-g)
    m=world(x,y,3.,3);m2=world(x,y,11.,4);m3=world(x,y,34.,5);Lg=up(GF(L,2.5));Lm=up(GF(L[::4,::4],4));v=np.clip(Lg/np.maximum(Lm,25),.84,1.14)
    lawn=LAWN*(1+np.stack([.05*m+.055*m2+.04*m3,.045*m+.03*m2+.02*m3,.05*m+.005*m2],2))*v[...,None]
    tr=c['trunk'];tr=tr[(tr[:,0]>x-8)&(tr[:,0]<x+CH+8)&(tr[:,1]>y-8)&(tr[:,1]<y+CH+8)];soil=Image.new('L',(1024,1024));sh=Image.new('L',(1024,1024));d1,d2=ImageDraw.Draw(soil),ImageDraw.Draw(sh);k=1024/CH;bed=[]
    for a,b,_,r in tr:
        u,w=(a-x)*k,(y+CH-b)*k;q=(.45+r*2.2)*k;d1.ellipse((u-q,w-q,u+q,w+q),fill=255);bed.append((u,w));q=min(2.+r*9,5.5)*k;d2.ellipse((u-q,w-q,u+q,w+q),fill=255)
    so=np.clip(up(GF(np.asarray(soil)/255.,1.3))*1.5-.45+.14*e1,0,1);rim=4*g*(1-g);so=np.maximum(so,rim*.55)*g**.5
    lawn=lawn*(1-.75*so[...,None])+SOIL*(1+.10*m[...,None])*(.75*so[...,None])
    ok=(pave>.5)&~rd;t=even(L,ok,11.)/130.;det=np.clip(up(L-GF(L,4)),-14,10)*.5                                               # real stains and repairs from the photo, cars cut off
    import roadlook as RL                                                                                                    # lots and alleys: age and tone from the photo, fresh sealer to bleached grey; lanes polished, stalls stained
    wr=np.clip((t*130-104)/50+.06*m2+.07*m3,.14,1);tr_=up(GF(ln(c['aisle'],2.6),5.));alz=up(GF(ln([g for g,w in c['svc'] if w>4],2.2),4.));st_=up(np.clip(lotz-GF(ln(c['aisle'],6.5),2.),0,1))
    lot=RL.basecol(wr,np.zeros((TX,TX),bool))*(np.clip(t,.75,1.25)**.35*(1+.04*m2+.035*e2+.03*m)*(1+.09*tr_+.07*alz)*(1-.10*st_))[...,None]+det[...,None]*1.25;stain=np.clip(world(x,y,.7,6)-1.5,0,1.2);sp_=np.clip(world(x,y,.28,16)-1.7,0,1)*st_;lot*=(1-.24*stain-.34*sp_)[...,None]
    gravel=GRAVEL*(1+.05*m+.07*m2+.05*e2)[...,None];gravel=gravel*(1-.35*np.clip(world(x,y,2.2,7)-.9,0,1)[...,None])+LAWN*.35*np.clip(world(x,y,2.2,7)-.9,0,1)[...,None]
    tt=(np.arange(TX)+.5)/PX;ex_,ny_=np.meshgrid(x+tt,y+CH-tt);u_=(ex_+.02*m)/3.;v_=(ny_+.02*m)/3.;jn=np.minimum(np.abs(u_-np.round(u_)),np.abs(v_-np.round(v_)))*3.;tone=1+.045*np.sin(np.floor(u_+.5)*12.9+np.floor(v_+.5)*78.2)
    old=np.array((138,134,125),'f4')*((1+.05*m+.05*m2+.04*e2)*tone*(1-.35*np.clip(1.3-jn/.025,0,1))*(1-.2*stain)*t**.4)[...,None];real=real[...,None]      # plazas the map does not know: grey weathered slabs, no bright patches
    conc=WALK*(1+.04*m+.04*e2)[...,None]*real+old*(1-real)
    from lotshapes import SHAPES
    from shapely.geometry import Polygon as PG
    if 'stad' not in c: w=next((z for z in GR.osm() if z['type']=='way' and z['id']==614516704),None);c['stad']=[('photo',ll([(a['lat'],a['lon']) for a in w['geometry']]))] if w else []
    pic_=None
    if 'med' not in c:                                                                                                     # medians of Northwestern Ave and Mitch Daniels Blvd: planting beds
        import pickle;from shapely.ops import unary_union as UU;from shapely.geometry import LineString as LS
        R_=pickle.load(open('data/shapes.pkl','rb'))['road'];M_=UU([LS(w['g']) for w in ways() if w.get('name') in('Northwestern Avenue','Mitch Daniels Boulevard') and len(w['g'])>1]);c['med']=[('mulch',list(PG(r).buffer(-.35).exterior.coords)) for z in getattr(R_,'geoms',[R_]) for r in z.interiors if PG(r).centroid.x<-430 and 50<PG(r).area<1000 and PG(r).length>35 and PG(r).area/PG(r).length<2.6 and PG(r).distance(M_)<9 and PG(r).buffer(-.35).geom_type=='Polygon']
    for kind,pts in SHAPES+c['stad']+c['med']:                                                                                                # places seen on the aerial photo and from the street: what they are paved or planted with
        q=PG(pts)
        if q.bounds[2]<x or q.bounds[0]>x+CH or q.bounds[3]<y or q.bounds[1]>y+CH: continue
        b=GF(raster(polys(q),x,y).astype('f4'),1.2);g=g*(1-b)+(b if kind in('grass','mulch') else 0);gr=gr*(1-b)+(b if kind=='gravel' else 0);w_=w_*(1-b)
        if kind=='conc':                                                                                                   # old concrete slabs, 4.5 m, joints filled with tar
            d=np.array(pts[1],float)-np.array(pts[0],float);d/=np.linalg.norm(d);tt=(np.arange(TX)+.5)/PX;ex_,ny_=np.meshgrid(x+tt,y+CH-tt);wv=.012*m;u_=(ex_*d[0]+ny_*d[1]+wv)/4.5;v_=(ny_*d[0]-ex_*d[1]+wv)/4.5;jn=np.minimum(np.abs(u_-np.round(u_)),np.abs(v_-np.round(v_)))*4.5;tone=1+.05*np.sin(np.floor(u_+.5)*12.9+np.floor(v_+.5)*78.2)
            cl=np.array((133,129,120),'f4')*((1+.035*m+.05*e2)*tone*(1-.55*np.clip(1.3-jn/.03,0,1))*(1-.25*stain)*(t**.3))[...,None];lot=lot*(1-b[...,None])+cl*b[...,None]
        if kind=='photo': pic_=b[...,None] if pic_ is None else np.maximum(pic_,b[...,None])                                                                                 # Ross-Ade Stadium: the field and seats straight from the photo
        if kind=='pavers': cl=np.array((134,124,112),'f4')*(1+.05*m+.07*e1)[...,None];lot=lot*(1-b[...,None])+cl*b[...,None]
        if kind=='mulch': lawn=lawn*(1-b[...,None])+np.array((66,56,46),'f4')*(1+.12*e1+.08*e2)[...,None]*b[...,None]
    o=lot*(1-gr[...,None])+gravel*gr[...,None];o=o*(1-w_[...,None])+conc*w_[...,None];o=o*(1-g[...,None])+lawn*g[...,None]
    if pic_ is not None: o=o*(1-pic_)+np.dstack([up(p[...,i].astype('f4')) for i in range(3)])*pic_
    bd=Image.new('L',(1024,1024));db=ImageDraw.Draw(bd)
    for u,w in bed:                                                                          # a round mulch bed where a tree stands in a lot
        if 0<=int(w)<1024 and 0<=int(u)<1024 and pave[int(w),int(u)]>.5 and not rd[int(w),int(u)]: q=1.15*k;db.ellipse((u-q,w-q,u+q,w+q),fill=255)
    bd=up(GF(np.asarray(bd)/255.,.6).astype('f4'))[...,None];o=o*(1-bd)+SOIL*(.95+.10*e1+.08*e2)[...,None]*bd
    b=raster(near(c['bt'],c['bld'],x,y),x,y,1024);ao=1-.42*np.exp(-EDT(~b)/k/.9)-.10*np.exp(-EDT(~b)/k/3.5);ao*=1-.17*GF(np.asarray(sh)/255.,5);o*=up(ao.astype('f4'))[...,None]
    q=lambda a:np.asarray(img(a*255).resize((1024,1024),Image.BOX));M=np.dstack([q(g),q((1-g)*(1-gr)),q((1-g)*gr)]);return img(o*GB+DITH(x,y)),Image.fromarray(M)
GB=1.3
RB=1.6                                                                      # street pictures are stored brighter (and shown darker): small files round dark greys to pink and green
DITH=lambda x,y:(np.random.default_rng(int(x*7+y*13)%2**32).random((TX,TX,1))-.5).astype('f4')*3
def _job(a):
    kind,i,j=a;q=f'{OUT}/tex/{kind}_{i}_{j}'
    if os.path.exists(q+'.pkl') and os.path.getmtime(q+'.pkl')>os.path.getmtime('scripts/skin.stamp'): return (f'{kind}_{i}_{j}.dds',*pickle.load(open(q+'.pkl','rb'))[1:])          # the name always from the square asked for: stored files were renumbered once and kept their old name inside
    import roadlook as RL;im,m=ground(X0+i*200.-4,Y0+j*200.-4) if kind=='ground' else RL.street(X0+i*200.-4,Y0+j*200.-4,sys.modules[__name__]);r=(f'{kind}_{i}_{j}.dds',dds(im),dds(m));pickle.dump(r,open(q+'.tmp','wb'));os.replace(q+'.tmp',q+'.pkl');return r
def detail(a,k=1.,hp=.09,col=1.,n=1024,mean=128,kind='Color'): return dds(img(neutral(cc(a,kind,n),k,hp,col)*mean))
def wallconcrete():
    """cast concrete wall, 3.33 m square: form joints, tie holes, rain streaks"""
    n=1024;a=cc('Concrete030',n=n);f=neutral(a,1.,.12,.4);q=neutral(cc('Concrete042A',n=n),.35,.2,.3);f=f*q;k=noise((n,n),2.,5);st=GF(np.random.default_rng(4).normal(size=(n,n)).astype('f4'),(90,3),mode='wrap');st/=st.std();v=np.array([204,197,180],'f4')*f*(1-.05*np.clip(st,0,2))[...,None]*(1+.04*noise((n,n),60.,8))[...,None]
    g=np.ones((n,n),'f4');yy=np.arange(n)
    for q in(0,512): g[:,(q-3)%n:(q-3)%n+6]*=.62;g[:,(q+4)%n:(q+4)%n+3]*=1.08
    g[508:513]*=.80
    for r in(150,360,660,870):
        for q in(128,384,640,896): y,x=np.ogrid[:n,:n];g[(y-r)**2+(x-q)**2<30]*=.5
    return dds(img(v*g[...,None]))
def slab(base,n=512,joint=True):
    """one sidewalk slab, trowelled edge"""
    a=neutral(cc('Concrete034',n=n),.55,.1,.4);v=np.array(base,'f4')*a;d=np.minimum(np.arange(n),np.arange(n)[::-1])/n*1.5;e=1-.45*np.exp(-(d/.012)**2)-.07*np.exp(-(d/.06)**2)
    if joint: v*=e[:,None,None]
    q=np.minimum(np.arange(n),np.arange(n)[::-1])/n*1.5;v*=(1-.12*np.exp(-(q/.05)**2))[None,:,None] if joint else 1;return dds(img(v))
def paintmark(c,n=512,seed=1):
    """road paint, 2 m square, worn through where the asphalt stands proud, cracked"""
    a=cc('Asphalt031',n=n,tile=2).mean(2);a=(a-GF(a,9,mode='wrap'));a/=a.std();w=noise((n,n),42.,seed);f=noise((n,n),3.,seed+1);v=np.array(c,'f4')*(1+.03*f+.05*noise((n,n),20.,seed+3)-.05*np.clip(a,0,2))[...,None]
    al=np.clip((1.45-a*.8-.75*w-.25*f)*1.1,0,1);im=img(v).convert('RGBA');im.putalpha(Image.fromarray((al*255).astype('u1')));return dds(im)
def paintwide(c,n=2048,seed=1):
    """road paint, 8 m square, so every stripe shows another piece: fresh, chipped, or half gone; grey with road film"""
    a=cc('Asphalt031',n=n,tile=8).mean(2);a=(a-GF(a,9,mode='wrap'));a/=a.std();w=noise((n,n),30.,seed);big=noise((n,n),170.,seed+5);f=noise((n,n),2.5,seed+1);cr=np.abs(noise((n,n),14.,seed+8));v=np.array(c,'f4')*(1+.03*f+.05*noise((n,n),20.,seed+3)-.06*np.clip(a,0,2)-.10*np.clip(big,-1,1.5)-.07*np.clip(noise((n,n),60.,seed+4),0,2))[...,None]
    al=np.clip((1.38-a*.75-.62*w-.30*f-.62*big-.9*np.clip(.05-cr,0,1)/.05*(w>-.3))*1.1,0,1);im=img(v).convert('RGBA');im.putalpha(Image.fromarray((al*255).astype('u1')));return dds(im)
def uvscale(k,names,s):
    """paint meshes: the same shapes, their picture spread over more metres"""
    import struct
    b=bytearray(k.nodes);I=lambda o:struct.unpack_from('<i',b,o)[0];z=I(4);n=I(8+z);p=8+z+5+64;c=0
    for _ in range(n):
        cl=I(p);z=I(p+4);q=p+8+z+5
        if cl==1: p=q+64;continue
        nv=I(q+3);ni=I(q+7+44*nv);e=q+11+44*nv+2*ni
        if k.mat[I(e)]['name'] in names: V=np.frombuffer(b,'<f4',11*nv,q+7).reshape(-1,11).copy();V[:,6:8]*=s;b[q+7:q+7+44*nv]=V.tobytes();c+=1
        p=e+33
    assert p==len(b);k.nodes=bytes(b);return c
ML=dict(shader='ksMultilayer',magicMult=2.4,ksAmbient=.40,ksDiffuse=.40)
def do_ground():
    k=kn5edit.Kn5(f'{SRC}/west_lafayette.kn5');J=[]
    for t in k.tex:
        q=t[:-4].split('_')
        if q[0] in('ground','road') and len(q)==3: J.append((q[0],int(q[1]),int(q[2])))
    from concurrent.futures import ProcessPoolExecutor as Ex
    os.makedirs(f'{OUT}/tex',exist_ok=True)
    if not os.path.exists('data/padclass.npy') or 'classes' in sys.argv: classes()
    with Ex(int(os.environ.get('JOBS',5))) as ex:
        for n,a,m in ex.map(_job,J): k.tex[n]=a;k.tex['m_'+n]=m
    import roadmat as RM,roadlook as RL;RL.info()
    k.tex['d_grass.dds']=detail('Grass004',.95,.07,.5);k.tex['d_pave.dds']=RM.grain('Asphalt031',1.45,.05,.12);k.tex['d_gravel.dds']=detail('Gravel041',1.35,.08,.3);k.tex['d_crack.dds']=detail('Asphalt026A',1.15,.06,.3);k.tex['d_none.dds']=dds(Image.new('RGB',(16,16)))
    k.tex.update(RM.details())
    for kind,i,j in J:
        n=f'{kind}_{i}_{j}'
        if kind=='ground': k.set(n,[n+'.dds','m_'+n+'.dds','d_grass.dds','d_pave.dds','d_gravel.dds','d_none.dds'],multR=.62,multG=.42,multB=.8,**{**ML,'magicMult':2.4/GB})
        else: k.set(n,RM.TEX(n),ksSpecular=.06,ksSpecularEXP=18.,**{**ML,'magicMult':2.4/RB,**RM.MUL})
    k.tex['concrete.dds']=wallconcrete();k.set('concrete','concrete.dds',ksAmbient=.42,ksDiffuse=.40)
    k.tex['asphalt.dds']=dds(img(np.array([92,92,91],'f4')*neutral(cc('Asphalt031'),1.45,.06,.15)));k.set('asphalt','asphalt.dds',ksAmbient=.42,ksDiffuse=.40,ksSpecular=.06)
    k.prune();k.save(f'{OUT}/west_lafayette.kn5');print('ground and streets:',len(J),'pictures,',os.path.getsize(f'{OUT}/west_lafayette.kn5')>>20,'MB')
def do_streets():
    k=kn5edit.Kn5(f'{SRC}/streets.kn5');k.tex['walk.dds']=slab((170,166,156));k.tex['d_conc.dds']=dds(img((1+(neutral(cc('Concrete036' if os.path.isdir('data/cc0/Concrete036') else 'Concrete023'),1.,.5,.6)-1)*1.3)*128));k.tex['m_one.dds']=dds(Image.new('RGB',(16,16),(255,0,0)));k.tex['d_none.dds']=dds(Image.new('RGB',(16,16)))
    k.set('sidewalk',['walk.dds','m_one.dds','d_conc.dds','d_none.dds','d_none.dds','d_none.dds'],multR=.13,multG=0.,multB=0.,**{**ML,'magicMult':2.0})
    k.tex['curb.dds']=slab((166,162,151),512,False);k.tex['curb_y.dds']=dds(img(np.array([203,158,40],'f4')*neutral(cc('Concrete034',n=512),.9,.2,.2)*(1-.10*np.clip(noise((512,512),3.,3)-1.2,0,1))[...,None]));k.tex['wall.dds']=wallconcrete()
    k.tex['white.dds']=paintwide((214,214,206),seed=1);k.tex['yellow.dds']=paintwide((203,152,38),seed=7);print('paint meshes',uvscale(k,('paint_white','paint_yellow'),.25));k.prune();k.save(f'{OUT}/streets.kn5')

# ---- buildings
def shade(h,k=1.): """light from above on a height field in 0-1""";d=np.roll(h,1,0)-np.roll(h,-1,0);return 1-np.clip(d*k,-.35,.5)
def siding2(c,n=1024,laps=16):
    """clapboards, 12.5 cm showing, 2 m square: each board catches light on its face and drops a thin shadow"""
    y=(np.arange(n)/n*laps);f=y%1;i=y.astype(int);r=np.random.default_rng(int(sum(c)));b=1+.030*r.normal(size=laps)[i];p=.955+.075*f;p=np.where(f<.10,.60+.30*(f/.10),p);p=np.where(f>.955,1.06,p);g=neutral(cc('WoodSiding009',n=n),.30,.05,.12).mean(2);v=np.outer(b*p,np.ones(n))*g
    for j in range(laps):
        for q in r.uniform(0,n,1 if r.random()<.6 else 0): a=int(j*n/laps);z=int((j+1)*n/laps);v[a:z,int(q):int(q)+3]*=.80                                        # butt joints
    s=GF(r.normal(size=(n,n)).astype('f4'),(70,5),mode='wrap');s/=s.std();v*=1-.022*np.clip(s,0,3)+.018*noise((n,n),90.,3);return dds(img(np.array(c,'f4')*v[...,None]))
def brick2(c,mortar,n=1024,rows=24,cols=8,spread=.13,hue=.05,seed=1):
    """running bond, 24 courses in 1.63 m; every brick its own tone, rough face from a real brick photo"""
    r=np.random.default_rng(seed);y=np.arange(n)/n*rows;i=y.astype(int);fy=y%1;x=np.arange(n)/n*cols;o=np.zeros((n,n,3),'f4');t=r.normal(size=(rows,cols));h=r.normal(size=(rows,cols));d=r.random((rows,cols));grain=neutral(cc('Concrete034',n=n),1.6,.03,.0).mean(2);edge=noise((n,n),2.,seed+3)*.012
    for k in range(rows):
        m=i==k;xx=x+(.5 if k%2 else 0);j=xx.astype(int)%cols;fx=xx%1;T=1+spread*np.clip(t[k][j],-2,2);T=np.where(d[k][j]<.07,T*.68,T);col=np.array(c,'f4')[None]*T[:,None]*np.stack([1+hue*h[k][j],np.ones(n),1-hue*h[k][j]],1);F=fy[m][:,None];E=edge[m];mw=.085;ins=(np.minimum(fx,1-fx)[None]*2.55+E>mw*.62)&(np.minimum(F,1-F)+E>mw);lit=np.where(F>1-mw-.10,.84,np.where(F<mw+.10,1.07,1.));mo=np.array(mortar,'f4')*(np.where(F<mw,.74,1.))[...,None];o[m]=np.where(ins[...,None],col[None]*lit[...,None],mo*np.ones((1,n,1)))
    s=noise((n,n),80.,seed+9);return dds(img(o*grain[...,None]*(1+.035*s)[...,None]*(1+.03*noise((n,n),1.,seed+5))[...,None]))
def shingle2(c,n=1024,rows=28,seed=2):
    """laminated asphalt shingles, 14 cm showing, 4 m square"""
    r=np.random.default_rng(seed+int(sum(c)));v=np.ones((n,n),'f4');y=np.arange(n)/n*rows;i=y.astype(int);fy=y%1
    for k in range(rows):
        m=i==k;e=np.sort(r.choice(np.arange(0,n,6),34,replace=False));a=np.searchsorted(e,np.arange(n))%34;T=(1+.115*r.normal(size=34))[a];up_=(r.random(34)<.5)[a];F=fy[m][:,None];L=np.where(F<.14,.66,1.)*np.where(F>.90,1.05,1.);thick=np.where(up_[None]&(F<.22),.72,1.);j=np.r_[0,np.abs(np.diff(a))>0];v[m]=T[None]*L*thick*(1-.22*j[None]*(up_[None]))
    g=1+.085*noise((n,n),.8,seed+2)+.03*noise((n,n),55.,seed+3);s=GF(r.normal(size=(n,n)).astype('f4'),(120,9),mode='wrap');s/=s.std();return dds(img(np.array(c,'f4')*(v*g*(1-.045*np.clip(s,0,3)))[...,None]))
def claytile(c,n=1024,rows=12,cols=16,seed=5):
    """interlocking clay tiles, 33 cm courses with a rounded roll every 25 cm, 4 m square"""
    r=np.random.default_rng(seed);y=np.arange(n)/n*rows;x=np.arange(n)/n*cols;fy=(y%1)[:,None];fx=(x%1)[None];i=y.astype(int)[:,None];j=x.astype(int)[None];k=(1+.10*r.normal(size=(rows,cols)))[i,j];w=r.normal(size=(rows,cols))[i,j]
    v=.80+.34*np.sin(np.pi*np.clip(fx/.62,0,1))-.22*np.exp(-((fx-.66)/.05)**2)+.04*fx;v=v*np.where(fy<.10,.58+4.*fy,1.)*np.where(fy>.93,1.07,1.)*k*(1+.05*noise((n,n),1.,seed)+.05*noise((n,n),40.,seed+1));o=np.array(c,'f4')*v[...,None];o[...,1:]*=(1+.05*w)[...,None];return dds(img(o))
def plain(c,k=.6,n=512,src='Concrete034',hp=.15): return dds(img(np.array(c,'f4')*neutral(cc(src,n=n),k,hp,.2)*(1+.010*noise((n,n),60.,4)+.012*noise((n,n),1.2,5))[...,None]))
def windows_atlas():
    S=Image.new('RGB',(2048,2048))
    for r in range(4):
        for k in range(4):
            a=np.asarray(Image.open(f'data/wincells/{r}_{k}.png').convert('RGB')).astype('f4');w={0:232,1:226,2:92,3:60}[k] if r<2 else 230 if r==2 or k==2 else 214 if k==1 else 66;ref=a[4:40,200:300] if r<3 else a[2:14,200:300];a*=min(w/max(ref.mean(),1),1.15);S.paste(img(a),(k*512,r*512))
    return dds(S)
def do_houses():
    src=open('scripts/09_houses.py',encoding='utf8').read();ns={};exec('\n'.join(l for l in src.splitlines() if l.startswith(('SID=','BRK=','ROOF='))),ns);k=kn5edit.Kn5(f'{SRC}/houses.kn5');T=k.tex
    for n,c in ns['SID'].items(): T[f'sid_{n}.dds']=siding2(c)
    for q,(n,c) in enumerate(ns['BRK'].items()): T[f'brk_{n}.dds']=brick2(c,(176,168,154) if n!='dark' else (128,120,110),spread=.12 if n=='red' else .075,hue=.04 if n=='red' else .02,seed=q+1)
    T['brk_light.dds']=brick2((186,178,164),(160,156,148),spread=.06,hue=.02,seed=9)
    for n,c in ns['ROOF'].items(): T[f'roof_{n}.dds']=shingle2(c) if n!='white' else plain(c,1.2)
    if 'roof_tile.dds' in T: T['roof_tile.dds']=claytile((138,80,60))
    T['atlas.dds']=windows_atlas();T['stone.dds']=dds(img(np.array((190,182,164),'f4')*neutral(cc('Bricks008'),1.,.35,.5)));T['found.dds']=dds(img(np.array((150,146,138),'f4')*neutral(cc('Bricks066'),.9,.3,.2)));T['gravel.dds']=dds(img(np.array((150,145,134),'f4')*neutral(cc('Gravel041'),1.2,.1,.3)));T['wood.dds']=dds(img(np.array((134,118,98),'f4')*neutral(cc('WoodSiding011',n=512),1.2,.3,.4)))
    for n,c in dict(tan=(186,172,146),grey=(146,145,141)).items(): T[f'blk_{n}.dds']=dds(img(np.array(c,'f4')*neutral(cc('Bricks066'),1.1,.4,.2)*(1+.05*noise((1024,1024),1.5,3))[...,None]))
    for m in k.mat:
        n=m['name']
        if n.startswith('st_') or n in('panel','trim','trimdark'):
            a=np.asarray(Image.open(io.BytesIO(T[n+'.dds'])).convert('RGB')).reshape(-1,3).mean(0);T[n+'.dds']=plain(a,.28 if n.startswith('st_') or n=='panel' else .15,hp=.05)
    k.prune();k.save(f'{OUT}/houses.kn5');print('houses',os.path.getsize(f'{OUT}/houses.kn5')>>20,'MB')
def do_trees():
    import shutil;shutil.copy(f'{SRC}/trees.kn5',OUT)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True);A=sys.argv[1:] or ['ground','streets'];import shutil
    for f in('houses','trees','props'):
        if not os.path.exists(f'{OUT}/{f}.kn5'): shutil.copy(f'{SRC}/{f}.kn5',OUT)
    for a in A:
        if a!='classes': globals()['do_'+a]()
