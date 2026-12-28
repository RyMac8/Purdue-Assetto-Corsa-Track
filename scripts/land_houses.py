"""Buildings of the countryside, level B beside the roads and C behind -> build/land/houses.pkl and build/land/house_solids.pkl
measured: outline (OpenStreetMap), wall height, roof shape and pitch (2017 laser scan), roof colour (2023 aerial photo). From street photos where data/expand/looks.json has the building. By kind (guess): wall colour of the others, windows, doors, porches"""
from land_kit import *
import tex as TX,zlib,json,collections,shapely.ops
from PIL import ImageDraw
from shapely.affinity import translate
from shapely.strtree import STRtree
SID=dict(white=(226,225,217),cream=(218,208,182),grey=(154,158,158),blue=(126,143,160),tan=(184,167,140),sage=(140,152,134));BRK=dict(red=(130,74,58),brown=(120,88,70));ROOF=dict(char=(68,67,68),grey=(100,99,97),brown=(100,82,68),light=(142,140,135));MET=dict(white=(216,217,214),red=(132,46,40),green=(62,88,72),grey=(150,154,154))
WB=['sid_'+k for k in SID]+['brk_'+k for k in BRK];RB=['sh_'+k for k in ROOF]+['met_'+k for k in MET];BM=8.;UW=16.
def sheet(names):
    """8 surfaces above each other, each 16 m wide (repeats) and 8 m high"""
    r=np.random.default_rng(3);A=np.zeros((4096,1024,3),'f4')
    for i,n in enumerate(names):
        k,c=n.split('_');im=TX.siding(SID[c],128) if k=='sid' else TX.brick(BRK[c],n=512).resize((104,104),Image.LANCZOS) if k=='brk' else TX.shingle(ROOF[c],n=512).resize((256,256),Image.LANCZOS) if k=='sh' else TX.metal(MET[c],n=128);t=np.asarray(im).astype('f4');q=np.tile(t,(512//t.shape[0]+1,1024//t.shape[1]+1,1))[:512]
        if q.shape[1]%1024: j=np.linspace(0,round(1024/t.shape[1])*t.shape[1],1024,endpoint=False).astype(int)%q.shape[1];q=q[:,j]
        w=GF(r.normal(size=(512,1024)),(30,14),mode='wrap');w/=w.std();A[i*512:(i+1)*512]=q[:512]*(1+.013*w[...,None])
    return Image.fromarray(A.clip(0,255).astype('u1'))
def atlas():
    """windows, doors (the town's sheet) and barn doors, garage doors, plain colours"""
    A=Image.new('RGB',(2048,1024),(150,150,150));A.paste(TX.atlas(),(0,0));d=ImageDraw.Draw(A);c=256
    def sq(k,r,col): d.rectangle((1024+k*c,r*c,1024+k*c+c-1,r*c+c-1),fill=col);return 1024+k*c,r*c
    for k,col in enumerate(((206,206,200),(126,44,38),(70,84,74),(150,154,154))):                             # sliding barn doors
        x,y=sq(k,0,col);[d.line((x+i*16,y,x+i*16,y+255),fill=tuple(int(v*.9) for v in col),width=2) for i in range(16)];w=(236,235,229) if k else (120,120,116);d.rectangle((x+3,y+3,x+252,y+252),outline=w,width=9);d.line((x+128,y,x+128,y+255),fill=w,width=9);d.rectangle((x,y,x+255,y+7),fill=(60,60,58))
    for k,col in enumerate(((228,227,220),(198,186,160),(120,96,74),(236,236,232))):                            # two-car garage doors
        x,y=sq(k,1,col);[(d.rectangle((x+8+i*61,y+8+j*62,x+60+i*61,y+60+j*62),outline=tuple(int(v*.82) for v in col),width=3)) for i in range(4) for j in range(4)];d.rectangle((x,y,x+255,y+5),fill=(70,70,68))
        if k==3: [TX.glass(d,x+14+i*61,y+14,x+54+i*61,y+54) for i in range(4)]
    for k,col in enumerate(((232,231,225),(150,147,140),(46,46,48),(110,92,74))): sq(k,2,col)                   # white trim, concrete, black, wood
    for k,col in enumerate(((130,74,58),(196,186,166),(92,96,98),(120,124,126))): sq(k,3,col)                   # chimney brick, stone, dark metal, light metal
    return A
# shops of the north: letters over the door redrawn as plain text in the shop's colours (own drawing, no logos)
INK={'CVS Pharmacy':(196,40,36),'Walgreens':(206,36,40),"McDonald's":(240,186,44),'Chipotle':(110,44,30),"Applebee's":(186,40,40),"Culver's":(38,74,150),'U-Haul':(226,110,34),'Kroger':(36,74,156),'Ace Hardware':(206,34,44),"Domino's":(34,92,160),'Circle K':(214,52,40),'Slim Chickens':(206,46,42),'Huntington Bank':(70,130,60),'Regions Bank':(86,142,60),'Old National Bank':(40,82,140)}
def letters(names):
    """one line of letters per shop, see-through around them"""
    from PIL import ImageFont
    A=Image.new('RGBA',(2048,2048),(0,0,0,0));d=ImageDraw.Draw(A);o={}
    for i,n in enumerate(names[:64]):
        x,y=(i%4)*512,(i//4)*128;f=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',92)
        while d.textlength(n,font=f)>496: f=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',f.size-3)
        c=INK.get(n,(236,234,228));d.rectangle((x,y,x+511,y+127),fill=(*c,0));d.text((x+256,y+64),n,font=f,fill=(*c,255),anchor='mm');w=d.textlength(n,font=f);o[n]=((x+256-w/2-4)/2048,(y+64-f.size*.62)/2048,(x+256+w/2+4)/2048,(y+64+f.size*.62)/2048,(w+8)/(f.size*1.24))
    return A,o
def isshop(t,area):
    k=t.get('building')
    if k in('house','detached','apartments','semidetached_house','garage','garages','shed','church','roof','hotel','office','warehouse') or t.get('name') in('storage_rental',) or 'Church' in t.get('name','') or t.get('shop')=='storage_rental': return False
    return k in('retail','supermarket') or (k=='commercial' and area<4000) or 'shop' in t or t.get('amenity') in('fast_food','restaurant','bank','pharmacy','fuel','cafe','post_office','bar','car_wash') or (k=='yes' and bool(t.get('name')) and 250<area<8000 and t.get('amenity') is None and t.get('tourism') is None and t.get('leisure') is None and t.get('office') is None)
def cell(r,k): return k/8+.002,r/4+.003,(k+1)/8-.002,(r+1)/4-.003
PL=dict(trim=(2,4),conc=(2,5),black=(2,6),wood=(2,7),brick=(3,4),stone=(3,5),dark=(3,6),light=(3,7))
def clip(P,v,a,b):
    """polygon part with a <= v <= b"""
    for s,l in((1,a),(-1,-b)):
        q=[];w=[]
        for i in range(len(P)):
            p0,p1,v0,v1=P[i],P[(i+1)%len(P)],v[i],v[(i+1)%len(P)];i0,i1=s*v0>=l-1e-7,s*v1>=l-1e-7
            if i0: q.append(p0);w.append(v0)
            if i0!=i1: t=(l*s-v0)/(v1-v0);q.append(p0+(p1-p0)*t);w.append(l*s)
        P,v=q,w
        if len(P)<3: return None,None
    return np.array(P),np.array(v)
class Bld:
    def __init__(s,o): s.O=o;s.n=collections.Counter()
    def face(s,m,band,P,out,ua,va,at,two=False):
        """flat piece in one of the 8 surfaces: ua = direction along (repeats), va = direction up"""
        P=np.asarray(P,float);ua,va,out=(np.asarray(q,float) for q in(ua,va,out));v=P@va;v0=v.min();v=v-v0;top_=v.max();k=0
        while k*7.9<top_-1e-6:
            q,w=clip(P,v,k*7.9,(k+1)*7.9);k+=1
            if q is None: continue
            n=np.cross(q[1]-q[0],q[2]-q[0]);l=np.linalg.norm(n)
            if l<1e-9: continue
            n=n/l
            if n@out<0: q,w=q[::-1],w[::-1];n=-n
            U=np.column_stack([q@ua/UW,(band+.006+(1-(w-(k-1)*7.9)/BM)*.985)/8]);T=np.array([[0,i,i+1] for i in range(1,len(q)-1)]);s.O.add(m,q,np.tile(n,(len(q),1)),U,T,at=at)
            if two: s.O.add(m,q,np.tile(-n,(len(q),1)),U,T[:,::-1],at=at)
    def pic(s,c,P,out,at,flat=False):
        """picture cell on 4 corners: lower left, lower right, upper right, upper left seen from outside"""
        a,b,c_,d=c;P=np.asarray(P,float);T=np.array([[0,1,2],[0,2,3]]);n=np.cross(P[1]-P[0],P[2]-P[0]);l=np.linalg.norm(n)
        if l<1e-9: return
        n/=l
        if n@np.asarray(out,float)<0: n=-n;T=T[:,::-1]
        U=np.tile([(a+c_)/2,(b+d)/2],(4,1)) if flat else np.array([[a,d],[c_,d],[c_,b],[a,b]]);s.O.add('ho_atlas',P,np.tile(n,(4,1)),U,T,at=at)
    def block(s,c,x,hx,hy,hz,col,at): boxy(s.O,'ho_atlas',c,x,hx,hy,hz,uv=np.tile([(cell(*PL[col])[0]+cell(*PL[col])[2])/2,(cell(*PL[col])[1]+cell(*PL[col])[3])/2],(4,1)),at=at)
def rects(poly,ax,o):
    """right-angled outline -> rectangles, biggest first (as in 09_houses.py)"""
    ay=np.array([-ax[1],ax[0]]);C=np.array(poly.exterior.coords[:-1])-o;U,V=C@ax,C@ay
    def cl(a):
        r=[]
        for x in np.sort(a):
            if not r or x-r[-1][-1]>.7: r.append([x])
            else: r[-1].append(x)
        return np.array([np.mean(q) for q in r])
    us,vs=cl(U),cl(V)
    if not(2<=len(us)<=26 and 2<=len(vs)<=26): return []
    mu,mv=(us[1:]+us[:-1])/2,(vs[1:]+vs[:-1])/2;q=o+np.array([[a*ax+b*ay for a in mu] for b in mv]);M=contains_xy(poly,q[...,0].ravel(),q[...,1].ravel()).reshape(len(mv),len(mu));out=[]
    while M.any() and len(out)<8:
        best=None
        for j0 in range(len(mv)):
            run=np.ones(len(mu),bool)
            for j1 in range(j0,len(mv)):
                run&=M[j1]
                for i,k in np.where(np.diff(np.r_[0,run.astype(int),0]))[0].reshape(-1,2):
                    du,dv=us[k]-us[i],vs[j1+1]-vs[j0];f=du*dv*min(1,min(du,dv)/3.)
                    if best is None or f>best[0]: best=(f,i,k,j0,j1)
        _,i,k,j0,j1=best;M[j0:j1+1,i:k]=False
        if us[k]-us[i]>1.2 and vs[j1+1]-vs[j0]>1.2: out.append((us[i],us[k],vs[j0],vs[j1+1]))
    return out
def fit(o,ax,r,y0):
    """flat, gable or hip roof with eave height and rise, from the 1 m scan"""
    ay=np.array([-ax[1],ax[0]]);u0,u1,v0,v1=r;l,w=u1-u0,v1-v0;u=np.linspace(u0+.5,u1-.5,max(3,int(l/.8)));v=np.linspace(v0+.5,v1-.5,max(3,int(w/.8)));uu,vv=[a.ravel() for a in np.meshgrid(u,v)];q=o+uu[:,None]*ax+vv[:,None]*ay;h=near('top',q)-y0;g=(h>1.9)&(h<40)
    if g.sum()<8 or g.mean()<.35: return None
    h,uu,vv=h[g],uu[g]-(u0+u1)/2,vv[g]-(v0+v1)/2;A,B=l/2-abs(uu),w/2-abs(vv);R=[]
    for nm,f in(('flat',None),('gu',B),('gv',A),('hip',np.minimum(A,B))):
        X=np.ones((len(h),1)) if f is None else np.column_stack([np.ones(len(h)),f]);m=np.ones(len(h),bool)
        for _ in range(4):
            if m.sum()<6: break
            b=np.linalg.lstsq(X[m],h[m],rcond=None)[0];e=h-X@b;s=max(np.median(abs(e)),.1);m=(e<2.*s)&(e>-3*s)
        R.append((np.mean(np.minimum(abs(h-X@b),1.2))+(0 if f is None else .04)+(.04 if nm=='hip' else 0),nm,float(b[0]),float(b[1]) if f is not None else 0.))
    _,nm,e,s=min(R)
    if nm!='flat' and s<.12: nm,e,s='flat',float(np.median(h)),0.
    return (nm,float(np.clip(e,2.2,30)),float(min(s,1.1)))
def main():
    S=pickle.load(open(f'{D}/shapes.pkl','rb'));rd=pickle.load(open(f'{D}/roads.pkl','rb'));surf(np.zeros((1,2)));A=rd['main']+rd['side'];PO=S['P'];LK=json.load(open('data/expand/looks.json')) if os.path.exists('data/expand/looks.json') else {};O=Out(384.);X=Bld(O);say('loaded')
    O.mat('ho_wall',O.tex('ho_wall.dds',sheet(WB)),name='house_wall',mesh=dict(far=2600.),ksAmbient=.40,ksDiffuse=.40);O.mat('ho_roof',O.tex('ho_roof.dds',sheet(RB)),name='house_roof',mesh=dict(far=2600.),ksAmbient=.40,ksDiffuse=.40);O.mat('ho_atlas',O.tex('ho_atlas.dds',atlas()),name='house_window',mesh=dict(far=420.,shadow=False),ksAmbient=.40,ksDiffuse=.36,ksSpecular=.2,ksSpecularEXP=60.)
    big=[i for i in range(len(A)) if A[i]['group'] in('main','minor')];pub=unary_union([PO[i] for i in big]).buffer(.8);prepare(pub);L=[LineString(A[i]['P']) for i in big if len(A[i]['P'])>1];RT=STRtree(L);dr=[q for q in A if q['group']=='drive'];DE=np.array([q['P'][e] for q in dr for e in(0,-1)]);DT=cKDTree(DE);NM=unary_union([LineString(r_['P'][::4]) for r_ in rd['main']]);R=S['R'];reach=S['B'].buffer(300);have=S['have'];B=[]
    for x in osm():
        t=x.get('tags',{})
        if x['type']!='way' or 'building' not in t or t['building'] in('no','roof','construction') or len(x['geometry'])<4: continue
        g=Polygon(geo(x)).buffer(0)
        if g.geom_type!='Polygon' or g.area<12 or not reach.contains(g.centroid) or have.contains(g.centroid): continue
        if g.intersection(pub).area>.3*g.area: X.n['on the road, left out']+=1;continue
        if g.intersects(pub): c=np.array(g.centroid.coords[0]);p=np.array(shapely.ops.nearest_points(NM,g.centroid)[0].coords[0]);v=(c-p)/np.linalg.norm(c-p);k=0
        while g.intersects(pub) and k<16: g=translate(g,*(v*.5));k+=1
        if g.intersection(pub).area>2.5: X.n['on the road, left out']+=1;continue
        B.append((x['id'],t,g))
    say('buildings',len(B));NB=box(-4200,900,-600,4700);SH={id:t for id,t,g in B if NB.contains(g.centroid) and isshop(t,g.area) and id!=74270068};LA,LU=letters(sorted({t['name'] for t in SH.values() if t.get('name') and t['name']!='mall'}));O.mat('ho_sign',O.tex('ho_sign.dds',LA),name='shop_sign',shader='ksPerPixelAT',mk=dict(at=1),ksAlphaRef=.4,mesh=dict(far=420.,shadow=False),ksAmbient=.45,ksDiffuse=.42);print('shops',len(SH),'names',len(LU))
    BT=STRtree([b[2] for b in B]);solid=[];out_={}
    for id,t,g in B:
        r=np.random.default_rng(zlib.crc32(str(id).encode()));lk=LK.get(str(id),{});g=g.simplify(.25);area=g.area;ce=np.array(g.centroid.coords[0]);d=g.distance(NM);inR=R.contains(g);near_=d<140 and inR;k=t['building'];C=np.array(g.exterior.coords)[:-1];zv=surf(C) if inR else bare(C);zv=np.where(np.isfinite(zv),zv,bare(C));y0=float(np.percentile(zv,25));ylo=float(zv.min())-.5;at_=tuple(ce);up=np.array([0,1.,0])
        solid.append((np.array(g.exterior.coords),ylo,y0+3.));q=[g.representative_point().coords[0]]+[tuple(v) for v in (C-ce)*.6+ce];q=np.array(q);ph=near('photo',q).astype(float);rgb=np.percentile(ph[ph.sum(1)>0],60,axis=0) if (ph.sum(1)>0).any() else np.array([100,98,95.]);lum=rgb.mean();sat=rgb.max()-rgb.min()
        if id==74270068: continue                                                                                 # the large store has its own model (land_store.py)
        round_=area/(g.length**2/(4*np.pi))>.93 and area<700
        if round_ or k in('silo','storage_tank'):                                                                 # grain bin: ribbed steel, cone roof
            ra=np.sqrt(area/np.pi);h=near('top',ce+np.array([[0,0],[ra*.6,0],[-ra*.6,0],[0,ra*.6],[0,-ra*.6]]))-y0;H=float(np.median(h)) if np.median(h)>2.5 else min(6.,ra*1.5);cone=ra*.5;e=max(H-cone*.45,2.4);th=np.linspace(0,2*np.pi,19)
            for a,b in zip(th[:-1],th[1:]):
                p,q=(ce+ra*np.array([np.cos(v),np.sin(v)]) for v in(a,b));m=(a+b)/2;n=np.array([np.cos(m),0,-np.sin(m)]);ua=np.array([-np.sin(m),0,-np.cos(m)]);X.face('ho_wall' if False else 'ho_roof',7,[[p[0],ylo,-p[1]],[q[0],ylo,-q[1]],[q[0],y0+e,-q[1]],[p[0],y0+e,-p[1]]],n,ua,up,at_);X.face('ho_roof',7,[[p[0],y0+e,-p[1]],[q[0],y0+e,-q[1]],[ce[0],y0+e+cone,-ce[1]]],n+up,ua,(up*.45-n*.9),at_)
            X.n['bins']+=1;continue
        E=np.diff(np.vstack([C,C[:1]]),axis=0);le=np.linalg.norm(E,axis=1);an=np.arctan2(E[:,1],E[:,0]);th=.25*np.angle((le**1.5*np.exp(4j*an)).sum());ax=np.array([np.cos(th),np.sin(th)]);RR=rects(g,ax,ce);cov=sum((a[1]-a[0])*(a[3]-a[2]) for a in RR)/area if RR else 0
        shedk=k in('farm_auxiliary','barn','shed','hangar','industrial','warehouse','stable','greenhouse','cowshed');shop=id in SH;civic=shop or k in('school','commercial','retail','office','university','church','chapel','fire_station','public','hotel','civic','hospital') or (k=='yes' and area>900);apt=k in('apartments','dormitory') or (k=='residential' and area>300);shed=shedk or(k=='yes' and not civic and len(RR)<=2 and area>95 and ((lum>168 and sat<26) or (rgb[0]-rgb[1]>26))) or lk.get('kind')=='shed';garage=k in('garage','garages') or(area<75 and not shed)
        if lk.get('kind')=='house': shed=garage=civic=False
        dflt=(('gu',8.2,.35) if apt else ('flat',6.5,0.) if civic else ('gu',4.2,.3) if shed else ('gu',2.6,.45) if garage else ('gu',3. if r.random()<.6 else 5.6,.5))
        if not(.8<cov<1.25):                                                                                      # odd outline: walls along it, flat roof
            mr=np.array(g.minimum_rotated_rectangle.exterior.coords);a=(mr[1]-mr[0])/np.linalg.norm(mr[1]-mr[0]);uv=(C-ce)@np.column_stack([a,[-a[1],a[0]]]);F=fit(ce,a,(uv[:,0].min(),uv[:,0].max(),uv[:,1].min(),uv[:,1].max()),y0) or dflt;parts=[];hm=F[1]
            if F[0]!='flat': F=('flat',F[1]+F[2]*np.ptp(uv,0).min()/4,0.)
        else:
            parts=[]
            for a in RR:
                o_,x_,q=ce,ax,a
                if a[3]-a[2]>a[1]-a[0]+.3: x_=np.array([-ax[1],ax[0]]);q=(a[2],a[3],-a[1],-a[0])
                parts.append([x_,q,fit(ce,x_,q,y0)])
            f0=next((p[2] for p in parts if p[2]),None)
            if f0 is None: X.n['height guessed']+=1
            f0=f0 or dflt
            for i_,p in enumerate(parts):
                if p[2] is None: p[2]=(f0[0],f0[1] if i_==0 else min(f0[1],3.4),f0[2])
                if p[2][0]=='flat' and not civic and not apt and area<900 and p[2][1]<9: w=p[1][3]-p[1][2];p[2]=('gu',max(p[2][1]-.09*w,2.4),.36)       # houses here have pitched roofs; trees over the roof hide it from the scan
            hm=parts[0][2][1]
        met=shed or(lum>175 and sat<22 and not civic and not apt)
        if met: rf='met_'+('red' if rgb[0]-rgb[1]>24 else 'green' if rgb[1]-rgb[0]>8 and lum<140 else 'white' if lum>150 else 'grey')
        else: rf='sh_'+min(ROOF,key=lambda n:abs(np.mean(ROOF[n])*1.05-lum)+1.6*abs((ROOF[n][0]-ROOF[n][2])-(rgb[0]-rgb[2])*.7))
        wl=r.choice(['met_white','met_grey','met_red','met_green','sid_tan'],p=[.38,.22,.22,.06,.12]) if shed else r.choice(['brk_red','brk_brown'],p=[.6,.4]) if civic else r.choice(['brk_red','brk_brown','sid_tan','sid_cream','sid_grey'],p=[.25,.2,.2,.15,.2]) if apt else r.choice(WB,p=[.33,.11,.13,.06,.11,.04,.13,.09]);wl=lk.get('wall',wl);rf=lk.get('roof',rf)
        out_[id]=dict(d=round(d),c=ce.round(1).tolist(),kind='shed' if shed else 'civic' if civic else 'apt' if apt else 'garage' if garage else 'house',wall=str(wl),roof=rf,h=round(hm,1),area=round(area));mw='ho_wall' if wl in WB else 'ho_roof';bw=(WB if wl in WB else RB).index(wl);br=RB.index(rf)
        def wall(a,b,h0,h1,out,gable=None):
            a,b=np.asarray(a,float),np.asarray(b,float);dv=(b-a)/max(np.linalg.norm(b-a),1e-6);ua=np.array([dv[0],0,-dv[1]]);on=np.array([out[0],0,-out[1]]);P=[[a[0],h0,-a[1]],[b[0],h0,-b[1]],[b[0],h1,-b[1]]]+([gable] if gable is not None else [])+[[a[0],h1,-a[1]]];X.face(mw,bw,P,on,ua,up,at_)
            if near_:
                f=on*.03;hc=y0+.32 if not shed else y0+1.05;cc=cell(*PL['conc'] if not shed else PL['dark' if bw%2 else 'light'])
                if (not shed or id%2) and h1-h0>1.5: X.pic(cc,[np.array([a[0],h0,-a[1]])+f,np.array([b[0],h0,-b[1]])+f,np.array([b[0],hc,-b[1]])+f,np.array([a[0],hc,-a[1]])+f],on,at_,flat=True)
        def pane(a,dv,on,s,y,w,h,c,o=.05): p=np.asarray(a)+dv*(s-w/2);q=np.asarray(a)+dv*(s+w/2);f=np.array([on[0],0,-on[1]])*o;X.pic(c,[np.array([p[0],y,-p[1]])+f,np.array([q[0],y,-q[1]])+f,np.array([q[0],y+h,-q[1]])+f,np.array([p[0],y+h,-p[1]])+f],np.array([on[0],0,-on[1]]),at_);X.n['windows']+=1
        jn=RT.nearest(Point(*ce));fp=np.array(L[jn].interpolate(L[jn].project(Point(*ce))).coords[0]);to=(fp-ce)/max(np.linalg.norm(fp-ce),.1);dd,di=DT.query(ce);de=DE[di] if dd<max(26,np.sqrt(area)*1.6) else None;oth=[B[j][2] for j in BT.query(g.buffer(1.5)) if B[j][0]!=id]
        W_=[]                                                                                                     # walls: a, b, out, eave height, part
        if not parts:
            q=C if g.exterior.is_ccw else C[::-1];T=y0+F[1]
            for i in range(len(q)):
                a,b=q[i],q[(i+1)%len(q)];l=np.linalg.norm(b-a)
                if l<.3: continue
                dv=(b-a)/l;on=np.array([dv[1],-dv[0]]);wall(a,b,ylo,T+.5,on);W_.append((a,b,on,F[1],None))
                if near_: X.pic(cell(*PL['stone']),[[a[0]+on[0]*.06,T+.2,-a[1]-on[1]*.06],[b[0]+on[0]*.06,T+.2,-b[1]-on[1]*.06],[b[0]+on[0]*.06,T+.52,-b[1]-on[1]*.06],[a[0]+on[0]*.06,T+.52,-a[1]-on[1]*.06]],[on[0],0,-on[1]],at_,flat=True)
            for z in shapely.ops.triangulate(g):
                if g.contains(z.representative_point()): X.face('ho_roof',4 if lum>150 else 7 if lum>110 else 0,[[v[0],T+.1,-v[1]] for v in list(z.exterior.coords)[:3]],up,[1,0,0],[0,0,1],at_)
        for pi,(x_,(u0,u1,v0,v1),(nm,e,s)) in enumerate(parts):
            y_=np.array([-x_[1],x_[0]]);xy=lambda u,v:ce+x_*u+y_*v;T=y0+e;l,w=u1-u0,v1-v0;ov=.45 if not shed else .25
            if garage: ov=.25
            if nm=='gv': xy=lambda u,v,x_=x_,y_=y_:ce+x_*u+y_*v
            cs=[(xy(u0,v0),xy(u1,v0),-y_),(xy(u1,v0),xy(u1,v1),x_),(xy(u1,v1),xy(u0,v1),y_),(xy(u0,v1),xy(u0,v0),-x_)];P3=lambda u,v,h:np.array([*xy(u,v),0])[[0,2,1]]*[1,1,-1]+[0,h,0];um,vm=(u0+u1)/2,(v0+v1)/2;gb=[None]*4;X3,Y3=np.array([x_[0],0,-x_[1]]),np.array([y_[0],0,-y_[1]])
            if nm=='gu': rz=T+s*w/2;gb[1],gb[3]=P3(u1,vm,rz),P3(u0,vm,rz)
            if nm=='gv': rz=T+s*l/2;gb[0],gb[2]=P3(um,v0,rz),P3(um,v1,rz)
            for (a,b,on),gg in zip(cs,gb): wall(a,b,ylo,T+(.5 if nm=='flat' else 0),on,gg);W_.append((a,b,on,e,pi))
            dn=s*ov
            if nm=='flat': X.face('ho_roof',4 if lum>150 else 7,[P3(u0,v0,T+.1),P3(u1,v0,T+.1),P3(u1,v1,T+.1),P3(u0,v1,T+.1)],up,X3,Y3,at_)
            elif nm in('gu','gv'):
                if nm=='gu': Q=lambda sg:[P3(u0-ov,vm+sg*(w/2+ov),T-dn),P3(u1+ov,vm+sg*(w/2+ov),T-dn),P3(u1+ov,vm,rz),P3(u0-ov,vm,rz)];ua,va,rg=X3,Y3,(P3(u0-ov,vm,rz),P3(u1+ov,vm,rz))
                else: Q=lambda sg:[P3(um+sg*(l/2+ov),v0-ov,T-dn),P3(um+sg*(l/2+ov),v1+ov,T-dn),P3(um,v1+ov,rz),P3(um,v0-ov,rz)];ua,va,rg=Y3,X3,(P3(um,v0-ov,rz),P3(um,v1+ov,rz))
                for sg in(-1,1):
                    q=np.array(Q(sg))+[0,.06,0];n_=np.cross(q[1]-q[0],q[2]-q[0]);sl=-sg*va+up*s;sl=sl/np.linalg.norm(sl);X.face('ho_roof',br,q,up,ua,sl,at_,two=near_)
                    if near_:                                                                                     # fascia along the eave and up the gables
                        f=np.array([0,-.2,0]);oe=sg*va;X.pic(cell(*PL['trim']),[q[0]+f,q[1]+f,q[1],q[0]],oe,at_,flat=True)
                        for a,b,on in((q[0],q[3],-ua),(q[1],q[2],ua)): X.pic(cell(*PL['trim']),[a+f,b+f,b,a],on,at_,flat=True);X.pic(cell(*PL['trim']),[a+f,b+f,b,a],-on,at_,flat=True)
            else:
                m_=min(l,w)/2;rz=T+s*m_;U0,U1,V0,V1=u0-ov,u1+ov,v0-ov,v1+ov;c4=[P3(U0,V0,T-dn),P3(U1,V0,T-dn),P3(U1,V1,T-dn),P3(U0,V1,T-dn)];ra,rb=(P3(u0+m_,vm,rz),P3(u1-m_,vm,rz)) if l>=w else (P3(um,v0+m_,rz),P3(um,v1-m_,rz));fs=[([c4[0],c4[1],rb,ra],-Y3,X3),([c4[2],c4[3],ra,rb],Y3,X3),([c4[1],c4[2],rb],X3,Y3),([c4[3],c4[0],ra],-X3,Y3)] if l>=w else [([c4[3],c4[0],ra,rb],-X3,Y3),([c4[1],c4[2],rb,ra],X3,Y3),([c4[0],c4[1],ra],-Y3,X3),([c4[2],c4[3],rb],Y3,X3)];rg=(ra,rb)
                for q,on,ua in fs:
                    q=np.array(q)+[0,.06,0];sl=-on+up*s;X.face('ho_roof',br,q,on+up,ua,sl/np.linalg.norm(sl),at_,two=near_)
                    if near_: X.pic(cell(*PL['trim']),[q[0]-[0,.2,0],q[1]-[0,.2,0],q[1],q[0]],on,at_,flat=True)
            if pi==0 and near_ and not shed and not garage and not civic and not apt and r.random()<.45 and nm!='flat':
                c=rg[0]+(rg[1]-rg[0])*r.uniform(.15,.85)+va*0 if nm!='hip' else (rg[0]+rg[1])/2;X.block(c+[0,.25,0],(x_[0],x_[1]),.42,.3,1.1,'brick',at_)
        if not near_: X.n['level C']+=1;continue
        # ---- openings on the free walls
        free=lambda p:not g.buffer(-.05).contains(Point(*p)) and not any(o.contains(Point(*p)) for o in oth);FW=[(a,b,on,e,pi) for a,b,on,e,pi in W_ if np.linalg.norm(b-a)>2.2 and free((a+b)/2+on*.6)];X.n['level B']+=1
        if not FW: continue
        key=lambda f:f[2]@to*8+min(np.linalg.norm(f[1]-f[0]),12)*.3-(f[4] or 0)*1.;fr=max(range(len(FW)),key=lambda i:key(FW[i]));ga=None
        if de is not None and not civic and not apt:
            c_=[(i,np.linalg.norm((FW[i][0]+FW[i][1])/2-de)-(FW[i][2]@((de-ce)/max(np.linalg.norm(de-ce),.1)))*4-(3 if FW[i][4] else 0)) for i in range(len(FW)) if np.linalg.norm(FW[i][1]-FW[i][0])>(5.6 if area>150 else 3.4)]
            if c_: ga=min(c_,key=lambda q:q[1])[0]
        if ga is None and (garage or shed): ga=fr
        if ga==fr and len(FW)>1 and not garage and not shed and np.linalg.norm(FW[fr][1]-FW[fr][0])<9.5: ga=next((i for i in range(len(FW)) if i!=fr and np.linalg.norm(FW[i][1]-FW[i][0])>5.6),None)
        trim=0 if wl!='sid_white' or r.random()<.6 else 3;gc=int(r.choice([0,0,1,3,3,2]))
        for i,(a,b,on,e,pi) in enumerate(FW):
            l=np.linalg.norm(b-a);dv=(b-a)/l;busy=[]
            if shed:
                if i==ga: w=min(4.4,l*.6);h=min(e-.35,4.2);pane(a,dv,on,l/2,y0+.02,w,max(h,2.3),cell(0,4+(0 if wl=='met_white' else 1 if wl=='met_red' else 2 if wl=='met_green' else 3)));busy.append((l/2-w/2-.4,l/2+w/2+.4))
                elif l>7 and r.random()<.7: s=l*r.uniform(.12,.3);pane(a,dv,on,s,y0+.02,1.,2.1,cell(2,1))
                if l>9 and i!=ga and r.random()<.5: [pane(a,dv,on,s,y0+1.5,1.1,.9,cell(1,3)) for s in np.arange(l*.4,l-1.5,4.5)]
                continue
            if i==ga:
                w=4.9 if l>5.6 else 2.6;s=l-w/2-.7 if i==fr and l>9 else l/2;h=2.15 if e>2.4 else 2.
                pane(a,dv,on,s,y0+.02,w,h,cell(1,4+gc));busy.append((s-w/2-.5,s+w/2+.5))
            if garage: 
                if i!=ga and r.random()<.5: pane(a,dv,on,l/2,y0+1.1,.9,1.,cell(0,trim))
                continue
            if shop:                                                                                              # glass front, a flat roof over it, the name; plain walls behind
                fx=i==fr or (l>9 and on@to>.55)
                if not fx: 
                    if l>8: pane(a,dv,on,l*.82,y0+.02,1.05,2.1,cell(2,1))
                    continue
                gh=min(2.5,e-1.0);nb=max(1,int((l-1.6)/2.9));s0=l/2-(nb-1)*1.45
                for k_ in range(nb):
                    if k_==nb//2 and i==fr: pane(a,dv,on,s0+k_*2.9,y0+.02,2.2,min(2.5,gh+.3),cell(3,0))
                    else: pane(a,dv,on,s0+k_*2.9,y0+.45,2.6,gh-.3,cell(3,3))
                m_=a+dv*l/2+on*.55;hz=.22;yc=y0+min(gh+.55,e-.4);X.block(np.array([m_[0],yc,-m_[1]]),on,.55,l/2-.35,hz,'dark' if bw%2 else 'light',at_)
                if i==fr and t.get('name') in LU:
                    u_=LU[t['name']];h_=float(np.clip(e-(yc-y0)-hz-.35,.55,1.3));w_=min(h_*u_[4],l*.7);h_=w_/u_[4];y_=yc+hz+.12+h_/2;p_,q_=(a+dv*(l/2-w_/2)+on*.09,a+dv*(l/2+w_/2)+on*.09);n3=np.array([on[0],0,-on[1]]);V_=np.array([[p_[0],y_-h_/2,-p_[1]],[q_[0],y_-h_/2,-q_[1]],[q_[0],y_+h_/2,-q_[1]],[p_[0],y_+h_/2,-p_[1]]]);T_=np.array([[0,1,2],[0,2,3]])
                    U_=np.array([[u_[0],u_[3]],[u_[2],u_[3]],[u_[2],u_[1]],[u_[0],u_[1]]])
                    if np.cross(V_[1]-V_[0],V_[2]-V_[0])@n3<0: U_=U_[[1,0,3,2]];T_=T_[:,::-1]
                    O.add('ho_sign',V_,np.tile(n3,(4,1)),U_,T_,at=at_);X.n['shop names']+=1
                continue
            fl=lk.get('storeys') or max(1,int(round((e-.1)/2.85)));door=None
            if i==fr:
                fs=[s for s in np.arange(1.1,l-1.,.25) if all(s+.8<p or s-.8>q for p,q in busy)]
                if fs: door=min(fs,key=lambda s:abs(s-l*(.5 if l<9 or civic else .42)));pane(a,dv,on,door,y0+.18,1.05 if not civic else 2.,2.15,cell(2,int(r.integers(4))) if not civic else cell(3,0));busy.append((door-.8,door+.8));X.block(np.array([*(a+dv*door+on*.75),0])[[0,2,1]]*[1,1,-1]+[0,y0-.12,0],on,.75,.95,.28,'conc',at_)
            st=3.3 if civic or apt else 3.;nb=max(1,int((l-1.2)/st+.35))
            for f in range(fl):
                hs=(e-.1)/fl;ty=y0+f*hs+(.95 if hs>2.5 else .8);wh=min(1.4 if not civic else 1.7,hs-1.35)
                if wh<.7: continue
                for k_ in range(nb):
                    s=l/2+(k_-(nb-1)/2)*min(st,(l-1.4)/max(nb-1,1) if nb>1 else st);w=(1.6 if (k_+i)%3==0 and not apt else 1.)*1. if not civic else 1.9
                    if apt: w=1.7 if k_%2 else 1.1
                    if s-w/2<.35 or s+w/2>l-.35 or (f==0 and any(p<s+w/2 and s-w/2<q for p,q in busy)): continue
                    if not apt and not civic and i!=fr and r.random()<.3: continue
                    pane(a,dv,on,s,ty,w,wh,cell(3,1) if w>1.5 and trim==0 and not civic else cell(3,3) if civic else cell(int(id)%2,trim))
            if i==fr and door is not None and not civic and not apt and r.random()<lk.get('porch',.42) and l>6:            # porch: slab, posts, lean-to roof
                p0,p1=max(door-2.6,.3),min(door+2.6,l-.3);p1=min([p1]+[p for p,q in busy if p>door+1.]);dp=1.9;hh=min(e-.1,2.75);V=lambda s,o,y:np.array([*(a+dv*s+on*o),0])[[0,2,1]]*[1,1,-1]+[0,y,0];mid=(p0+p1)/2;X.block(V(mid,dp/2,y0-.1),on,dp/2,(p1-p0)/2,.27,'conc',at_);dv3=np.array([dv[0],0,-dv[1]]);on3=np.array([on[0],0,-on[1]]);sl=-on3+up*.25;X.face('ho_roof',br,[V(p0-.2,dp+.25,y0+hh-.2),V(p1+.2,dp+.25,y0+hh-.2),V(p1+.2,0,y0+hh+.33),V(p0-.2,0,y0+hh+.33)],up,dv3,sl/np.linalg.norm(sl),at_,two=True);X.pic(cell(*PL['trim']),[V(p0-.2,dp+.24,y0+hh-.38),V(p1+.2,dp+.24,y0+hh-.38),V(p1+.2,dp+.24,y0+hh-.18),V(p0-.2,dp+.24,y0+hh-.18)],on3,at_,flat=True)
                for s in np.linspace(p0+.1,p1-.1,3 if p1-p0<4 else 4): X.block(V(s,dp-.1,y0+hh/2),on,.06,.06,hh/2-.1,'trim',at_)
                X.n['porches']+=1
    pickle.dump(solid,open(f'{OUTL}/house_solids.pkl','wb'));json.dump(out_,open('data/expand/houses.json','w'));say(dict(X.n),collections.Counter(v['kind'] for v in out_.values()));O.save('houses')
if __name__=='__main__': main()
