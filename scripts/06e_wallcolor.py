"""Step 6e: wall colours of houses, measured on Mapillary street photos (CC BY-SA 4.0; only a colour name per house is kept, no picture content). Every house is projected into up to 4 photos that see its street side,
the road in the same photo sets the white balance, and the photos vote. -> data/wallcolor.json {house id: [material, votes, photos, rgb]}"""
import json,sys,os,math,urllib.request,datetime,importlib.util,pickle,collections
sys.path.insert(0,'scripts')
from common import *
from PIL import Image
from concurrent.futures import ThreadPoolExecutor as TP
from shapely.geometry import LineString,Point,Polygon
from shapely.strtree import STRtree
from gl import Surf
sp=importlib.util.spec_from_file_location('m','scripts/06_mapillary.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);T=m.token()
I=[i for i in json.load(open('data/mapillary/images.json')) if not i.get('is_pano')];P=ll([(g[1],g[0]) for g in((i.get('computed_geometry') or i['geometry'])['coordinates'] for i in I)]);H=np.array([i.get('computed_compass_angle') or i.get('compass_angle') or 0 for i in I],float)
ds=pickle.load(open('data/houses.pkl','rb'));S=Surf(np.load('data/surface.npy'));ids=[k for k in ds['feet'] if not str(ds['info'].get(k,{}).get('wall','')).startswith('st_') and ds['feet'][k].area>45];F=[max(getattr(ds['feet'][k],'geoms',[ds['feet'][k]]),key=lambda q:q.area) for k in ids];tr=STRtree(F);z=lambda p:np.nan_to_num(S(np.atleast_2d(p)),nan=20.)
from scipy.spatial import cKDTree
kd=cKDTree(P);cand={};need=collections.Counter()
for n,(k,g) in enumerate(zip(ids,F)):
    c=np.array(g.centroid.coords[0]);o=[]
    C=np.array(g.exterior.coords)
    for j in kd.query_ball_point(c,60):
        d=c-P[j];l=np.hypot(*d);b=math.degrees(math.atan2(d[0],d[1]));dh=abs((H[j]-b+180)%360-180)
        if l<7 or dh>34: continue
        best=None                                                                        # the wall that faces the camera
        for a,e in zip(C[:-1],C[1:]):
            u=e-a;L=np.hypot(*u);mid=(a+e)/2
            if L<3: continue
            nn=np.array([u[1],-u[0]])/L*(1 if g.exterior.is_ccw else -1);v=P[j]-mid;s=(nn@v)/np.hypot(*v)*L/np.hypot(*v)
            if s>.045 and(best is None or s>best[0]): best=(s,a,e)
        if best is None: continue
        mid=(best[1]+best[2])/2;ray=LineString([P[j],mid+(P[j]-mid)/np.hypot(*(P[j]-mid))*.4])
        if any(q!=n for q in tr.query(ray,'intersects')): continue
        o.append((best[0]*(1-dh/60),j,best[1],best[2]))
    o.sort(key=lambda q:-q[0]);use=[];seq=[]
    for q in o:
        if len(use)>=4: break
        if any(np.hypot(*(P[q[1]]-P[w[1]]))<4 for w in use): continue
        use.append(q)
    if use: cand[k]=use;need.update(q[1] for q in use)
print('houses',len(ids),'seen on a photo',len(cand),'photos needed',len(need))
if '-n' in sys.argv: sys.exit()
os.makedirs('data/mapillary/wall',exist_ok=True);cf='data/mapillary/credits.json';CR=json.load(open(cf))
def get(j):
    i=I[j]['id'];p=f'data/mapillary/wall/{i}'
    try:
        if not os.path.exists(p+'.json'):
            r=json.load(urllib.request.urlopen(urllib.request.Request(f'https://graph.mapillary.com/{i}?fields=thumb_1024_url,camera_parameters,computed_rotation,camera_type',headers={'Authorization':'OAuth '+T}),timeout=60));open(p+'.jpg','wb').write(urllib.request.urlopen(r['thumb_1024_url'],timeout=90).read());r.pop('thumb_1024_url');json.dump(r,open(p+'.json','w'))
        return 1
    except Exception as e: return 0
with TP(8) as ex: print('photos on disk',sum(ex.map(get,list(need))),'of',len(need))
for j in need: CR[I[j]['id']]=dict(by=(I[j].get('creator') or {}).get('username'),year=datetime.datetime.fromtimestamp(I[j]['captured_at']/1000).year,license='CC BY-SA 4.0',url='https://www.mapillary.com/app/?pKey='+I[j]['id'])
json.dump(CR,open(cf,'w'),indent=1)
def rod(r):
    r=np.array(r,float);t=np.linalg.norm(r);k=r/max(t,1e-9);K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]);return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
PH={}
def photo(j):
    if j in PH: return PH[j]
    p=f"data/mapillary/wall/{I[j]['id']}"
    try: r=json.load(open(p+'.json'));im=np.asarray(Image.open(p+'.jpg').convert('RGB')).astype(float)
    except Exception: PH[j]=None;return None
    h,w=im.shape[:2];f=(r.get('camera_parameters') or [.78])[0]*max(w,h);R=rod(r['computed_rotation']) if r.get('computed_rotation') else None
    if R is None: a=np.radians(H[j]);R=np.array([[np.cos(a),-np.sin(a),0],[0,0,-1.],[np.sin(a),np.cos(a),0]])
    rd=im[int(h*.72):int(h*.92),int(w*.35):int(w*.65)].reshape(-1,3);v=rd.mean(1);rd=rd[(v>np.percentile(v,25))&(v<np.percentile(v,75))];wb=np.median(rd,0);sat=(wb.max()-wb.min())/max(wb.max(),1);PH[j]=(im,f,R,wb if sat<.22 and wb.mean()>45 else None);return PH[j]
def name(c):
    """colour relative to the road (about 0.16 reflectance) -> wall material"""
    r,g,b=c;v=(r+g+b)/3;rb=r/max(b,.01);rg=r/max(g,.01);gb=g/max(b,.01)
    if rb>1.42 and rg>1.16: return 'brk_red' if v<1.25 and rb>1.6 else 'brk_brown' if v<1.05 else 'brk_tan'
    if rb>1.42: return 'sid_yellow' if v>1.35 else 'sid_tan' if v>.95 else 'sid_brown'
    if rb>1.17: return 'sid_cream' if v>1.35 else 'sid_tan' if v>.85 else 'brk_brown'
    if rb<.80: return 'sid_blue' if v>.8 else 'sid_slate'
    if g>r*1.04 and gb>1.04: return 'sid_sage' if v>.85 else 'sid_green'
    return 'sid_white' if v>1.30 else 'sid_grey' if v>.80 else 'sid_slate'
O={};DBG=[];WHY=collections.Counter()
for k,use in cand.items():
    v=[];h=ds['info'][k]['h']
    for s,j,a,b in use:
        q=photo(j)
        if q is None: continue
        im,f,R,wb=q
        if wb is None: WHY['no road']+=1;continue
        cz=float(z(P[j])[0])+1.7;t=np.linspace(.12,.88,28);y=np.linspace(.30,.82,18);X=a+(b-a)*t[:,None];gz=z(X);pt=np.array([[x[0]-P[j][0],x[1]-P[j][1],g_+h*u-cz] for x,g_ in zip(X,gz) for u in y]);c=pt@R.T;ok=c[:,2]>2;c=c[ok];uv=c[:,:2]/c[:,2:]*f+[im.shape[1]/2,im.shape[0]/2];uv=uv[(uv[:,0]>3)&(uv[:,0]<im.shape[1]-4)&(uv[:,1]>3)&(uv[:,1]<im.shape[0]-4)].astype(int)
        if len(uv)<.5*len(pt) or np.ptp(uv[:,0])<26: WHY['outside']+=1;continue
        px=np.array([im[q_[1]-1:q_[1]+2,q_[0]-1:q_[0]+2].mean((0,1)) for q_ in uv]);l=px.mean(1);green=(px[:,1]>px[:,0]*1.03)&(px[:,1]>px[:,2]*1.12);sky=(l>215)&(px[:,2]>=px[:,0]);good=px[~green&~sky&(l>38)]
        if len(good)<.45*len(px): WHY['leaves or dark']+=1;continue
        c=good/wb;L=np.log(np.clip(c,.05,20));b0=None                                     # biggest group of like colours = the wall
        for q_ in L[::5]:
            n=(np.abs(L-q_)<.14).all(1)
            if b0 is None or n.sum()>b0.sum(): b0=n
        if b0.mean()<.28: WHY['mixed']+=1;continue
        cc=np.exp(np.median(L[b0],0));DBG.append((k,j,uv,name(cc),cc));v.append((name(cc),float(b0.mean()),cc.round(2).tolist()))
    if not v: continue
    w=collections.Counter()
    for n_,s_,_ in v: w[n_]+=s_
    n_,s_=w.most_common(1)[0];O[k]=[n_,round(s_/sum(w.values()),2),len(v),next(c for a,_,c in v if a==n_)]
json.dump(O,open('data/wallcolor.json','w'));print('houses with a measured colour',len(O),collections.Counter(v[0] for v in O.values()).most_common());print('agreement where several photos voted',np.mean([v[1] for v in O.values() if v[2]>1]).round(2),sum(v[2]>1 for v in O.values()))
print(dict(WHY))
pickle.dump([(k,I[j]['id'],uv,n,c) for k,j,uv,n,c in DBG],open('data/wall_dbg.pkl','wb'))
