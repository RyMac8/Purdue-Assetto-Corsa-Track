"""What grows where: 2 m map of the countryside from laser scan (tree heights), USDA crop map 2023 (which crop on which field), OpenStreetMap (water, golf, buildings) and distance to roads -> cls.npy, canopy.npy (dm), field.npy
1 woods 2 corn 3 soybeans 4 wheat or hay stubble 5 lawn, mown 6 tall grass 7 water 8 building 9 paved or gravel yard 10 golf fairway 11 green 12 bunker 13 pasture, hay"""
from land import *
import pickle,urllib.request,re
from scipy.ndimage import maximum_filter as XF,minimum_filter as NF,binary_opening as BO,binary_closing as BC,label as LB,distance_transform_edt as EDT,zoom
from PIL import ImageDraw
from shapely import affinity
FB=(-18900,-6900,3900,8900)
def crops():
    f=f'{PH}/cdl_far.tif'
    if not os.path.exists(f):
        T=Transformer.from_crs(LOCAL,5070,always_xy=True);x,y=T.transform([FB[0],FB[2],FB[2],FB[0]],[FB[1],FB[1],FB[3],FB[3]]);b=[int(min(x))-300,int(min(y))-300,int(max(x))+300,int(max(y))+300]
        t=urllib.request.urlopen('https://nassgeodata.gmu.edu/axis2/services/CDLService/GetCDLFile?year=2023&bbox=%d,%d,%d,%d'%tuple(b),timeout=90).read().decode();open(f,'wb').write(urllib.request.urlopen(re.search(r'<returnURL>(.*?)</returnURL>',t).group(1),timeout=90).read())
    im=Image.open(f);tg=im.tag_v2;px=tg[33550][0];x0,y1=tg[33922][3],tg[33922][4];return np.asarray(im),x0,y1,px
def crop_at(p,C=None):
    a,x0,y1,px=C or crops();T=Transformer.from_crs(LOCAL,5070,always_xy=True);x,y=T.transform(p[:,0],p[:,1]);return a[np.clip(((y1-y)/px).astype(int),0,a.shape[0]-1),np.clip(((x-x0)/px).astype(int),0,a.shape[1]-1)]
CDL={1:2,12:2,13:2,5:3,26:3,24:4,21:4,23:4,28:4,27:4,36:13,37:13,58:13,176:13,61:6,152:6,64:6,121:5,122:5,123:5,124:5,141:1,142:1,143:1,63:1,190:1,195:6,111:7,83:7,92:7,131:6}
class Paint:
    """polygons and lines drawn into a grid"""
    def __init__(s,b,c): s.b=b;s.c=c;s.w=int((b[2]-b[0])/c);s.h=int((b[3]-b[1])/c)
    def new(s): s.im=Image.new('L',(s.w,s.h),0);s.d=ImageDraw.Draw(s.im);return s
    def px(s,p): p=np.asarray(p,float);return [((x-s.b[0])/s.c-.5,(y-s.b[1])/s.c-.5) for x,y in p]
    def poly(s,g,v=1):
        for q in getattr(g,'geoms',[g]):
            if q.geom_type!='Polygon' or q.area<1: continue
            s.d.polygon(s.px(q.exterior.coords),fill=v)
            for i in q.interiors: s.d.polygon(s.px(i.coords),fill=0)
        return s
    def line(s,p,w,v=1): s.d.line(s.px(p),fill=v,width=max(1,int(round(w/s.c))),joint='curve');return s
    def get(s): return np.asarray(s.im)
if __name__=='__main__':
    S=pickle.load(open(f'{D}/shapes.pkl','rb'));S['allr']=S['allr'].union(S['deck'].buffer(1.5));c=2;b=(W[0],W[2],W[1],W[3]);h,w=NY//c,NX//c;g=grid('ground');t=grid('top');can=np.zeros((h,w),'f4');n=500                         # canopy height
    for j in range(0,h,n): a=t[j*c:(j+n)*c][:len(g[j*c:(j+n)*c])//c*c]-g[j*c:(j+n)*c];a=np.where(g[j*c:(j+n)*c]!=0,a,0)[:,:w*c];a=np.clip(a,0,45);can[j:j+n]=a.reshape(len(a)//c,c,w,c).max((1,3))[:h-j]
    P=Paint(b,c);bld=P.new()
    for x in osm():
        if x['type']=='way' and 'building' in x.get('tags',{}) and len(x['geometry'])>3: bld.poly(Polygon(geo(x)).buffer(0))
    bld=bld.get()>0;bn=XF(bld,3);tall=(can>3.2)&~bn;tr=BO(tall,np.ones((2,2)));print('woods and trees %.1f km2, thin things left out %.2f km2'%(tr.sum()*4/1e6,(tall&~tr).sum()*4/1e6))
    dens_=GF(tr.astype('f4'),4.);wood=(dens_>.50);wood=BO(BC(wood,iterations=2),iterations=2);xs=W[0]+(np.arange(w)+.5)*c;ys=W[2]+(np.arange(h)+.5)*c;C=crops();cd=np.zeros((h,w),'u1')
    for j in range(0,h,400): X,Y=np.meshgrid(xs,ys[j:j+400]);cd[j:j+400]=crop_at(np.column_stack([X.ravel(),Y.ravel()]),C).reshape(X.shape)
    lut=np.full(256,6,'u1');[lut.__setitem__(a,v) for a,v in CDL.items()];cd=lut[cd]
    db_=EDT(~bld)*c;rng=np.random.default_rng(2);nz_=GF(rng.normal(size=(h//4+1,w//4+1)),3);nz_=zoom(nz_/nz_.std(),4,order=1)[:h,:w];gc_=P.new();[gc_.poly(Polygon(geo(x)).buffer(0)) for x in osm() if x['type']=='way' and x.get('tags',{}).get('leisure') in('golf_course','park','pitch','sports_centre') and len(x['geometry'])>3];gc_=gc_.get()>0                     # the crop map calls whole road strips 'developed': lawn only near houses
    L=np.stack([GF((cd==v).astype('f4'),7.) for v in(2,3,4,13,5,6)]);L[4]*=(db_<44+7*nz_)|gc_;own=np.array([2,3,4,13,5,6],'u1')[L.argmax(0)];mx=L.max(0);field=np.isin(own,(2,3,4))&(mx>.42)
    U=S['U'];rd=P.new().poly(S['allr'].buffer(.3)).get()>0;mr=P.new().poly(U['main']).get()>0;dr=EDT(~rd)*c;dm=EDT(~mr)*c;db=EDT(~bld)*c;dw=EDT(~wood)*c
    wa=P.new();[wa.poly(p) for p,_ in S['water']];wa=wa.get()>0;st=P.new()
    for x in osm():
        q=x.get('tags',{})
        if x['type']=='way' and q.get('waterway') in('stream','ditch','river') and q.get('tunnel') is None: st.line(geo(x),3.5 if q['waterway']=='stream' else 2.)
    st=st.get()>0;ds=EDT(~st)*c;rng=np.random.default_rng(1);nz=GF(rng.normal(size=(h//4+1,w//4+1)),3);nz=zoom(nz/nz.std(),4,order=1)[:h,:w]
    field&=(dr>7.5+1.2*nz)&(db>24+3*nz)&(dw>4+1.5*nz)&(ds>6+nz)&~wa;field=BO(field,iterations=4);lb,k=LB(field);sz=np.bincount(lb.ravel());small=sz<900;small[0]=False;field&=~small[lb]
    cls=np.where(own==13,13,6).astype('u1');lawn=((own==5)&(mx>.05))|(db<26+4*nz);cls[lawn]=5;cls[(dm<6.5+1.1*nz)]=5                                     # mown strip beside the road
    cls[(dm>=6.5+1.1*nz)&(dm<13+3*nz)&~lawn]=6;cls[field]=own[field];cls[(ds<5+nz)&~wa&(cls!=5)]=6
    gf=lambda *k_:[Polygon(geo(x)).buffer(0) for x in osm() if x['type']=='way' and x.get('tags',{}).get('golf') in k_ and len(x['geometry'])>3];gc=P.new();[gc.poly(Polygon(geo(x)).buffer(0)) for x in osm() if x['type']=='way' and x.get('tags',{}).get('leisure')=='golf_course' and len(x['geometry'])>3];gc=gc.get()>0;cls[gc]=np.where((nz>.9)[gc],6,5)
    for v,ks in((10,('fairway',)),(11,('green','tee')),(12,('bunker',))): m=P.new();[m.poly(q) for q in gf(*ks)];cls[m.get()>0]=v
    G=golf();ell=lambda e:affinity.translate(affinity.scale(Point(0,0).buffer(1.),e['rx'],e['ry']),*e['at'])                       # The Ravines: read off the aerial photo, the map has no holes there
    for v,L in((10,[LineString(f['line']).buffer(f['width']/2) for f in G.get('fairway',[])]),(11,[ell(e) for k_ in('green','tee') for e in G.get(k_,[])]),(12,[ell(e) for e in G.get('bunker',[])])): m=P.new();[m.poly(q) for q in L];cls[m.get()>0]=v
    cls[wood]=1;cls[wood&(dr<2.6+1.3*nz)]=6;sm=P.new();sl=P.new()                                  # a ragged grass verge between the asphalt and the woods
    for x in osm():                                                              # parking lots, drives, farm yards: pavement on the map, drives as lines
        q=x.get('tags',{})
        if x['type']=='way' and len(x['geometry'])>3 and q.get('amenity')=='parking' and q.get('highway') is None: sm.poly(Polygon(geo(x)).buffer(0))
        if x['type']=='way' and q.get('highway') in('service','track'): sl.line(geo(x),6. if q.get('service') in(None,'parking_aisle') and q['highway']=='service' else 3.4)
        if x['type']=='way' and q.get('aeroway') in('runway','taxiway'): sm.line(geo(x),40. if q['aeroway']=='runway' else 16.)
        if x['type']=='way' and q.get('aeroway')=='apron' and len(x['geometry'])>3: sm.poly(Polygon(geo(x)).buffer(0))
    cls[((sm.get()>0)|((sl.get()>0)&(dr>3.5)))&~wood]=9;cls[bld]=8;cls[wa]=7;isl=P.new();[isl.poly(q) for L_ in [pickle.load(open(f'{D}/roads.pkl','rb'))] for r_ in L_['main']+L_['side'] for q in (r_.get('isl') or [])];isl=isl.get()>0;cls[isl]=5
    fid=LB(np.isin(cls,(2,3,4))&~rd)[0].astype('i4');src=(rd&~isl);ii=EDT(src,return_distances=False,return_indices=True);cls=cls[ii[0],ii[1]]                       # under the roads: what lies beside them, so no grey rim shows
    np.save(f'{D}/cls.npy',cls);np.save(f'{D}/canopy.npy',np.where(tr|(tall&wood),np.clip(can*5,0,255),0).astype('u1'));np.save(f'{D}/field.npy',fid)
    R=P.new().poly(S['R']).get()>0;N='- woods corn soybeans wheat lawn tall_grass water building paved fairway green bunker pasture'.split();q=np.bincount(cls[R],minlength=14);print({N[i]:round(q[i]*4/1e6,2) for i in range(1,14)},'km2, fields',fid.max())
    pal=np.array([(0,0,0),(38,78,36),(92,132,48),(120,160,70),(190,175,110),(120,170,90),(140,150,90),(70,95,110),(180,60,50),(150,150,150),(90,180,90),(60,220,120),(230,220,170),(150,165,100)],'u1');v=pal[cls][::-1];v[~R[::-1]]=v[~R[::-1]]//2;Image.fromarray(v[::3,::3]).save('data/expand/v_cls.jpg',quality=88)
