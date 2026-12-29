"""Trees of the countryside: every treetop of the laser scan at its place and height; full models beside the roads, picture trees beyond, undergrowth along the edges of the woods, tree lines up to the horizon
-> build/land/woods.pkl, build/land/trunks.npy (solid trunks)"""
from land_kit import *
from scipy.ndimage import maximum_filter as XF,distance_transform_edt as EDT
from land_class import Paint
import collections
NS={}
def models():
    """the town's tree models"""
    if not NS:
        s=open('scripts/10_trees.py',encoding='utf8').read();a=s.index('CEN=[]');b=s.index('K=KN5();lv=');exec('import numpy as np\n'+s[a:b],NS)
    return NS
def light(seed,kind,low,cards,grow):
    """the same tree with fewer leaf cards and a simple trunk"""
    N=models();w,l,asp=N['decid'](seed,kind,low,cards);r=np.random.default_rng(seed);W_=[N['tube'](np.array([0,-.03,0.]),np.array([0,.02,0.]),.034,.021,6),N['tube'](np.array([0,.02,0.]),np.array([.004,.34,.004]),.021,.0125,6),N['tube'](np.array([.004,.34,.004]),np.array([.012,.66,-.01]),.0125,.004,4)]
    for i in range(4): a=i*1.7+r.uniform(0,.6);y=.24+.08*i;b0=np.array([.004,y,.004]);b1=b0+[np.cos(a)*.13,.13,np.sin(a)*.13];W_.append(N['tube'](b0,b1,.0075,.002,3))
    l=list(l);l[0]=l[4]+(l[0]-l[4])*grow;return N['cat'](W_),l,asp
def bush(seed,cards=16):
    """shrub: leaf cards over a flat dome, no trunk"""
    N=models();r=np.random.default_rng(seed);L=[];N['CEN'].clear()
    for i in range(cards):
        a=i*2.39996+r.uniform(-.2,.2);f=np.sqrt((i+.5)/cards);z=r.uniform(.18,.80)*(1.1-.55*f);c=np.array([np.cos(a)*f*.8,z,np.sin(a)*f*.8]);n=np.array([np.cos(a+r.normal()*.6),.25,np.sin(a+r.normal()*.6)]);n/=np.linalg.norm(n);u=np.cross(n,[0,1,0]);u/=np.linalg.norm(u);v=np.cross(u,n);v=v if v[1]>0 else -v;s=.34*r.uniform(.8,1.15);L.append(N['quad'](c,u*s,v*s,np.array([c[0]*.4,.9,c[2]*.4]),(int(r.integers(0,3)),0 if r.random()<.75 else 1)))
    return None,N['cat'](L),1.
def atlas():
    """picture sheet: 16 trees and bushes, drawn from the models -> image, sizes"""
    import trees_tex as TT
    from gl import impostor
    N=models();lv=TT.real_leaves();D_=N['decid'];V=[D_(1,0),D_(2,1,.2),D_(3,2,.16),D_(4,0,.2,64),D_(5,1,.24,64),D_(11,2,.07,56),D_(12,0,.05,56),D_(13,1,.10,64), D_(21,0,.22,60),D_(22,2,.12,60),N['conif'](6),N['conif'](7),bush(31),bush(32,20),bush(33,13),D_(14,1,.04,40)]
    T=[(1,1,1),(1.04,1.02,.92),(.93,.98,.95),(1,1,1),(.92,.96,.9),(1.06,1.03,.9),(.97,1,.94),(1.02,1.,1.),(1.10,1.05,.86),(.88,.94,.92),(1,1,1),(.92,.97,1.),(.86,.92,.86),(.84,.92,.88),(.92,.92,.8),(1.,1.02,.92)];S=Image.new('RGBA',(4096,2048),(60,80,40,0));dm=[];os.makedirs('build/tmp',exist_ok=True);from kn5write import KN5;bk=dds(TT.real_bark());ld=dds(lv)
    for i,((w,l,asp),t) in enumerate(zip(V,T)):
        q=KN5();q.texture('leaves.dds',ld);q.texture('bark.dds',bk);a=q.material('leaves','leaves.dds',shader='ksTree',at=1,ksAlphaRef=.45);b=q.material('bark','bark.dds');H_=10.
        if w is not None: q.mesh('w',w[0]*H_,w[1],w[2],w[3],b)
        q.mesh('l',l[0]*H_,l[1],l[2],l[3],a);q.save('build/tmp/tw.kn5');W_=max(np.abs(l[0][:,0]).max(),np.abs(l[0][:,2]).max())*2.04*H_;yt=l[0][:,1].max()*H_*1.01;im=np.asarray(impostor('build/tmp/tw.kn5',W_,yt,512,1024).convert('RGBA')).astype(float);im[...,:3]*=t;S.paste(Image.fromarray(im.clip(0,255).astype('u1'),'RGBA'),(i%8*512,i//8*1024));dm.append((W_/H_/2,yt/H_))
    return S,dm,ld,bk
def treeline(S,dm):
    """wide pictures of a wood seen from far away, put together from the tree pictures: 2 rows of 2048 x 512 = 80 x 20 m"""
    r=np.random.default_rng(4);o=Image.new('RGBA',(2048,1024),(58,78,40,0))
    for row in(0,1):
        L=[]
        for lay in range(3):
            for x in np.arange(-60,2100,58 if lay else 74): L.append((lay,x+r.uniform(-25,25)))
        for lay,x in L:
            i=int(r.integers(0,10));c=S.crop((i%8*512,i//8*1024,i%8*512+512,i//8*1024+1024));h=int((r.uniform(.66,.98)-.13*lay)*500);w=int(h*.62*r.uniform(.9,1.25));c=c.resize((w,h),Image.LANCZOS);a=np.asarray(c).astype(float);a[...,:3]*=(.80,.90,1.)[lay];c=Image.fromarray(a.clip(0,255).astype('u1'),'RGBA');t=Image.new('RGBA',o.size,(0,0,0,0));t.paste(c,(int(x-w/2),row*512+512-h));m=np.zeros((1024,2048),bool);m[row*512:row*512+512]=True;t_=np.asarray(t).copy();t_[~m]=0;o=Image.alpha_composite(o,Image.fromarray(t_,'RGBA'))
    a=np.asarray(o).copy()
    for row in(0,1):                                                                # closed at the bottom, so no daylight shows under the crowns
        q=a[row*512:row*512+512];e=np.clip((np.arange(512)-330)/60,0,1)[:,None];q[...,3]=np.maximum(q[...,3],(e*255).astype('u1'));d=q[...,:3].sum(2)<40;q[d]=(44,58,32,255) if False else np.column_stack([np.full(d.sum(),46),np.full(d.sum(),60),np.full(d.sum(),34),q[d][:,3]])
    return Image.fromarray(a,'RGBA')
def cards(o,m,p,z,hw,yt,ang,uv,two=2,n=None):
    """many upright pictures at once: p map points, z ground, hw half width, yt height, uv (n,4) = u0 v0 u1 v1; grouped by square"""
    p=np.asarray(p);N_=len(p)
    if not N_: return 0
    k=np.floor(p/o.cl.get(m,o.c)).astype(int);key=k[:,0]*100000+k[:,1];od=np.argsort(key,kind='stable');b=np.r_[np.where(np.diff(key[od],prepend=key[od][0]-1))[0],N_];t=0
    for a,e in zip(b[:-1],b[1:]):
        i=od[a:e];c=np.column_stack([p[i,0],z[i],-p[i,1]]);Vs=[];Us=[]
        for q in range(two):
            g=ang[i]+q*np.pi/2;d=np.column_stack([np.cos(g),np.zeros(len(i)),np.sin(g)])*hw[i][:,None];up=np.column_stack([np.zeros(len(i)),yt[i],np.zeros(len(i))]);Vs.append(np.stack([c-d,c+d,c+d+up,c-d+up],1));f=(np.arange(len(i))%2==0)^(q==1);u0,u1=np.where(f,uv[i,0],uv[i,2]),np.where(f,uv[i,2],uv[i,0]);Us.append(np.stack([np.column_stack([u0,uv[i,3]]),np.column_stack([u1,uv[i,3]]),np.column_stack([u1,uv[i,1]]),np.column_stack([u0,uv[i,1]])],1))
        V=np.concatenate(Vs).reshape(-1,3);U=np.concatenate(Us).reshape(-1,2);j=np.arange(len(V)//4)[:,None]*4;T=np.vstack([j+[0,1,2],j+[0,2,3],j+[0,2,1],j+[0,3,2]]);T=T[np.argsort(T.min(1)//4,kind='stable')];o.add(m,V,np.tile([0,1.,0],(len(V),1)),U,T,at=p[i].mean(0));t+=len(T)
    return t
def main():
    S=pickle.load(open(f'{D}/shapes.pkl','rb'));S['allr']=S['allr'].union(S['deck'].buffer(1.5));cls=np.load(f'{D}/cls.npy');can=np.load(f'{D}/canopy.npy').astype('f4')/5;b=(W[0],W[2],W[1],W[3]);P=Paint(b,2);rd=pickle.load(open(f'{D}/roads.pkl','rb'));surf(np.zeros((1,2)));say('loaded')
    R=S['R'].difference(S['have'].buffer(26));prepare(R);Rm=P.new().poly(R).get()>0;gm=lambda g:EDT(~(P.new().poly(g).get()>0))*2;dm,di=gm(S['U']['main']),gm(S['U']['minor']);wood=cls==1;de=EDT(wood)*2;no=P.new().poly(S['allr'].buffer(1.2)).get()>0
    C=GF(can,.6);k=(((C==XF(C,3))&(C>3.2)&(C<=13))|((C==XF(C,5))&(C>13)))&Rm&(cls!=7);j,i=np.where(k);r=np.random.default_rng(5);p=np.column_stack([W[0]+(i+.5)*2,W[2]+(j+.5)*2])+r.uniform(-.8,.8,(len(i),2));h=can[j,i];h=np.where(h>0,h,C[j,i]);h=np.clip(h,3.2,38)
    al=S['allr'].buffer(1.1);prepare(al);bad=contains_xy(al,p[:,0],p[:,1])                                                                # trunks on pavement move to the edge or go
    bl=unary_union([Polygon(geo(x)).buffer(1.6) for x in osm() if x['type']=='way' and 'building' in x.get('tags',{}) and len(x['geometry'])>3]);prepare(bl);mv=0;keep=np.ones(len(p),bool)
    for q in np.where(bad)[0]:
        g=al.boundary if False else None
        for d_ in(1.5,2.5,3.5,4.5):
            c=p[q]+d_*np.column_stack([np.cos(np.arange(12)*np.pi/6),np.sin(np.arange(12)*np.pi/6)]);f=~contains_xy(al,c[:,0],c[:,1])
            if f.any(): p[q]=c[np.where(f)[0][0]];mv+=1;break
        else: keep[q]=False
    keep&=~contains_xy(bl,p[:,0],p[:,1]);p,h,i,j=p[keep],h[keep],i[keep],j[keep];kd=cKDTree(p);d2=kd.query(p,k=4)[0][:,1:].mean(1);rad=np.clip(np.minimum(.21*h+1.5,d2*.85+1.1),1.3,8.5)
    px=np.mean([near('photo',p+[a,c]) .astype(float) for a in(-2,0,2) for c in(-2,0,2)],0);con=(px[:,1]-(px[:,0]+px[:,2])/2>3.6)&(h>4.5);z=surf(p);z=np.where(np.isfinite(z),z,bare(p));say('trees',len(p),'moved off the road',mv,'evergreens',int(con.sum()))
    O=Out(256.);At,dims,ld,bk=pickle.load(open(f'{OUTL}/atlas.pkl','rb')) if os.path.exists(f'{OUTL}/atlas.pkl') else None or (None,)*4
    if At is None: At=atlas();pickle.dump(At,open(f'{OUTL}/atlas.pkl','wb'));At,dims,ld,bk=At
    At.save('data/expand/v_atlas.png');TL=treeline(At,dims);TL.save('data/expand/v_treeline.png');say('pictures')
    tr=dict(shader='ksTree',mk=dict(at=1),ksAmbient=.40,ksDiffuse=.22,ksAlphaRef=.40);LOD=190.
    for t,q in(('cw_far.dds',At),('cw_line.dds',TL)): O.tex(t,q)
    O.tex('cw_leaves.dds',ld);O.tex('cw_bark.dds',bk);O.mat('cw_pic','cw_far.dds',name='treefar',cell=384.,mesh=dict(far=2200.,shadow=False,pair=True),**tr);O.mat('cw_pic2','cw_far.dds',name='treefar2',cell=1152.,mesh=dict(near=1640.,far=4800.,shadow=False,pair=True),**tr);O.mat('cw_lod','cw_far.dds',name='treelod',cell=192.,mesh=dict(near=LOD-4,far=2200.,shadow=False,pair=True),**tr);O.mat('cw_low','cw_far.dds',name='bush',cell=320.,mesh=dict(far=330.,shadow=False),**tr);O.mat('cw_leaf','cw_leaves.dds',name='tree',cell=192.,mesh=dict(far=LOD+4,pair=True),**dict(tr,ksAlphaRef=.45));O.mat('cw_bark','cw_bark.dds',name='trunk',cell=192.,mesh=dict(far=LOD+4,pair=True),ksAmbient=.36,ksDiffuse=.34);O.mat('cw_line','cw_line.dds',name='treeline',cell=3072.,mesh=dict(shadow=False),**tr)
    cell=lambda c:np.column_stack([(c%8)/8+.001,(c//8)/2+.002,(c%8+1)/8-.001,(c//8+1)/2-.002]);dA=np.array(dims)
    DM,DI,DE,WD=dm[j,i],di[j,i],de[j,i],wood[j,i];near_=((DM<15)|((DI<8)&(DM<400)))|((DM<26)&~WD);edge=DE<9
    var=np.where(con,r.choice([10,11],len(p)),np.where(~WD|edge,r.choice([1,2,5,6,7,9,15],len(p)),r.choice([0,1,2,3,4,8,9],len(p))));var=np.where(~con&(h<6),r.choice([5,6,15,2],len(p)),var);rad=np.where(con,np.minimum(rad,.22*h+.6),rad);asp=np.where(con,.2,.34);sx=rad/asp/1.12;sy=h/1.03;hw=dA[var,0]*sx;yt=dA[var,1]*sy;ang=r.uniform(0,np.pi,len(p));hw=np.where(near_,hw,np.minimum(hw,np.minimum(DM,DI)+1.3))                      # picture trees keep out of the lanes
    st_=unary_union([S['U']['main'],S['U']['minor']]).buffer(.4);prepare(st_)
    n1=cards(O,'cw_pic',p[~near_],z[~near_]-.15,hw[~near_],yt[~near_],ang[~near_],cell(var[~near_]));i3=np.arange(len(p))[::3];n3=cards(O,'cw_pic2',p[i3],z[i3]-.15,hw[i3]*1.6,yt[i3],ang[i3],cell(var[i3]));say('beyond 2.2 km every third tree, wider:',n3);n2=cards(O,'cw_lod',p[near_],z[near_]-.1,hw[near_],yt[near_],ang[near_],cell(var[near_]));say('picture trees',int((~near_).sum()),'triangles',n1,'| full trees',int(near_.sum()))
    MOD=[light(41,0,.20,26,1.22),light(42,1,.20,26,1.22),light(43,2,.16,26,1.22),light(44,0,.08,28,1.2),light(45,2,.06,28,1.2),light(46,1,.10,28,1.2)];FUL=[light(51,0,.20,58,1.06),light(52,1,.20,58,1.06),light(53,2,.16,58,1.06),light(54,0,.10,60,1.06),light(55,2,.10,60,1.06),light(56,1,.12,60,1.06)];CF=[models()['conif'](6)];tr_=[];cut_=0
    for q in np.where(near_)[0]:
        w,l,asp_=CF[0] if con[q] else (FUL if DM[q]<24 and (edge[q] or not WD[q]) else MOD)[int(r.integers(3,6)) if edge[q] or not WD[q] else int(r.integers(0,3))];a=r.uniform(0,2*np.pi);ca,sa=np.cos(a),np.sin(a);M=np.array([[ca,0,sa],[0,1,0],[-sa,0,ca]]);s=rad[q]/asp_/1.12;sc=np.array([s,sy[q],s]);ob=np.array([p[q,0],z[q],-p[q,1]]);ws=np.array([h[q]*.62+2.5]*3);ws[1]=sc[1];O.add('cw_bark',(w[0]*ws)@M.T+ob,w[1]@M.T,w[2],w[3],at=p[q]);LV=l[0]*sc if l[4] is None else l[4]*sc+(l[0]-l[4])*min(s*1.12,sc[1]*.62);W_=LV@M.T+ob;ix=l[3]
        if min(DM[q],DI[q])<rad[q]*1.5+2:                                             # branches over a street are cut to 4.6 m, as on real roads
            c_=W_[ix].mean(1);lowp=W_[ix][:,:,1].min(1)<z[q]+5.4;g_=lowp&contains_xy(st_,c_[:,0],-c_[:,2])
            if g_.any(): gz=surf(np.column_stack([c_[g_,0],-c_[g_,2]]));g_[np.where(g_)[0]]=W_[ix][g_][:,:,1].min(1)<np.nan_to_num(gz,nan=z[q])+4.6;ix=ix[~g_];cut_+=int(g_.sum())
        O.add('cw_leaf',W_,l[1],l[2],ix,at=p[q]);tr_.append((*p[q],z[q],max(.12,.019*ws[0])))
    np.save(f'{OUTL}/trunks.npy',np.array(tr_));say('full trees done, low branches cut over streets',cut_,'| with twice the leaves, beside the roads',int((near_&(DM<24)&(edge|~WD)&~con).sum()))
    # undergrowth: along every wood edge within 900 m of a main road, and inside the woods beside the roads
    e1=wood&(de<3.1)&(dm<900)&Rm&~no;e2=wood&(de>=3.1)&((dm<45)|(di<16))&Rm&~no;a,c=np.where(e1);f=r.random(len(a))<np.where(dm[a,c]<150,.42,.26);a2,c2=np.where(e2);f2=r.random(len(a2))<.15;a,c=np.r_[a[f],a2[f2]],np.r_[c[f],c2[f2]];q=np.column_stack([W[0]+(c+.5)*2,W[2]+(a+.5)*2])+r.uniform(-1,1,(len(a),2));ok=~contains_xy(al,q[:,0],q[:,1])&~contains_xy(bl,q[:,0],q[:,1]);q=q[ok];d0=np.minimum(dm[a,c],di[a,c])[ok];zz=surf(q);g=np.isfinite(zz);q,zz,d0=q[g],zz[g],d0[g]
    v=r.choice([1,2,3,5,6,7,8,9,15],len(q));hh=np.clip(r.lognormal(.85,.35,len(q)),1.2,5.5)*np.clip(.45+d0/14,.45,1.);wd=np.minimum(hh*r.uniform(.55,.95,len(q)),shp.distance(shp.points(q),S['allr'])+.3);cu=cell(v);cu[:,3]=cu[:,1]+(cu[:,3]-cu[:,1])*np.where(np.isin(v,(6,15)),.62,.55);n3=cards(O,'cw_low',q,zz-.12-.05*hh,wd,hh*1.05,r.uniform(0,np.pi,len(q)),cu,two=1);say('undergrowth',len(q),'triangles',n3)
    # tree lines beyond the border, from the crop map
    import land_class as LCC
    dom=S['dom'].difference(S['B'].buffer(20));prepare(dom);g=44.;x0,y0,x1,y1=dom.bounds;X,Y=np.meshgrid(np.arange(x0,x1,g),np.arange(y0,y1,g));q=np.column_stack([X.ravel(),Y.ravel()])+r.uniform(-14,14,(X.size,2));lut=np.full(256,6,'u1');[lut.__setitem__(a_,v_) for a_,v_ in LCC.CDL.items()];cd=lut[LCC.crop_at(q)];im=(cd==1).reshape(X.shape);full=im&np.roll(im,1,0)&np.roll(im,-1,0)&np.roll(im,1,1)&np.roll(im,-1,1);town=(cd==5)&(r.random(len(cd))<.16);sel=(im&~full).ravel()|(full.ravel()&(r.random(len(q))<.45));sel=(sel|town)&contains_xy(dom,q[:,0],q[:,1]);wh=(np.where(town,1,0))[sel];q=q[sel];zz=bare(q)
    hh=np.where(wh==1,r.uniform(9,14,len(q)),r.uniform(16,24,len(q)));ww=np.where(wh==1,r.uniform(14,22,len(q)),r.uniform(30,38,len(q)));u=r.uniform(0,.45,len(q));row=r.integers(0,2,len(q));uv=np.column_stack([u,row*.5+.002,u+np.where(wh==1,.25,.52),row*.5+.498]);n4=cards(O,'cw_line',q,zz-1.5,ww,hh,r.uniform(0,np.pi,len(q)),uv,two=2);say('distant tree lines',len(q),'triangles',n4);O.save('woods')
if __name__=='__main__': main()
