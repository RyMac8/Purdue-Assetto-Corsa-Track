"""Preview renderer (graphics card): sun, shadows, see-through leaves and layered ground, close to how the game shades them. Also gives exact surface heights."""
from common import *
import sys,io;sys.path.insert(0,'scripts');import kn5,moderngl
from PIL import Image
VS='''#version 330
in vec3 p;in vec3 n;in vec2 t;in vec3 tg;uniform mat4 M;uniform mat4 L;out vec3 N;out vec3 TG;out vec2 T;out vec3 W;out vec4 S;void main(){gl_Position=M*vec4(p,1);N=n;TG=tg;T=t;W=p;S=L*vec4(p,1);}'''
FS='''#version 330
in vec3 N;in vec3 TG;in vec2 T;in vec3 W;in vec4 S;out vec4 o;uniform int nmd,addi,rfl;uniform float dmul,dnb,fC,fE,fM,kS,kE;
vec3 skyc(vec3 d){float h=d.y;vec3 s=mix(vec3(.86,.90,.94),vec3(.38,.56,.82),pow(clamp(h,0.,1.),.6));float a=atan(d.z,d.x);float t=.10+.07*sin(a*5.)*sin(a*11.+1.)+.05*sin(a*23.);return mix(mix(vec3(.34,.33,.31),vec3(.24,.27,.20),smoothstep(-.12,.0,h)),s,smoothstep(t-.02,t+.03,h));}
uniform sampler2D d,m,r,g,b;uniform sampler2D sh;uniform int multi,at,tree,bl;uniform float mr,mg,mb,mm,ka,kd,ref;uniform vec3 sun,eye;uniform float bright;uniform int raw,wat;
void main(){vec4 c=texture(d,T);if(at==1&&c.a<max(ref,.35))discard;
 if(multi==1){vec4 k=texture(m,T);c.rgb*=(texture(r,W.xz*mr).rgb*k.r+texture(g,W.xz*mg).rgb*k.g+texture(b,W.xz*mb).rgb*k.b)*mm;}
 vec3 nn=normalize(N);float ga=1.;if(nmd==1){vec3 dt=texture(r,T*dmul).rgb;c.rgb=mix(c.rgb,c.rgb*dt,1.-c.a);vec3 tt=normalize(TG);vec3 b0=texture(m,T).xyz*2.-1.;nn=normalize(cross(tt,nn)*-b0.y*0.+cross(nn,tt)*b0.x-tt*b0.y+nn*b0.z);vec3 q0=texture(g,T*dmul).xyz*2.-1.;vec3 n2=normalize(cross(nn,tt)*q0.x-tt*q0.y+nn*q0.z);nn=normalize(mix(nn,n2,(1.-c.a)*dnb));}
 if(raw==1){o=vec4(c.rgb,1);return;}
 vec3 q=S.xyz/S.w*.5+.5;float l=0;for(int i=-1;i<2;i++)for(int j=-1;j<2;j++)l+=(q.x<0||q.x>1||q.y<0||q.y>1)?1.:(texture(sh,q.xy+vec2(i,j)/4096.).r<q.z-.0007?0.:1.);l/=9;
 float nl=max(dot(nn,sun),0);if(tree==1)nl=.75;vec3 a=mix(vec3(.80,.86,1.0),vec3(1.0,1.0,1.02),nn.y*.5+.5);
 vec3 f=c.rgb*(a*ka*1.25+vec3(1.12,1.05,.93)*kd*nl*l*1.9);if(wat==0&&tree==0){vec3 V=normalize(eye-W);vec3 H=normalize(V+sun);f+=vec3(1.12,1.05,.93)*1.9*kS*pow(max(dot(nn,H),0.),kE+1.)*l*step(0.,dot(nn,sun));}if(nmd==1||rfl==1){vec3 V=normalize(eye-W);float fr=min(pow(1.-clamp(dot(nn,V),0.,1.),fE)+fC,fM);vec3 rc=skyc(reflect(-V,nn));f=addi==1?f+fr*rc:mix(f,rc,fr);}if(wat==1){vec3 V=normalize(eye-W);float fr=.10+.55*pow(1.-clamp(V.y,0.,1.),5.);float w1=.5+.5*sin(W.x*.9+sin(W.z*.35)*2.)*sin(W.z*1.3+sin(W.x*.22)*2.);f=mix(f,vec3(.60,.72,.86),clamp(fr*(.75+.5*w1),0.,1.));}f*=bright;float z=length(W-eye);f=mix(vec3(.74,.82,.90),f,exp(-z/4200.));o=vec4(f,bl==1?c.a:1);}'''
def look(e,a):
    f=np.array(a,float)-e;f/=np.linalg.norm(f);u0=[0,1,0] if abs(f[1])<.99 else [0,0,-1];r=np.cross(f,u0);r/=np.linalg.norm(r);u=np.cross(r,f);m=np.eye(4);m[0,:3],m[1,:3],m[2,:3]=r,u,-f;m[:3,3]=-m[:3,:3]@np.array(e,float);return m
class Scene:
    def __init__(s,files):
        s.x=moderngl.create_standalone_context(require=330);s.pr=s.x.program(VS,FS);s.ms=[];s.tex={};s.info=[]
        for f in files:
            k=kn5.read(f);raw=k['raw'];import struct
            i=14
            T={}
            for _ in k['tex']:
                i+=4;n=struct.unpack_from('<i',raw,i)[0];nm=raw[i+4:i+4+n].decode();i+=4+n;z=struct.unpack_from('<i',raw,i)[0]
                im=Image.open(io.BytesIO(raw[i+4:i+4+z])).convert('RGBA');t=s.x.texture(im.size,4,im.tobytes());t.build_mipmaps();t.anisotropy=8.;T[nm]=t;i+=4+z
            nt=0
            for n in k['nodes']:
                if n['cls']!=2: continue
                nt+=n['ni']//3
                vb=s.x.buffer(raw[n['v']:n['v']+44*n['nv']]);ib=s.x.buffer(raw[n['i']:n['i']+2*n['ni']]);va=lambda p:s.x.vertex_array(p,[(vb,'3f 3f 2f 3f','p','n','t','tg')] if p is s.pr else [(vb,'3f 32x','p')],ib,index_element_size=2)
                s.ms.append(dict(name=n['name'],mat=k['mats'][n['mat']],T=T,va=va(s.pr),vb=vb,ib=ib,rend=n['rend'],near=n['lin'],far=n['lout'],c=np.array(n['sph'][:3]),r=n['sph'][3],cast=n['flags'][0],tr=n['flags'][2]))
            s.info.append((os.path.basename(f),len(k['mats']),sum(n['cls']==2 for n in k['nodes']),nt,os.path.getsize(f)>>20,k['left']))
        s.white=s.x.texture((1,1),4,b'\xff'*4)
    def draw(s,M,L,eye,sun,fb,cull,sh=None,br=1.,shadow=False,raw=0):
        n=0;tr=0
        for pas in(0,1):
            for m in s.ms:
                if not m['rend'] or (shadow and not m['cast']): continue
                nm,shd,bl,at,dp,pr,sm=m['mat'];
                if (bl>0)!=(pas==1) or (shadow and bl): continue
                d=np.linalg.norm(m['c']-eye)
                if (m['near'] and d<m['near']) or (m['far'] and d>m['far']): continue
                q=M@np.r_[m['c'],1.]
                if cull and (q[3]<-m['r'] or abs(q[0])>q[3]*1.+m['r']*cull or abs(q[1])>q[3]+m['r']*cull): continue
                p=dict(pr);T=m['T'];tx=[T.get(a[2],s.white) for a in sm];P=s.pr
                if 'NMDetail' in shd: tx=[tx[0],tx[1],tx[3],tx[4]]
                multi=shd=='ksMultilayer';w=dict(M=tuple(M.T.ravel()),L=tuple(L.T.ravel()),multi=int(multi),at=int(at or shd.endswith('AT')),tree=int(shd=='ksTree'),bl=int(bl>0),mr=p.get('multR',1),mg=p.get('multG',1),mb=p.get('multB',1),mm=p.get('magicMult',1),ka=p['ksAmbient'],kd=p['ksDiffuse'],ref=p['ksAlphaRef'],sun=tuple(sun),eye=tuple(eye),bright=br,raw=raw,wat=int('NM_UVMult' in shd),nmd=int('NMDetail' in shd),rfl=int('Reflection' in shd),addi=int(p.get('isAdditive',1)),dmul=p.get('detailUVMultiplier',1),dnb=p.get('detailNormalBlend',1),fC=p.get('fresnelC',0),fE=p.get('fresnelEXP',5),fM=p.get('fresnelMaxLevel',0),kS=p.get('ksSpecular',0),kE=p.get('ksSpecularEXP',10),d=0,m=1,r=2,g=3,sh=4,b=5)
                for k,v in w.items():
                    if k in P: P[k].value=v
                for i in range(5): (tx[i] if i<len(tx) else s.white).use(i if i<4 else 5)
                if sh: sh.use(4)
                if pas: s.x.enable(moderngl.BLEND);fb.depth_mask=dp!=1          # see-through pictures marked so read depth but do not write it, as in the game
                m['va'].render();n+=1;tr+=m['ib'].size//6
            s.x.disable(moderngl.BLEND);fb.depth_mask=True
        return n,tr
    def shot(s,eye,at,W=1280,H=720,fov=58,sun=(.45,.75,.48),ss=2,size=170,br=1.):
        eye=np.array(eye,float);at=np.array(at,float);sun=np.array(sun);sun/=np.linalg.norm(sun);f=(at-eye)/np.linalg.norm(at-eye);c=eye+f*size*.8;X=s.x
        v=look(c+sun*900,c);o=np.diag([1/size,1/size,-2/1800,1.]);o[2,3]=-1;L=o@v;dt=X.depth_texture((4096,4096));dt.compare_func='';sf=X.framebuffer(depth_attachment=dt);sf.use();sf.clear();X.enable(moderngl.DEPTH_TEST);X.disable(moderngl.CULL_FACE);s.white.use(4);s.draw(L,L,eye,sun,sf,0,s.white,shadow=True)
        w,h=W*ss,H*ss;fb=X.framebuffer([X.texture((w,h),4)],X.depth_renderbuffer((w,h)));fb.use();fb.clear(.62,.76,.93,1.);t=np.tan(np.radians(fov/2));nr,fr=.3,9000.;p=np.zeros((4,4));p[0,0]=1/t;p[1,1]=W/H/t;p[2,2]=-(fr+nr)/(fr-nr);p[2,3]=-2*fr*nr/(fr-nr);p[3,2]=-1
        X.enable(moderngl.CULL_FACE);X.front_face='ccw';X.disable(moderngl.CULL_FACE);M=p@look(eye,at);s.stat=s.draw(M,L,eye,sun,fb,1.8*max(1,1/t),dt,br);a=np.frombuffer(fb.read(components=3),'u1').reshape(h,w,3)[::-1];im=Image.fromarray(a)
        bg=(a==np.array([158,194,237])).all(2)|(np.abs(a.astype(int)-[158,194,237]).sum(2)<3);g=np.linspace(0,1,h)[:,None,None];sky=np.array([92,140,205])*(1-g)+np.array([205,222,238])*g;b=a.copy();b[bg]=np.broadcast_to(sky,a.shape)[bg].astype('u1');im=Image.fromarray(b).resize((W,H),Image.LANCZOS);dt.release();sf.release();fb.release();return im
def impostor(file,w,h,W=256,H=512,ang=0.):
    '''flat see-through picture of one tree standing at the origin'''
    s=Scene([file]);v=look(np.array([np.sin(ang)*50,h/2,np.cos(ang)*50]),np.array([0,h/2,0.]));o=np.diag([2/w,2/h,-1/60.,1.]);fb=s.x.framebuffer([s.x.texture((W*3,H*3),4)],s.x.depth_renderbuffer((W*3,H*3)));fb.use();fb.clear(0,0,0,0);s.x.enable(moderngl.DEPTH_TEST);s.draw(o@v,o@v,np.zeros(3),np.array([0,1.,0]),fb,0,s.white,raw=1)
    a=np.frombuffer(fb.read(components=4),'u1').reshape(H*3,W*3,4)[::-1].astype(float);f=lambda x:x.reshape(H,3,W,3,-1).mean((1,3));m=a[...,3:]/255;A=f(m);c=f(a[...,:3]*m)/np.maximum(A,1e-3)
    from scipy.ndimage import gaussian_filter as G
    b=np.dstack([G(c[...,k]*A[...,0],6) for k in range(3)])/np.maximum(G(A[...,0],6),.01)[...,None];c=np.where(A>.35,c,b);return Image.fromarray(np.dstack([c,A*255]).clip(0,255).astype('u1'),'RGBA')
def heights(file,want=lambda n:n.startswith(('1ROAD','1GRASS','1PAVED')) and 'bridge' not in n,R=.25):
    """exact height of the built surface on a fine grid (nan where there is none), drawn from above on the graphics card"""
    x=moderngl.create_standalone_context(require=330);p=x.program('''#version 330
in vec3 p;uniform vec4 b;out float y;void main(){y=p.y;gl_Position=vec4((p.x-b.x)/b.z*2-1,(-p.z-b.y)/b.w*2-1,-p.y/400.,1);}''','''#version 330
in float y;out float o;void main(){o=y;}''');k=kn5.read(file);W,H=int((X1-X0)/R),int((Y1-Y0)/R);fb=x.framebuffer([x.texture((W,H),1,dtype='f4')],x.depth_renderbuffer((W,H)));fb.use();fb.clear(-999,0,0,0);x.enable(moderngl.DEPTH_TEST);p['b'].value=(X0,Y0,X1-X0,Y1-Y0)
    for n in k['nodes']:
        if n['cls']==2 and want(n['name']): x.vertex_array(p,[(x.buffer(k['raw'][n['v']:n['v']+44*n['nv']]),'3f 32x','p')],x.buffer(k['raw'][n['i']:n['i']+2*n['ni']]),index_element_size=2).render()
    h=np.frombuffer(fb.read(components=1,dtype='f4'),'f4').reshape(H,W).copy();h[h<-900]=np.nan;return h
class Surf:
    def __init__(s,h,R=.25): s.h=h;s.R=R
    def __call__(s,p):
        p=np.asarray(p,float).reshape(-1,2);x=(p[:,0]-X0)/s.R-.5;y=(p[:,1]-Y0)/s.R-.5;i=np.clip(np.floor(x).astype(int),0,s.h.shape[1]-2);j=np.clip(np.floor(y).astype(int),0,s.h.shape[0]-2);a,b=np.clip(x-i,0,1),np.clip(y-j,0,1);H=s.h
        q=np.stack([H[j,i],H[j,i+1],H[j+1,i],H[j+1,i+1]]);w=np.stack([(1-a)*(1-b),a*(1-b),(1-a)*b,a*b])*np.isfinite(q);return np.where(w.sum(0)>.01,np.nansum(np.nan_to_num(q)*w,0)/np.maximum(w.sum(0),1e-9),np.nan)
