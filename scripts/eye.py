"""Driver's-eye pictures from any set of model files, loading only what is near: eye.py out.jpg "file1,file2" e,n,heading[,up[,pitch]] ...   (heading in degrees, 0 = north, 90 = east). FOV, REACH, COLS, W, H, SKIP (names of meshes left out)"""
import sys,re;sys.path.insert(0,'scripts')
from gl import *
import struct
REACH=float(os.environ.get('REACH',4000));SK=re.compile(os.environ.get('SKIP','^$'))
class Near(Scene):
    def __init__(s,files,eyes,cap=1024):
        s.x=moderngl.create_standalone_context(require=330);s.pr=s.x.program(VS,FS);s.ms=[];s.tex={};s.info=[];s.phys=[];E=np.array([(e[0],-e[1]) for e in eyes],float);used=0
        for f in files:
            k=kn5.read(f);raw=k['raw'];i=14;off={}
            for _ in k['tex']:
                i+=4;n=struct.unpack_from('<i',raw,i)[0];nm=raw[i+4:i+4+n].decode();i+=4+n;z=struct.unpack_from('<i',raw,i)[0];off[nm]=(i+4,z);i+=4+z
            T={}
            def tex(nm):
                if nm not in T:
                    a,z=off[nm];b=raw[a:a+z];h,w=struct.unpack_from('<II',b,12);l=struct.unpack_from('<I',b,28)[0]
                    if min(w,h)>=8 and w*h>cap*cap and l>1 and b[84:88] in(b'DXT1',b'DXT5'):                 # start at a smaller mip level: saves memory, same look at this size
                        bs=8 if b[84:88]==b'DXT1' else 16;o=128;hd=bytearray(b[:128])
                        while w*h>cap*cap: o+=max((w+3)//4,1)*max((h+3)//4,1)*bs;w//=2;h//=2;l-=1
                        struct.pack_into('<II',hd,12,h,w);struct.pack_into('<I',hd,28,l);b=bytes(hd)+b[o:]
                    im=Image.open(io.BytesIO(b)).convert('RGBA');t=s.x.texture(im.size,4,im.tobytes());t.build_mipmaps();t.anisotropy=8.;T[nm]=t
                return T[nm]
            for n in k['nodes']:
                if n['cls']!=2 or SK.search(n['name']): continue
                c=np.array(n['sph'][:3]);r=n['sph'][3];d=np.hypot(*(E-c[[0,2]]).T).min()
                if n['name'][:1]=='1' and d<r+6 and 'WALL' not in n['name']: s.phys.append((np.frombuffer(raw,'<f4',11*n['nv'],n['v']).reshape(-1,11)[:,:3],np.frombuffer(raw,'<u2',n['ni'],n['i']).reshape(-1,3)))
                if not n['rend'] or d>r+REACH or (n['lout'] and d>n['lout']+60): continue
                vb=s.x.buffer(raw[n['v']:n['v']+44*n['nv']]);ib=s.x.buffer(raw[n['i']:n['i']+2*n['ni']]);m=k['mats'][n['mat']]
                for q in m[6]:
                    if q[2] in off: tex(q[2])
                s.ms.append(dict(name=n['name'],mat=m,T=T,va=s.x.vertex_array(s.pr,[(vb,'3f 3f 2f 3f','p','n','t','tg')],ib,index_element_size=2),vb=vb,ib=ib,rend=True,near=n['lin'],far=n['lout'],c=c,r=r,cast=n['flags'][0],tr=n['flags'][2]))
        s.white=s.x.texture((1,1),4,b'\xff'*4)
    def ground(s,x,y):
        h=[]
        for V,T in s.phys:
            A,B,C=V[T[:,0]],V[T[:,1]],V[T[:,2]];z=-y;d=(B[:,2]-C[:,2])*(A[:,0]-C[:,0])+(C[:,0]-B[:,0])*(A[:,2]-C[:,2])
            with np.errstate(all='ignore'): a=((B[:,2]-C[:,2])*(x-C[:,0])+(C[:,0]-B[:,0])*(z-C[:,2]))/d;b=((C[:,2]-A[:,2])*(x-C[:,0])+(A[:,0]-C[:,0])*(z-C[:,2]))/d
            k=(a>=0)&(b>=0)&(a+b<=1);h+=list((a*A[:,1]+b*B[:,1]+(1-a-b)*C[:,1])[k])
        return max(h) if h else np.nan
if __name__=='__main__':
    V=[[float(v) for v in a.split(',')] for a in sys.argv[3:]];s=Near(sys.argv[2].split(','),V);W,H=int(os.environ.get('W',960)),int(os.environ.get('H',540));o=[]
    for v in V:
        e,n,h=v[:3];u=v[3] if len(v)>3 else 1.2;pt=np.radians(v[4] if len(v)>4 else -1.5);y=s.ground(e,n);a=np.radians(h);f=np.array([np.sin(a)*np.cos(pt),np.sin(pt),-np.cos(a)*np.cos(pt)]);q=np.array([e,(0 if np.isnan(y) else y)+u,-n]);o.append(s.shot(q,q+f*20,W=W,H=H,fov=float(os.environ.get('FOV',68)),size=float(os.environ.get('SHADOW',150))));print([round(z) for z in v[:3]],'ground',round(float(y),2),'meshes, triangles',s.stat)
    c=int(os.environ.get('COLS',2));c=min(c,len(o));S=Image.new('RGB',(W*c,H*-(-len(o)//c)));[S.paste(m,(i%c*W,i//c*H)) for i,m in enumerate(o)];S.save(sys.argv[1],quality=87)
