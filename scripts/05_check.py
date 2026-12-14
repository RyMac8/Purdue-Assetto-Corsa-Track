"""Step 5: read the finished KN5 back, test it, and draw preview pictures. Usage: 05_check.py <track folder>"""
from common import *
import sys,io
sys.path.insert(0,'scripts');import kn5
from PIL import Image
from scipy.spatial import cKDTree
F=sys.argv[1];NAME=os.path.basename(F);k=kn5.read(f'{F}/{NAME}.kn5');raw=k['raw'];print('version',k['v'],'| textures',len(k['tex']),'| materials',len(k['mats']),'| nodes',len(k['nodes']),'| unread bytes',k['left'])
# textures back out of the file
import struct
tex={};i=14
for _ in k['tex']:
    i+=4;n=struct.unpack_from('<i',raw,i)[0];nm=raw[i+4:i+4+n].decode();i+=4+n;z=struct.unpack_from('<i',raw,i)[0];tex[nm]=np.asarray(Image.open(io.BytesIO(raw[i+4:i+4+z])).convert('RGB'));i+=4+z
M=[];bad=0
for n in k['nodes']:
    if n['cls']!=2: continue
    v=np.frombuffer(raw,'<f4',n['nv']*11,n['v']).reshape(-1,11).astype(float);t=np.frombuffer(raw,'<u2',n['ni'],n['i']).reshape(-1,3).astype(int)
    bad+=int(not np.isfinite(v).all())+int(t.max()>=len(v));M.append((n,v,t))
print('meshes',len(M),'| broken',bad,'| largest',max(len(v) for _,v,_ in M),'vertices | triangles',sum(len(t) for _,_,t in M))
def soup(f): 
    q=[(v[t][:,:,:3]) for n,v,t in M if f(n['name'])];return np.concatenate(q)
road=soup(lambda s:s.startswith('1ROAD'));nr=np.cross(road[:,1]-road[:,0],road[:,2]-road[:,0]);ar=np.linalg.norm(nr,axis=1)/2
g=np.hypot(nr[:,0],nr[:,2])/np.maximum(np.abs(nr[:,1]),1e-9);print('road faces pointing down',int((nr[:,1]<0).sum()),'| slope median %.1f%%, 99th pct %.1f%%'%(np.median(g)*100,np.percentile(g,99)*100),'| steeper than 25%%: %d faces, %.0f m2'%((g>.25).sum(),ar[g>.25].sum()))
w=np.where(g>.25)[0]
if len(w):
    c=road[w].mean(1)[:,[0,2]];seen=[]
    for p in c:
        if all(np.hypot(*(p-q))>25 for q in seen): seen.append(p)
    print('  steep spots (east,north):',[(round(p[0]),round(-p[1])) for p in seen[:25]])
# height along the lap
V=road.reshape(-1,3);top=cKDTree(V[:,[0,2]])
L=LOOP;d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))];s=np.arange(0,d[-1],1.);P_=np.column_stack([np.interp(s,d,L[:,0]),np.interp(s,d,L[:,1])])
ds,ii=top.query(np.column_stack([P_[:,0],-P_[:,1]]),k=3);h=(V[ii][:,:,1]/(ds+.05)).sum(1)/(1/(ds+.05)).sum(1);print('lap: road missing at',int((ds[:,0]>2.5).sum()),'of',len(s),'points | height %.1f to %.1f m'%(h.min(),h.max()))
for n in k['nodes']:
    if n['name'].startswith('AC_'):
        p=n['m'][12:15];dd,j=top.query([p[0],p[2]]);print(' ',n['name'],'height above road %.2f m'%(p[1]-V[j][1]),'road %.1f m away'%dd)
# ---- software renderer
def render(eye,look,W=1200,H=640,fov=62,far=900):
    eye=np.array(eye,float);f=np.array(look,float)-eye;f/=np.linalg.norm(f);r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,f);S=W/2/np.tan(np.radians(fov/2))
    im=np.zeros((H,W,3));im[:]=np.linspace([.45,.62,.85],[.80,.87,.93],H)[:,None]*255;zb=np.full((H,W),1e9);sun=np.array([.4,.8,.45]);sun/=np.linalg.norm(sun)
    for n,v,t in M:
        if not n['rend']: continue
        c=np.array(n['sph'][:3]);
        if np.linalg.norm(c-eye)-n['sph'][3]>far or (c-eye)@f<-n['sph'][3]: continue
        T=tex[k['mats'][n['mat']][6][0][2]];th,tw=T.shape[:2];q=v[:,:3]-eye;cam=np.column_stack([q@r,q@u,q@f]);sh=.55+.5*np.clip(v[:,3:6]@sun,0,1)
        tt=t[(cam[t][:,:,2]>.25).all(1)]
        if not len(tt): continue
        x=W/2+cam[:,0]/np.maximum(cam[:,2],1e-6)*S;y=H/2-cam[:,1]/np.maximum(cam[:,2],1e-6)*S
        X,Y=x[tt],y[tt];vis=(X.max(1)>0)&(X.min(1)<W)&(Y.max(1)>0)&(Y.min(1)<H)
        for a,b,c_ in tt[vis]:
            x0,x1=int(max(min(x[a],x[b],x[c_]),0)),int(min(max(x[a],x[b],x[c_])+1,W-1));y0,y1=int(max(min(y[a],y[b],y[c_]),0)),int(min(max(y[a],y[b],y[c_])+1,H-1))
            D=(y[b]-y[c_])*(x[a]-x[c_])+(x[c_]-x[b])*(y[a]-y[c_])
            if abs(D)<1e-9 or x1<x0 or y1<y0: continue
            gy,gx=np.mgrid[y0:y1+1,x0:x1+1];w0=((y[b]-y[c_])*(gx+.5-x[c_])+(x[c_]-x[b])*(gy+.5-y[c_]))/D;w1=((y[c_]-y[a])*(gx+.5-x[c_])+(x[a]-x[c_])*(gy+.5-y[c_]))/D;w2=1-w0-w1
            m=(w0>=-1e-4)&(w1>=-1e-4)&(w2>=-1e-4)
            if not m.any(): continue
            iz=w0/cam[a,2]+w1/cam[b,2]+w2/cam[c_,2];z=1/np.maximum(iz,1e-9);m&=z<zb[y0:y1+1,x0:x1+1]
            if not m.any(): continue
            k0,k1,k2=w0/cam[a,2]*z,w1/cam[b,2]*z,w2/cam[c_,2]*z;U=k0*v[a,6]+k1*v[b,6]+k2*v[c_,6];Q=k0*v[a,7]+k1*v[b,7]+k2*v[c_,7];s_=k0*sh[a]+k1*sh[b]+k2*sh[c_]
            col=T[(Q*th).astype(int)%th,(U*tw).astype(int)%tw]*np.clip(s_,0,1.15)[...,None];fg=np.clip(z/far,0,1)[...,None]**1.5;col=col*(1-fg)+np.array([204,222,237])*fg
            im[y0:y1+1,x0:x1+1][m]=col[m];zb[y0:y1+1,x0:x1+1][m]=z[m]
    return Image.fromarray(np.clip(im,0,255).astype('uint8'))
def yat(e,n): return V[top.query([e,-n])[1]][1]
def drive(a,b,up=1.5):
    (e,n),(e2,n2)=ll([a])[0],ll([b])[0];return render([e,yat(e,n)+up,-n],[e2,yat(e2,n2)+up*.6,-n2])
WY={}
for w in ways(): WY.setdefault(w['name'],[]).append(w['g'])
def on(street,p,toward,back=0.,ahead=35.):
    '''camera in the street nearest point p, looking toward another point'''
    from shapely.geometry import LineString,Point
    p,q=ll([p])[0],ll([toward])[0];l=min((LineString(g) for g in WY[street]),key=lambda l:l.distance(Point(p)));s=l.project(Point(p));sg=1 if l.project(Point(q))>=s else -1
    s=np.clip(s-sg*back,0,l.length);e=np.clip(s+sg*ahead,0,l.length);a,b=l.interpolate(s),l.interpolate(e);j=top.query([a.x,-a.y])[1];a=V[j];c=top.query([b.x,-b.y])[1];b=V[c]
    return render([a[0],a[1]+1.4,a[2]],[b[0],b[1]+1.1,b[2]])
D='Dehart Street';R_='North River Road'
shots=dict(dehart_hill_going_up=(D,(40.43225,-86.8996),(40.4327,-86.9030)),dehart_hill_from_top=(D,(40.43262,-86.9018),(40.4321,-86.8991)),dehart_at_131=(D,(40.43268,-86.9040),(40.4327,-86.9057)),vine_at_453=('Vine Street',(40.4301,-86.9082),(40.4270,-86.9082)),river_road_bridge=(R_,(40.4249,-86.90265),(40.4262,-86.9018)),state_street=('East State Street',(40.4222,-86.9048),(40.4214,-86.9027)),boathouse_start=('Brown Street',(40.42278,-86.8981),(40.42277,-86.89765)),williams_roundabout=('South River Road',(40.4196,-86.9058),(40.4186,-86.9063)))
if len(sys.argv)>2: shots={q:shots[q] for q in sys.argv[2].split(',') if q in shots}
os.makedirs('previews',exist_ok=True)
for nm,a in shots.items(): on(*a).save(f'previews/{nm}.png');print('drew',nm,flush=True)
if len(sys.argv)<3 or 'overview' in sys.argv[2]: render([-250,620,1500],[-100,20,-60],1400,900,50,4000).save('previews/overview.png');print('drew overview')
