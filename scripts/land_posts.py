"""Roadside of the countryside -> build/land/posts.pkl and build/land/solids.pkl (what a car can hit)
measured: utility poles and high-voltage towers (laser scan, OpenStreetMap), railway line and its bridges, signal junctions, road names. By rule: guard rails, signs, mailboxes, fences, reflector posts"""
from land_kit import *
from land_roads import at_line,LB
from PIL import ImageDraw,ImageFont
import collections
FN=lambda z:ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',max(6,int(z)))
def sign_sheet(names):
    """faces: the town's own, plus higher speed limits, route shields, street names and railway crossing signs -> picture, cells"""
    import signs as SG
    for v in('45','50','55'): SG.F['s'+v]=SG.F['s40']
    A=Image.new('RGB',(2048,4096),(150,154,156));U={};x=y=m=0;W_,K_,G_,B_,R_,Y_=(240,240,236),(24,24,24),(18,98,62),(20,60,130),(182,24,34),(247,196,30)
    def put(n,im,size,shape=None,low=2.1):
        nonlocal x,y,m
        w,h=im.size
        if x+w+6>2048: x=0;y+=m+6;m=0
        assert y+h<4096,n;b=Image.new('RGB',(w+4,h+4),im.getpixel((w//2,2)));A.paste(im,(x+2,y+2));U[n]=(((x+2.5)/2048,(y+2.5)/4096,(x+w+1.5)/2048,(y+h+1.5)/4096),size,shape,low);x+=w+6;m=max(m,h)
    for n in('stop','yield_','allway','s30','s35','s40','s45','s50','s55','rab','curve','curver','chevl','chevr','obj','lanel','stopah','keepr','owr','noentry'): f=SG.F[n];put(n,SG.face(n),f[:2],f[2],f[3])
    def shield(t,kind):
        im=Image.new('RGB',(400,400),K_);d=ImageDraw.Draw(im)
        if kind=='us': d.polygon([(200,370),(70,310),(40,220),(60,130),(35,80),(80,35),(130,60),(200,40),(270,60),(320,35),(365,80),(340,130),(360,220),(330,310)],fill=W_)
        else: d.ellipse((25,25,375,375),fill=W_)
        d.text((200,205),t,K_,FN(190 if len(t)<3 else 150),anchor='mm');return im.resize((170,170),Image.LANCZOS)
    for t,k in(('52','us'),('231','us'),('26','st')): put('r'+t,shield(t,k),(.61,.61))
    im=Image.new('RGB',(400,400),(150,154,156));d=ImageDraw.Draw(im);d.line((40,40,360,360),fill=W_,width=70);d.line((360,40,40,360),fill=W_,width=70)
    for t,g,c in(('RAIL',-45,(118,118)),('ROAD',-45,(284,284)),('CROSSING',45,(200,200))): q=Image.new('L',(300,60),0);ImageDraw.Draw(q).text((150,30),t,255,FN(44 if t!='CROSSING' else 40),anchor='mm');q=q.rotate(g,expand=True);im.paste(K_,(c[0]-q.size[0]//2,c[1]-q.size[1]//2),q)
    put('cross',im.resize((250,250),Image.LANCZOS),(1.22,1.22))
    im=Image.new('RGB',(400,400),Y_);d=ImageDraw.Draw(im);d.ellipse((14,14,386,386),outline=K_,width=10);d.line((85,85,315,315),fill=K_,width=26);d.line((315,85,85,315),fill=K_,width=26);d.text((95,200),'R',K_,FN(110),anchor='mm');d.text((305,200),'R',K_,FN(110),anchor='mm');th=np.linspace(0,2*np.pi,13)[:-1];put('rrahead',im.resize((200,200),Image.LANCZOS),(.91,.91),[(np.cos(t),np.sin(t)) for t in th])
    g=golf().get('sign')
    if g: im=Image.new('RGB',(480,220),(22,58,38));d=ImageDraw.Draw(im);d.rectangle((8,8,471,211),outline=(214,196,140),width=5);d.text((240,86),g['name'],(236,226,190),ImageFont.truetype('C:/Windows/Fonts/georgiab.ttf',54),anchor='mm');d.text((240,156),g['sub'],(236,226,190),ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',38),anchor='mm');put('golf',im,(2.4,1.1))
    for n in names:
        t=n.replace(' Road',' Rd').replace(' Street',' St').replace(' Drive',' Dr').replace(' Avenue',' Ave').replace(' Lane',' Ln').replace(' Boulevard',' Blvd').replace(' Court',' Ct').replace('North ','N ').replace('South ','S ').replace('West ','W ').replace('East ','E ');w=int(60+27*len(t));im=Image.new('RGB',(w*2,120),G_);d=ImageDraw.Draw(im);d.rectangle((4,4,w*2-5,115),outline=W_,width=4);d.text((w,60),t,W_,FN(72),anchor='mm');put('name '+n,im.resize((int(w*.62),37),Image.LANCZOS),(.0052*w,.23),None,2.35)
    return A,U
def lattice_tex():
    im=Image.new('RGBA',(256,1024),(0,0,0,0));d=ImageDraw.Draw(im);c=(142,146,146,255)
    for x in(5,250): d.line((x,0,x,1024),fill=c,width=11)
    for y in range(0,1024,128): d.line((0,y,256,y),fill=c,width=6);d.line((0,y,256,y+128),fill=c,width=6);d.line((256,y,0,y+128),fill=c,width=6)
    return im
def rail_tex(n=512):
    """track from above: 4.6 m wide, 4.6 m long, ballast, wooden sleepers"""
    r=np.random.default_rng(2);f=[x for x in os.listdir('data/cc0/Gravel041') if x.endswith('_Color.jpg')][0];g=np.asarray(Image.open(f'data/cc0/Gravel041/{f}').convert('RGB').resize((n,n))).astype('f4');g=g/g.mean((0,1))*np.array((122,116,108),'f4');im=Image.fromarray(g.clip(0,255).astype('u1'));d=ImageDraw.Draw(im);k=n/4.6
    for i in range(8): y=(i+.5)*n/8;c=tuple(int(v*(1+.12*r.normal())) for v in(84,70,58));d.rectangle((n/2-1.3*k,y-.115*k,n/2+1.3*k,y+.115*k),fill=c)
    for s in(-1,1): d.rectangle((n/2+s*.7175*k-.09*k,0,n/2+s*.7175*k+.09*k,n),fill=(96,78,64))
    return im
def concrete(): 
    f=[x for x in os.listdir('data/cc0/Concrete034') if x.endswith('_Color.jpg')][0];a=np.asarray(Image.open(f'data/cc0/Concrete034/{f}').convert('RGB').resize((512,512))).astype('f4');return Image.fromarray((a/a.mean((0,1))*np.array((172,167,156))).clip(0,255).astype('u1'))
class Side:
    def __init__(s):
        s.o=O=Out(384.);s.solid=[];s.cnt=collections.Counter();far=lambda f,**k:dict(mesh=dict(far=f,shadow=k.pop('shadow',True)),**k)
        m=lambda n,im,f,sh=True,**k:O.mat(n,O.tex(n+'.dds',im),mesh=dict(far=f,shadow=sh),**{**dict(ksAmbient=.40,ksDiffuse=.38),**k})
        m('po_wood',noise_tex((116,100,82),.12,seed=4),900.);m('po_steel',noise_tex((158,162,162),.04),900.,ksSpecular=.2,ksSpecularEXP=40.);m('po_wire',Image.new('RGB',(16,16),(34,34,36)),420.,False);m('po_rail',noise_tex((166,168,166),.07,seed=9),600.,ksSpecular=.25,ksSpecularEXP=30.);m('po_conc',concrete(),2500.);m('po_white',noise_tex((214,212,204),.05),350.);m('po_black',noise_tex((40,40,42),.05),700.);m('po_yellow',noise_tex((196,158,40),.03),900.);m('po_board',noise_tex((206,202,190),.08,seed=6),500.);m('po_track',rail_tex(),1500.,False);m('po_railtop',noise_tex((120,104,92),.1),500.,ksSpecular=.3,ksSpecularEXP=30.);m('po_red',noise_tex((170,34,30),.05),400.);m('po_far',noise_tex((158,162,162),.03),4000.)
        O.mat('po_lattice',O.tex('po_lattice.dds',lattice_tex()),shader='ksPerPixelAT',mk=dict(at=1),mesh=dict(far=6000.,shadow=False),ksAmbient=.42,ksDiffuse=.36,ksAlphaRef=.4)
        f=Image.new('RGB',(64,192),(30,31,30));d=ImageDraw.Draw(f)
        def face(lit):
            A=Image.new('RGB',(64,192),(30,31,30));d=ImageDraw.Draw(A)
            for i,(on,off) in enumerate((((255,60,44),(58,20,18)),((250,190,50),(60,46,16)),((70,240,150),(16,54,36)))): d.ellipse((11,9+i*60,53,51+i*60),fill=on if lit==i else off)
            return A
        for n,l in(('po_red3',0),('po_green3',2)): m(n,face(l),900.,False,ksAmbient=.85,ksDiffuse=.3)
    def box(s,p,y,r=.15,h=2.): s.solid.append((*map(float,p),float(y),float(r),float(h)))
    def post(s,p,h,r=.03,m='po_steel',hit=True):
        y=float(surf([p])[0])
        if not np.isfinite(y): return None
        b=np.array([p[0],y,-p[1]]);tube(s.o,m,b-[0,.25,0],b+[0,h,0],r,r,5,at=p)
        if hit: s.box(p,y,max(r,.05),h)
        return b
    def plate(s,U,n,c,f,mat='po_sign',back=True):
        """sign face, centre c in game coordinates, looking along f (east, north)"""
        uv,(w,h),sh,_=U[n];f=np.array([f[0],0,-f[1]],float);f/=np.linalg.norm(f);r=np.cross([0,1,0],f);u=np.array([0,1.,0]);pts=sh or [(-1,-1),(1,-1),(1,1),(-1,1)];V=np.array([c+r*a*w/2+u*b*h/2 for a,b in pts]);T=[[0,i,i+1] for i in range(1,len(pts)-1)];Uv=[[uv[0]+(a+1)/2*(uv[2]-uv[0]),uv[3]-(b+1)/2*(uv[3]-uv[1])] for a,b in pts]
        if np.cross(V[1]-V[0],V[2]-V[0])@f<0: T=[t[::-1] for t in T]
        s.o.add(mat,V+f*.02,np.tile(f,(len(V),1)),Uv,T,at=(c[0],-c[2]))
        if back: s.o.add('po_steel',V,np.tile(-f,(len(V),1)),Uv,[t[::-1] for t in T],at=(c[0],-c[2]))
def free(G,p,d,far=9.,st=.25):
    """from p along d to the first spot off every road"""
    for k in np.arange(0,far,st):
        q=np.asarray(p)+np.asarray(d)*k
        if not contains_xy(G,*q): return q
    return None
def wire_(O,p,q,sag,n=8,m='po_wire',w=.016):
    u=np.linspace(0,1,n+1)[:,None];P=np.array(p)*(1-u)+np.array(q)*u;P[:,1]-=4*sag*(u*(1-u))[:,0];d=np.array(q)-np.array(p);v=np.cross(d,[0,1,0]);v=v/np.linalg.norm(v)*w;V=[];T=[]
    for o in(v,np.array([0,w,0])): b=len(V)*(n+1);V+=[P-o,P+o];i=np.arange(n);T.append(np.vstack([np.column_stack([i,i+n+1,i+n+2]),np.column_stack([i,i+n+2,i+1]),np.column_stack([i,i+n+2,i+n+1]),np.column_stack([i,i+1,i+n+2])])+b)
    V=np.vstack(V);O.add(m,V,np.tile([0,1.,0],(len(V),1)),np.full((len(V),2),.5),np.vstack(T),at=((p[0]+q[0])/2,-(p[2]+q[2])/2))
def find_poles(A,big):
    """thin things 5.5-17 m tall standing free in the scan, in even rows beside a road"""
    P_=np.vstack([A[i]['P'] for i in big]);kd=cKDTree(P_);t,g=grid('top'),grid('ground');n=600;C=[]
    for y in range(0,NY,n):
        for x in range(0,NX,n):
            c=(W[0]+x+n/2,W[2]+y+n/2)
            if kd.query(c)[0]>n*.75+30: continue
            a=slice(max(y-6,0),y+n+6),slice(max(x-6,0),x+n+6);h=np.asarray(t[a])-np.asarray(g[a]);h=np.where((np.asarray(g[a])==0)|(h<0)|(h>60),0,h);hi=h>5.;L,k=LB(hi,np.ones((3,3)))
            if not k: continue
            sz=np.bincount(L.ravel());busy=GF(hi.astype('f4'),4.)
            from scipy.ndimage import find_objects
            for i,o in enumerate(find_objects(L),1):
                if sz[i]>9 or max(o[0].stop-o[0].start,o[1].stop-o[1].start)>5: continue
                j,ii=np.where(L[o]==i);cy,cx=j.mean()+o[0].start,ii.mean()+o[1].start
                if not(6<=cy<n+6 and 6<=cx<n+6) or busy[int(cy),int(cx)]>.10: continue
                H=float(h[o][L[o]==i].max())
                if 5.5<H<17: C.append((W[0]+a[1].start+cx+.5,W[2]+a[0].start+cy+.5,H,sz[i]))
    return np.array(C)
def main():
    rd=pickle.load(open(f'{D}/roads.pkl','rb'));S=pickle.load(open(f'{D}/shapes.pkl','rb'));ST_=pickle.load(open(f'{D}/stops.pkl','rb')) if os.path.exists(f'{D}/stops.pkl') else dict(stops=[],sig=np.zeros((0,2)));mainr=rd['main'];A=mainr+rd['side'];PO=S['P'];R=S['R'].buffer(-2);prepare(R);surf(np.zeros((1,2)));say('loaded');X=Side();O=X.o;cnt=X.cnt;r=np.random.default_rng(21);big=[i for i,q in enumerate(A) if q['group'] in('main','minor')];pave=unary_union(list(PO)).buffer(.35);prepare(pave);pub=unary_union([PO[i] for i in big]);prepare(pub);bl=unary_union([Polygon(geo(x)).buffer(1.) for x in osm() if x['type']=='way' and 'building' in x.get('tags',{}) and len(x['geometry'])>3]);prepare(bl)
    names=sorted({A[i]['name'] for i in big if A[i]['name'] and ';' not in A[i]['name']});AT,U=sign_sheet(names);O.mat('po_sign',O.tex('po_sign.dds',AT),mesh=dict(far=420.,shadow=False),ksAmbient=.45,ksDiffuse=.42);say('signs drawn',len(U))
    # ---- utility poles
    C=find_poles(A,big);line=[A[i] for i in big if A[i]['s'][-1]>120];used=np.zeros(len(C),bool);kC=cKDTree(C[:,:2]);rows=[]
    for q in sorted(line,key=lambda q:-q['s'][-1]):
        kd=cKDTree(q['P']);d,j=kd.query(C[:,:2],distance_upper_bound=float(q['h'].max()+22));ok=np.isfinite(d)&~used;ix=np.where(ok)[0]
        if len(ix)<3: continue
        off=((C[ix,:2]-q['P'][j[ix]])*q['n'][j[ix]]).sum(1);s_=q['s'][j[ix]]
        for sg in(-1,1):
            m=(off*sg>q['h'][j[ix]]*.9+.3);I=ix[m];o_,z=off[m],s_[m];od=np.argsort(z);I,o_,z=I[od],o_[od],z[od];left=list(range(len(I)))
            while len(left)>2:                                                     # longest even row on this side
                best=[]
                for a in left[:40]:
                    ch=[a];
                    for b_ in left:
                        if b_>ch[-1] and 24<z[b_]-z[ch[-1]]<118 and abs(o_[b_]-o_[ch[-1]])<1.6+.02*(z[b_]-z[ch[-1]]): ch.append(b_)
                    if len(ch)>len(best): best=ch
                if len(best)<4: break
                rows.append((q,sg,I[best]));used[I[best]]=True;left=[v for v in left if v not in best and not(z[best[0]]-20<z[v]<z[best[-1]]+20)]
    np_=0
    for q,sg,I in rows:
        P_=C[I];prev=None;gaps=np.linalg.norm(np.diff(P_[:,:2],axis=0),axis=1);typ=np.median(gaps[gaps<75]) if (gaps<75).any() else 55.;pts=[P_[0]]
        for a,b_,g in zip(P_[:-1],P_[1:],gaps):
            k=int(round(g/typ))
            for e in range(1,k): pts.append(a+(b_-a)*e/k)
            pts.append(b_)
        pts=np.array(pts);arms=2 if np.median(P_[:,2])>12.5 else 1
        for i,(x,y,H,_) in enumerate(pts):
            p=np.array([x,y])
            if not contains_xy(R,*p): prev=None;continue
            if contains_xy(pave,*p):
                p2=free(pave,p,(p-q['P'][cKDTree(q['P']).query(p)[1]])/max(np.linalg.norm(p-q['P'][cKDTree(q['P']).query(p)[1]]),.1),5.)
                if p2 is None: prev=None;continue
                p=p2
            z=float(surf([p])[0]);H=float(np.clip(H,8.,15.));ob=np.array([p[0],z,-p[1]]);a,b_=pts[max(i-1,0),:2],pts[min(i+1,len(pts)-1),:2];f=(b_-a)/max(np.linalg.norm(b_-a),1e-6);r3=np.array([f[1],0,f[0]]);tube(O,'po_wood',ob-[0,.3,0],ob+[0,H,0],.17,.11,7,at=p);X.box(p,z,.18,3.);tip=[]
            for k in range(arms):
                yb=H-.35-1.5*k;tube(O,'po_wood',ob+[0,yb,0]-r3*1.15,ob+[0,yb,0]+r3*1.15,.055,.055,4,at=p)
                for e in(-1.05,0,1.05): tube(O,'po_steel',ob+[0,yb+.04,0]+r3*e,ob+[0,yb+.20,0]+r3*e,.04,.03,4,at=p);tip.append(ob+[0,yb+.2,0]+r3*e)
            tip+=[ob+[0,H-3.0,0]+r3*-.15,ob+[0,H-3.6,0]+r3*-.15]
            if r.random()<.14: tube(O,'po_steel',ob+[0,H-2.4,0]+r3*.42,ob+[0,H-1.4,0]+r3*.42,.24,.24,8,at=p)
            if prev is not None and np.linalg.norm(prev[0]-tip[0])<130: [wire_(O,a_,b2,.35+.0002*np.linalg.norm(a_-b2)**2) for a_,b2 in zip(prev,tip)]
            prev=tip;np_+=1
    cnt['poles']=np_;say('thin tall things in the scan',len(C),'pole rows',len(rows),'poles',np_)
    # ---- high-voltage lines
    for x in osm():
        t=x.get('tags',{})
        if x['type']!='way' or t.get('power')!='line': continue
        g=np.asarray(geo(x));L=LineString(g)
        if not L.intersects(S['B'].buffer(1500)): continue
        kv=max(int(v) for v in str(t.get('voltage','138000')).split(';') if v.isdigit()) if t.get('voltage') else 138000;big_=kv>200000;prev=None
        for i,p in enumerate(g):
            if not S['B'].buffer(1500).contains(Point(*p)) or S['have'].contains(Point(*p)): prev=None;continue
            i_,j_=int(p[1]-W[2]),int(p[0]-W[0]);H=0.
            if 12<i_<NY-12 and 12<j_<NX-12: q=grid('top')[i_-10:i_+11,j_-10:j_+11]-grid('ground')[i_-10:i_+11,j_-10:j_+11];H=float(q[(q>0)&(q<80)].max()) if ((q>0)&(q<80)).any() else 0
            H=H if H>16 else (34. if big_ else 22.);z=float(bare([p])[0]);ob=np.array([p[0],z,-p[1]]);a,b_=g[max(i-1,0)],g[min(i+1,len(g)-1)];f=(b_-a)/max(np.linalg.norm(b_-a),1e-6);r3=np.array([f[1],0,f[0]]);f3=np.array([f[0],0,-f[1]]);tip=[]
            if contains_xy(pave,*p): prev=None;continue
            if big_:                                                               # lattice tower: body of four faces, three arms
                w0,w1=3.6,.9
                for u,v in((r3,f3),(-r3,f3),(f3,r3),(-f3,r3)):
                    for (h0,h1,a0,a1) in((0,H*.62,w0,w1),(H*.62,H,w1,w1*.8)):
                        V=np.array([ob+u*a0-v*a0+[0,h0,0],ob+u*a0+v*a0+[0,h0,0],ob+u*a1+v*a1+[0,h1,0],ob+u*a1-v*a1+[0,h1,0]]);n_=(h1-h0)/14.;O.add('po_lattice',np.vstack([V,V]),np.vstack([np.tile(u,(4,1)),np.tile(-u,(4,1))]),[[0,n_],[1,n_],[1,0],[0,0]]*2,[[0,1,2],[0,2,3],[4,6,5],[4,7,6]],at=p)
                for h_,l in((H*.66,7.5),(H*.80,6.3),(H*.94,5.2)):
                    for sg in(-1,1): tube(O,'po_far',ob+[0,h_,0]+r3*sg*w1*.8,ob+[0,h_+.1,0]+r3*sg*l,.32,.08,4,at=p);tip.append(ob+[0,h_-1.8,0]+r3*sg*l);tube(O,'po_far',ob+[0,h_,0]+r3*sg*l,ob+[0,h_-1.8,0]+r3*sg*l,.09,.09,4,at=p)
                X.box(p,z,3.6,6.)
            else:
                tube(O,'po_far' if H>19 else 'po_wood',ob-[0,.3,0],ob+[0,H,0],.34,.17,8,at=p);X.box(p,z,.36,4.)
                for k,(h_,l) in enumerate(((H-3.,2.4),(H-5.6,2.4),(H-8.2,2.4))): sg=1 if k%2 else -1;tube(O,'po_far',ob+[0,h_,0],ob+[0,h_+.35,0]+r3*sg*l,.08,.05,4,at=p);tip.append(ob+[0,h_-.5,0]+r3*sg*l)
            tip.append(ob+[0,H,0])
            if prev is not None and len(prev)==len(tip):
                for a_,b2 in zip(prev,tip): wire_(O,a_,b2,np.linalg.norm(a_-b2)**2*(.00011 if b2 is not tip[-1] else .00006),12,'po_hv',.035)
            prev=tip;cnt['towers']+=1
    O.mat('po_hv','po_wire.dds',mesh=dict(far=1500.,shadow=False),ksAmbient=.4,ksDiffuse=.3);say('towers',cnt['towers'])
    # ---- guard rails: where the ground beside a main road drops away, and before bridges
    def wbeam(c,n_,sg,ends=True):
        """steel beam along points c (map), n_ = outward direction"""
        z=surf(c)
        if not np.isfinite(z).all() or len(c)<3: return
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];h=np.full(len(c),.70)
        if ends: h=np.where(s<4,.25+.45*s/4,h);h=np.where(s[-1]-s<4,.25+.45*(s[-1]-s)/4,h)
        prof=((.0,-.155),(.055,-.08),(.0,0.),(.055,.08),(.0,.155));In=-n_;pr=[g3(c+In*(.10+a),z+h+b) for a,b in prof];nn=np.column_stack([In[:,0],np.zeros(len(c)),-In[:,1]])
        for a0 in range(0,len(c)-1,24):
            j=slice(a0,min(a0+25,len(c)))
            for u,v in zip(pr[:-1],pr[1:]): ribbon(O,'po_rail',u[j],v[j],s[j]/3.8,N=nn[j],two=True,at=c[j].mean(0))
        for q in np.arange(1,s[-1],1.905): p=np.array([np.interp(q,s,c[:,k]) for k in(0,1)]);y=float(np.interp(q,s,z));m=np.array([np.interp(q,s,n_[:,k]) for k in(0,1)]);boxy(O,'po_wood',np.array([p[0],y+.30,-p[1]])+[0,.02,0],m,.09,.075,.42,at=p)
        X.solid.append(('wall',np.asarray(c),z,.80));cnt['guard rail m']+=s[-1]
    def parapet(c,n_,z,h=.82,w=.32,low=1.5):
        """concrete barrier on a bridge edge with the side of the deck below"""
        o=c+n_*w;s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]/3.;N1=np.column_stack([-n_[:,0],np.zeros(len(c)),n_[:,1]]);ribbon(O,'po_conc',g3(c,z-.05),g3(c+n_*.06,z+h),s,0,.3,N=N1);ribbon(O,'po_conc',g3(c+n_*.06,z+h),g3(o,z+h),s,0,.12);ribbon(O,'po_conc',g3(o,z+h),g3(o,z-low),s,0,.8,N=-N1);X.solid.append(('wall',np.asarray(c),z,1.0));cnt['bridge side m']+=s[-1]*3
    def steel(c,n_,z):
        """low concrete curb with two dark steel rails on posts, as on the Lindberg Road bridge"""
        parapet(c,n_,z,.24,.34);m=c+n_*.17;g=np.r_[0,np.cumsum(np.linalg.norm(np.diff(m,axis=0),axis=1))];q=np.linspace(0,g[-1],max(2,int(g[-1]/2.4)+1));p=np.column_stack([np.interp(q,g,m[:,i]) for i in(0,1)]);y=np.interp(q,g,z)
        for a_,b2,u,v in zip(p[:-1],p[1:],y[:-1],y[1:]):
            for e in(.62,1.02): tube(O,'po_black',(a_[0],u+e,-a_[1]),(b2[0],v+e,-b2[1]),.055,.055,6,at=a_)
        for a_,u in zip(p,y): tube(O,'po_black',(a_[0],u+.2,-a_[1]),(a_[0],u+1.08,-a_[1]),.06,.05,4,at=a_)
    for i,q in enumerate(mainr):
        if q['ring']: continue
        P_,n_,h=q['P'],q['n'],q['h'];xo=unary_union([PO[j] for j in range(len(A)) if j!=i and A[j]['group'] in('main','minor','drive') and PO[j].distance(PO[i])<1.]).buffer(2.5);prepare(xo)
        for sg in(-1,1):
            if q['one'] and q['part']=='bypass' and sg<0 and q.get('paved_median') is not None:
                pm=np.interp(q['s'],np.linspace(0,q['s'][-1],len(q['paved_median'])),q['paved_median'].astype(float))>.3
            else: pm=np.zeros(len(P_),bool)
            c=P_+n_*sg*(h+.55)[:,None];ed=surf(P_+n_*sg*(h-.1)[:,None]);dr=np.nanmin([surf(P_+n_*sg*(h+d)[:,None]) for d in(3.,4.5,6.,8.)],axis=0);dr2=surf(P_+n_*sg*(h+3.5)[:,None]);need=((ed-dr>2.7)&(ed-dr2>.75));need=GF1(need.astype(float),3)>.35;br=np.zeros(len(P_),bool)
            for a,b_ in q.get('deck',[]): need[max(a-20,0):a]=True;need[b_+1:b_+21]=True;need[a:b_+1]=False
            for a,b_ in q['bridge']: br[max(a-1,0):b_+2]=True;need[max(a-18,0):b_+19]=True
            for a,b_ in q.get('deck',[]): pm[a:b_+1]=True
            ok=~contains_xy(xo,c[:,0],c[:,1])&contains_xy(R,c[:,0],c[:,1])&~pm;need&=ok
            e=np.where(np.diff(np.r_[0,need.astype(int),0]))[0].reshape(-1,2);g=[]
            for a,b_ in e:
                if g and a-g[-1][1]<14 and ok[g[-1][1]:a].all(): g[-1][1]=b_
                else: g.append([a,b_])
            for a,b_ in g:
                if (b_-a)*2<22 and not br[a:b_].any(): continue
                k=np.arange(a,b_);w=br[k]
                for u,v in np.where(np.diff(np.r_[0,(~w).astype(int),0]))[0].reshape(-1,2):
                    if v-u>4: wbeam(c[k[u:v]],n_[k[u:v]]*sg,sg)
                for u,v in np.where(np.diff(np.r_[0,w.astype(int),0]))[0].reshape(-1,2):
                    if v-u>2: j=k[u:v];cc=P_[j]+n_[j]*sg*(h[j]+.02)[:,None];z=surf(P_[j]+n_[j]*sg*(h[j]-.15)[:,None]);(steel if q['name']=='Lindberg Road' else parapet)(cc,n_[j]*sg,z)
    say('guard rails',{k:round(v) for k,v in cnt.items()})
    # ---- railway: track on its bank, decks over the roads, level crossings
    from shapely.ops import linemerge
    import land_check as LC
    from region import SOUTH
    sr=pickle.load(open('x/south/data/shapes.pkl','rb'))['road'];ST=LC.tris(['x/south/build/final/west_lafayette/west_lafayette.kn5'])[0];ST=np.vstack([t for t,_ in ST]);pub0=pub;pub=unary_union([pub,sr.buffer(0)]);prepare(pub);surf0=surf
    def surf_(p):
        z=surf0(p);o=~np.isfinite(z)
        if o.any():
            c=np.asarray(p,float)[o];q=ST[:,:,[0,2]].mean(1)*[1,-1];k=(q[:,0]>c[:,0].min()-25)&(q[:,0]<c[:,0].max()+25)&(q[:,1]>c[:,1].min()-25)&(q[:,1]<c[:,1].max()+25)
            if k.any(): z[o]=LC.drop(ST[k],c)[0]
        return z
    rl=[LineString(geo(x)) for x in osm() if x['type']=='way' and x.get('tags',{}).get('railway')=='rail' and x['tags'].get('service') is None];rl=linemerge(rl);tr=[]
    for L in getattr(rl,'geoms',[rl]):
        g=L.intersection(S['B'].buffer(700))
        for q in getattr(g,'geoms',[g]):
            if q.geom_type!='LineString' or q.length<60: continue
            s=np.arange(0,q.length,4.);c=np.array([q.interpolate(v).coords[0] for v in s]);c=np.column_stack([GF1(c[:,k],3,mode='nearest') for k in(0,1)]);t=np.gradient(c,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];n_=np.column_stack([t[:,1],-t[:,0]]);zb=np.median([bare(c+n_*v) for v in(-1.2,0,1.2)],0);top_=near('top',c);dk=contains_xy(pub.buffer(7),c[:,0],c[:,1]);sm_=GF1(zb,3,mode='nearest');gap=np.zeros(len(c),bool)
            for a,b_ in np.where(np.diff(np.r_[0,dk.astype(int),0]))[0].reshape(-1,2):
                a0,b0=max(a-5,0),min(b_+5,len(c)-1);zr=np.nanmin(np.r_[surf_(c[a:b_]),99.]);lv=(zb[a0]+zb[b0])/2
                if np.isfinite(zr) and lv-zr>4.: gap[max(a-1,0):b_+1]=True;kk=np.arange(a0,b0+1);zb[kk]=np.interp(kk,[a0,b0],[zb[a0],zb[b0]])
            zz=GF1(zb,4,mode='nearest')+.12;tr.append((c,t,n_,s,zz,gap))
            inS=contains_xy(S['have'].buffer(-1),c[:,0],c[:,1])&~gap
            for a in range(0,len(c)-1,16):
                j=np.arange(a,min(a+17,len(c)));p=c[j].mean(0);far_=not S['B'].contains(Point(*p))
                if inS[j].all() and False: continue
                sf=surf_(c[j]);over=contains_xy(pub,c[j,0],c[j,1])&~gap[j];zj=np.where(over&np.isfinite(sf),sf+.03,zz[j]);ribbon(O,'po_track',g3(c[j]-n_[j]*2.3,zj-.02),g3(c[j]+n_[j]*2.3,zj-.02),s[j]/4.6,at=p)
                for sg in(-1,1):
                    e=c[j]+n_[j]*sg*.7175;ribbon(O,'po_railtop',g3(e-n_[j]*.035,zj+.13*(~over)+.004),g3(e+n_[j]*.035,zj+.13*(~over)+.004),s[j],at=p)
                    if not far_: ribbon(O,'po_railtop',g3(e-n_[j]*sg*.04,zj+.13*(~over)),g3(e-n_[j]*sg*.04,zj-.03),s[j],N=np.column_stack([-n_[j,0]*sg,0*sf,n_[j,1]*sg]),at=p);ribbon(O,'po_track',g3(c[j]+n_[j]*sg*2.3,zj-.02),g3(c[j]+n_[j]*sg*3.1,zj-.75),s[j]/4.6,0,.2,at=p)
            for a,b_ in np.where(np.diff(np.r_[0,gap.astype(int),0]))[0].reshape(-1,2):          # steel plate girders on concrete abutments
                j=np.arange(max(a-1,0),min(b_+1,len(c)));z=zz[j];u=s[j]/3.
                for sg in(-1,1):
                    e=c[j]+n_[j]*sg*2.75;N1=np.column_stack([n_[j,0]*sg,0*z,-n_[j,1]*sg]);ribbon(O,'po_board',g3(e,z+.95),g3(e,z-1.15),u,0,.7,N=N1);ribbon(O,'po_board',g3(e-n_[j]*sg*.35,z+.95),g3(e-n_[j]*sg*.35,z-1.1),u,0,.7,N=-N1);ribbon(O,'po_board',g3(e-n_[j]*sg*.35,z+.95),g3(e,z+.95),u,0,.15)
                ribbon(O,'po_conc',g3(c[j]-n_[j]*2.75,z-1.12),g3(c[j]+n_[j]*2.75,z-1.12),u,N=(0,-1.,0));cl=z-1.15-surf_(c[j]);okc=contains_xy(pub,c[j,0],c[j,1]);cnt['railway bridges']+=1;print('   railway bridge at',c[j[len(j)//2]].round(),'length',round(s[j[-1]]-s[j[0]]),'clearance over the road %.1f m'%np.nanmin(np.where(okc,cl,99)))
                for k,sg in((j[0],1),(j[-1],-1)):
                    p=c[k];y=float(zz[k])-1.15;g_=float(surf_([p+t[k]*sg*3.])[0]);g_=g_ if np.isfinite(g_) else y-5;boxy(O,'po_conc',(p[0],(y+g_-.8)/2,-p[1]),t[k]*sg,.8,3.6,max((y-g_+.8)/2,.3),at=p)
                    if not contains_xy(pub,*p): X.solid.append(('wall',np.array([p-n_[k]*3.6,p+n_[k]*3.6]),np.array([g_,g_]),max(y-g_,1.)))
                q=np.arange(j[0]+2,j[-1]-1);med=[k for k in q if not Polygon([c[k]+t[k]*a_+n_[k]*b__ for a_,b__ in((-.9,-3.),(.9,-3.),(.9,3.),(-.9,3.))]).intersects(pub)];
                if med:                                                             # pier where a grass median allows it
                    k=med[len(med)//2];p=c[k];g_=float(surf_([p])[0]);y=float(zz[k])-1.15
                    if np.isfinite(g_) and y-g_>2: boxy(O,'po_conc',(p[0],(y+g_)/2,-p[1]),t[k],.5,2.6,(y-g_)/2,at=p);X.box(p,g_,1.2,4.)
            x_=contains_xy(unary_union([PO[i] for i in big]),c[:,0],c[:,1])&~gap                       # level crossings
            for a,b_ in np.where(np.diff(np.r_[0,x_.astype(int),0]))[0].reshape(-1,2):
                p=c[(a+b_)//2];i=min(big,key=lambda i:np.linalg.norm(A[i]['P']-p,axis=1).min());q=A[i];k=int(np.linalg.norm(q['P']-p,axis=1).argmin())
                if not contains_xy(R,*p): continue
                cnt['level crossings']+=1
                for sg in(-1,1):
                    kk=k-sg*3
                    if not 0<=kk<len(q['P']): continue
                    e=free(pave,q['P'][kk]+q['n'][kk]*sg*(q['h'][kk]+.6),q['n'][kk]*sg)
                    if e is None: continue
                    b0=X.post(e,4.4,.06);f=-q['t'][kk]*sg
                    if b0 is not None:
                        X.plate(U,'cross',b0+[0,3.7,0]+np.array([f[0],0,-f[1]])*.08,f);[tube(O,'po_red',b0+[0,2.65,0]+np.array([q['n'][kk][0],0,-q['n'][kk][1]])*w+np.array([f[0],0,-f[1]])*.02,b0+[0,2.65,0]+np.array([q['n'][kk][0],0,-q['n'][kk][1]])*w+np.array([f[0],0,-f[1]])*.14,.16,.16,8,at=e) for w in(-.38,.38)];tube(O,'po_steel',b0+[0,2.65,0]-np.array([q['n'][kk][0],0,-q['n'][kk][1]])*.4,b0+[0,2.65,0]+np.array([q['n'][kk][0],0,-q['n'][kk][1]])*.4,.04,.04,4,at=e)
                    kk=k-sg*60
                    if 0<=kk<len(q['P']):
                        e=free(pave,q['P'][kk]+q['n'][kk]*sg*(q['h'][kk]+1.2),q['n'][kk]*sg);b0=X.post(e,2.9) if e is not None else None
                        if b0 is not None: X.plate(U,'rrahead',b0+[0,2.45,0]-np.array([q['t'][kk][0],0,-q['t'][kk][1]])*sg*.05,-q['t'][kk]*sg)
    pub=pub0
    pickle.dump(tr,open(f'{D}/rail.pkl','wb'));say('railway',{k:round(v) for k,v in cnt.items() if 'rail' in k or 'cross' in k})
    # ---- signals: mast arms on the far right corner of every arm of a lit junction
    sig=ST_['sig'];cl=[]
    for p in sig:
        for c in cl:
            if np.linalg.norm(np.mean(c,0)-p)<55: c.append(p);break
        else: cl.append([p])
    for c in cl:
        m=np.mean(c,0);arms=[]
        for i in big:
            q=A[i];d=np.linalg.norm(q['P']-m,axis=1);k=int(d.argmin())
            if d[k]>34 or q['ring']: continue
            for sg in((1,) if q['one'] else (1,-1)):                                  # driving direction towards the junction
                k0=k
                while 0<=k0-sg<len(d) and d[k0]<30 and abs(k0-k)<30: k0-=sg
                if d[k0]<22: continue
                k1=k
                while 0<=k1+sg<len(d) and d[k1]<21 and abs(k1-k)<20: k1+=sg
                arms.append((q,sg,k0,k1,i))
        gr=0;ax=None;poles=[]
        def pole(e):
            """steel pole on a corner, shared when one stands there already"""
            for w in poles:
                if np.linalg.norm(w-e)<8: return w
            z=float(surf([e])[0]);ob=np.array([e[0],z,-e[1]]);tube(O,'po_steel',ob-[0,.3,0],ob+[0,8.6,0],.19,.13,8,at=e);X.box(e,z,.22,3.);poles.append(e);return e
        for q,sg,k0,k1,i in arms:
            t=q['t'][k0]*sg;n_=np.array([t[1],-t[0]]);ax=t if ax is None else ax;grn=abs(t@ax)>.7;h=q['h'][k0];lo=0.6 if not q['one'] else -h+1.5;lanes=max(1,min(4,int(round((h-lo)/3.6))));far_=m+t*max((q['P'][k1]-m)@t,14.)+n_*((q['P'][k0]-m)@n_);e=free(pave,far_+n_*(h+.8),n_,16.);w_=free(pave,far_-n_*(h+.8),-n_,42.,.5)
            if e is None or w_ is None or not contains_xy(R,*e) or not contains_xy(R,*w_): continue
            e,w_=pole(e),pole(w_);n3=np.array([n_[0],0,-n_[1]]);t3=np.array([t[0],0,-t[1]]);ze,zw=(float(surf([v])[0]) for v in(e,w_));pa,pb=np.array([e[0],ze+8.2,-e[1]]),np.array([w_[0],zw+8.2,-w_[1]]);sag=.035*np.linalg.norm(pa-pb);wire_(O,pa,pb,sag,12,'po_hv',.02);wire_(O,pa-[0,1.9,0],pb-[0,1.9,0],.2,12,'po_hv',.012);gr+=1;span=np.linalg.norm(pb-pa)
            for l in range(lanes):
                o=lo+1.8+l*3.6;c2=far_+n_*o;u=np.linalg.norm(c2-e)/max(np.linalg.norm(w_-e),1.);yw=pa[1]*(1-u)+pb[1]*u-4*sag*u*(1-u);g_=float(np.nan_to_num(surf([c2])[0],nan=ze));cc=np.array([*(e+(w_-e)*u),0.])[[0,2,1]]*[1,1,-1];top_=max(yw,g_+6.3);cc[1]=min(top_-.75,g_+5.9);tube(O,'po_steel',cc+[0,.54,0],[cc[0],yw,cc[2]],.02,.02,4,at=e);boxy(O,'po_black',cc,-t,.11,.18,.54,at=e);V=np.array([cc-t3*.115+n3*a*.155+np.array([0,b_*.47,0]) for a,b_ in((-1,-1),(1,-1),(1,1),(-1,1))]);T=[[0,1,2],[0,2,3]];T=T if np.cross(V[1]-V[0],V[2]-V[0])@(-t3)>0 else [a[::-1] for a in T];O.add('po_green3' if grn else 'po_red3',V,np.tile(-t3,(4,1)),[[0,1],[1,1],[1,0],[0,0]],T,at=e)
            cross_=[a for a in arms if abs(a[0]['t'][a[2]]@t)<.6 and 'name '+a[0]['name'] in U]
            if cross_: u=.12;c3=pa*(1-u)+pb*u;X.plate(U,'name '+cross_[0][0]['name'],c3-[0,4*sag*u*(1-u)+.35,0]-t3*.03,-t)
        cnt['signal junctions']+=gr>0;cnt['signal arms']+=gr
    # ---- stop signs with street names, speed limits, route signs, curves
    for p,t,h,lit,i in ST_['stops']:
        if lit: continue
        n_=np.array([t[1],-t[0]]);e=free(pave,p+n_*(h+.7)-t*1.,n_)
        if e is None or not contains_xy(R,*e): continue
        b0=X.post(e,3.05)
        if b0 is None: continue
        X.plate(U,'stop',b0+[0,2.45,0]-np.array([t[0],0,-t[1]])*.05,-t);q=A[i];j=min(range(len(mainr)),key=lambda j:PO[j].distance(Point(*p)));cnt['stop signs']+=1
        if 'name '+q['name'] in U: X.plate(U,'name '+q['name'],b0+[0,3.02,0],n_);X.plate(U,'name '+q['name'],b0+[0,3.02,0],-n_,back=False)
        if 'name '+mainr[j]['name'] in U: X.plate(U,'name '+mainr[j]['name'],b0+[0,3.27,0],-t);X.plate(U,'name '+mainr[j]['name'],b0+[0,3.27,0],t,back=False)
    def sign(q,k,sg,n,off=1.9,extra=()):
        if not 2<k<len(q['P'])-2: return
        t=q['t'][k]*sg;n_=np.array([t[1],-t[0]]);e=free(pave,q['P'][k]+n_*(q['h'][k]+off),n_,4.)
        if e is None or not contains_xy(R,*e) or contains_xy(bl,*e): return
        b0=X.post(e,U[n][3]+U[n][1][1]+.05)
        if b0 is None: return
        y=U[n][3]+U[n][1][1]/2;f3=np.array([t[0],0,-t[1]])*.05
        for a in(n,*extra): X.plate(U,a,b0+[0,y,0]-f3,-t);y+=U[a][1][1]+.04
        cnt['signs']+=1
    g=golf().get('sign')
    if g:                                                                              # name board at the golf course drive: that there is one is certain, its look is a guess
        c=np.array(g['at'],float);w=np.array([.93,.37]);w/=np.linalg.norm(w);y=float(surf([c])[0]);f_=np.array([-w[1],w[0]])
        for s_ in(-1.32,1.32): X.post(c+w*s_,2.)
        for s_ in(1,-1): X.plate(U,'golf',np.array([c[0],y+1.28,-c[1]])+np.array([f_[0],0,-f_[1]])*.07*s_,f_*s_)
        cnt['golf course sign']+=1
    for k,q in enumerate(golf().get('islands',[])):                                    # lamps of the car park: that they stand on the islands is seen, which islands is a guess
        g=Polygon(q)
        if not 18<g.area<40 or k%3: continue
        c=np.array(g.centroid.coords[0]);z=float(surf([c])[0])
        if not np.isfinite(z): continue
        b=np.array([c[0],z,-c[1]]);tube(O,'po_conc',b-[0,.3,0],b+[0,.75,0],.28,.28,8,at=c);tube(O,'po_steel',b+[0,.7,0],b+[0,10.6,0],.10,.07,6,at=c);X.box(c,z,.28,3.);cnt['car park lamps']+=1
        for s_ in(-1,1): tube(O,'po_steel',b+[0,10.5,0],b+[.95*s_,10.6,.35*s_],.04,.04,4,at=c);boxy(O,'po_black',b+[1.2*s_,10.6,.44*s_],(s_,0),.32,.18,.09,at=c)
    # speed limits: own list for the first roads, the map data for the rest
    lim={'bypass':'s50'};own={0:'s35',1:'s45',2:'s35',3:'s55',4:'s45',5:'s45',6:'s35',7:'s45',8:'s45',10:'s45',13:'s30',15:'s30',27:'s35',29:'s40',32:'s40',33:'s30',34:'s35',36:'s35',37:'s30'}
    def limit(q,k,sp):
        """speed limit of the map data at this spot"""
        v='s'+str(q['tags'][min(k,len(q['tags'])-1)].get('maxspeed','')).split(' ')[0];return v if v in('s30','s35','s40','s45','s50','s55') else sp
    for i,q in enumerate(mainr):
        if q['s'][-1]<300 or q['ring']: continue
        sp=lim['bypass'] if q['part']=='bypass' else own.get(i,'s45');nn=len(q['P'])
        for sg in((1,) if q['one'] else (1,-1)):
            for k in np.arange(130,nn-60,900)+(0 if sg>0 else 210): sign(q,int(k),sg,sp if i in own and q['part']!='bypass' else limit(q,int(k),sp),2.4 if q['part']=='bypass' else 1.9)
            rt=('r52','r231') if q['part']=='bypass' else ('r26',) if i==3 else ()
            if rt:
                for k in np.arange(260,nn-60,1300)+(0 if sg>0 else 330): sign(q,int(k),sg,rt[0],2.4,rt[1:])
            if q['part']!='bypass':                                                    # sharp bends: arrow sign before, chevrons in the bend
                a_=np.unwrap(np.arctan2(q['t'][:,1],q['t'][:,0]));kv=np.gradient(GF1(a_,5))/2.*sg;tight=abs(kv)>1/115.
                for a,b_ in np.where(np.diff(np.r_[0,tight.astype(int),0]))[0].reshape(-1,2):
                    if b_-a<8: continue
                    left=kv[a:b_].mean()>0;s0=(a-45 if sg>0 else b_+45);sign(q,s0,sg,'curve' if left else 'curver')
                    out=-1 if left else 1
                    for k in range(a+2,b_-1,14):
                        t=q['t'][k]*sg;n_=np.array([t[1],-t[0]]);e=free(pave,q['P'][k]+n_*(-out if False else (1 if left else -1))*(q['h'][k]+1.5),n_*(1 if left else -1),4.)
                        if e is None or not contains_xy(R,*e): continue
                        b0=X.post(e,1.85,hit=False)
                        if b0 is not None: X.plate(U,'chevl' if left else 'chevr',b0+[0,1.5,0]-np.array([t[0],0,-t[1]])*.05,-t);cnt['chevrons']+=1
    # reflector posts on the bypass
    for q in mainr:
        if q['part']!='bypass': continue
        for k in range(20,len(q['P'])-10,45):
            e=q['P'][k]+q['n'][k]*(q['h'][k]+.9)
            if contains_xy(pave,*e) or not contains_xy(R,*e): continue
            b0=X.post(e,1.15,.045,'po_white',hit=False);t=q['t'][k]
            if b0 is not None: boxy(O,'po_yellow',b0+[0,1.0,0]-np.array([t[0],0,-t[1]])*.05,-t,.012,.04,.075,at=e);cnt['reflector posts']+=1
    say('signs',{k:round(v) for k,v in cnt.items()})
    # ---- mailboxes at the drives of the country roads, sometimes two or three together
    MB=cKDTree(np.vstack([mainr[i]['P'] for i in(0,1,3,4,5,6,7,8,10)]));own_=np.concatenate([[i]*len(mainr[i]['P']) for i in(0,1,3,4,5,6,7,8,10)]);idx=np.concatenate([np.arange(len(mainr[i]['P'])) for i in(0,1,3,4,5,6,7,8,10)]);done=[]
    for i in range(len(mainr),len(A)):
        q=A[i]
        if q['group']!='drive': continue
        for en in(0,-1):
            d,j=MB.query(q['P'][en])
            if d>9: continue
            m=mainr[own_[j]];k=int(idx[j]);side=np.sign((q['P'][-1 if en==0 else 0]-m['P'][k])@m['n'][k]) or 1;sg=side;dirn=m['t'][k]*sg;p0=m['P'][k]+m['n'][k]*sg*(m['h'][k]+.55)+dirn*(q['h'][en]+3.2)
            if any(np.linalg.norm(p0-z)<9 for z in done) or own_[j]==10 and k<760: continue
            done.append(p0)
            for e in range(1+(r.random()<.22)+(r.random()<.08)):
                p=p0+dirn*.55*e
                if contains_xy(pave,*p) or not contains_xy(R,*p): continue
                b0=X.post(p,1.05,.05,'po_wood')
                if b0 is None: continue
                f=-m['n'][k]*sg;c=b0+[0,1.17,0];mt=['po_white','po_black','po_black','po_steel'][int(r.integers(4))];boxy(O,mt,c,f,.24,.09,.09,at=p);f3=np.array([f[0],0,-f[1]]);u=np.array([m['t'][k][0],0,-m['t'][k][1]]);tube(O,mt,c+[0,.09,0]-f3*.24,c+[0,.09,0]+f3*.24,.09,.09,8,at=p);boxy(O,'po_red',c+u*.105+[0,.12,0],f,.05,.008,.07,at=p);cnt['mailboxes']+=1
    # ---- fences: wire on wooden posts round pastures, white boards here and there
    from land_class import Paint
    from scipy.ndimage import label
    cls=np.load(f'{D}/cls.npy');mk=Paint((W[0],W[2],W[1],W[3]),2);country=[i for i in(0,1,3,4,5,6,7,8,10)]
    for i in country:
        q=mainr[i]
        for sg in(-1,1):
            o=q['h']+9.5;c=q['P']+q['n']*sg*o[:,None];d=q['P']+q['n']*sg*(o+9)[:,None];v=cls[np.clip(((d[:,1]-W[2])/2).astype(int),0,cls.shape[0]-1),np.clip(((d[:,0]-W[0])/2).astype(int),0,cls.shape[1]-1)]==13;v=GF1(v.astype(float),6)>.6;ok=v&~contains_xy(pave.buffer(1.2),c[:,0],c[:,1])&contains_xy(R,c[:,0],c[:,1])&~contains_xy(bl,c[:,0],c[:,1])
            for a,b_ in np.where(np.diff(np.r_[0,ok.astype(int),0]))[0].reshape(-1,2):
                if b_-a<20 or r.random()<.25: continue
                j=np.arange(a,b_);cc=np.column_stack([GF1(c[j,k],4,mode='nearest') for k in(0,1)]);z=surf(cc)
                if not np.isfinite(z).all(): continue
                s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(cc,axis=0),axis=1))];board=r.random()<.35;stp=2.6 if board else 3.8;hh=1.25;m='po_board' if board else 'po_wood';nv=np.column_stack([q['n'][j,0],0*z,-q['n'][j,1]])
                for u in np.arange(0,s[-1],stp): p=np.array([np.interp(u,s,cc[:,k]) for k in(0,1)]);y=np.interp(u,s,z);tube(O,m,(p[0],y-.2,-p[1]),(p[0],y+hh+.08,-p[1]),.065,.06,5,at=p)
                for y0 in((.35,.75,1.15) if board else (.3,.55,.8,1.05,1.25)):
                    w=.07 if board else .009
                    for a0 in range(0,len(j)-1,24): l=slice(a0,min(a0+25,len(j)));ribbon(O,m if board else 'po_wire',g3(cc[l],z[l]+y0-w),g3(cc[l],z[l]+y0+w),s[l]/2.,N=nv[l],two=True,at=cc[l].mean(0))
                X.solid.append(('wall',cc[::3],z[::3],1.2));cnt['fence m']+=s[-1]
    # street lamps on the two city-like pieces
    for i,(a,b_),st in((13,(5,315),23),(10,(10,480),25)):
        q=mainr[i]
        for k in range(a,min(b_,len(q['P'])-3),st):
            for sg in((-1,1) if (k//st)%2==0 else (1,)):
                e=free(pave,q['P'][k]+q['n'][k]*sg*(q['h'][k]+.9),q['n'][k]*sg,3.)
                if e is None or not contains_xy(R,*e): continue
                z=float(surf([e])[0]);ob=np.array([e[0],z,-e[1]]);d3=np.array([-q['n'][k][0]*sg,0,q['n'][k][1]*sg]);tube(O,'po_black',ob-[0,.2,0],ob+[0,8.6,0],.10,.06,8,at=e);tube(O,'po_black',ob+[0,8.6,0],ob+[0,9.,0]+d3*2.2,.04,.035,5,at=e);boxy(O,'po_black',ob+[0,9.,0]+d3*2.5,(d3[0],-d3[2]),.36,.13,.07,at=e);X.box(e,z,.12,3.);cnt['street lamps']+=1
    pickle.dump(X.solid,open(f'{OUTL}/solids.pkl','wb'));say({k:round(v) for k,v in cnt.items()},'solid things',len(X.solid));O.save('posts')
if __name__=='__main__': main()
