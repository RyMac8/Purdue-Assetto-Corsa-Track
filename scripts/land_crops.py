"""Fields and verges as in late June: corn knee to waist high (0.8 m), soybeans 0.35 m, ripe wheat 0.85 m, tall grass and wild flowers beside the roads -> build/land/crops.pkl"""
from land_kit import *
import collections,shapely
from land_woods import cards
from land_class import Paint
from scipy.ndimage import distance_transform_edt as EDT,find_objects
from PIL import ImageDraw
SSAA=2
def blade(d,x,y,a,l,w,c,bend=.5,n=6):
    """tapered bent leaf; a = angle from upright, pixels"""
    P=[];X,Y=x,y
    for i in range(n+1): P.append((X,Y));g=a+bend*np.sign(a or 1)*i/n*1.3;X+=np.sin(g)*l/n;Y-=np.cos(g)*l/n
    P=np.array(P);t=np.gradient(P,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;q=np.column_stack([-t[:,1],t[:,0]]);u=np.linspace(0,1,n+1);s=(w/2*np.sin(np.pi*np.clip(u*.85+.15,0,1))**.7)[:,None];d.polygon([tuple(v) for v in np.vstack([P+q*s,(P-q*s)[::-1]])],fill=c)
def finish_rgba(im,w,h,base):
    im=im.resize((w,h),Image.LANCZOS);a=np.asarray(im).astype(float);f=a[...,3:]/255;b=np.dstack([GF(a[...,k]*f[...,0],5) for k in range(3)])/np.maximum(GF(f[...,0],5),.02)[...,None];b=np.where(GF(f[...,0],5)[...,None]>.02,b,base);a[...,:3]=np.where(f>.5,a[...,:3],b);return Image.fromarray(a.clip(0,255).astype('u1'),'RGBA')
def side_tex(kind,seed=1,w=1024,h=256):
    """plants from the side, 4 m wide, seamless left to right"""
    r=np.random.default_rng(seed);W_,H_=w*SSAA,h*SSAA;im=Image.new('RGBA',(W_,H_),(0,0,0,0));d=ImageDraw.Draw(im);k=W_/4.
    def put(fn,x):
        for o in(-W_,0,W_): fn(x+o)
    j=lambda c,s=.12:tuple(int(np.clip(v*(1+s*q),0,255)) for v,q in zip(c,r.normal()*np.ones(3)*.7+r.normal(size=3)*.3))+(255,)
    if kind=='corn':
        for lay in range(2):
            for i in range(24):
                x=(i+.5+.3*r.normal())*W_/24;hh=H_*r.uniform(.72,.93);L=[(r.uniform(.12,.85),r.choice([-1,1])*r.uniform(.35,.95),r.uniform(.30,.55),j((78,112,40) if lay else (58,88,34))) for _ in range(9)];cs=j((92,120,52));put(lambda X:(d.line([(X,H_),(X,H_-hh*.8)],fill=cs,width=int(.022*k)),[blade(d,X,H_-hh*y,a,l*k,.055*k,c,.75) for y,a,l,c in L]),x)
    if kind=='soy':
        for i in range(1500): x=r.uniform(0,W_);y=H_-H_*r.uniform(.02,.86)*(1-.12*abs(np.sin(x/W_*np.pi*20)));s=r.uniform(.028,.05)*k;c=j((84,118,48) if y<H_*.5 else (58,86,36));put(lambda X:d.ellipse((X-s,y-s*.7,X+s,y+s*.7),fill=c),x)
    if kind=='wheat':
        for i in range(520): x=r.uniform(0,W_);hh=H_*r.uniform(.72,.97);a=r.normal()*.10;c=j((196,166,96),.10);put(lambda X:(d.line([(X,H_),(X+np.sin(a)*hh*.85,H_-hh*.86)],fill=c,width=max(2,int(.006*k))),blade(d,X+np.sin(a)*hh*.85,H_-hh*.86,a*2.2,hh*.16,.020*k,j((206,176,104),.08),.4,4)),x)
    return finish_rgba(im,w,h,dict(corn=(70,100,38),soy=(74,106,44),wheat=(190,160,94))[kind])
def grass_tex(w=2048,h=512):
    """4 tufts beside each other, each 1.6 m wide and 0.9 m tall: green with seed heads, half dry, with white and blue flowers, reeds"""
    r=np.random.default_rng(7);W_,H_=w*SSAA,h*SSAA;im=Image.new('RGBA',(W_,H_),(0,0,0,0));d=ImageDraw.Draw(im);c_=W_/4;k=c_/1.6
    j=lambda c,s=.13:tuple(int(np.clip(v*(1+s*q),0,255)) for v,q in zip(c,r.normal()*np.ones(3)*.7+r.normal(size=3)*.3))+(255,)
    for t,(cols,n,hm) in enumerate(((((110,130,58),(92,114,50),(126,138,70)),420,.78),(((156,146,88),(128,134,70),(174,158,100)),400,.86),(((106,126,58),(118,132,64)),330,.66),(((88,116,54),(104,124,58)),240,.95))):
        for i in range(n):
            u=r.uniform(-1,1);x=c_*(t+.5+.33*u);hh=H_*hm*r.uniform(.45,1.)*(1-.45*abs(u)**2.2);a=u*.24+r.normal()*.13;blade(d,x,H_,a,hh,(.011 if t<3 else .018)*k,j(cols[int(r.integers(len(cols)))]),.42 if t<3 else .2,5)
        for i in range(34 if t<2 else 0): u=r.uniform(-.8,.8);x=c_*(t+.5+.38*u);hh=H_*r.uniform(.72,.98)*(1-.3*u*u);a=u*.12+r.normal()*.05;q=j((178,160,108));X=x+np.sin(a)*hh;d.line([(x,H_),(X,H_-hh*.9)],fill=q,width=max(2,int(.004*k)));blade(d,X,H_-hh*.88,a*2,hh*.13,.022*k,q,.3,4)
        if t==2:
            for i in range(26): u=r.uniform(-.85,.85);x=c_*(t+.5+.40*u);hh=H_*r.uniform(.5,.95);X=x+u*.05*k;d.line([(x,H_),(X,H_-hh)],fill=j((96,118,56)),width=max(2,int(.005*k)));fl=i%3;s=(.045 if fl else .022)*k;[d.ellipse((X+dx-s*.3,H_-hh+dy-s*.16,X+dx+s*.3,H_-hh+dy+s*.16),fill=(226,226,214,255) if fl else (108,128,206,255)) for dx,dy in zip(r.normal(size=14)*s*.55,r.normal(size=14)*s*.16)]
        if t==3:
            for i in range(12): u=r.uniform(-.7,.7);x=c_*(t+.5+.36*u);hh=H_*r.uniform(.75,.95);d.line([(x,H_),(x,H_-hh)],fill=j((112,126,66)),width=max(2,int(.006*k)));d.line([(x,H_-hh*.93),(x,H_-hh*.76)],fill=j((92,60,34)),width=int(.022*k))
    return finish_rgba(im,w,h,(118,128,64))
def top_tex(kind,n=1024,seed=3):
    """field from above, 6.1 m square: 8 rows of corn, 16 of soybeans, drilled wheat; rows run up the picture"""
    r=np.random.default_rng(seed);N=n*SSAA;g=GF(r.normal(size=(N//2,N//2)),(6,2),mode='wrap');g/=g.std();soil=np.array((98,84,62) if kind!='wheat' else (158,132,80))*(1+.07*g[...,None]);im=Image.fromarray(np.repeat(np.repeat(soil,2,0),2,1).clip(0,255).astype('u1'));d=ImageDraw.Draw(im);k=N/6.1
    j=lambda c,s=.12:tuple(int(np.clip(v*(1+s*q),0,255)) for v,q in zip(c,r.normal()*np.ones(3)*.7+r.normal(size=3)*.3))
    def put(fn,x,y):
        for a in(-N,0,N):
            for b in(-N,0,N):
                if -N*.1<x+a<N*1.1 and -N*.1<y+b<N*1.1: fn(x+a,y+b)
    if kind=='corn':
        for lay in range(3):
            for row in range(8):
                for i in range(36):
                    x=(row+.5)*N/8+r.normal()*.03*k;y=(i+r.uniform(-.3,.3))*N/36
                    for q in range(3+lay): a=r.uniform(0,2*np.pi);l=r.uniform(.26,.46)*k;c=j([(52,80,32),(72,104,40),(92,126,50)][lay]);put(lambda X,Y:blade(d,X,Y,a,l,.055*k,c,.35,4),x,y)
    if kind=='soy':
        for lay in range(3):
            for row in range(16):
                for i in range(150): x=(row+.5)*N/16+r.normal()*(.085-.012*lay)*k;y=r.uniform(0,N);s=r.uniform(.022,.040)*k;c=j([(56,84,36),(80,112,48),(102,134,60)][lay]);put(lambda X,Y:d.ellipse((X-s,Y-s,X+s,Y+s),fill=c),x,y)
    if kind=='wheat':
        for i in range(26000): x,y=r.uniform(0,N),r.uniform(0,N);x=(np.round(x/(N/32))+r.normal()*.24)*N/32;a=r.normal()*.5;l=r.uniform(.05,.10)*k;c=j([(168,138,76),(196,166,98),(210,182,112)][int(r.integers(3))],.07);put(lambda X,Y:blade(d,X,Y,a,l,.020*k,c,.2,3),x,y)
    return im.resize((n,n),Image.LANCZOS)
H_={2:.62,3:.27,4:.72};HS_={2:.86,3:.38,4:.90};NM={2:'corn',3:'soy',4:'wheat'}
def outline(m,x0,y0,c=2.):
    """cells of one field -> polygon"""
    B_=[]
    for j in range(len(m)):
        e=np.where(np.diff(np.r_[0,m[j].astype(int),0]))[0].reshape(-1,2);B_+=[box(x0+a*c,y0+j*c,x0+b*c,y0+(j+1)*c+.01) for a,b in e]
    g=unary_union(B_).buffer(1.6,join_style=1).buffer(-2.4).buffer(.8).simplify(.9);return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>300]
def main():
    S=pickle.load(open(f'{D}/shapes.pkl','rb'));S['allr']=S['allr'].union(S['deck'].buffer(1.5));cls=np.load(f'{D}/cls.npy');fid=np.load(f'{D}/field.npy');rd=pickle.load(open(f'{D}/roads.pkl','rb'));surf(np.zeros((1,2)));b=(W[0],W[2],W[1],W[3]);P=Paint(b,2);r=np.random.default_rng(11);O=Out(256.);say('loaded')
    lit=dict(ksAmbient=.40,ksDiffuse=.36);at_=dict(shader='ksTree',mk=dict(at=1),ksAmbient=.40,ksDiffuse=.24,ksAlphaRef=.42)
    for k,n in NM.items(): O.mat(f'cr_{n}',O.tex(f'cr_{n}.dds',top_tex(n)),name=f'crop_{n}',cell=512.,mesh=dict(far=2300.,shadow=False),**lit);O.mat(f'cr_{n}_s',O.tex(f'cr_{n}_s.dds',side_tex(n)),name=f'crop_{n}_edge',cell=384.,mesh=dict(far=520.,shadow=False),**at_);O.mat(f'cr_{n}_r',f'cr_{n}_s.dds',name=f'crop_{n}_row',cell=192.,mesh=dict(far=70.,shadow=False),**at_)
    O.mat('cr_grass',O.tex('cr_grass.dds',grass_tex()),name='tallgrass',cell=192.,mesh=dict(far=95.,shadow=False),**at_);say('pictures')
    main_=unary_union([LineString(r_['P'][::5]) for r_ in rd['main']]);mk=EDT(~(P.new().poly(S['U']['main']).get()>0))*2;mi=EDT(~(P.new().poly(S['U']['minor']).get()>0))*2;Rg=S['R'].buffer(-1);prepare(Rg);al=S['allr'].buffer(1.5);prepare(al);cnt=collections.Counter();obj=find_objects(fid)
    for f,o in enumerate(obj,1):
        if o is None: continue
        m=fid[o]==f
        if m.sum()<200: continue
        kind=int(np.bincount(cls[o][m]).argmax());n=NM.get(kind)
        if not n: continue
        x0,y0=W[0]+o[1].start*2,W[2]+o[0].start*2
        for g in outline(m,x0,y0):
            if not Rg.contains(g): g=g.intersection(Rg);g=max(getattr(g,'geoms',[g]),key=lambda q:q.area)
            if g.geom_type!='Polygon' or g.area<300: continue
            mr=g.minimum_rotated_rectangle;c=np.array(mr.exterior.coords);e=c[1:3]-c[:2];e=e[np.linalg.norm(e,axis=1).argmax()];t=e/np.linalg.norm(e);ang=np.degrees(np.arctan2(t[1],t[0]))%90;ang=0 if min(ang,90-ang)<8 else ang;t=(np.array([1.,0]) if abs(t[0])>abs(t[1]) else np.array([0,1.])) if ang==0 else t;u=np.array([t[1],-t[0]])
            R_=[shp.get_coordinates(dens(q,7.)) for q in(g.exterior,*g.interiors) if q.length>12];X,Y=np.meshgrid(np.arange(g.bounds[0]+4,g.bounds[2],13.),np.arange(g.bounds[1]+4,g.bounds[3],13.));q=np.column_stack([X.ravel(),Y.ravel()])+r.uniform(-1.5,1.5,(X.size,2));inn=g.buffer(-3.5);q=q[contains_xy(inn,q[:,0],q[:,1])];pts=np.vstack(R_+[q]);z=surf(pts);bad=~np.isfinite(z)
            if bad.any(): z[bad]=bare(pts[bad])
            T=Delaunay(pts).simplices;cc=pts[T].mean(1);T=T[contains_xy(g,cc[:,0],cc[:,1])];w0=pts[T];ar=cr2(w0[:,1]-w0[:,0],w0[:,2]-w0[:,0]);T=T[abs(ar)>.02];ar=ar[abs(ar)>.02];T[ar<0]=T[ar<0][:,::-1]
            V=g3(pts,z+H_[kind]);fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);N=np.zeros_like(V);[np.add.at(N,T[:,i],fn) for i in range(3)];N/=np.linalg.norm(N,axis=1)[:,None]+1e-9;uv=np.column_stack([pts@u,pts@t])/6.1;cc=pts[T].mean(1);key=np.floor(cc/O.cl[f'cr_{n}']).astype(int)
            for kk in np.unique(key,axis=0): s=(key==kk).all(1);a,ix=np.unique(T[s],return_inverse=True);O.add(f'cr_{n}',V[a],N[a],uv[a],ix.reshape(-1,3),at=(kk+.5)*O.cl[f'cr_{n}'])
            cnt[n+' ha']+=g.area/1e4
            # plants along the edge, and rows near the roads
            for q in(g.exterior,*g.interiors):
                if q.length<12: continue
                for off,lay in((.0,0),(-.55,1)):
                    c=shp.get_coordinates(dens(q,4.));c=np.vstack([c,c[:1]])
                    if off:
                        q2=g.buffer(off).exterior if q is g.exterior else None
                        if q2 is None or q2.is_empty or q2.length<12: continue
                        c=shp.get_coordinates(dens(q2,4.));c=np.vstack([c,c[:1]])
                    dr=near_d(mk,c);z=surf(c);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];ok=np.isfinite(z)&(dr<(500 if not lay else 120))
                    for a,b_ in np.where(np.diff(np.r_[0,ok.astype(int),0]))[0].reshape(-1,2):
                        for a0 in range(a,b_-1,30): j=slice(a0,min(a0+31,b_));upright(O,f'cr_{n}_s',c[j],z[j]-.05,HS_[kind]+.05,s[j]/4.);cnt['edges']+=1
            near_f=np.asarray(g.intersection(main_.buffer(62)).bounds) if g.distance(main_)<60 else None
            if near_f is not None and len(near_f)==4 and np.isfinite(near_f).all():
                gg=g.buffer(-.8).intersection(main_.buffer(60));sp=.7625*(2 if kind==2 else 1.5 if kind==3 else 2.4)
                for h_ in getattr(gg,'geoms',[gg]):
                    if h_.geom_type!='Polygon' or h_.area<60: continue
                    c=np.array(h_.exterior.coords);lo,hi=(c@u).min(),(c@u).max();a,b_=(c@t).min(),(c@t).max()
                    for v in np.arange(np.ceil(lo/sp)*sp,hi,sp):
                        L=LineString([u*v+t*(a-1),u*v+t*(b_+1)]).intersection(h_)
                        for l in getattr(L,'geoms',[L]):
                            if l.geom_type!='LineString' or l.length<3: continue
                            c2=np.array(l.interpolate(np.linspace(0,l.length,max(2,int(l.length/14)+1))).tolist() if False else [l.interpolate(x_).coords[0] for x_ in np.linspace(0,l.length,max(2,int(l.length/14)+1))]);z=surf(c2)
                            if np.isfinite(z).all():
                                for a0 in range(0,len(c2)-1,8): j=slice(a0,min(a0+9,len(c2)));upright(O,f'cr_{n}_r',c2[j],z[j]-.05,HS_[kind]*r.uniform(.95,1.08)+.05,(c2[j]@t)/4.+v*.37);cnt['rows']+=1
    say(dict((k,round(float(v))) for k,v in cnt.items()))
    X=(mk<34)|((mi<14)&(mk<500));j,i=np.where(((cls==6)|(cls==13))&X);d=mk[j,i];dens_1=np.where(cls[j,i]==6,np.where(d<17,.62,.22),.10)*4*.8;dens_1=np.where(d>34,.12*4,dens_1);n=r.poisson(dens_1);j,i=np.repeat(j,n),np.repeat(i,n);q=np.column_stack([W[0]+(i+r.random(len(i)))*2,W[2]+(j+r.random(len(j)))*2]);ok=~contains_xy(al,q[:,0],q[:,1])&contains_xy(Rg,q[:,0],q[:,1]);q=q[ok];z=surf(q);ok=np.isfinite(z);q,z=q[ok],z[ok]
    from land_ground import wn
    fl=wn(q[:,0],q[:,1],30.,31);dry=wn(q[:,0],q[:,1],55.,32);g=GF(grid('ground')[::1,::1][:1,:1],1) if False else None;low=z-bare(q+0)*1.;rel=wn(q[:,0],q[:,1],9.,33);v=np.where(fl>1.15,2,np.where(dry+.4*rel>.9,1,0));wet=near_wet(q);v=np.where(wet&(r.random(len(q))<.75),3,v);hh=np.where(v==3,r.uniform(1.0,1.6,len(q)),r.uniform(.45,.85,len(q)));hw=np.where(v==3,.8,.62)*r.uniform(.85,1.25,len(q));uv=np.column_stack([v/4+.002,np.full(len(q),.004),(v+1)/4-.002,np.full(len(q),.996)]);t=cards(O,'cr_grass',q,z-.04,hw,hh,r.uniform(0,np.pi,len(q)),uv,two=1);say('tall grass',len(q),'triangles',t);O.save('crops')
def near_d(d,p): return d[np.clip(((p[:,1]-W[2])/2).astype(int),0,d.shape[0]-1),np.clip(((p[:,0]-W[0])/2).astype(int),0,d.shape[1]-1)]
def near_wet(p):
    """beside ditches and ponds"""
    P=Paint((W[0],W[2],W[1],W[3]),2);m=P.new()
    for x in osm():
        q=x.get('tags',{})
        if x['type']=='way' and q.get('waterway') in('stream','ditch') and q.get('tunnel') is None: m.line(geo(x),5.)
        if x['type']=='way' and q.get('natural')=='water' and len(x['geometry'])>3: m.line(geo(x),4.)
    return near_d(m.get()>0,p)
def upright(o,m,c,z,h,u):
    """standing strip along points c, seen from both sides"""
    A=g3(c,z);B=A+[0,h,0];n=len(A);i=np.arange(n-1);T=np.vstack([np.column_stack([i,i+1,n+i]),np.column_stack([i+1,n+i+1,n+i])]);T=np.vstack([T,T[:,::-1]]);o.add(m,np.vstack([A,B]),np.tile([0,1.,0],(2*n,1)),np.vstack([np.column_stack([u,np.full(n,.995)]),np.column_stack([u,np.full(n,.01)])]),T,at=np.asarray(c).mean(0))
if __name__=='__main__': main()
