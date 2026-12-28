"""Shared fine textures for the detailed buildings: build/hd/<name>.png, _n.png (bump) and hd.json. Every building uses the same files, so they are loaded once.
Drawn by this script (siding, shingles, rock-face block, painted wood, window interiors, shrubs) or taken from CC0 photos in data/cc0 (brick, concrete, leaves). No picture of a real building is used.
The colour of a fine texture is relative: its mean is stored in hd.json, the building's own picture is divided by it."""
import sys,os,json;sys.path.insert(0,'scripts')
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import gaussian_filter as G
from concurrent.futures import ThreadPoolExecutor
O='build/hd';os.makedirs(O,exist_ok=True);N=1024
def noise(seed,cells,n=N,m=None):
    """repeating soft noise 0..1: cells = (rows, columns)"""
    g=np.random.default_rng(seed);a=g.random(cells);m=m or n;ry,rx=int(np.ceil(n/cells[0])),int(np.ceil(m/cells[1]));t=np.asarray(Image.fromarray((np.pad(a,2,mode='wrap')*255).astype('u1')).resize(((cells[1]+4)*rx,(cells[0]+4)*ry),Image.BICUBIC),float)/255;return np.asarray(Image.fromarray((t[2*ry:-2*ry,2*rx:-2*rx]*255).astype('u1')).resize((m,n),Image.BILINEAR),float)/255
def normal(h,s):
    """height (px units) -> bump picture, x right, y up"""
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))/2*s;dy=(np.roll(h,-1,0)-np.roll(h,1,0))/2*s;n=np.dstack([-dx,dy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True);return Image.fromarray(((n*.5+.5)*255).round().clip(0,255).astype('u1'))
R={}
def put(n,c,nm):
    c=np.asarray(c,float);c=np.repeat(c[...,None],3,2) if c.ndim==2 else c;k=np.quantile(c,.985);c=(c/k).clip(0,1);Image.fromarray((c*255).astype('u1')).save(f'{O}/{n}.png');nm.save(f'{O}/{n}_n.png');R[n]=dict(mean=[round(float(v),4) for v in c.reshape(-1,3).mean(0)])
y,x=np.mgrid[0:N,0:N]
def siding():
    """8 boards per tile, row 0 = top edge of a board"""
    k=8;t=(y/N*k)%1;b=np.floor(y/N*k).astype(int);g=np.random.default_rng(3);tone=(1+g.normal(0,.012,k))[b];px=N/k
    h=t*7.;h=np.where(t<.02,7.*(1-t/.02),h);wav=(noise(5,(4,6))-.5)*5+(noise(6,(16,8))-.5)*1.2;gr=noise(7,(512,24))-.5
    c=tone*(1+.02*gr)*(1.0-.50*np.exp(-(t/.045)**2)-.10*np.exp(-(t/.18)**2))*(1+.03*np.exp(-((1-t)/.03)**2))*(1-.012*(noise(8,(6,5))-.5));put('siding',c,normal(h+wav+gr*.15,.55))
def shingle():
    """15 courses of 7 tabs, architectural shingles: mixed tones, some double layers"""
    C,K=15,7;g=np.random.default_rng(11);r=np.floor(y/N*C).astype(int);t=(y/N*C)%1;u=(x/N*K+np.array([0,.5,.18,.68,.36,.86,.54,.04,.72,.22,.9,.4,.08,.58,.26])[r])%K;w=np.array([[0,.42,1.05,1.4,2.1,2.75,3.2,3.9,4.3,5.0,5.6,6.1,6.6]])+g.uniform(-.1,.1,(C,13));w[:,0]=0
    i=(u[...,None]>=w[r]).sum(-1)-1;tn=g.uniform(.85,1.05,(C,13))[r,i];up=g.random((C,13))[r,i]>.5;e=np.abs(u[...,None]-w[r]).min(-1)*N/K;gran=np.random.default_rng(12).normal(0,1,(N,N));gran=G(gran,.7,mode='wrap')*1.5
    c=tn*(1+.10*gran)*(1-.55*np.exp(-(t/.07)**2))*(1-.28*np.exp(-(e/1.6)**2)*(t>.1))*(.94+.10*noise(13,(8,8)));h=np.where(up,2.6,0.)+t*3.4+gran*.35;put('shingle',c,normal(G(h,.6,mode='wrap'),.8))
def block():
    """rock-face concrete block, 0.4 x 0.2 m: 6 x 12 per tile"""
    C,K=12,6;g=np.random.default_rng(21);r=np.floor(y/N*C).astype(int);t=(y/N*C)%1;u=(x/N*K+.5*(r%2))%K;i=u.astype(int);s=u%1;dy=np.minimum(t,1-t)*N/C;dx=np.minimum(s,1-s)*N/K;d=np.minimum(dx,dy);tn=g.uniform(.86,1.05,(C,K))[r,i];f=.5*noise(22,(24,24))+.3*noise(23,(60,60))+.2*noise(24,(150,150));p=np.clip((d-3)/14,0,1)**.6
    h=p*(9+26*(f-.35));gx=G(h,1.2,mode='wrap');sh=np.clip(np.roll(gx,3,0)-gx,-6,6)/6;j=np.clip((d-1.5)/2.5,0,1);c=(1+(tn-1)*.6 if abs(float(np.mean(tn))-1)<.25 else tn)*(.76+.24*j)*(.91+.18*(f-.35))*(1-.09*sh);put('block',c,normal(gx,.25))
def paint():
    """painted or stained wood: faint grain along the board"""
    gr=.6*noise(31,(300,14))+.4*noise(32,(512,40));w=noise(33,(10,8));put('paint',.95+.09*(gr-.5)+.05*(w-.5),normal(gr*1.0+w*1.5,.4))
def cc(n,f,own,con,s=1.):
    q=f'data/cc0/{f}/{f}_2K-JPG_';a=np.asarray(Image.open(q+'Color.jpg').convert('RGB').resize((N,N),Image.LANCZOS),float);m=a.mean(2,keepdims=True);a=a*own+m*(1-own);a/=a.reshape(-1,3).mean(0);a=1+(a-1)*con
    if os.path.exists(q+'AmbientOcclusion.jpg'): a*=(.55+.45*np.asarray(Image.open(q+'AmbientOcclusion.jpg').convert('L').resize((N,N),Image.LANCZOS),float)/255)[...,None]
    z=np.asarray(Image.open(q+'NormalGL.jpg').convert('RGB').resize((N,N),Image.LANCZOS),float)/255*2-1;z[...,:2]*=s;z/=np.linalg.norm(z,axis=2,keepdims=True);put(n,a,Image.fromarray(((z*.5+.5)*255).clip(0,255).astype('u1')))
# ---- what the windows show: 8 x 4 tiles, the reflection comes from the game
W,H=256,256
def tile(i):
    g=np.random.default_rng(100+i);yy=np.arange(H)[:,None]/H;xx=np.arange(W)[None,:]/W;b=np.array([[34,35,38],[44,40,35],[30,33,38],[50,46,40]][i%4],float);room=b*(1.25-.7*yy[...,None])*np.ones((H,W,1))
    im=Image.fromarray(room.clip(0,255).astype('u1'));d=ImageDraw.Draw(im);k=i//8
    for _ in range(int(g.integers(3,7))): x0=int(g.uniform(0,.85)*W);w_=int(g.uniform(.1,.35)*W);h0=int(g.uniform(.35,.85)*H);c=g.uniform(.7,1.7)*b;d.rectangle((x0,h0,x0+w_,H),fill=tuple(int(v) for v in c.clip(0,255)))
    if i%5==1: x0=int(g.uniform(.2,.7)*W);d.ellipse((x0,60,x0+26,84),fill=(214,186,130))
    if i%7==3: d.rectangle((int(.55*W),40,int(.85*W),96),fill=(92,84,72));d.rectangle((int(.57*W),44,int(.83*W),92),fill=(66,74,84))
    a=np.asarray(im.filter(ImageFilter.GaussianBlur(2.2)),float);pal=[(214,212,204),(200,192,176),(186,188,190),(222,216,200),(160,150,136),(206,204,200)];col=np.array(pal[int(g.integers(6))],float)
    def blind(drop,per=4.2): s=(.80+.20*np.sin(np.arange(H)*2*np.pi/per))[:,None]*(1+.03*np.sin(xx*9+i));return col*s[...,None]*(.86-.16*yy[...,None])
    m=np.zeros((H,W))
    if k==0: dr=[1.,1.,.55,.82,1.,.40,.66,1.][i%8];c=blind(dr);m=(yy<dr)*np.ones((1,W))
    elif k==1:
        f=.76+.20*np.sin(xx*2*np.pi*11+1.5*np.sin(yy*5+i))+.08*np.sin(xx*70);c=col*f[...,None]*np.ones((H,1,1))*(.9-.2*yy[...,None]);w=[.30,.42,.22,.5,.34,.18,.5,.26][i%8];sw=w*(1-.22*np.exp(-((yy-.62)/.16)**2));m=((xx<sw)|(xx>1-sw))*1.
        if i%8 in(3,6): m=np.ones((H,W))*.93
    elif k==2:
        dr=[0,.5,0,.33,0,0,.72,0][i%8];c=col*np.ones((H,W,1))*(.92-.12*yy[...,None])*(1+.02*np.sin(xx*4)[...,None]);m=(yy<dr)*np.ones((1,W))
    else:
        j=i%8
        if j<4: s=.74+.24*np.abs(np.sin(xx*np.pi*9+j));c=col*s[...,None]*np.ones((H,1,1))*(.8-.12*yy[...,None]);w=[1.,.62,.35,.8][j];m=(xx<w)*np.ones((H,1))
        else: c=a;a=a*[.55,.7,.5,.85][j-4]
    m=G(m.astype(float),.6)[...,None];a=a*(1-m)+c*m;sh=1-.45*np.exp(-(yy/.05)**2)-.16*np.exp(-(xx/.04)**2)-.16*np.exp(-((1-xx)/.04)**2);return (a*sh[...,None]).clip(0,255).astype('u1')
def windows():
    S=np.zeros((4*H,8*W,3),'u1')
    for i in range(32): S[i//8*H:i//8*H+H,i%8*W:i%8*W+W]=tile(i)
    Image.fromarray(S).save(f'{O}/windows.png');R['windows']=dict(mean=[round(float(v)/255,4) for v in S.reshape(-1,3).mean(0)])
def shrub():
    """two 512 tiles: clipped hedge (small light leaves), loose dark evergreen; made of CC0 leaf photos"""
    S=Image.new('RGBA',(1024,512),(0,0,0,0));L=[]
    for f in('LeafSet019','LeafSet010'):
        q=f'data/cc0/{f}/{f}_2K-JPG_';c=Image.open(q+'Color.jpg').convert('RGB');a=Image.open(q+'Opacity.jpg').convert('L');im=Image.merge('RGBA',(*c.split(),a));from scipy.ndimage import label,find_objects
        l,n=label(np.asarray(a.resize((512,512)))>128);o=[z for z in find_objects(l) if (z[0].stop-z[0].start)*(z[1].stop-z[1].start)>900];L.append([im.crop((z[1].start*4,z[0].start*4,z[1].stop*4,z[0].stop*4)) for z in o])
    for k,(tint,sz,cnt) in enumerate((((.60,.76,.34),34,1500),((.42,.62,.34),46,900))):
        g=np.random.default_rng(50+k);T=Image.new('RGBA',(512,512),(0,0,0,0))
        for j in range(cnt):
            a=L[0][int(g.integers(len(L[0])))];s=sz*g.uniform(.6,1.2)/max(a.size);r=np.sqrt(g.random())*.92;t=g.uniform(0,2*np.pi);px,py=256+r*250*np.cos(t),256+r*246*np.sin(t);q=a.resize((max(int(a.width*s),3),max(int(a.height*s),3)),Image.LANCZOS).rotate(g.uniform(0,360),expand=True);v=np.asarray(q).astype(float);lum=v[...,:3].mean(2,keepdims=True)/110.;v[...,:3]=np.array(tint)*190*lum.clip(.4,1.5)*(.40+.75*j/cnt)*g.uniform(.8,1.15);q=Image.fromarray(v.clip(0,255).astype('u1'),'RGBA');T.alpha_composite(q,(int(np.clip(px-q.width/2,0,511-q.width)),int(np.clip(py-q.height/2,0,511-q.height))))
        S.paste(T,(512*k,0))
    a=np.asarray(S).astype(float);w=a[...,3:]/255;b=np.dstack([G(a[...,k]*w[...,0],9) for k in range(3)])/np.maximum(G(w[...,0],9),.02)[...,None];a[...,:3]=np.where(w>.4,a[...,:3],b);Image.fromarray(a.clip(0,255).astype('u1'),'RGBA').save(f'{O}/shrub.png')
def brickr():
    """red brick with its own grey mortar: same photo, bricks tinted, joints kept"""
    q='data/cc0/Bricks020/Bricks020_2K-JPG_';a=np.asarray(Image.open(q+'Color.jpg').convert('RGB').resize((N,N),Image.LANCZOS),float);m=a.mean(2);d=np.asarray(Image.open(q+'Displacement.jpg').convert('L').resize((N,N),Image.LANCZOS),float);t=np.quantile(d,.30);j=np.clip((d-t+14)/22,0,1);r=noise(41,(18,5));k=(m/np.median(m[j>.9]))**.8;br=k[...,None]*np.array([1.,.60,.50])*.60*(.78+.44*r)[...,None];mo=(m/np.median(m[j<.2]) if (j<.2).any() else k)[...,None]*np.array([.86,.80,.72]);c=br*j[...,None]+mo*(1-j[...,None]);z=np.asarray(Image.open(q+'NormalGL.jpg').convert('RGB').resize((N,N),Image.LANCZOS));put('brickr',c,Image.fromarray(z))
def brickk():
    """red brick with scattered burnt, nearly black bricks: four small copies of 'brickr' (one tile = 2.44 m), about every 30th brick darkened"""
    from scipy.ndimage import label,find_objects
    q='data/cc0/Bricks020/Bricks020_2K-JPG_';two=lambda im:np.tile(np.asarray(im.resize((N//2,N//2),Image.LANCZOS),float),(2,2,1) if im.mode=='RGB' else (2,2));c=two(Image.open(f'{O}/brickr.png').convert('RGB'));d=two(Image.open(q+'Displacement.jpg').convert('L'));l,n=label(G(d,.6)>np.quantile(d,.36))
    B=[(i+1,z) for i,z in enumerate(find_objects(l)) if 14<z[0].stop-z[0].start<34 and 60<z[1].stop-z[1].start<150 and min(z[0].start,z[1].start)>2 and max(z[0].stop,z[1].stop)<N-2];g=np.random.default_rng(83);D=[];m=np.zeros((N,N))
    for k in g.permutation(len(B)):
        i,z=B[k];u=np.array([z[0].start,z[1].start])
        if len(D)<len(B)//20+1 and all(np.hypot(*(u-v))>90 for v in D): D.append(u);m[z]=g.uniform(.62,.78)
    c*=1-G(m,.7)[...,None];put('brickk',c/255,Image.fromarray(two(Image.open(f'{O}/brickr_n.png').convert('RGB')).round().astype('u1')));print('bricks',len(B),'dark',len(D))
def gblock():
    """glass blocks, 8 x 8 per tile: dark joints, soft pillow, slightly different tones, faint waves inside"""
    k=8;px=N/k;t=(y/N*k)%1;s=(x/N*k)%1;r,c=np.floor(y/N*k).astype(int),np.floor(x/N*k).astype(int);d=np.minimum(np.minimum(t,1-t),np.minimum(s,1-s))*px;g=np.random.default_rng(71);tn=(1+g.normal(0,.028,(k,k)))[r,c];j=np.clip((d-3.5)/2.5,0,1);e=np.exp(-((d-9)/5)**2)
    w=np.sin((s+.18*np.sin(t*7+r))*2*np.pi*3)*.018+(noise(72,(40,40))-.5)*.04;v=tn*(.80+.16*(1-t))*(1+w)*(1-.20*e);h=np.clip(d/16,0,1)**.5*9+w*18
    put('gblock',np.where(j<1,.62*(1-j)+v*j,v),normal(G(h,1.,mode='wrap'),.5))
if __name__=='__main__':
    if sys.argv[1:]:                                                                       # only these textures, the others stay as they are
        R=json.load(open(f'{O}/hd.json'));[globals()[n]() for n in sys.argv[1:]];json.dump(R,open(f'{O}/hd.json','w'),indent=1);print({n:R.get(n) for n in sys.argv[1:]});sys.exit()
    J=[siding,shingle,block,paint,lambda:cc('brick','Bricks020',.35,.85,1.),brickr,lambda:cc('conc','Concrete034',.2,.55,1.),windows,shrub,gblock]
    with ThreadPoolExecutor(6) as p: [f.result() for f in [p.submit(j) for j in J]]
    w=sum(noise(60+i,(k,2*k),512,1024)*a for i,(k,a) in enumerate(((8,26.),(16,9.))));normal(w,.055).save(f'{O}/glass_n.png');Image.new('RGB',(8,8),(128,128,255)).save(f'{O}/flat_n.png');Image.new('RGB',(8,8),(255,255,255)).save(f'{O}/maps.png');json.dump(R,open(f'{O}/hd.json','w'),indent=1);print(R)
    f=['siding','shingle','block','brickr','brick','conc'];A=Image.new('RGB',(6*340,1050))
    for i,n in enumerate(f): A.paste(Image.open(f'{O}/{n}.png').resize((340,340)),(i*340,0));A.paste(Image.open(f'{O}/{n}_n.png').resize((340,340)),(i*340,340))
    A.paste(Image.open(f'{O}/windows.png').resize((740,370)),(0,680));s=Image.open(f'{O}/shrub.png').resize((740,370));A.paste(s,(760,680),s);A.save(f'{O}/sheet.jpg',quality=90)
