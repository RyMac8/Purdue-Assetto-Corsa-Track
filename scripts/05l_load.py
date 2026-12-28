"""Step 5l: how much the game has to draw from the driver's seat. The game cannot be run from here, so this only counts: meshes (draw calls) and triangles inside the view and inside their LOD range, at 1.2 m height every 60 m
along every street, both directions. Good for comparing versions with each other, not for a frame rate. 05l_load.py <folder with west_lafayette.kn5> ..."""
import sys,mmap;sys.path.insert(0,'scripts')
import kn5
from common import *
from shapely.geometry import Polygon,LineString,Point
from gl import Surf
def _init(s,p): f=open(p,'rb');s.b=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ);s.i=0            # read in place: these files are over 1 GB
kn5.R.__init__=_init
S=Surf(np.load('data/surface.npy'));A=dict(first=Polygon(BND0).buffer(0),campus=Polygon(CAMPUS),west=Polygon(WEST));V={k:[] for k in A}
for w in ways():
    if len(w['g'])<2 or w['tags'].get('bridge')=='yes': continue
    l=LineString(w['g'])
    for s in np.arange(5,l.length-5,60):
        a,b=[np.array(l.interpolate(q).coords[0]) for q in(s-2,s+2)];d=(b-a)/np.linalg.norm(b-a);c=(a+b)/2
        for k,g in A.items():
            if g.buffer(-5).contains(Point(*c)):
                y=float(S(c[None])[0])
                if np.isfinite(y): V[k]+=[(c[0],y+1.2,-c[1],d[0],-d[1]),(c[0],y+1.2,-c[1],-d[0],d[1])]
                break
def more():
    """views from the bigger free roam map: South campus streets and all main country roads, both ways, every 120 m"""
    import pickle
    P='data/expand/land/roads.pkl';o={}
    if not os.path.exists(P): return o
    v=lambda p,y,d:[(p[0],y+1.2,-p[1],d[0],-d[1]),(p[0],y+1.2,-p[1],-d[0],d[1])]
    for r in pickle.load(open(P,'rb'))['main']:
        for i in range(10,len(r['P'])-5,max(1,int(120/max(r['s'][1]-r['s'][0],.1)))): o.setdefault('bypass' if r['part']=='bypass' else 'country',[]).extend(v(r['P'][i],r['z'][i],r['t'][i]))
    for l in json.load(open('x/south/data/lines.json')):
        q=np.array(l['pts'],float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
        for a in np.arange(20,t[-1]-10,90): c,e=[np.array([np.interp(a+k,t,q[:,0]),np.interp(a+k,t,q[:,1])]) for k in(0,4)];o.setdefault('south',[]).append((c[0],None,-c[1],*((e-c)/np.linalg.norm(e-c)*[1,-1])))
    return o
V.update(more());V={k:v for k,v in V.items()};HF=np.radians(84)/2
def gaps(D):
    """no part may switch off before its far version is on, from any side: limit of the near mesh >= start of the far one + distance between their centres"""
    k=kn5.read(f'{D}/west_lafayette.kn5');M=[n for n in k['nodes'] if n['cls']==2];far={};cell=lambda s,q=1:(int(s.split('_')[-3])//q,int(s.split('_')[-2])//q);bad=n_=0;worst=1e9;none=0;lim=0;close=1e9
    for n in M:
        if n['name'].startswith(('housefarwall','housefarwin','treeblock')): far.setdefault((n['name'].split('_')[0],*cell(n['name'])),n)
        if n['rend'] and n['flags'][1] and n['lout']>0: lim+=1
    if not far: print(D,': no simplified far versions, meshes with a far limit',lim);return
    for n in M:
        s=n['name']
        if s.startswith('house_'):
            if n['lout']<=0: continue
            mn=k['mats'][n['mat']][0]
            if mn=='letters': continue
            key=('housefarwin' if mn=='atlas' else 'housefarwall',*cell(s))
        elif s.startswith('treefar_'): key=('treeblock',*cell(s,4))
        else: continue
        f=far.get(key);n_+=1
        if f is None: none+=1;continue
        m=n['lout']-f['lin']-float(np.linalg.norm(np.subtract(n['sph'][:3],f['sph'][:3])));worst=min(worst,m);bad+=m<0;close=min(close,f['lin']-f['sph'][3])
    print(f"{D}: near parts {n_}, far version on too late {bad} (smallest overlap {worst:.1f} m), without a far version {none}, far versions start at least {close:.0f} m away from any part; meshes with a far limit {lim}")
for D in sys.argv[1:]:
    N=[];gaps(D)
    FL=[l[5:].strip() for l in open(f'{D}/models_freeroam.ini') if l.startswith('FILE=')];big='country.kn5' in FL
    for f in FL:
        k=kn5.read(f'{D}/{f}')
        for n in k['nodes']:
            if n['cls']==2 and n['rend'] and n['flags'][1]: N.append((*n['sph'],n['lin'],n['lout'],n['ni']//3,n['flags'][0]))
    N=np.array(N,float);C,R,LI,LO,T,SH=N[:,:3],N[:,3],N[:,4],N[:,5],N[:,6],N[:,7];LO=np.where(LO<=0,1e9,LO);print(f'{D}: {len(N)} visible meshes, {T.sum()/1e6:.2f} M triangles in the file')
    if big:                                                                          # heights of the South views from the finished ground there
        import land_check as LC
        q=[i for i,v in enumerate(V.get('south',[])) if v[1] is None]
        if q: A_=np.vstack([t for t,_ in LC.tris([f'{D}/south.kn5'])[0]]);z=LC.drop(A_,np.array([(V['south'][i][0],-V['south'][i][2]) for i in q]))[0];V['south']=[(*V['south'][i][:1],h+1.2,*V['south'][i][2:]) for i,h in zip(q,z) if np.isfinite(h)]
    for k,P in V.items():
        if not len(P) or (k in('south','bypass','country') and not big): continue
        P=np.array(P,float)
        m_=[];t_=[];s_=[]
        for x,y,z,dx,dz in P:
            v=C-[x,y,z];r=np.linalg.norm(v,axis=1);on=(r>=LI)&(r<LO);h=np.hypot(v[:,0],v[:,2]);c=(v[:,0]*dx+v[:,2]*dz)/np.maximum(h,1e-6);an=np.arccos(np.clip(c,-1,1))-np.arcsin(np.clip(R/np.maximum(r,1e-6),0,1));see=on&((an<HF)|(r<R))
            m_.append(see.sum());t_.append(T[see].sum());s_.append(T[on&(SH>0)&(r-R<150)].sum())
        i=int(np.argmax(t_));print(f'  {k:8s} {len(P):4d} views | meshes median {np.median(m_):5.0f}, most {max(m_):5.0f} | triangles median {np.median(t_)/1e6:.2f} M, 95% {np.percentile(t_,95)/1e6:.2f} M, most {max(t_)/1e6:.2f} M at ({P[i][0]:.0f},{-P[i][2]:.0f}) | shadow casters near, median {np.median(s_)/1e6:.2f} M')
