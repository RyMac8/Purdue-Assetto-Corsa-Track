"""Open a KN5 file, swap textures and materials, keep every mesh byte for byte."""
import struct,io
from kn5write import PROPS,EXTRA,SLOTS,S as _S
class Kn5:
    def __init__(s,path):
        b=open(path,'rb').read();assert b[:6]==b'sc6969';o=10;I=lambda o:struct.unpack_from('<i',b,o)[0];s.tex={}
        n=I(o);o+=4
        for _ in range(n): o+=4;z=I(o);nm=b[o+4:o+4+z].decode();o+=4+z;z=I(o);s.tex[nm]=b[o+4:o+4+z];o+=4+z
        n=I(o);o+=4;s.mat=[]
        def st(o): z=I(o);return b[o+4:o+4+z].decode(),o+4+z
        for _ in range(n):
            nm,o=st(o);sh,o=st(o);bl,at=b[o],b[o+1];dp=I(o+2);o+=6;k=I(o);o+=4;P=[];T=[]
            for _ in range(k): a,o=st(o);P.append([a,struct.unpack_from('<f',b,o)[0]]);o+=40
            k=I(o);o+=4
            for _ in range(k): a,o=st(o);o+=4;t,o=st(o);T.append([a,t])
            s.mat.append(dict(name=nm,shader=sh,blend=bl,at=at,depth=dp,props=P,tex=T))
        s.nodes=b[o:]
    def set(s,name,tex,shader='ksPerPixel',blend=0,at=0,depth=0,**over):
        """redefine the material(s) with this name"""
        tex=[tex] if isinstance(tex,str) else tex;sl=SLOTS.get(shader,['txDiffuse']);assert len(sl)==len(tex),(name,shader);k=0
        for m in s.mat:
            if m['name']==name: m.update(shader=shader,blend=blend,at=at,depth=depth,props=[[a,over.get(a,v)] for a,v in PROPS+EXTRA.get(shader,[])],tex=[[a,t] for a,t in zip(sl,tex)]);k+=1
        assert k,name
    def prune(s):
        used={t for m in s.mat for _,t in m['tex']}
        for t in list(s.tex):
            if t not in used: del s.tex[t]
    def save(s,path):
        miss={t for m in s.mat for _,t in m['tex']}-set(s.tex);assert not miss,miss
        with open(path,'wb') as f:
            f.write(b'sc6969'+struct.pack('<ii',5,len(s.tex)))
            for n,d in s.tex.items(): f.write(struct.pack('<i',1)+_S(n)+struct.pack('<i',len(d))+d)
            f.write(struct.pack('<i',len(s.mat)))
            for m in s.mat:
                f.write(_S(m['name'])+_S(m['shader'])+struct.pack('<BBi',m['blend'],m['at'],m['depth'])+struct.pack('<i',len(m['props'])))
                for k,v in m['props']: f.write(_S(k)+struct.pack('<f',v)+bytes(36))
                f.write(struct.pack('<i',len(m['tex'])))
                for i,(a,t) in enumerate(m['tex']): f.write(_S(a)+struct.pack('<i',i)+_S(t))
            f.write(s.nodes)
