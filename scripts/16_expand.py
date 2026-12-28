"""Step 16: the bigger free roam map as its own track folder (build/expand/west_lafayette), ready to install; the finished track in build/final stays as it is.
The lap keeps every one of its files byte for byte. Free roam gets its own copy of the town (town.kn5) and three new files (south.kn5, bypass.kn5, country.kn5).
In that copy the old outer wall, the barricades at roads that now go on and the old backdrop where there is real land now are left out, and everything gets a distance limit:
ground of the town beyond 1.3 km is shown by a coarse sheet (land_town.py). A limit changes only what is drawn, never what the car can touch.
16_expand.py [source folder] [output folder]"""
import sys,os,re,shutil,struct,mmap,pickle,json;sys.path.insert(0,'scripts')
import numpy as np
from kn5edit import Kn5
from common import *
from shapely.geometry import Polygon,Point,box
from shapely import contains_xy,prepare
A_=sys.argv[1] if len(sys.argv)>1 else 'build/final/west_lafayette';O=sys.argv[2] if len(sys.argv)>2 else 'build/expand/west_lafayette';SOUTH='x/south/build/final/west_lafayette/west_lafayette.kn5';LAND='build/land/out';NAME='west_lafayette'
S_=lambda t:struct.pack('<i',len(t.encode()))+t.encode()
class File:
    """kn5 read in place: where the pictures, materials and every mesh lie"""
    def __init__(s,p):
        s.f=open(p,'rb');b=s.b=mmap.mmap(s.f.fileno(),0,access=mmap.ACCESS_READ);I=s.I=lambda o:struct.unpack_from('<i',b,o)[0];assert b[:6]==b'sc6969' and I(6)==5;o=10;n=I(o);o+=4;s.tex={}
        def st(o): z=I(o);return b[o+4:o+4+z].decode(),o+4+z
        for _ in range(n): o+=4;nm,o=st(o);z=I(o);s.tex[nm]=(o+4,z);o+=4+z
        n=I(o);o+=4;s.mat=[]
        for _ in range(n):
            a=o;nm,o=st(o);sh,o=st(o);o+=6;k=I(o);o+=4
            for _ in range(k): _q,o=st(o);o+=40
            k=I(o);o+=4;T=[]
            for _ in range(k): _q,o=st(o);o+=4;t,o=st(o);T.append(t)
            s.mat.append((nm,sh,T,a,o))
        s.start=o;assert I(o)==1;nm,q=st(o+4);s.kids=I(q);q+=5+64;s.head=(o,q);s.nodes=[]                       # root
        for _ in range(s.kids):
            a=q;c=I(q);nm,q=st(q+4);assert I(q)==0,nm;q+=5
            if c==1: q+=64;s.nodes.append(dict(cls=1,name=nm,a=a,e=q));continue
            assert c==2;fl=q;nv=I(q+3);v=q+7;ni=I(v+44*nv);i=v+44*nv+4;t=i+2*ni;m,ly,lin,lout=struct.unpack_from('<iiff',b,t);sp=struct.unpack_from('<4f',b,t+16);r=b[t+32];q=t+33;s.nodes.append(dict(cls=2,name=nm,a=a,e=q,nv=nv,v=v,ni=ni,i=i,t=t,mat=m,lin=lin,lout=lout,sph=sp,rend=r,fl=b[fl:fl+3]))
        assert q==len(b),p
    def raw(s,d,lout=None,mat=None):
        x=bytearray(s.b[d['a']:d['e']]);k=d['t']-d['a']
        if mat is not None: struct.pack_into('<i',x,k,mat)
        if lout is not None: struct.pack_into('<f',x,k+12,lout)
        return bytes(x)
    def VT(s,d): return np.frombuffer(s.b,'<f4',11*d['nv'],d['v']).reshape(-1,11),np.frombuffer(s.b,'<u2',d['ni'],d['i']).reshape(-1,3)
    def write(s,p,items):
        """same pictures and materials, chosen meshes"""
        a,e=s.head
        with open(p,'wb') as f:
            for k in range(0,a,1<<26): f.write(s.b[k:min(k+(1<<26),a)])
            z=s.I(a+4);f.write(s.b[a:a+8+z]+struct.pack('<i',len(items))+s.b[a+12+z:e])
            for x in items: f.write(x)
GROUND=re.compile(r'1(GRASS|ROAD|PAVED)')
def limits(F):
    """drawn meshes without a distance limit get one"""
    o={}
    for d in F.nodes:
        if d['cls']==2 and d['rend'] and not d['lout']: o[id(d)]=(1300. if GROUND.match(d['name']) else 3300.)+d['sph'][3]
    return o
def part(F,d,V,T,lout=None):
    """the same mesh with fewer triangles"""
    c=(V[:,:3].min(0)+V[:,:3].max(0))/2;return struct.pack('<i',2)+S_(d['name'])+struct.pack('<iB',0,1)+d['fl']+struct.pack('<i',len(V))+V.astype('<f4').tobytes()+struct.pack('<i',T.size)+T.astype('<u2').tobytes()+struct.pack('<iiff',d['mat'],0,d['lin'],d['lout'] or lout or (0. if not d['rend'] else 3300.+float(np.linalg.norm(V[:,:3]-c,axis=1).max())))+(struct.pack('<4f',*d['sph']) if d['lin'] or d['lout'] else struct.pack('<4f',*c,float(np.linalg.norm(V[:,:3]-c,axis=1).max())))+struct.pack('<B',d['rend'])
def double(new,S,old):
    """what this file still puts on land that belongs to another one: function(mesh name, triangles) -> which triangles go"""
    from scipy.spatial import cKDTree
    from shapely.ops import unary_union
    dirs={'town':'data','south':'x/south/data'};so=S['have'].difference(old.buffer(.5));away=so.union(S['R']).difference(old.buffer(1.6)) if new=='town' else old.buffer(-.5);prepare(away);P=np.array([p[:4] for p in pickle.load(open(f'{dirs[new]}/trunks.pkl','rb'))],float);go=contains_xy(away,P[:,0],P[:,1]);kd=cKDTree(P[:,:2]);kg=cKDTree(P[go,:2]);HS=None
    if new=='south':                                                                  # houses that stand in the town and are drawn by the town already
        a,b=[[Polygon(c).buffer(0) for c,_,_ in pickle.load(open(f'{dirs[k]}/houses.pkl','rb'))['walls'] if len(c)>3] for k in('south','town')];b=unary_union(b);h=[g for g in a if g.area>4 and old.contains(g.centroid) and g.intersection(b).area>.5*g.area];HS=unary_union(h).buffer(1.6);prepare(HS);print('  houses standing twice:',len(h))
    print('  trees on the land of another file:',int(go.sum()))
    def f(name,c):
        x,y=c[:,0],-c[:,2];o=np.zeros(len(c),bool)
        if re.match('tree|trunk',name): return go[kd.query(np.column_stack([x,y]))[1]]
        if name.startswith('1WALL_solid'):
            d,i=kg.query(np.column_stack([x,y]));o=d<P[go][i,3]*1.2+.05
        if HS is not None and (name.startswith('house') or name.startswith('1WALL_solid')): o|=contains_xy(HS,x,y)
        if name.startswith('bank_') and new=='south': o|=contains_xy(away,x,y)
        if name.startswith('water') and new=='town': o|=contains_xy(S['R'],x,y)
        return o
    return f
def menu(S,sc=5.):
    """map in the game and menu texts of the bigger free roam"""
    from PIL import Image,ImageDraw
    from shapely.ops import unary_union
    G=[pickle.load(open(f,'rb'))['road'] for f in('data/shapes.pkl','x/south/data/shapes.pkl')]+[S['U'][k] for k in('main','minor')];b=np.array([g.bounds for g in G]);x0,y0,x1,y1=b[:,0].min(),b[:,1].min(),b[:,2].max(),b[:,3].max();mg=20;ox,oz=mg*sc-x0,mg*sc+y1;w,h=int((x1-x0)/sc)+2*mg,int((y1-y0)/sc)+2*mg;k=4;im=Image.new('L',(w*k,h*k),0);d=ImageDraw.Draw(im)
    for g in G:
        for p in getattr(g.buffer(3.),'geoms',[g.buffer(3.)]):
            for r,c in((p.exterior,255),*((i,0) for i in p.interiors if Polygon(i).area>80)): d.polygon([((x+ox)/sc*k,(oz-y)/sc*k) for x,y in r.coords],fill=c)
    im=im.resize((w,h),Image.LANCZOS);m=Image.merge('RGBA',[Image.new('L',im.size,255)]*3+[im]);m.save(f'{O}/freeroam/map.png');open(f'{O}/freeroam/data/map.ini','w').write(f'[PARAMETERS]\nWIDTH={w}\nHEIGHT={h}\nMARGIN={mg}\nSCALE_FACTOR={sc}\nMAX_SIZE=1600\nX_OFFSET={ox:.2f}\nZ_OFFSET={oz:.2f}\nDRAWING_SIZE=10\n')
    for fn,bg in(('outline.png',(0,0,0,0)),('preview.png',(24,30,36,255))):
        q=m.copy();q.thumbnail((345,190),Image.LANCZOS);a=q.getchannel('A').point(lambda v:min(255,int(v*2.2)));q.putalpha(a);c=Image.new('RGBA',(355,200),bg);c.alpha_composite(q,((355-q.width)//2,(200-q.height)//2));(c.convert('RGB') if fn[0]=='p' else c).save(f'{O}/ui/freeroam/{fn}')
    p=f'{O}/ui/freeroam/ui_track.json';j=json.load(open(p,encoding='utf8'));j['description']=j['description'].replace('The whole map, open.','The whole map, open: the town, the south campus, the US 52 bypass and the country roads out to The Ravines golf course.').replace('USGS 3DEP, 2018.','USGS 3DEP, 2017 and 2018. Crops: USDA, 2023.');json.dump(j,open(p,'w',encoding='utf8'),indent=1)
def main():
    os.makedirs(O,exist_ok=True)
    for r,_,fs in os.walk(A_):
        os.makedirs(os.path.join(O,os.path.relpath(r,A_)),exist_ok=True)                    # empty folders too
        for f in fs:
            q=os.path.join(O,os.path.relpath(os.path.join(r,f),A_));os.makedirs(os.path.dirname(q),exist_ok=True);shutil.copyfile(os.path.join(r,f),q)
    S=pickle.load(open('data/expand/land/shapes.pkl','rb'));OW=S['OW'];prepare(OW);old=pickle.load(open('data/shapes.pkl','rb'))['area'].buffer(0);NEW=S['R'].union(S['have'].difference(old.buffer(1.)).buffer(-.5)).buffer(90.);prepare(NEW);REAL=S['R'].union(S['have'].difference(old.buffer(1.)));prepare(REAL);REAL2=REAL.buffer(3.);prepare(REAL2)                   # the old edge stays the edge where no new land follows within 90 m
    for src,new in((f'{A_}/{NAME}.kn5','town'),(SOUTH,'south')):
        F=File(src);DB=double(new,S,old);n2=0;mn=lambda d:F.mat[d['mat']][0];L=limits(F);out=[];n=dict(walls=0,barricades=0,kept=0,backdrop=0)
        for d in F.nodes:
            if d['cls']!=2: out.append(F.b[d['a']:d['e']]);continue
            if d['name'].startswith('1WALL_edge'):
                V,T=F.VT(d);c=V[T][:,:,[0,2]].mean(1);k=~contains_xy(NEW,c[:,0],-c[:,1]);n['walls']+=int((~k).sum())
                if k.all(): out.append(F.raw(d))
                elif k.any(): u,ix=np.unique(T[k],return_inverse=True);out.append(part(F,d,V[u],ix.reshape(-1,3)))
                continue
            if re.fullmatch(r'block\d+\w*',d['name']):
                if not contains_xy(NEW,d['sph'][0],-d['sph'][2]): n['kept']+=1
                else: n['barricades']+=1;continue
            if mn(d)=='farland': n['backdrop']+=d['ni']//3;continue
            if mn(d)=='background' or mn(d).startswith('bg_'):                             # the flat backdrop goes wherever real ground lies now, and dips under it at the rim
                V,T=F.VT(d);c=V[T][:,:,[0,2]].mean(1);k=contains_xy(OW,c[:,0],-c[:,1])&~contains_xy(REAL,c[:,0],-c[:,1]);n['backdrop']+=int((~k).sum());i=contains_xy(REAL2,V[:,0],-V[:,2])
                if mn(d)=='background' and k.any() and i.any(): V=V.copy();V[i,1]-=3.;u,ix=np.unique(T[k],return_inverse=True);out.append(part(F,d,V[u],ix.reshape(-1,3)));continue
                if k.any() and not k.all(): u,ix=np.unique(T[k],return_inverse=True);out.append(part(F,d,V[u],ix.reshape(-1,3)));continue
                if not k.any(): continue
            if re.match('tree|trunk|1WALL_solid|house|bank_|water',d['name']):
                V,T=F.VT(d);k=~DB(d['name'],V[T][:,:,:3].mean(1));n2+=int((~k).sum())
                if not k.any(): continue
                if not k.all(): u,ix=np.unique(T[k],return_inverse=True);out.append(part(F,d,V[u],ix.reshape(-1,3),L.get(id(d))));continue
            out.append(F.raw(d,lout=L.get(id(d))))
        print('  triangles of trees, houses and water that stood double:',n2);F.write(f'{O}/{new}.kn5',out);print(new,'for free roam:',len(F.nodes),'->',len(out),'meshes | left out:',n['walls'],'triangles of the old edge wall,',n['barricades'],'barricade pieces (',n['kept'],'kept where the old edge is still the edge ),',n['backdrop'],'backdrop triangles | distance limit set on',len(L))
    for f in('bypass','country'): shutil.copyfile(f'{LAND}/{f}.kn5',f'{O}/{f}.kn5')
    open(f'{O}/models_freeroam.ini','w').write(''.join(f'[MODEL_{i}]\nFILE={n}\nPOSITION=0,0,0\nROTATION=0,0,0\n\n' for i,n in enumerate(['town.kn5','buildings.kn5','south.kn5','bypass.kn5','country.kn5','freeroam.kn5'])))
    menu(S)
    print('folder',round(sum(os.path.getsize(os.path.join(r,f)) for r,_,q in os.walk(O) for f in q)/2**20),'MB')
if __name__=='__main__': main()
