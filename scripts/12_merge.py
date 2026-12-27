"""Step 12: join roads, streets, houses, trees and props into one track file, add solid (unseen) walls round buildings, trunks and posts."""
from common import *
import sys,struct,pickle,shutil;sys.path.insert(0,'scripts');import kn5
from shapely.geometry import Point
from scipy.spatial import cKDTree
D='build/west_lafayette';SK='build/skin';import os;pick=lambda f:f'{SK}/{f}' if os.path.exists(f'{SK}/{f}') else f'{D}/{f}'          # repainted parts (skin.py) go first
F=['west_lafayette.kn5','streets.kn5','decals.kn5','rails.kn5','houses.kn5','trees.kn5','props.kn5'];OUT='build/final/west_lafayette';T={};MB=[];N=[]
def span(b):
    """raw bytes of textures and materials"""
    o=10;i=lambda:struct.unpack_from('<i',b,o)[0];n=i();o+=4;tx=[]
    for _ in range(n): a=o;o+=4;z=i();nm=b[o+4:o+4+z].decode();o+=4+z;z=i();o+=4+z;tx.append((nm,b[a:o]))
    n=i();o+=4;mt=[]
    for _ in range(n):
        a=o
        for _ in(0,1): o+=4+i()
        o+=6;k=i();o+=4
        for _ in range(k): o+=4+i();o+=40
        k=i();o+=4
        for _ in range(k): o+=4+i();o+=4;o+=4+i()
        mt.append(b[a:o])
    return tx,mt,o
def half(n,raw):
    """the same picture without its largest size"""
    h=12+len(n.encode());hd=bytearray(raw[h:h+128]);H_,W_=struct.unpack_from('<II',hd,12);cut=(W_//4)*(H_//4)*(8 if hd[84:88]==b'DXT1' else 16);struct.pack_into('<II',hd,12,H_//2,W_//2);struct.pack_into('<I',hd,28,struct.unpack_from('<I',hd,28)[0]-1);struct.pack_into('<I',hd,20,cut//4);d=bytes(hd)+raw[h+128+cut:];return raw[:h-4]+struct.pack('<i',len(d))+d
import lod as LOD
LODF=('houses.kn5','streets.kn5','rails.kn5','props.kn5','trees.kn5');VIS=[];MN={}
F=[f for f in F if os.path.exists(pick(f))]
for f in F:
    b=open(pick(f),'rb').read();k=kn5.read(pick(f));tx,mt,o=span(b);base=len(MB)
    for n,raw in tx:
        if AREA and n.startswith('ground') and struct.unpack_from('<I',raw,12+len(n.encode())+12)[0]==2048: raw=half(n,raw)
        if n in T: assert T[n]==raw or f=='x',('two different textures share a name',n,f)
        T[n]=raw
    MN.update({m[0]:(m,base+i) for i,m in enumerate(k['mats'])} if f=='houses.kn5' else {})
    MB+=mt;z=struct.unpack_from('<i',b,o+4)[0];p=o+8+z+5+64                  # skip the root node
    for d in k['nodes'][1:]:
        if d['cls']==2:
            e=d['i']+2*d['ni']+16+16+1;
            if AREA and (d['name'].startswith('1WALL_edge') or d['name'][:5]=='block' and d['name'][5:6].isdigit()): p=e;continue
            mn=k['mats'][d['mat']][0]
            if mn=='wire': d['flags']=(0,)+tuple(d['flags'][1:])                  # power lines: thin wires would throw wide smeared shadows on the road
            if d['rend'] and d['flags'][1] and d['name'][0]!='1' and (d['lout']==0) and f in LODF: VIS.append((f,LOD.M(b,d,d['mat']+base,mn)));p=e;continue          # gets a distance limit below
            q=bytearray(b[p:e]);struct.pack_into('<i',q,d['i']+2*d['ni']-p,d['mat']+base);N.append(bytes(q))
        else:
            e=p+4+4+len(d['name'].encode())+5+64
            if not d['name'].startswith('AC_'): N.append(b[p:e])                  # spawns and timing gates go into the layout files, see 13_layouts.py
        p=e
    assert p==len(b),(f,p,len(b))
# distance limits and simplified far versions, see lod.py
def lods():
    of=lambda f,*n:[m for g,m in VIS if g==f and (not n or m.mname in n)];H=of('houses.kn5');plain=sorted(n for n,(m,_) in MN.items() if m[1]=='ksPerPixel' and m[2:4]==(0,0) and abs(dict(m[5])['ksAmbient']-.4)<1e-4 and abs(dict(m[5])['ksDiffuse']-.4)<1e-4 and not dict(m[5])['ksSpecular'])
    tn={n:MN[n][0][6][0][2] for n in plain};im,uv=LOD.palette(plain,{n:T[tn[n]][12+len(tn[n].encode()):] for n in plain});T['far_build.dds']=struct.pack('<i',1)+S_('far_build.dds')+struct.pack('<i',len(im))+im;i=MN['brk_red'][1];r=MB[i];assert r.count(S_('brk_red'))==1 and r.count(S_(tn['brk_red']))==1
    MB.append(r.replace(S_('brk_red'),S_('far_build')).replace(S_(tn['brk_red']),S_('far_build.dds')));fb=len(MB)-1
    def far_h(q):
        P=[];W=[]
        for m in q:
            g=LOD.big(m.V,m.T,.35)
            if g is None: continue
            if m.mname=='atlas': W.append(g)
            else: V=g[0].copy();V[:,6:8]=uv[m.mname];P.append((V,g[1]))
        return [(a,b,(0,1,0),c) for a,b,c in(('wall',fb,P),('win',MN['atlas'][1],W)) if c]
    o=[];A=[m for m in H if m.mname in uv or m.mname=='atlas'];R=[m for m in H if m not in A];n,a,b=LOD.tier(A,1,450.,far_h,'housefar');o+=n;print('buildings: near',a,'far',b)
    o+=LOD.limit([m for m in R if m.mname=='letters'],450.)+LOD.keep([m for m in R if m.mname!='letters'])
    s=of('streets.kn5');o+=LOD.limit([m for m in s if m.mname=='sidewalk'],750.)+LOD.limit([m for m in s if m.mname not in('sidewalk','retaining')],500.)+LOD.keep([m for m in s if m.mname=='retaining'])
    s=of('rails.kn5');thin=('galvanised','ironfence','whitefence','blackrail');o+=LOD.limit([m for m in s if m.mname in thin],500.)+LOD.keep([m for m in s if m.mname not in thin])
    s=of('props.kn5');big=('background','farland','water','bridgeconc','bridgeroad','bg_roof','bg_brick','bg_grey','bg_tan');lamp=('lampglass','signal_green','signal_red','walksignal','signalbody')
    o+=LOD.merge([m for m in s if m.mname=='farland'],999,'farland')+LOD.merge([m for m in s if m.mname=='background' or m.mname[:3]=='bg_'],3,'bgblock')+LOD.keep([m for m in s if m.mname in('water','bridgeconc','bridgeroad')])+LOD.limit([m for m in s if m.mname in lamp],700.)+LOD.limit([m for m in s if m.mname not in big+lamp],500.)
    s=of('trees.kn5');tf=[m for m in s if m.name[:7]=='treefar'];n,a,b=LOD.tier(tf,4,500.,lambda q:[('',q[0].mat,q[0].flags,[(m.V,m.T) for m in q])],'treeblock');o+=n+LOD.keep([m for m in s if m not in tf]);print('far trees: cells',a,'blocks',b)
    return o
S_=lambda s:struct.pack('<i',len(s.encode()))+s.encode()
if AREA:                                                                    # a neighbouring area: no backdrop, no edge walls; nothing where the first map already stands
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components;from shapely import contains_xy,prepare
    SKIPM=('background','farland','bridgeconc','bridgeroad','bg_roof','bg_brick','bg_grey','bg_tan','water');own=pickle.load(open('data/shapes.pkl','rb'))['area'].buffer(.5);prepare(own);V2=[];cut=0
    for g,m in VIS:
        if m.mname in SKIPM: continue
        if g=='props.kn5':
            n_=len(m.V);T_=m.T.reshape(-1,3);c_=connected_components(coo_matrix((np.ones(2*len(T_)),(np.r_[T_[:,0],T_[:,1]],np.r_[T_[:,1],T_[:,2]])),(n_,n_)),False)[1];k_=np.bincount(c_);cx=np.bincount(c_,m.V[:,0])/k_;cy=-np.bincount(c_,m.V[:,2])/k_;ok_=contains_xy(own,cx,cy)
            if not ok_.all():
                keep_=ok_[c_[T_[:,0]]];cut+=int((~ok_).sum());u_=np.unique(T_[keep_]);
                if not len(u_): continue
                r_=np.zeros(n_,int);r_[u_]=np.arange(len(u_));m.V=m.V[u_];m.T=r_[T_[keep_]]
        V2.append((g,m))
    print('parts left out because the first map has them',cut,'meshes',len(VIS)-len(V2));VIS=V2
n0=len(N);N+=lods();print('visible meshes with a distance setting: in',len(VIS),'out',len(N)-n0)
# unseen solid shapes
road=pickle.load(open('data/shapes.pkl','rb'))['road'];S=lambda s:struct.pack('<i',len(s.encode()))+s.encode();cells={}
def wall(pts,y0,y1,closed=True):
    """one-sided wall round a closed outline, facing outwards: the game only stops a car that meets the front of a triangle"""
    p=np.asarray(pts,float);p=p if np.hypot(*(p[0]-p[-1]))<1e-6 else np.vstack([p,p[:1]])
    if (p[:-1,0]*p[1:,1]-p[1:,0]*p[:-1,1]).sum()<0: p=p[::-1]          # counter-clockwise seen from above, so outside is on the right
    c=p.mean(0)
    for a,b in zip(p[:-1],p[1:]):
        if np.hypot(*(b-a))<.02: continue
        V=np.array([[a[0],y0,-a[1]],[b[0],y0,-b[1]],[b[0],y1,-b[1]],[a[0],y1,-a[1]]]);cells.setdefault((int(c[0]//200),int(c[1]//200)),[]).append(V)
H=pickle.load(open('data/houses.pkl','rb'));nh=nt=np_=0;import real as RB;assert H.get('real',[])==sorted(RB.IDS),'list of own building models changed: run 09_houses.py and skin.py houses first, or a building shows twice or not at all'
for c,y0,y1 in H['walls']:
    if road.distance(Point(*c.mean(0)))<70: wall(c,y0,y1);nh+=1
def post(x,y,g,r,h=2.5):
    k=[(x+r*math.cos(a),y+r*math.sin(a)) for a in np.linspace(0,2*np.pi,7)+.78];wall(k,g-.2,g+h)
for x,y,g,r in pickle.load(open('data/trunks.pkl','rb')):
    if road.distance(Point(x,y))<40: post(x,y,g,max(r,.14));nt+=1
for x,y,g,r in H.get('posts',[]): post(x,y,g,r,1.6);np_+=1
for x,y,g,r in pickle.load(open('data/posts.pkl','rb')):
    if r>.06: post(x,y,g,r);np_+=1                      # thin sign posts give way, as real breakaway ones do
from gl import Surf
SF=Surf(np.load('data/surface.npy'))
for x,y in json.load(open('data/columns.json')): post(x,y,float(SF([(x,y)])[0]),.62,4.);np_+=1
nw=0
for (a,b),L in cells.items():
    for i in range(0,len(L),5000):
        V=np.vstack(L[i:i+5000]).astype('<f4');n=len(V)//4;t=(np.arange(n)[:,None]*4+np.array([0,1,2,0,2,3])).astype('<u2').ravel();z=np.zeros((len(V),11),'<f4');z[:,:3]=V;fn=np.cross(V[1::4]-V[::4],V[2::4]-V[::4]);z[:,3:6]=np.repeat(fn/np.linalg.norm(fn,axis=1)[:,None],4,0);z[:,8]=1;c=(V.min(0)+V.max(0))/2;r=float(np.linalg.norm(V-c,axis=1).max())
        N.append(struct.pack('<i',2)+S(f'1WALL_solid_{a}_{b}_{i}')+struct.pack('<iB',0,1)+struct.pack('<BBB',0,1,0)+struct.pack('<i',len(V))+z.tobytes()+struct.pack('<i',t.size)+t.tobytes()+struct.pack('<iiff',0,0,0,0)+struct.pack('<4f',*c,r)+struct.pack('<B',0));nw+=len(t)//3
shutil.copytree(D,OUT,dirs_exist_ok=True,ignore=shutil.ignore_patterns('*.kn5','ui','data','ai','map.png'));RB.copy(OUT)          # buildings with their own model stay in their own small file
with open(f'{OUT}/west_lafayette.kn5','wb') as f:
    f.write(b'sc6969'+struct.pack('<ii',5,len(T))+b''.join(T.values())+struct.pack('<i',len(MB))+b''.join(MB)+struct.pack('<i',1)+S('track')+struct.pack('<iB',len(N),1)+struct.pack('<16f',*np.eye(4).ravel()));[f.write(q) for q in N]
k=kn5.read(f'{OUT}/west_lafayette.kn5');M=[n for n in k['nodes'] if n['cls']==2];nm=[n['name'] for n in k['nodes']]
print('solid: houses',nh,'trunks',nt,'posts',np_,'|',nw,'triangles');print('final file',os.path.getsize(f'{OUT}/west_lafayette.kn5')>>20,'MB | textures',len(T),'materials',len(MB),'meshes',len(M),'triangles',sum(n['ni'] for n in M)//3,'| unread bytes',k['left'],'| repeated names',len(nm)-len(set(nm)),'| biggest mesh',max(n['nv'] for n in M))
