"""Minimal KN5 reader, used to check our export against the game's own files."""
import struct,sys
class R:
    def __init__(s,p): s.b=open(p,'rb').read();s.i=0
    def u(s,f):
        r=struct.unpack_from('<'+f,s.b,s.i);s.i+=struct.calcsize('<'+f);return r if len(r)>1 else r[0]
    def s_(s): n=s.u('i');r=s.b[s.i:s.i+n].decode('latin1');s.i+=n;return r
def read(p):
    r=R(p);assert r.b[:6]==b'sc6969';r.i=6;v=r.u('i')
    if v>5: r.u('i')
    tex=[]
    for _ in range(r.u('i')): r.u('i');n=r.s_();z=r.u('i');tex.append((n,z));r.i+=z
    mats=[]
    for _ in range(r.u('i')):
        n=r.s_();sh=r.s_();ab,at=r.u('BB');dm=r.u('i') if v>4 else 0
        pr=[]
        for _ in range(r.u('i')): pn=r.s_();pr.append((pn,r.u('f')));r.i+=36
        sm=[]
        for _ in range(r.u('i')): a=r.s_();b=r.u('i');sm.append((a,b,r.s_()))
        mats.append((n,sh,ab,at,dm,pr,sm))
    nodes=[]
    def node(depth,parent):
        c=r.u('i');n=r.s_();k=r.u('i');act=r.u('B');d=dict(cls=c,name=n,depth=depth,parent=parent)
        if c==1: d['m']=r.u('16f')
        elif c==2:
            d['flags']=r.u('BBB');nv=r.u('i');d['v']=r.i;d['nv']=nv;r.i+=44*nv;ni=r.u('i');d['i']=r.i;d['ni']=ni;r.i+=2*ni
            d['mat'],d['layer'],d['lin'],d['lout']=r.u('iiff');d['sph']=r.u('4f');d['rend']=r.u('B')
        else: raise SystemExit(f'node class {c} {n}')
        nodes.append(d)
        for _ in range(k): node(depth+1,n)
    node(0,None);return dict(v=v,tex=tex,mats=mats,nodes=nodes,left=len(r.b)-r.i,raw=r.b)
if __name__=='__main__':
    k=read(sys.argv[1]);print('version',k['v'],'textures',len(k['tex']),'materials',len(k['mats']),'nodes',len(k['nodes']),'bytes left',k['left'])
    for m in k['mats']:
        if any(q in m[0].lower() for q in('asph','road','grass','kerb')): print('MAT',m)
    M=[n for n in k['nodes'] if n['cls']==2];print('max verts',max(n['nv'] for n in M),'max idx',max(n['ni'] for n in M))
    for n in M:
        if n['name'][:1].isdigit(): print('PHYS',n['name'],n['flags'],n['nv'],n['ni']//3,'mat',k['mats'][n['mat']][0],'rend',n['rend'],'lod',n['lin'],n['lout'],'parent',n['parent']);
    for n in k['nodes']:
        if n['name'].startswith('AC_'): print('OBJ',n['cls'],n['name'],n['parent'],[round(x,2) for x in n.get('m',[])])
