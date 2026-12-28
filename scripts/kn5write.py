"""KN5 (version 5) writer. Layout verified against the game's own tracks with kn5.py."""
import struct,io
import numpy as np
from PIL import Image
S=lambda s:struct.pack('<i',len(s.encode()))+s.encode()
PROPS=[('ksAmbient',.45),('ksDiffuse',.4),('ksSpecular',0.),('ksSpecularEXP',10.),('ksEmissive',0.),('ksAlphaRef',0.)]
EXTRA={'ksPerPixelAlpha':[('alpha',1.)],'ksMultilayer':[('multR',1.),('multG',1.),('multB',0.),('multA',0.),('magicMult',1.),('boh',0.)],
 'ksPerPixelNM_UVMult':[('diffuseMult',0.),('normalMult',40.),('bo',0.),('fresnelC',.075),('fresnelEXP',12.),('fresnelMaxLevel',.5),('boh',0.)]}      # same settings and order as the game's own tracks
EXTRA['ksPerPixelMultiMap_NMDetail']=[('fresnelC',0.),('fresnelEXP',5.),('fresnelMaxLevel',.05),('isAdditive',1.),('useDetail',1.),('detailUVMultiplier',6.),('shadowBiasMult',0.),('detailNormalBlend',1.)]      # order read from the game's own files
SLOTS={'ksPerPixelMultiMap_NMDetail':['txDiffuse','txNormal','txMaps','txDetail','txNormalDetail'],'ksPerPixelNM_UVMult':['txDiffuse','txNormal'],'ksMultilayer':['txDiffuse','txMask','txDetailR','txDetailG','txDetailB','txDetailA']}
def dds(im,fmt=None):
    """image -> DDS with mipmaps; alpha keeps its coverage in the small sizes so leaves don't vanish with distance"""
    a=im.mode=='RGBA';fmt=fmt or('DXT5' if a else 'DXT1');q=im if a else im.convert('RGB');L=[];cov=None
    if a: cov=(np.asarray(im)[...,3]>127).mean()
    while True:
        o=q
        if a and L and cov>0:
            v=np.asarray(q).astype(float);A=v[...,3];t=np.quantile(A,1-cov) if cov<1 else 255
            if 4<t<127: v[...,3]=np.clip(A*127.5/t,0,255);o=Image.fromarray(v.astype('uint8'),'RGBA')
        b=io.BytesIO();o.save(b,'DDS',pixel_format=fmt);L.append(b.getvalue())
        if min(q.size)<=4: break
        if a:                                       # average colour weighted by alpha, so edges don't go dark
            v=np.asarray(q).astype(float);w=v[...,3:]+.5;h,wd=v.shape[0]//2,v.shape[1]//2;f=lambda x:x[:h*2,:wd*2].reshape(h,2,wd,2,-1).mean((1,3));q=Image.fromarray(np.dstack([f(v[...,:3]*w)/f(w),f(v[...,3:])]).clip(0,255).astype('uint8'),'RGBA')
        else: q=q.resize((q.size[0]//2,q.size[1]//2),Image.BOX)
    hd=bytearray(L[0][:128]);fl=struct.unpack_from('<I',hd,8)[0]|0x20000;struct.pack_into('<I',hd,8,fl);struct.pack_into('<I',hd,28,len(L));struct.pack_into('<I',hd,108,0x401008)
    return bytes(hd)+b''.join(x[128:] for x in L)
class KN5:
    def __init__(s): s.tex=[];s.mat=[];s.nodes=[];s.have=set()
    def texture(s,name,data):
        if name not in s.have: s.have.add(name);s.tex.append((name,data))
    def material(s,name,tex,shader='ksPerPixel',blend=0,at=0,depth=0,**over): s.mat.append((name,[tex] if isinstance(tex,str) else tex,shader,blend,at,depth,over));return len(s.mat)-1
    def dummy(s,name,pos,fwd):
        f=np.array([fwd[0],0,fwd[1]],float);f/=np.linalg.norm(f);l=np.cross([0,1,0],f)
        m=[*l,0,0,1,0,0,*f,0,*pos,1];s.nodes.append(struct.pack('<i',1)+S(name)+struct.pack('<iB',0,1)+struct.pack('<16f',*m))
    def mesh(s,name,v,n,uv,tri,mat,visible=True,near=0.,far=0.,shadow=True,transparent=False,sphere=None):
        v=np.asarray(v,'<f4');tri=np.asarray(tri,'<u2');assert len(v)<65000 and len(tri),(name,len(v))
        t=np.zeros((len(v),3),'<f4');t[:,0]=1
        a=np.hstack([v,np.asarray(n,'<f4'),np.asarray(uv,'<f4'),t]).astype('<f4')
        c=(v.min(0)+v.max(0))/2;r=float(np.linalg.norm(v-c,axis=1).max())
        if sphere is not None: c=np.asarray(sphere,'<f4');r=float(np.linalg.norm(v-c,axis=1).max())
        s.nodes.append(struct.pack('<i',2)+S(name)+struct.pack('<iB',0,1)+struct.pack('<BBB',shadow,1,transparent)+struct.pack('<i',len(v))+a.tobytes()
          +struct.pack('<i',tri.size)+tri.tobytes()+struct.pack('<iiff',mat,0,near,far)+struct.pack('<4f',*c,r)+struct.pack('<B',visible))
    def save(s,path,root='track'):
        with open(path,'wb') as f:
            f.write(b'sc6969'+struct.pack('<i',5)+struct.pack('<i',len(s.tex)))
            for n,d in s.tex: f.write(struct.pack('<i',1)+S(n)+struct.pack('<i',len(d))+d)
            f.write(struct.pack('<i',len(s.mat)))
            for n,t,sh,bl,at,dp,o in s.mat:
                pr=PROPS+EXTRA.get(sh,[]);sl=SLOTS.get(sh,['txDiffuse']);assert len(t)==len(sl),(n,sh)
                f.write(S(n)+S(sh)+struct.pack('<BBi',bl,at,dp)+struct.pack('<i',len(pr)))
                for k,v in pr: f.write(S(k)+struct.pack('<f',o.get(k,v))+bytes(36))
                f.write(struct.pack('<i',len(sl)))
                for i,(a,b) in enumerate(zip(sl,t)): f.write(S(a)+struct.pack('<i',i)+S(b))
            f.write(struct.pack('<i',1)+S(root)+struct.pack('<iB',len(s.nodes),1)+struct.pack('<16f',*np.eye(4).ravel()))
            for n in s.nodes: f.write(n)
class Batch:
    """collects geometry per (200 m cell, material) and writes it as few meshes"""
    def __init__(s,cell=200.): s.c=cell;s.d={}
    def add(s,mat,v,n,uv,tri,at=None):
        v=np.asarray(v,float);p=v.mean(0) if at is None else at;k=(mat,int(np.floor(p[0]/s.c)),int(np.floor(p[2]/s.c)));b=s.d.setdefault(k,[[],[],[],[],0]);b[0].append(v);b[1].append(np.asarray(n,float));b[2].append(np.asarray(uv,float));b[3].append(np.asarray(tri,int)+b[4]);b[4]+=len(v)
    def write(s,K,pre,**kw):
        tot=0
        for (m,x,z),(v,n,uv,t,_) in sorted(s.d.items()):
            i=0
            while i<len(v):
                j=i;c=0
                while j<len(v) and c+len(v[j])<60000: c+=len(v[j]);j+=1
                o=sum(len(q) for q in v[:i]);T=np.vstack(t[i:j])-o;K.mesh(f'{pre}_{m}_{x}_{z}_{i}',np.vstack(v[i:j]),np.vstack(n[i:j]),np.vstack(uv[i:j]),T,m,**kw);tot+=len(T);i=j
        return tot
