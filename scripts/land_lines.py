"""Paint of the new roads, laid on the finished surface: measured lines (land_marks.py), stop bars, turn arrows, gravel and dust along the edges -> build/land/lines.pkl"""
from land_kit import *
import land_over as OV
surf=OV.Over(surf)
from land_roads import at_line,poly
from land_roads import poly as r_poly
from land_mesh import old_height
DASH=(3.05,12.19);LIFT=.014
def inside(G,p): return contains_xy(G,p[:,0],p[:,1])
def smooth_line(s,o,st=1.5):
    q=np.arange(s[0],s[-1],st);return q,np.interp(q,s,o)
class Paint:
    def __init__(s,o): s.o=o;s.n=0.
    def line(s,p,m,w,keep=None,dash=None,s0=None):
        """stripe along points p (map), width w; keep = points allowed; dash = (paint, period)"""
        p=np.asarray(p,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
        if d[-1]<1: return
        t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;n=np.column_stack([t[:,1],-t[:,0]]);k=np.ones(len(p),bool) if keep is None else keep.copy()
        if dash:
            a=np.arange((-(s0 or 0.))%dash[1],d[-1]-dash[0],dash[1]);I=[(x,x+dash[0]) for x in a];I=[(a_,b_) for a_,b_ in I if np.interp((a_+b_)/2,d,k.astype(float))>.99]
        else:
            e=np.where(np.diff(np.r_[0,k.astype(int),0]))[0].reshape(-1,2);I=[]
            for a,b in e:
                if d[b-1]-d[a]<2.: continue
                c=np.arange(d[a],d[b-1],60.);c=np.r_[c,d[b-1]] if d[b-1]-c[-1]>5 else np.r_[c[:-1],d[b-1]] if len(c)>1 else np.array([d[a],d[b-1]]);I+=list(zip(c[:-1],c[1:]))
        for a,b in I:
            q=np.linspace(a,b,max(2,int(round((b-a)/1.5))+1));c=np.column_stack([np.interp(q,d,p[:,i]) for i in(0,1)]);v=np.column_stack([np.interp(q,d,n[:,i]) for i in(0,1)]);A,B=c-v*w/2,c+v*w/2;z=np.maximum(np.maximum(surf(A),surf(B)),surf(c)-.004)
            if not np.isfinite(z).all(): continue
            ribbon(s.o,m,g3(A,z+LIFT),g3(B,z+LIFT),q/2.,at=c.mean(0));s.n+=(b-a)*w
    def patch(s,m,P,T,uv=None):
        z=surf(P)
        if np.isfinite(z).all(): s.o.add(m,g3(P,z+LIFT+.002),np.tile([0,1.,0],(len(P),1)),P/2. if uv is None else uv,T)
def wear(c,seed):
    """road paint with small gaps where tyres have worn it off"""
    r=np.random.default_rng(seed);a=GF(r.normal(size=(256,256)),(5,1.5),mode='wrap');a/=a.std();b=GF(r.normal(size=(256,256)),1.,mode='wrap');b/=b.std();al=np.clip(235-90*np.clip(a*.6+b*.7-1.1,0,2),0,255);k=np.array(c)*(1+.05*b[...,None]);return Image.fromarray(np.dstack([k.clip(0,255),al]).astype('u1'),'RGBA')
def arrow_tex():
    """left / right / straight arrows as on US roads, 3 beside each other"""
    from PIL import ImageDraw
    im=Image.new('L',(768,512),0);d=ImageDraw.Draw(im)
    def head(x,y,dx,dy,s=52): nx,ny=-dy,dx;d.polygon([(x+dx*s*1.35,y+dy*s*1.35),(x+nx*s,y+ny*s),(x-nx*s,y-ny*s)],fill=255)
    d.line([(150,500),(150,250),(120,200),(95,185)],fill=255,width=30,joint='curve');head(95,185,-.95,-.3)
    d.line([(362,500),(362,250),(392,200),(417,185)],fill=255,width=30,joint='curve');head(417,185,.95,-.3)
    d.line([(640,500),(640,130)],fill=255,width=30);head(640,130,0,-1)
    a=np.asarray(im).astype(float);r=np.random.default_rng(3);g=GF(r.normal(size=a.shape),2.);a*=np.clip(1-.3*np.clip(g/g.std()-1,0,2),0,1);return Image.fromarray(np.dstack([np.full(a.shape,214.),np.full(a.shape,214.),np.full(a.shape,206.),a]).astype('u1'),'RGBA')
def main():
    rd=pickle.load(open(f'{D}/roads.pkl','rb'));ra=pickle.load(open(f'{D}/roads_a.pkl','rb'))['main'];E=pickle.load(open(f'{D}/edges.pkl','rb'));S=pickle.load(open(f'{D}/shapes.pkl','rb'));main,side=rd['main'],rd['side'];A=main+side;PO=S['P'];say('loaded');surf(np.zeros((1,2)))
    DS=pickle.load(open(f'{D}/dash.pkl','rb'));O=Out(384.);AT=dict(shader='ksPerPixelAT',mk=dict(at=1),ksAlphaRef=.35,mesh=dict(far=520.,shadow=False));cr=dict(AT,ksAmbient=.42,ksDiffuse=.42)
    O.mat('ln_white',O.tex('ln_white.dds',wear((206,206,198),1)),name='paint',**cr);O.mat('ln_yellow',O.tex('ln_yellow.dds',wear((206,158,52),2)),name='paint',**cr);O.mat('ln_arrow',O.tex('ln_arrow.dds',arrow_tex()),name='paint',**cr);P=Paint(O)
    from land_ground import edge_strip
    O.mat('ln_edge',O.tex('ln_edge.dds',edge_strip()),name='verge',**dict(cr,mesh=dict(far=260.,shadow=False)))
    big=[i for i,r in enumerate(A) if r['group'] in('main','minor')];T=STRtree([PO[i] for i in big]);pair=lambda i,j:i<len(main) and j<len(main) and A[i]['part']==A[j]['part']=='bypass' and A[i]['one'] and A[j]['one'] and A[i]['P'].shape and abs(A[i]['rank']-A[j]['rank'])<3
    def cross(i,grow=0.,only=None):
        """pavement of all other public roads that touch road i"""
        q=[big[j] for j in T.query(PO[i])];q=[j for j in q if j!=i and not pair(i,j) and (only is None or A[j]['group'] in only)];return unary_union([PO[j].buffer(grow) for j in q]) if q else Polygon()
    HP=json.load(open(f'{D}/hand.json')) if os.path.exists(f'{D}/hand.json') else {}       # centre lines and single lines read by eye off the photos
    bays=0;R=S['R'];prepare(R);km=dict(white=0.,yellow=0.)
    for k,r in enumerate(ra):
        e=E.get(k)
        if e is None or r['ring']: continue
        s=e['s'];L=e.get('L');X=cross(k,.3);Xb=cross(k,1.2,('main',));XM=cross(k,4.,('main',));[prepare(g) for g in(X,Xb,XM)];surf.on(main[k]);own=PO[k].buffer(-.06)
        if surf.r: sk=OV.strip(main[k],.3);own=own.union(sk.buffer(-.36)).buffer(.6).buffer(-.6);X,Xb,XM=[g.difference(sk.buffer(3.)) for g in(X,Xb,XM)]
        prepare(own);sm=lambda o,q=1.2:GF1(o,q,mode='nearest')
        def draw(o,m,w,dash=None,gap=Xb,sel=None):
            q,oo=smooth_line(s,o);p=at_line(r,q,oo);kp=inside(own,p)&~inside(gap,p)&inside(R,p)
            if sel is not None: kp&=np.interp(q,s,sel.astype(float))>.5
            P.line(p,m,w,kp,dash)
        if L is None:
            if r['one'] and k in(28,29):                                          # one lane with paved shoulders
                hh=np.interp(s,r['s'],r['h']);draw(-hh+1.0,'ln_yellow',.12);draw(np.maximum(hh-1.9,-hh+4.6),'ln_white',.12);continue
            if r['one'] and k in(30,31,34,36):                                    # town street between curbs: lanes counted from the right, the third one is a turn lane
                q=main[k]['two'];f=lambda v:np.interp(s,q['s'],q[v]);bl,br,fl,fr=f('bl'),f('br'),f('fl'),f('fr')
                if k!=31: draw((bl+br)/2,'ln_white',.12,DASH)
                draw(bl+.1,'ln_white',.12,sel=bl-fl>2.4);draw(br-.1,'ln_white',.12,sel=fr-br>2.4)
                if k==31: draw((bl+br)/2,'ln_white',.12,sel=s<62)
                continue
            if r['one'] and r['h'].max()<6 and k in(*range(14,26),44,45): oy,ow=e['l']*0-np.interp(s,r['s'],r['h'])+.35,np.interp(s,r['s'],r['h'])-.35;draw(oy,'ln_yellow',.12);draw(ow,'ln_white',.12)
            continue
        if 'd' in L:                                                              # bypass, one direction
            d,w,tg=L['d'],L['w'],r['tags'];ix=np.clip(np.searchsorted(r['s'],s),0,len(tg)-1);left=np.array([(tg[i].get('turn:lanes','|').split('|')[0]).startswith('left') for i in ix])
            if k in(11,26):                                                       # 3-4 lanes each way at the north end
                y=np.array(L['y'],float);w=np.array(w,float)
                for h_ in HP.get('hand',{}).get(str(k),[]):                          # edges read by eye: lines just inside them, a shoulder beside the concrete barrier
                    h_=np.array(h_,float);m=(s>=h_[0,0])&(s<=h_[-1,0]);b_=HP.get('barrier',{}).get('11') or [(1e9,0)];b_=np.array(b_,float)
                    if k==11: sh=(s>b_[0,0]+8)&(s<b_[-1,0]-4)
                    else: q_=at_line(r,s,0*s);c_=at_line(ra[11],b_[:,0],b_[:,1]);sh=np.array([LineString(c_).distance(Point(*v))<14 for v in q_])
                    y[m]=np.interp(s[m],h_[:,0],h_[:,1])+.45+1.6*GF1(sh.astype(float),4.)[m];w[m]=np.interp(s[m],h_[:,0],h_[:,2])-.4
                nl=np.maximum(np.round((w-y)/3.55),2);draw(y,'ln_yellow',.15);draw(w,'ln_white',.15);read=np.zeros(len(s),bool)
                for h_ in HP.get('hand',{}).get(str(k),[]): read|=(s>=h_[0][0])&(s<=h_[-1][0])
                draw(y-.28,'ln_yellow',.12,sel=~read)
                for j in range(1,int(nl.max())): draw(y+(w-y)/nl*j,'ln_white',.12,DASH,sel=nl>j)
                continue
            g=np.where(left)[0];lf=np.zeros(len(s))                                # 0 .. 1: the yellow line swings out over 45 m before the bay begins
            for a,b in np.where(np.diff(np.r_[0,left.astype(int),0]))[0].reshape(-1,2): lf[a:b]=1;t_=np.arange(1,16);j=a-t_;q=j>=0;lf[j[q]]=np.maximum(lf[j[q]],1-smooth(t_[q]/15.))
            draw(d-3.72-3.62*lf,'ln_yellow',.15);bay=lf>.97;draw(d-3.70,'ln_white',.15,sel=bay);draw(w,'ln_white',.15);rb=w-d>5.9;draw(d+3.70,'ln_white',.15,sel=rb)
            draw(d,'ln_white',.12,DASH);bars=[(-3.6-3.62*0,3.5)]
            for (sel,off,cell) in((bay,-5.5,0),(rb,5.5,1)):
                for a,b in np.where(np.diff(np.r_[0,sel.astype(int),0]))[0].reshape(-1,2):
                    q=s[a]+12.;end=s[min(b,len(s)-1)]
                    while q<end-6:
                        c=at_line(r,np.array([q]),np.interp([q],s,d+off))[0];t=at_line(r,np.array([q+1]),np.interp([q+1],s,d+off))[0]-c;t/=np.linalg.norm(t);n=np.array([t[1],-t[0]])
                        if not contains_xy(XM,*c) and contains_xy(own,*c): h=np.array([c-n*.75-t*1.2,c+n*.75-t*1.2,c+n*.75+t*1.2,c-n*.75+t*1.2]);P.patch('ln_arrow',h,[[0,1,2],[0,2,3]],[[cell/3+.03,1],[(cell+1)/3-.03,1],[(cell+1)/3-.03,0],[cell/3+.03,0]]);bays+=1
                        q+=28.
        else:
            y,a,b=L['y'],L['a'],L['w'];y2=y.copy()
            if k==10: y2=y+4.9*(1-smooth((s-780)/90))
            if k==15: y2=y+3.8*(1-smooth((s-930)/40))
            if k==13: y=np.interp(s,[0,60,122,160,215,330,360,400,440,480,550,600,640],[4.2,2.6,.9,1.2,.3,-.2,-.3,1.5,2,-.7,-.8,2.5,2.2]);y2=y
            if str(k) in HP.get('yellow',{}): q=np.array(HP['yellow'][str(k)],float);m=(s>=q[0,0])&(s<=q[-1,0]);y=np.array(y,float);y[m]=np.interp(s[m],*q.T);y=GF1(y,2.);y2=y
            if str(k) in HP.get('white',{}): q=np.array(HP['white'][str(k)],float);m=(s>=q[0,0])&(s<=q[-1,0]);a,b=np.array(a,float),np.array(b,float);a[m]=np.interp(s[m],q[:,0],q[:,1]);b[m]=np.interp(s[m],q[:,0],q[:,2]);a,b=GF1(a,2.),GF1(b,2.)
            wide=y2-y>1.;yq=GF1(L['q'][0],5.) if k!=13 else np.ones(len(s))
            kv=np.zeros(len(s));p=at_line(r,s,y);t=np.gradient(p,axis=0);a_=np.unwrap(np.arctan2(t[:,1],t[:,0]));kv=GF1(abs(np.gradient(GF1(a_,3)))/3.,8);z=np.interp(s,r['s'],r['z']);cv=np.gradient(np.gradient(GF1(z,8)))/9.;near_x=np.zeros(len(s),bool)
            if not XM.is_empty:
                Xf=XM.buffer(70);near_x=inside(Xf,p)
            solid=GF1(((kv>1/420.)|(cv<-.00042)|near_x|(k in(13,42))).astype(float),14)>.18        # no passing: bends, crests, junctions, River Road (double line on the photo)
            if k in DS and k!=42: solid=DS[k]|(GF1(near_x.astype(float),14)>.18)                                      # read from the photo (land_dash.py)
            draw(y-.10,'ln_yellow',.10,sel=solid|wide);draw(y+.10,'ln_yellow',.10,sel=solid&~wide,);draw(y+.10,'ln_yellow',.10,DASH,sel=wide);draw(y,'ln_yellow',.11,DASH,sel=~solid&~wide)
            if wide.any(): draw(y2+.10,'ln_yellow',.10,sel=wide);draw(y2-.10,'ln_yellow',.10,DASH,sel=wide)
            if k==13: draw(a+3.6,'ln_white',.11,DASH);draw(b-3.6,'ln_white',.11,DASH)
            elif k in(32,33,42): pass                                                # curbs, no edge lines
            else: draw(a,'ln_white',.11,gap=X);draw(b,'ln_white',.11,gap=X)
            for u,v,sg in((y,a,-1),(y2,b,1)):                                       # more than one lane on a side
                wd=(v-u)*sg;nl=np.round(wd/3.55)
                if k==13: continue
                for j in range(1,4):
                    f=nl>j
                    if f.sum()*3<25: continue
                    draw(u+sg*(wd-3.55*(nl-j)*0-0)*0+u*0+sg*3.45*j,'ln_white',.11,DASH,sel=GF1(f.astype(float),3)>.6)
    for k,L in HP.get('paint',{}).items():                                           # single lines read off the photo: colour, width, [(metres along, offset), ...]
        r=main[int(k)];surf.on(r)
        for m,w,q in L:
            q=np.array(q,float);n=max(3,int(np.hypot(*np.diff(q,axis=0).T).sum()/1.));u=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(q)),np.arange(len(q)));v=np.column_stack([np.interp(u,np.arange(len(q)),q[:,c]) for c in(0,1)]);P.line(at_line(ra[int(k)],v[:,0],v[:,1]),m,w,np.ones(n,bool),None)
    surf.on(None)
    say('lines',round(P.n),'m2 paint, arrows',bays)
    # stop bars: public side roads that end on a main road; at signals also on the main road
    sig=[ll([(x['lat'],x['lon'])])[0] for x in osm() if x['type']=='node' and x.get('tags',{}).get('highway')=='traffic_signals'];sig=np.array([p for p in sig if R.contains(Point(*p))]).reshape(-1,2);MU=unary_union([PO[i] for i in range(len(main))]);prepare(MU);stops=[];nb=0
    def bar(p,t,l,rr,w=.45):
        nonlocal nb
        n=np.array([t[1],-t[0]]);q=np.linspace(l+.25,rr-.25,max(2,int((rr-l)/1.5)+1));A_,B_=p+n*q[:,None],p+n*q[:,None]+t*w;z=np.maximum(surf(A_),surf(B_))
        if np.isfinite(z).all(): ribbon(O,'ln_white',g3(A_,z+LIFT+.003),g3(B_,z+LIFT+.003),q/2.);nb+=1
    for i in range(len(main),len(A)):
        r=A[i]
        if r['group']!='minor': continue
        for en in(0,-1):
            p=r['P'];m=inside(MU,p)
            if not m[en] and MU.distance(Point(*p[en]))>1.5: continue
            o=np.where(~m)[0]
            if len(o)<8: continue
            j=o[0] if en==0 else o[-1];j=j+2 if en==0 else j-2
            if not 0<=j<len(p) or not contains_xy(R,*p[j]): continue
            t=r['t'][j]*(-1 if en==0 else 1);h=r['h'][j];paved=r['hw'] in('primary','secondary','tertiary') or h>3.2;lit=len(sig) and np.linalg.norm(sig-p[j],axis=1).min()<38
            if paved: bar(p[j],t,0.,h)
            stops.append((p[j],t,h,bool(lit),i))
    for k in range(len(main)):                                                      # signals on the main roads: a bar in front of each junction
        r=main[k]
        if r['ring'] or not len(sig): continue
        kd=cKDTree(sig);X=cross(k,0.,('main','minor'))
        if X.is_empty: continue
        prepare(X);ins=inside(X,r['P'])&(kd.query(r['P'])[0]<48);e=np.where(np.diff(np.r_[0,ins.astype(int),0]))[0].reshape(-1,2)
        g=[]
        for a,b in e:
            if g and (a-g[-1][1])*2<22: g[-1][1]=b
            else: g.append([a,b])
        for a,b in g:
            for j,sg in(((max(a-3,0),1),) if r['one'] else ((max(a-3,0),1),(min(b+3,len(r['P'])-1),-1))):
                if j in(0,len(r['P'])-1) or not contains_xy(R,*r['P'][j]): continue
                ea=E.get(k);sj=np.interp(0,[0,1],[r['s'][j],0]);l,h=(0.,r['h'][j]-.5)
                if ea and ea.get('L'):
                    La=ea['L'];ia=int(np.linalg.norm(at_line(ra[k],ea['s'],ea['s']*0)-r['P'][j],axis=1).argmin());c0=(r['P'][j]-ra[k]['P'][int(np.linalg.norm(ra[k]['P']-r['P'][j],axis=1).argmin())])@r['n'][j]
                    if 'd' in La: lt=str(ra[k]['tags'][min(int(ea['s'][ia]/2),len(ra[k]['tags'])-1)].get('turn:lanes','')).startswith('left');l,h=La['d'][ia]-3.7-(3.6 if lt else 0)-c0,La['w'][ia]-c0
                    else: u=La['y'][ia]-c0;l,h=(u,La['w'][ia]-c0) if sg>0 else (-u,-(La['a'][ia]-c0))
                if h-l>2: bar(r['P'][j],r['t'][j]*sg,l,h,.55)
    pickle.dump(dict(stops=stops,sig=sig),open(f'{D}/stops.pkl','wb'));say('stop bars',nb,'side road ends',len(stops))
    # gravel, dust and grass creeping over the edge of the country roads
    allp=unary_union([PO[i] for i in big]);n=0
    for i in big:
        r=A[i];co=(i<len(main) and r['part']=='country' and i not in(13,)) or (r['group']=='minor' and r['hw'] in('unclassified','tertiary','secondary'))
        if not co or r['ring']: continue
        g=cross(i,.6);prepare(g);q=r['P'];u=r['s']/12.
        for sg in(-1,1):
            c=q+r['n']*(sg*r['h'])[:,None];ok=~inside(g,c)&inside(R,c)&~inside(S['allr'],c+r['n']*sg*.8)          # nothing where another road or lot goes on
            for a,b in np.where(np.diff(np.r_[0,ok.astype(int),0]))[0].reshape(-1,2):
                for a0 in range(a,b-2,40):
                    j=slice(a0,min(a0+41,b));aa=c[j]-r['n'][j]*sg*.42;bb=c[j]+r['n'][j]*sg*.95;za,zb,zc=surf(aa),surf(bb),surf(c[j])
                    if not(np.isfinite(za).all() and np.isfinite(zb).all()): continue
                    ribbon(O,'ln_edge',g3(aa,za+.010),g3(c[j],np.maximum(zc,(za+zb)/2-.02)+.016),u[j],0.,.31);ribbon(O,'ln_edge',g3(c[j],np.maximum(zc,(za+zb)/2-.02)+.016),g3(bb,zb+.024),u[j],.31,1.);n+=1
    # ---- paving seam where a new road starts at the end of an old one: hides the gutter that runs round the old end
    import shapely
    O.mat('ln_seam',O.tex('ln_seam.dds',noise_tex((96,93,88),.09,seed=21)),name='paint',mesh=dict(far=420.,shadow=False),ksAmbient=.385,ksDiffuse=.355,ksSpecular=.05,ksSpecularEXP=14.);H=old_height(rd['have']);hv=rd['have'];ns=0
    for i,r in enumerate(A):
        if r['group'] not in('main','minor') or PO[i].distance(hv)>1.5: continue
        g=shapely.line_merge(hv.boundary.intersection(r_poly(r)).intersection(S['allr'].buffer(.6)))
        for l in getattr(g,'geoms',[g]):
            if l.geom_type!='LineString' or l.length<2.5: continue
            q=np.linspace(0,l.length,int(l.length/.8)+2);c=np.array([l.interpolate(v).coords[0] for v in q]);t=np.gradient(c,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];nn=np.column_stack([t[:,1],-t[:,0]]);nn=GF1(nn,1.,axis=0,mode='nearest');nn/=np.linalg.norm(nn,axis=1)[:,None]
            if not hv.contains(Point(*(c[len(c)//2]+nn[len(c)//2]*.8))): nn=-nn
            w=.12*np.sin(q*1.7)+.05*np.sin(q*4.1);a=c+nn*(.95+.7*w)[:,None];b=c-nn*(.3+.5*w)[:,None];z=lambda p:np.fmax(np.nan_to_num(H(p),nan=-1e3),np.nan_to_num(surf(p),nan=-1e3));za,zc,zb=z(a),np.maximum(z(c),np.maximum(z(c+nn*.2),z(c-nn*.2))),z(b)
            if min(za.min(),zc.min(),zb.min())<-900: k=(za>-900)&(zc>-900)&(zb>-900);a,b,c,za,zb,zc,q=a[k],b[k],c[k],za[k],zb[k],zc[k],q[k]
            if len(q)<3: continue
            ribbon(O,'ln_seam',g3(a,za+.011),g3(c,zc+.013),q/.9,0.,1.05,two=True);ribbon(O,'ln_seam',g3(c,zc+.013),g3(b,zb+.011),q/.9,1.05,1.4,two=True);ns+=1
    say('paving seams',ns)
    for b in golf().get('stalls',[]):                                                  # car park of the golf course: bays as on the photo
        a_,b_=np.array(b['a'],float),np.array(b['b'],float)
        for i in range(b['n']+1): c=a_+(b_-a_)*i/b['n'];P.line(np.array([c,c+[0,-b['depth']]]),'ln_yellow',.10)
        if b.get('line'): P.line(np.array([a_,b_]),'ln_yellow',.10)
    isl_=unary_union([Polygon(q).buffer(0) for q in golf().get('islands',[])]).buffer(.22)                    # bay lines stop at the curbs of the islands
    for a_,b_ in golf().get('bays',[]):
        g_=LineString([a_,b_]).difference(isl_)
        for q_ in getattr(g_,'geoms',[g_]):
            if q_.length>.4: a_,b_=np.array(q_.coords[0]),np.array(q_.coords[-1]);P.line(np.linspace(a_,b_,max(2,int(np.hypot(b_[0]-a_[0],b_[1]-a_[1])/2)+1)),'ln_yellow',.10)
    # ---- curbs of the town streets and the car park: gutter, face and top in concrete on the raised edge of the ground (land_mesh.py)
    O.mat('ln_curb',O.tex('ln_curb.dds',noise_tex((151,148,140),.07,seed=31)),mesh=dict(far=520.,shadow=False),cell=192.,ksAmbient=.40,ksDiffuse=.37,ksSpecular=.03,ksSpecularEXP=12.);ar=S['allr'];prepare(ar);kc=0.
    for c,f in S.get('curb') or []:
        v=np.roll(c,-1,0)-np.roll(c,1,0);v/=np.linalg.norm(v,axis=1)[:,None]+1e-9;n_=np.column_stack([v[:,1],-v[:,0]]);w_=inside(ar,c+n_*.16);n_[w_]*=-1;f=f&~inside(ar,c+n_*.16)&inside(R,c)
        if f.all(): c,n_,f=[np.concatenate([x,x[:1]]) for x in(c,n_,f)]
        elif f.any(): k=int(np.where(~f)[0][0]);c,n_,f=np.roll(c,-k,0),np.roll(n_,-k,0),np.roll(f,-k)
        else: continue
        for a,b in np.where(np.diff(np.r_[0,f.astype(int),0]))[0].reshape(-1,2):
            for a0 in range(a,b-1,30):
                j=slice(a0,min(a0+31,b));p,q=c[j],n_[j]
                if len(p)<2: continue
                zi,ze,zt=surf(p-q*.30),surf(p-q*.01),surf(p+q*.165)
                if not(np.isfinite(zi).all() and np.isfinite(ze).all() and np.isfinite(zt).all()): continue
                zt=np.maximum(zt,ze)+.012;u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]/1.5;A_,B_,C_,D_,E_=g3(p-q*.30,zi+.008),g3(p,ze+.010),g3(p+q*.035,zt),g3(p+q*.175,zt),g3(p+q*.20,zt-.10);fc=np.column_stack([-q[:,0],np.full(len(p),.25),q[:,1]]);fc/=np.linalg.norm(fc,axis=1)[:,None];m_=p.mean(0);kc+=u[-1]*1.5
                ribbon(O,'ln_curb',A_,B_,u,0.,.2,at=m_);ribbon(O,'ln_curb',B_,C_,u,.2,.3,N=fc,at=m_);ribbon(O,'ln_curb',C_,D_,u,.3,.4,at=m_);ribbon(O,'ln_curb',D_,E_,u,.4,.47,N=-fc*[1,-1,1],at=m_)
    say('curbs %.1f km'%(kc/1e3))
    say('edge pieces',n);O.save('lines')
if __name__=='__main__': main()
