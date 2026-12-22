"""Finished models -> one game file: export.py [id ...]  (no id: every building whose status is built, checked or installed). Writes build/west_lafayette/buildings.kn5, the file the game loads next to the track: models and their solid parts. data/buildings/real.json lists what is in it.
export.py --one <id> writes data/buildings/<id>/out/one.kn5 only, for a quick preview.
Three distance versions per building, all measured from the same centre, so they change exactly together."""
from rb import *
import struct
from PIL import Image
from kn5write import KN5,S,dds
NEAR,MID=150.,450.
class Kn(KN5):
    def mesh3(s,name,v,n,uv,tri,mat,c,r,near,far,shadow=True,down=False):
        """like KN5.mesh, with real tangents (direction of growing u) and a given centre"""
        v,n,uv=[np.asarray(q,float) for q in(v,n,uv)];tri=np.asarray(tri,int);assert len(v)<65000 and len(tri) and name[0]!='1';a,b,d=v[tri].transpose(1,0,2);p,q,w=uv[tri].transpose(1,0,2);e1,e2,u1,u2=b-a,d-a,q-p,w-p;k=u1[:,0]*u2[:,1]-u2[:,0]*u1[:,1];k=np.where(np.abs(k)<1e-12,1e-12,k);t=(e1*u2[:,1:2]-e2*u1[:,1:2])/k[:,None];T=np.zeros_like(v)
        for i in range(3): np.add.at(T,tri[:,i],t)
        if down: t=(e2*u1[:,:1]-e1*u2[:,:1])/k[:,None];T=np.zeros_like(v);[np.add.at(T,tri[:,i],t) for i in range(3)]      # the game's detail bump shader wants the direction of growing v
        T-=n*(T*n).sum(1,keepdims=True);l=np.linalg.norm(T,axis=1,keepdims=True);alt=np.cross(n,[0,1.,0]);alt=np.where(np.linalg.norm(alt,axis=1,keepdims=True)<1e-3,[1.,0,0],alt);T=np.where(l>1e-9,T/np.maximum(l,1e-12),alt/np.linalg.norm(alt,axis=1,keepdims=True));A=np.hstack([v,n,uv,T]).astype('<f4');tri=tri.astype('<u2')
        s.nodes.append(struct.pack('<i',2)+S(name)+struct.pack('<iB',0,1)+struct.pack('<BBB',shadow,1,0)+struct.pack('<i',len(v))+A.tobytes()+struct.pack('<i',tri.size)+tri.tobytes()+struct.pack('<iiff',mat,0,near,far)+struct.pack('<4f',*c,r)+struct.pack('<B',1))
    def solid(s,name,rings,posts):
        """unseen walls round steps, ramps and posts: one-sided, facing outwards, because the game only stops a car that meets the front of a triangle"""
        Q=[(r,a,b) for r,a,b in rings]+[([(x+r*np.cos(t),y+r*np.sin(t)) for t in np.linspace(0,2*np.pi,7)[:-1]+.78],g-.2,g+2.5) for x,y,g,r in posts];V=[]
        for p,y0,y1 in Q:
            p=np.asarray(p,float);p=p[:-1] if np.hypot(*(p[0]-p[-1]))<1e-6 else p;n=np.roll(p,-1,0);p=p[::-1] if (p[:,0]*n[:,1]-n[:,0]*p[:,1]).sum()<0 else p
            for a,b in zip(p,np.roll(p,-1,0)):
                if np.hypot(*(b-a))>=.02: V.append([[a[0],y0,-a[1]],[b[0],y0,-b[1]],[b[0],y1,-b[1]],[a[0],y1,-a[1]]])
        if not V: return
        V=np.array(V).reshape(-1,3);k=len(V)//4;assert len(V)<65000;t=(np.arange(k)[:,None]*4+np.array([0,1,2,0,2,3])).astype('<u2').ravel();A=np.zeros((len(V),11),'<f4');A[:,:3]=V;n=np.cross(V[1::4]-V[::4],V[2::4]-V[::4]);A[:,3:6]=np.repeat(n/np.linalg.norm(n,axis=1)[:,None],4,0);A[:,8]=1;c=(V.min(0)+V.max(0))/2
        s.nodes.append(struct.pack('<i',2)+S('1WALL_'+name)+struct.pack('<iB',0,1)+struct.pack('<BBB',0,1,0)+struct.pack('<i',len(V))+A.tobytes()+struct.pack('<i',t.size)+t.tobytes()+struct.pack('<iiff',0,0,0,0)+struct.pack('<4f',*c,float(np.linalg.norm(V-c,axis=1).max()))+struct.pack('<B',0))
def flat(V,T,UV,N):
    """own corners per flat face (shared only between triangles of the same direction)"""
    k=np.c_[T.ravel(),np.repeat(np.round(N*200).astype(int),3,0)];u,i=np.unique(k,axis=0,return_inverse=True);return V[u[:,0]],u[:,1:]/np.linalg.norm(u[:,1:],axis=1,keepdims=True),UV[u[:,0]],i.reshape(-1,3)
game=lambda p,h=0.:np.c_[p[:,0],p[:,2]+h,-p[:,1]]
def add(K,id):
    D=f'{DB}/{id}/out';sp=jload(f'{DB}/{id}.json');m=np.load(f'{D}/model.npz');p=f"rb{id}";K.texture(f'{p}.dds',dds(Image.open(f'{D}/atlas.png').convert('RGB')));a=K.material(p,f'{p}.dds',ksAmbient=sp.get('ambient',.40),ksDiffuse=sp.get('diffuse',.40));g=K.material(p+'_glass',f'{p}.dds',ksAmbient=.38,ksDiffuse=.34,ksSpecular=.28,ksSpecularEXP=70.)
    V=game(m['V'],sp['reference']);N=game(m['N']);c=(V.min(0)+V.max(0))/2;r=float(np.linalg.norm(V-c,axis=1).max());d1,d2=r+NEAR,r+MID;cell=f'{int(c[0]//200)}_{int(c[2]//200)}_0';n=[]
    for tag,k,lo,hi in(('near',m['lod']<=2,0.,d1),('mid',m['lod']<=1,d1,d2)):
        G_=np.asarray(m['gloss'])>0
        for mt,q,s in((a,~G_,'w'),(g,G_,'g')):
            if (k&q).any(): v,nn,uv,t=flat(V,m['T'][k&q],m['UV'],N[k&q]);K.mesh3(f'rb_{id}_{tag}{s}_{cell}',v,nn,uv,t,mt,c,r,lo,hi)
        n.append(int(k.sum()))
    v,nn,uv,t=flat(V,m['T'][m['roof']],m['UV'],N[m['roof']]);fv=game(m['FV'],sp['reference']);K.mesh3(f'rb_{id}_far_{cell}',np.vstack([v,fv]),np.vstack([nn,game(m['FN'])]),np.vstack([uv,m['FU']]),np.vstack([t,m['FT']+len(v)]),a,c,r,d2,0.);n.append(len(t)+len(m['FT']));return n
SHINE=dict(siding=(.05,18.,.05),shingle=(.03,6.,.03),brick=(.025,6.,.03),brickr=(.025,6.,.03),block=(.02,5.,.03),conc=(.02,6.,.03),paint=(.09,28.,.07),metal=(.35,55.,.22))      # shine per kind: strength, sharpness, strongest reflection
def shared(K):
    """the fine textures, once for all detailed buildings"""
    if getattr(K,'hd',None): return K.hd
    H='build/hd/';im=lambda n:Image.open(H+n+'.png').convert('RGB');K.hd=dict(glass=None)
    for n in('flat_n','maps','glass_n','windows'): K.texture(f'hd_{n}.dds',dds(im(n)))
    K.hd['glass']=K.material('hd_glass',['hd_windows.dds','hd_glass_n.dds','hd_maps.dds','hd_maps.dds','hd_flat_n.dds'],'ksPerPixelMultiMap_NMDetail',ksAmbient=.42,ksDiffuse=.26,ksSpecular=.9,ksSpecularEXP=255.,fresnelC=.09,fresnelEXP=4.,fresnelMaxLevel=.62,isAdditive=0.,useDetail=0.,detailUVMultiplier=1.,detailNormalBlend=0.);return K.hd
def add_hd(K,id):
    H=shared(K);D=f'{DB}/{id}/out';sp=jload(f'{DB}/{id}.json');m=np.load(f'{D}/model.npz');p=f'rb{id}';MT=sp['mats'];at=Image.open(f'{D}/atlas.png');K.texture(f'{p}.dds',dds_plain(at));names=[str(n) for n in m['names']];V=game(m['V'],sp['reference']);N=game(m['N']);c=(V.min(0)+V.max(0))/2;r=float(np.linalg.norm(V-c,axis=1).max());d1,d2=r+NEAR,r+MID;cell=f'{int(c[0]//200)}_{int(c[2]//200)}_0';size=float(m['n'])/float(m['ppm']);G_={}
    for i,n in enumerate(names): q=MT.get(n,{});G_.setdefault('glass' if n.startswith('glass') else (q['det'],round(q.get('tile',1.5),4),q.get('shine') or q['det']),[]).append(i)
    def mat(k):
        if k=='glass': return H['glass']
        if k not in M_:
            det,tile,sh=k
            for n in(det,det+'_n'): K.texture(f'hd_{n}.dds',dds(Image.open(f'build/hd/{n}.png').convert('RGB'))) if f'hd_{n}.dds' not in K.have else None
            a,b,f=SHINE[sh];M_[k]=K.material(f"{p}_{det}{len(M_)}",[f'{p}.dds','hd_flat_n.dds','hd_maps.dds',f'hd_{det}.dds',f'hd_{det}_n.dds'],'ksPerPixelMultiMap_NMDetail',ksAmbient=sp.get('ambient',.40),ksDiffuse=sp.get('diffuse',.40),ksSpecular=a,ksSpecularEXP=b,fresnelMaxLevel=f,detailUVMultiplier=size/tile)
        return M_[k]
    M_={};T=m['T'];mi=m['mi'];out=[]
    for tag,keep,lo,hi in(('near',m['lod']<=2,0.,d1),('mid',m['lod']<=1,d1,d2),('far',m['roof'],d2,0.)):
        for j,(k,ix) in enumerate(G_.items()):
            q=keep&np.isin(mi,ix)
            q=np.nonzero(q)[0]
            for h in range(0,len(q),20000): z=q[h:h+20000];v,nn,uv,t=flat(V,T[z],m['UV'],N[z]);K.mesh3(f"rb_{id}_{tag}{'g' if k=='glass' else 'w'}{j}{f'p{h//20000}' if h else ''}_{cell}",v,nn,uv,t,mat(k),c,r,lo,hi,down=True)       # the format holds 65,000 points per mesh
        out.append(int(keep.sum()))
    f=K.material(p+'_far',f'{p}.dds',ksAmbient=sp.get('ambient',.40),ksDiffuse=sp.get('diffuse',.40));fv=game(m['FV'],sp['reference']);K.mesh3(f'rb_{id}_far_{cell}',fv,game(m['FN']),m['FU'],m['FT'],f,c,r,d2,0.);out[2]+=len(m['FT'])
    if sp.get('shrubs'):
        if 'shrub' not in H: K.texture('hd_shrub.dds',dds(Image.open('build/hd/shrub.png')));H['shrub']=K.material('hd_shrub','hd_shrub.dds','ksTree',at=1,ksAmbient=.40,ksDiffuse=.22,ksAlphaRef=.45)
        for tag,q,lo,hi in(('near',1,0.,d1),('mid',0,d1,d2)): v,nn,uv,t=shrubs(sp['shrubs'],q,id);v=game(v,sp['reference']);K.mesh3(f'rb_{id}_{tag}s_{cell}',v,game(nn),uv,t,H['shrub'],c,max(r,float(np.linalg.norm(v-c,axis=1).max())),lo,hi);out[0 if q else 1]+=len(t)
    return out
def shrubs(L,near,seed):
    """leaf cards: crossed upright ones and a lying one on top, lit softly from above"""
    g=np.random.default_rng(seed);V,N,U,T=[],[],[],[]
    for x,y,z,r,h,k in L:
        a0=g.uniform(0,np.pi);C=[]
        for i in range(4 if near else 2): a=a0+i*np.pi/(4 if near else 2);d=np.array([np.cos(a),np.sin(a),0])*r;s=g.uniform(-.12,.12,2)*r;C.append([[x-d[0],y-d[1],z-.06*h],[x+d[0],y+d[1],z-.06*h],[x+d[0]+s[0],y+d[1]+s[1],z+h],[x-d[0]+s[0],y-d[1]+s[1],z+h]])
        if near:
            for f in(.62,.86): q=r*(1.-.25*(f>.7));C.append([[x-q,y-q,z+h*f],[x+q,y-q,z+h*(f+.05)],[x+q,y+q,z+h*f],[x-q,y+q,z+h*(f-.05)]])
        for q in C:
            o=len(V)
            for (px,py,pz),(u,w) in zip(q,((.02,.98),(.98,.98),(.98,.02),(.02,.02))): V.append([px,py,pz]);n=np.array([(px-x)/r*.5,(py-y)/r*.5,.8]);N.append(n/np.linalg.norm(n));U.append([(k+u)/2,w])
            T+=[[o,o+1,o+2],[o,o+2,o+3],[o+2,o+1,o],[o+3,o+2,o]]
    return np.array(V),np.array(N),np.array(U),np.array(T)
def dds_plain(im):
    """DXT5 with mipmaps, colour kept as it is where alpha is 0 (alpha only tells the shader where the fine texture shows)"""
    import io;L=[];q=im;hd=None
    while True:
        b=io.BytesIO();q.save(b,'DDS',pixel_format='DXT5');L.append(b.getvalue())
        if min(q.size)<=4: break
        a=np.asarray(q,float);h,w=a.shape[:2];q=Image.fromarray(a.reshape(h//2,2,w//2,2,4).mean((1,3)).round().astype('u1'),'RGBA')
    hd=bytearray(L[0][:128]);struct.pack_into('<I',hd,8,struct.unpack_from('<I',hd,8)[0]|0x20000);struct.pack_into('<I',hd,28,len(L));struct.pack_into('<I',hd,108,0x401008);return bytes(hd)+b''.join(x[128:] for x in L)
_add=add
def add(K,id): return add_hd(K,id) if jload(f'{DB}/{id}.json').get('hd') else _add(K,id)
if __name__=='__main__':
    if sys.argv[1:2]==['--one']: K=Kn();print(add(K,int(sys.argv[2])));K.save(f'{DB}/{sys.argv[2]}/out/one.kn5');sys.exit()
    st=jload(f'{DB}/status.json',{});ids=[int(a) for a in sys.argv[1:]] or [int(i) for i,s in st.items() if s.get('state') in('built','checked','installed')];K=Kn();R={}
    for id in ids: sp=jload(f'{DB}/{id}.json');j=jload(f'{DB}/{id}/out/model.json');print(id,sp['name'],'triangles near/middle/far',add(K,id));y=sp['reference'];R[id]=dict(solid=[[r,a+y,b+y] for r,a,b in j['solid']],posts=[[a,b,h+y,r] for a,b,h,r in j['posts']]);R[id].update({k:sp[k] for k in('replaces','solid_rings') if sp.get(k)});K.solid(f'rb_{id}',R[id]['solid'],R[id]['posts'])
    K.save('build/west_lafayette/buildings.kn5','buildings');jsave(f'{DB}/real.json',R);print('buildings.kn5',os.path.getsize('build/west_lafayette/buildings.kn5')>>10,'KB,',len(ids),'buildings')
