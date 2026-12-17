"""Read and write the game's track files (kn5 version 5) as plain Python data, change meshes and materials. Used by 13b_lapcut.py and 13d_apex.py."""
import struct,os
import numpy as np
S_=lambda s:struct.pack('<i',len(s.encode()))+s.encode()
def load(p):
    b=open(p,'rb').read();assert b[:6]==b'sc6969';o=6;I=lambda:struct.unpack_from('<i',b,o)[0]
    v=I();o+=4;assert v==5,v
    def st():
        nonlocal o;z=struct.unpack_from('<i',b,o)[0];s=b[o+4:o+4+z].decode();o+=4+z;return s
    n=I();o+=4;tex=[]
    for _ in range(n): o+=4;nm=st();z=I();tex.append([nm,b[o+4:o+4+z]]);o+=4+z
    n=I();o+=4;mats=[]
    for _ in range(n):
        nm=st();sh=st();bl,at=b[o],b[o+1];dp=struct.unpack_from('<i',b,o+2)[0];o+=6;k=I();o+=4;P=[]
        for _ in range(k): a=st();P.append([a,b[o:o+40]]);o+=40
        k=I();o+=4;T=[]
        for _ in range(k): a=st();i=I();o+=4;T.append([a,i,st()])
        mats.append(dict(name=nm,shader=sh,bl=bl,at=at,dp=dp,props=P,tex=T))
    def node():
        nonlocal o;c=I();o+=4;nm=st();k=I();act=b[o+4];o+=5;d=dict(cls=c,name=nm,act=act)
        if c==1: d['m']=b[o:o+64];o+=64
        else:
            d['flags']=b[o:o+3];o+=3;nv=I();o+=4;d['V']=np.frombuffer(b,'<f4',nv*11,o).reshape(-1,11);o+=44*nv;ni=I();o+=4;d['I']=np.frombuffer(b,'<u2',ni,o);o+=2*ni
            d['tail']=b[o:o+16];d['sph']=b[o+16:o+32];o+=32;d['rend']=b[o];o+=1
        d['kids']=[node() for _ in range(k)];return d
    r=node();assert o==len(b) and all(not q['kids'] for q in r['kids']),'unexpected node tree'
    return dict(tex=tex,mats=mats,root=r)
def save(K,p):
    with open(p+'.tmp','wb') as f:
        f.write(b'sc6969'+struct.pack('<ii',5,len(K['tex'])))
        for n,d in K['tex']: f.write(struct.pack('<i',1)+S_(n)+struct.pack('<i',len(d))+d)
        f.write(struct.pack('<i',len(K['mats'])))
        for m in K['mats']:
            f.write(S_(m['name'])+S_(m['shader'])+struct.pack('<BBi',m['bl'],m['at'],m['dp'])+struct.pack('<i',len(m['props'])))
            for a,raw in m['props']: f.write(S_(a)+raw)
            f.write(struct.pack('<i',len(m['tex'])))
            for a,i,t in m['tex']: f.write(S_(a)+struct.pack('<i',i)+S_(t))
        r=K['root'];f.write(struct.pack('<i',1)+S_(r['name'])+struct.pack('<iB',len(r['kids']),r['act'])+r['m'])
        for d in r['kids']:
            if d['cls']==1: f.write(struct.pack('<i',1)+S_(d['name'])+struct.pack('<iB',0,d['act'])+d['m']);continue
            V=np.ascontiguousarray(d['V'],'<f4');I_=np.ascontiguousarray(d['I'],'<u2');assert len(V)<65536 and len(I_)%3==0 and len(I_),d['name']
            c=(V[:,:3].min(0)+V[:,:3].max(0))/2;rad=float(np.linalg.norm(V[:,:3]-c,axis=1).max());sph=d['sph'] if 'sph' in d else struct.pack('<4f',*c,rad)          # untouched meshes keep their own bytes
            f.write(struct.pack('<i',2)+S_(d['name'])+struct.pack('<iB',0,d['act'])+d['flags']+struct.pack('<i',len(V))+V.tobytes()+struct.pack('<i',I_.size)+I_.tobytes()+d['tail']+sph+bytes([d['rend']]))
    os.replace(p+'.tmp',p)
def mesh(name,V,I_,mat,shadow=1,visible=1):
    return dict(cls=2,name=name,act=1,flags=bytes([shadow,visible,0]),V=np.asarray(V,'<f4'),I=np.asarray(I_,'<u2'),tail=struct.pack('<iiff',mat,0,0.,0.),rend=1,kids=[])
matof=lambda d:struct.unpack_from('<i',d['tail'])[0]
def copy_mat(src,dst,mi,pre):
    """material mi of src (and its pictures) into dst, names with a prefix; returns its index in dst"""
    m=src['mats'][mi];nm=pre+m['name'];have={q['name']:i for i,q in enumerate(dst['mats'])}
    if nm in have: return have[nm]
    tx=dict(src['tex']);names={n for n,_ in dst['tex']}
    for _,_,t in m['tex']:
        if pre+t not in names: dst['tex'].append([pre+t,tx[t]]);names.add(pre+t)
    dst['mats'].append(dict(m,name=nm,tex=[[a,i,pre+t] for a,i,t in m['tex']]));return len(dst['mats'])-1
