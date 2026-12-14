"""Traffic signs and signals: draws the US sign faces and works out where each one stands.
Places come from the sign positions Mapillary has mapped from its street photos (CC BY-SA 4.0); the faces are drawn here from scratch."""
from common import *
import sys;sys.path.insert(0,'scripts')
import edges as ED
from PIL import Image,ImageDraw,ImageFont
from shapely.geometry import LineString,Point
FT=lambda z:ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',max(6,int(z)))
W_,K_,R_,Y_,G_,FY=(240,240,236),(24,24,24),(182,24,34),(247,196,30),(20,104,66),(206,222,40)
OCT=[(math.cos(math.radians(22.5+45*i))*1.082,math.sin(math.radians(22.5+45*i))*1.082) for i in range(8)];DIA=[(0,-1),(1,0),(0,1),(-1,0)];TRI=[(0,-1),(1,1),(-1,1)];PEN=[(-1,-1),(1,-1),(1,0),(0,1),(-1,0)]
# name: (width m, height m, outline or None for a rectangle, mounting height of the lower edge)
F=dict(stop=(.76,.76,OCT,2.1),yield_=(.91,.80,TRI,2.1),allway=(.46,.15,None,1.95),s20=(.61,.76,None,2.1),s25=(.61,.76,None,2.1),s30=(.61,.76,None,2.1),s35=(.61,.76,None,2.1),s40=(.61,.76,None,2.1),left=(.76,.91,None,2.1),right=(.76,.91,None,2.1),ahead=(.76,.91,None,2.1),noentry=(.76,.76,None,2.1),owr=(.91,.30,None,2.1),owl=(.91,.30,None,2.1),keepr=(.61,.76,None,1.5),keepl=(.61,.76,None,1.5),noleft=(.61,.61,None,2.1),noright=(.61,.61,None,2.1),nouturn=(.61,.61,None,2.1),nopark=(.30,.46,None,2.1),noturn=(.61,.76,None,2.1),ped=(.76,.76,DIA,2.1),school=(.76,.76,PEN,2.1),rab=(.76,.76,DIA,2.1),circ=(.76,.76,None,2.1),chevl=(.46,.61,None,1.2),chevr=(.46,.61,None,1.2),obj=(.30,.91,None,.6),lanes=(.91,.76,None,2.1),yped=(.91,.91,None,2.1),stopah=(.76,.76,DIA,2.1),play=(.76,.76,DIA,2.1),curve=(.76,.76,DIA,2.1),curver=(.76,.76,DIA,2.1),lanel=(.76,.76,DIA,2.1),noheavy=(.61,.61,None,2.1))
KEY=[('regulatory--stop--','stop'),('regulatory--yield--','yield_'),('regulatory--all-way','allway'),('speed-limit-20--g3','s20'),('regulatory--maximum-speed-limit-25','s25'),('speed-limit-30','s30'),('speed-limit-35','s35'),('speed-limit-40','s40'),('regulatory--turn-left--','left'),('regulatory--turn-right--','right'),('regulatory--go-straight--','ahead'),('regulatory--no-entry','noentry'),('regulatory--one-way-right','owr'),('regulatory--one-way-left','owl'),('regulatory--one-way-straight','owr'),('keep-right','keepr'),('keep-left','keepl'),('regulatory--no-left-turn','noleft'),('regulatory--no-right-turn','noright'),('regulatory--no-u-turn','nouturn'),('regulatory--no-parking','nopark'),('no-turn-on-red','noturn'),('warning--pedestrians-crossing','ped'),('warning--school-zone','school'),('warning--roundabout','rab'),('circular-intersection','circ'),('chevron-left','chevl'),('chevron-right','chevr'),('obstacle-delineator','obj'),('regulatory--lane-control','lanes'),('dual-lanes-turn-left-or-straight','lanes'),('yield-or-stop-for-ped','yped'),('warning--stop-ahead','stopah'),('warning--playground','play'),('curve-first-left','curve'),('warning--curve-left','curve'),('road-narrows','lanel'),('no-heavy-goods','noheavy')]
def arrow(d,pts,w,c):
    """thick line ending in an arrow head"""
    d.line(pts,fill=c,width=int(w),joint='curve');a,b=np.array(pts[-2],float),np.array(pts[-1],float);u=(b-a)/np.linalg.norm(b-a);n=np.array([-u[1],u[0]]);d.polygon([tuple(b+u*w*1.5),tuple(b+n*w*1.35-u*w*.4),tuple(b-n*w*1.35-u*w*.4)],fill=c)
def ban(d,w,h,y=.5,r=.40):
    m=min(w,h);c=(w/2,h*y);r*=m;d.ellipse((c[0]-r,c[1]-r,c[0]+r,c[1]+r),outline=R_,width=int(m*.075));q=r*.70;d.line((c[0]-q,c[1]-q,c[0]+q,c[1]+q),fill=R_,width=int(m*.075))
def man(d,x,y,s,c):
    """walking figure, s = height"""
    d.ellipse((x-s*.08,y-s*.5,x+s*.08,y-s*.34),fill=c);d.line((x,y-s*.3,x-s*.02,y+s*.08),fill=c,width=int(s*.15));d.line((x-s*.02,y+s*.05,x+s*.15,y+s*.28,x+s*.17,y+s*.5),fill=c,width=int(s*.09));d.line((x-s*.02,y+s*.05,x-s*.10,y+s*.28,x-s*.22,y+s*.48),fill=c,width=int(s*.09));d.line((x,y-s*.25,x+s*.16,y-s*.06,x+s*.24,y-s*.1),fill=c,width=int(s*.07));d.line((x,y-s*.25,x-s*.14,y-s*.06,x-s*.2,y+s*.04),fill=c,width=int(s*.07))
def face(n,k=560):
    """one sign face, drawn large and shrunk for smooth edges"""
    w0,h0,sh,_=F[n];w,h=int(w0*k),int(h0*k);bg=W_
    if n in('ped','rab','stopah','play','curve','curver','lanel','chevl','chevr','obj'): bg=Y_
    if n in('ped','school','play'): bg=FY
    if n in('stop','yield_','allway','noentry'): bg=R_ if n!='noentry' else W_
    if n in('owr','owl'): bg=K_
    im=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(im);P=lambda *q:[(x*w,y*h) for x,y in q];T=lambda x,y,s,z,c=K_:d.text((x*w,y*h),s,c,FT(z*h),anchor='mm')
    def rim(c=K_):
        if sh: 
            for r in(.93,): q=[((x*r+1)/2*w,(1-y*r)/2*h) for x,y in sh];d.line(q+q[:2],fill=c,width=int(w*.02),joint='curve')
        else: d.rounded_rectangle((w*.03,w*.03,w-w*.03,h-w*.03),int(w*.05),outline=c,width=max(2,int(w*.02)))
    if n=='stop': T(.5,.5,'STOP',.31,W_);q=[((x*.95+1)/2*w,(1-y*.95)/2*h) for x,y in sh];d.line(q+q[:2],fill=W_,width=int(w*.025))
    elif n=='yield_':
        q=[((x*f+1)/2*w,h*.30+(v-.30)*h*f) for f in(.60,) for x,v in((0,1),(1,0),(-1,0))];d.polygon(q,fill=W_);T(.5,.24,'YIELD',.13,R_)
    elif n=='allway': T(.5,.5,'ALL WAY',.62,W_)
    elif n[0]=='s' and n[1:].isdigit(): rim();T(.5,.16,'SPEED',.155);T(.5,.33,'LIMIT',.155);T(.5,.68,n[1:],.48)
    elif n in('left','right'):
        rim();s=-1 if n=='left' else 1;arrow(d,P((.5-s*.1,.62),(.5-s*.1,.30),(.5+s*.16,.30)),w*.11,K_);T(.5,.82,'ONLY',.2)
    elif n=='ahead': rim();arrow(d,P((.5,.62),(.5,.24)),w*.11,K_);T(.5,.82,'ONLY',.2)
    elif n=='noentry': d.ellipse((w*.05,h*.05,w*.95,h*.95),fill=R_);d.rectangle((w*.2,h*.43,w*.8,h*.57),fill=W_);T(.5,.27,'DO NOT',.13,W_);T(.5,.73,'ENTER',.13,W_)
    elif n in('owr','owl'):
        s=1 if n=='owr' else -1;q=[(.5+s*x,y) for x,y in((-.44,.28),(.25,.28),(.25,.12),(.46,.5),(.25,.88),(.25,.72),(-.44,.72))];d.polygon(P(*q),fill=W_);T(.5-s*.06,.5,'ONE WAY',.34)
    elif n in('keepr','keepl'): rim();s=1 if n=='keepr' else -1;d.ellipse((w*(.5-s*.14)-w*.09,h*.60,w*(.5-s*.14)+w*.09,h*.82),fill=K_);arrow(d,P((.5-s*.14,.16),(.5-s*.14,.30),(.5+s*.2,.52),(.5+s*.2,.72)),w*.09,K_)
    elif n in('noleft','noright'): s=-1 if n=='noleft' else 1;rim();arrow(d,P((.5-s*.1,.74),(.5-s*.1,.42),(.5+s*.12,.42)),w*.1,K_);ban(d,w,h)
    elif n=='nouturn': rim();arrow(d,P((.62,.74),(.62,.40),(.56,.32),(.46,.32),(.40,.40),(.40,.56)),w*.08,K_);ban(d,w,h)
    elif n=='noheavy': rim();d.rectangle((w*.24,h*.38,w*.58,h*.6),fill=K_);d.rectangle((w*.6,h*.46,w*.74,h*.6),fill=K_);[d.ellipse((w*x-w*.045,h*.57,w*x+w*.045,h*.66),fill=K_) for x in(.32,.46,.67)];ban(d,w,h)
    elif n=='nopark': rim(R_);T(.5,.32,'P',.36);ban(d,w,h,.32,.36);T(.5,.68,'NO',.12,R_);T(.5,.82,'PARKING',.10,R_)
    elif n=='noturn': rim();[T(.5,.17+.2*i,s,.17) for i,s in enumerate(('NO','TURN','ON','RED'))]
    elif n=='ped': rim();man(d,w*.5,h*.5,h*.5,K_)
    elif n=='school': rim();man(d,w*.40,h*.52,h*.48,K_);man(d,w*.62,h*.56,h*.40,K_)
    elif n=='play': rim();man(d,w*.5,h*.5,h*.42,K_);d.ellipse((w*.64,h*.6,w*.71,h*.67),fill=K_)
    elif n=='rab':
        rim()
        for a in(90,210,330): t=np.radians(np.linspace(a,a+78,9));arrow(d,[(w*.5+w*.19*math.cos(x),h*.5-h*.19*math.sin(x)) for x in t],w*.055,K_)
    elif n=='circ':
        rim()
        for a in(90,210,330): t=np.radians(np.linspace(a,a+72,9));arrow(d,[(w*.5+w*.29*math.cos(x),h*.5-h*.29*math.sin(x)) for x in t],w*.10,K_)
    elif n in('chevl','chevr'): s=-1 if n=='chevl' else 1;d.polygon(P(*[(.5+s*x,y) for x,y in((-.36,.06),(0,.06),(.4,.5),(0,.94),(-.36,.94),(.04,.5))]),fill=K_)
    elif n=='obj': [d.polygon([(0,y),(w,y+w),(w,y+w*1.55),(0,y+w*.55)],fill=K_) for y in np.arange(-w*2,h,w*1.1)]
    elif n=='lanes': rim();d.line(P((.5,.1),(.5,.9)),fill=K_,width=int(w*.015));arrow(d,P((.32,.78),(.32,.35),(.18,.35)),w*.065,K_);arrow(d,P((.74,.78),(.74,.25)),w*.065,K_)
    elif n=='yped': rim();arrow(d,P((.25,.12),(.25,.28)),w*.05,K_);d.polygon(P((.32,.1),(.76,.1),(.54,.42)),fill=R_);d.polygon(P((.43,.155),(.65,.155),(.54,.32)),fill=W_);T(.5,.56,'YIELD TO',.12);T(.5,.82,'PEDESTRIANS',.10)
    elif n=='stopah': rim();arrow(d,P((.5,.40),(.5,.26)),w*.06,K_);d.polygon([(w*(.5+x*.17),h*(.62+y*.17)) for x,y in OCT],fill=R_)
    elif n in('curve','curver'): rim();arrow(d,P((.60,.74),(.60,.60),(.42,.46),(.42,.30)),w*.075,K_)
    elif n=='lanel': rim();d.line(P((.38,.76),(.38,.26)),fill=K_,width=int(w*.05));d.line(P((.66,.76),(.66,.58),(.56,.42),(.56,.26)),fill=K_,width=int(w*.05),joint='curve')
    return im.resize((int(w0*280),int(h0*280)),Image.LANCZOS)
def atlas(N=2048):
    A=Image.new('RGB',(N,1024),(150,154,156));x=y=m=0;U={}
    for n in sorted(F,key=lambda n:-F[n][1]):
        im=face(n);w,h=im.size
        if x+w+6>N: x=0;y+=m+6;m=0
        assert y+h<=1024;b=Image.new('RGB',(w+4,h+4),im.getpixel((w//2,2)));A.paste(im,(x+2,y+2));U[n]=((x+2.5)/N,(y+2.5)/1024,(x+w+1.5)/N,(y+h+1.5)/1024);x+=w+6;m=max(m,h)
    return A,U
def clusters(want,r=7.,ang=70.):
    """join repeat sightings of one sign: [(x,y,direction it faces, sightings)]"""
    d=[v for v in json.load(open('data/mapillary/signs.json')).values() if want(v['v'])];d.sort(key=lambda v:v['seen'],reverse=True);C=[]
    for v in d:
        a=math.radians(v['dir']);u=np.array([math.sin(a),math.cos(a)]);p=np.array([v['x'],v['y']])
        for c in C:
            m=c[1]/np.linalg.norm(c[1])
            if np.hypot(*(c[0]/c[2]-p))<r and m@u>math.cos(math.radians(ang)): c[0]+=p;c[1]+=u;c[2]+=1;break
        else: C.append([p.copy(),u.copy(),1])
    return [(c[0]/c[2],c[1]/np.linalg.norm(c[1]),c[2]) for c in C]
def wanted():
    """[(face name, position, direction the face looks, times seen)]"""
    o=[]
    for n in F:
        ks=[k for k,f in KEY if f==n]
        if ks: o+=[(n,p,u,c) for p,u,c in clusters(lambda v:any(k in v for k in ks) and not('ahead' in v and n in('left','right')) and not(v.startswith('complementary--max')))]
    return o
def snap(p,u,W,reach=16.,turn=45.):
    """closest street whose traffic looks at a sign facing u: (way, distance along, +1 with / -1 against the way's direction, travel direction, centre, right curb offset, left curb offset) in the traveller's frame"""
    best=None;t=-np.asarray(u)
    for w in W:
        l=LineString(w['g']);d=l.distance(Point(*p))
        if d>reach or not ED.has(w['id']): continue
        s=l.project(Point(*p));s=min(max(s,.5),l.length-.5);c,n=ED.along(w['g'],np.array([s]));c,n=c[0],n[0];f=np.array([n[1],-n[0]]);k=1 if f@t>0 else -1
        if k<0 and w['tags'].get('oneway')=='yes': continue
        if abs(f@t)<math.cos(math.radians(turn)): continue
        L,R=[float(np.ravel(q)[0]) for q in ED.lr(w['id'],np.array([s]))];a,b=(-R,L) if k>0 else (L,-R);cost=d+(6 if w['tags'].get('highway')=='service' else 0)+8*(1-abs(f@t))
        if best is None or cost<best[0]: best=(cost,w,s,k,f*k,c,a,b)
    return best and best[1:]
if __name__=='__main__':
    A,U=atlas();A.save('data/signs_atlas.png');w=wanted();import collections;print(len(w),collections.Counter(n for n,*_ in w))
