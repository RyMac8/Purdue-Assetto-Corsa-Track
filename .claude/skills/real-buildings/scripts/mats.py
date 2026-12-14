"""Material pictures for one building: a CC0 photo tinted to the colour seen on the real building, plain colours, window glass, and the sign pictures of the building. -> <out>/mats/<name>.png + mats.json {name:{file,size:[w,h] in metres,fit}}
spec 'mats': name -> {"color":[r,g,b], "tex":CC0 name or none, "size":[metres the picture covers: w,h], "contrast":.8, "own":.2 (how much of the photo's own colour stays), "gloss":true for glass-like} or {"img":"img/x.png"} for a picture that fills its face"""
from rb import *
from PIL import Image,ImageFilter
import glob
def photo(n):
    f=[q for q in glob.glob(f'data/cc0/{n}/*') if 'Color' in q or 'Diffuse' in q]
    if not f: sys.exit(f'CC0 texture {n} is missing, fetch it with cc0.py')
    return Image.open(f[0]).convert('RGB')
def glass(k,w=384,h=512):
    """dark room behind, street and sky mirrored (data/reflect.png is a picture of this track itself)"""
    r=np.random.default_rng(90+k);im=Image.open('data/reflect.png').convert('RGB');W,H=im.size;x=int(r.uniform(0,max(W-H,1)));m=np.asarray(im.crop((x,int(H*.08),min(x+int(H*.8),W),int(H*.95))).resize((w,h),Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2)),float);y=np.linspace(0,1,h)[:,None,None];room=np.array([46,47,48])*(1-.35*y)+np.array([10,9,7])*np.sin(np.linspace(0,9,w))[None,:,None]*.6;return Image.fromarray((room*.62+m*(.40-.12*y)).clip(0,255).astype('u1'))
def make(m,px=1024):
    c=np.array(m.get('color',(128,128,128)),float)
    if m.get('tex'):
        a=np.asarray(photo(m['tex']).resize((px,px),Image.LANCZOS),float)
        if m.get('crop'): x0,y0,x1,y1=[int(v*px) for v in m['crop']];a=np.asarray(Image.fromarray(a[y0:y1,x0:x1].astype('u1')).resize((px,px),Image.LANCZOS),float)
        g=a.mean(2,keepdims=True);f=a*m.get('own',.2)+g*(1-m.get('own',.2));f=f/f.reshape(-1,3).mean(0);a=c*(1+(f-1)*m.get('contrast',.8))
    else:
        r=np.random.default_rng(int(sum(c))*7+3);n=sum(np.asarray(Image.fromarray((r.random((s,s))*255).astype('u1')).resize((256,256),Image.BICUBIC),float)/255-.5 for s in(8,32,128))/1.7;a=c*(1+n[...,None]*m.get('noise',.06))
        if m.get('boards'):                                                           # upright boards: thin dark joints every n metres
            w=m.get('size',[1,1])[0];k=max(int(round(w/m['boards'])),1);x=(np.arange(256)/256*k)%1;a=a*(1-.35*np.exp(-((np.minimum(x,1-x))*256/k/1.6)**2))[None,:,None]*(1+.05*np.sin(np.floor(np.arange(256)/256*k)*2.4))[None,:,None]
        if m.get('laps'):                                                             # lap siding: every board casts a thin shadow line on the one below
            w=m.get('size',[1,1])[1];k=max(int(round(w/m['laps'])),1);y=(np.arange(256)/256*k)%1;a=a*(1.02-.05*y-.30*np.exp(-(y/.09)**2))[:,None,None]
        a=np.repeat(np.repeat(a,2,0),2,1)
    return Image.fromarray(a.clip(0,255).astype('u1'))
def build(sp,out):
    os.makedirs(f'{out}/mats',exist_ok=True);R={}
    for n,m in {**{f'glass{k}':dict(glass=k,gloss=True) for k in range(4)},**sp['mats']}.items():
        f=f'{out}/mats/{n}.png'
        if 'img' in m: Image.open(f"{DB}/{sp['id']}/{m['img']}").convert('RGB').save(f);R[n]=dict(file=f,fit=True,gloss=m.get('gloss',False),size=[1,1])
        elif 'glass' in m and isinstance(m['glass'],int): glass(m['glass']).save(f);R[n]=dict(file=f,fit=True,gloss=True,size=[1,1])
        else: make(m).save(f);R[n]=dict(file=f,fit=False,gloss=m.get('gloss',False),size=m.get('size',[1.,1.]))
        R[n].update(dirt=m.get('dirt',1.),dens=m.get('dens',1.),avg=np.asarray(Image.open(f).convert('RGB'),float).reshape(-1,3).mean(0).round(1).tolist())
    jsave(f'{out}/mats.json',R);return R
