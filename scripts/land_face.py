"""Surfaces, window sheet and street fronts for the countryside buildings (used by land_houses.py).
Fronts come from data/expand/looks.json: tokens left to right as seen from the street, one row per floor."""
import numpy as np,tex as TX
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter as GF
SID=dict(white=(226,225,217),cream=(218,208,182),grey=(154,158,158),tan=(184,167,140),blue=(126,143,160),sage=(140,152,134),dkbrown=(92,76,64),dkblue=(66,84,106),dkgrey=(92,96,100),olive=(112,110,86),slate=(104,120,134),yellow=(222,204,146),teal=(74,140,152),brown=(126,102,82))
BRK=dict(red=(130,74,58),brown=(120,88,70),tan=(168,136,106),white=(206,200,190));ST=dict(tan=(176,160,134),grey=(146,144,140),white=(204,198,186))
ROOF=dict(char=(68,67,68),grey=(100,99,97),brown=(100,82,68),light=(142,140,135));MET=dict(white=(216,217,214),red=(132,46,40),green=(62,88,72),grey=(150,154,154))
WA=['sid_'+k for k in SID]+['board_tan','stucco'];WS=['brk_'+k for k in BRK]+['st_'+k for k in ST]+['half'];RB=['sh_'+k for k in ROOF]+['met_'+k for k in MET]+['sh_tan','met_blue','met_dark','sh_red']
BM=4.;PAD=.1875;USE=BM-2*PAD;UW=8.;RBM=8.;RUW=16.
def stone(c,n=512,seed=5):
    """laid stone, 4 m square: rows of uneven height, blocks of uneven length"""
    r=np.random.default_rng(seed);im=np.zeros((n,n,3));im[:]=(150,144,134);y=0
    while y<n:
        h=int(r.integers(18,44));h=h if n-y-h>16 else n-y;x=0
        while x<n:
            w=int(r.integers(30,110));w=w if n-x-w>24 else n-x;f=1+r.normal()*.12;im[y+1:y+h-2,x+1:x+w-2]=np.array(c)*f+r.normal(size=3)*5;im[y+1:y+4,x+1:x+w-2]*=1.09;im[y+h-5:y+h-2,x+1:x+w-2]*=.86;x+=w
        y+=h
    g=GF(r.normal(size=(n,n)),1.2,mode='wrap');return Image.fromarray((im*(1+.05*g/g.std())[...,None]).clip(0,255).astype('u1'))
def half(n=512):
    """light plaster between dark boards, 4 m square"""
    r=np.random.default_rng(6);a=np.zeros((n,n,3));a[:]=(214,204,182);g=GF(r.normal(size=(n,n)),2,mode='wrap');a*=(1+.03*g/g.std())[...,None]
    for x in range(0,n,128): a[:,x:x+18]=(74,58,46)
    a[n-16:]=(74,58,46);a[n//2-150:n//2-134]=(74,58,46);return Image.fromarray(a.clip(0,255).astype('u1'))
def lap(c,n=256,boards=12):
    """lap siding, 2 m square: straight boards with a shadow line, hardly any stain"""
    y=(np.arange(n)*boards/n)%1;sh=np.where(y>.86,.66,np.where(y<.08,1.05,1-.07*(1-y)))[:,None];r=np.random.default_rng(int(sum(c)));g=GF(r.normal(size=(n,n)),(20,60),mode='wrap');b=np.repeat(r.normal(size=(boards,1)),n//boards+1,0)[:n]*.008
    return Image.fromarray((np.array(c,float)*(sh*(1+.010*g/g.std()+b))[...,None]).clip(0,255).astype('u1'))
def pic1(n):
    """one surface: picture and how many metres it is wide at 128 px/m (walls) or 64 px/m (roofs)"""
    k,_,c=n.partition('_')
    if k=='sid': return lap(SID[c])
    if k=='brk': return TX.brick(BRK[c],n=512).resize((208,208),Image.LANCZOS)
    if k=='st': return stone(ST[c])
    if k=='half': return half()
    if k=='stucco': return TX.flat((206,196,176),n=512)
    if k=='board':                                                                                               # upright boards
        a=np.asarray(lap((178,156,124))).transpose(1,0,2);return Image.fromarray(a)
    if k=='sh': return TX.shingle(dict(ROOF,tan=(140,122,100),red=(120,62,52))[c],n=512).resize((256,256),Image.LANCZOS)
    return TX.metal(dict(MET,blue=(104,124,146),dark=(58,60,64))[c],n=128)
def sheet(names,rows):
    """surfaces above each other, 1024 x 512 pixels each; repeats sideways"""
    r=np.random.default_rng(3);A=np.zeros((512*rows,1024,3),'f4')
    for i,n in enumerate(names):
        t=np.asarray(pic1(n).convert('RGB')).astype('f4');q=np.tile(t,(512//t.shape[0]+1,1024//t.shape[1]+1,1))[:512]
        if 1024%t.shape[1]: j=np.linspace(0,round(1024/t.shape[1])*t.shape[1],1024,endpoint=False).astype(int)%q.shape[1];q=q[:,j]
        w=GF(r.normal(size=(512,1024)),(30,14),mode='wrap');w/=w.std();A[i*512:(i+1)*512]=q[:512,:1024]*(1+.013*w[...,None])
    return Image.fromarray(A.clip(0,255).astype('u1'))
COL=dict(white=(230,229,223),black=(34,34,36),dkgrey=(74,76,80),grey=(140,142,142),dkbrown=(66,50,40),brown=(112,82,60),tan=(182,162,132),cream=(216,206,180),red=(164,40,36),dkred=(104,34,32),orange=(214,108,38),yellow=(222,176,52),green=(58,112,62),dkgreen=(40,66,52),blue=(48,86,150),dkblue=(38,52,80),teal=(48,112,118),concrete=(158,155,148),stone=(196,186,166),dark=(74,76,80))
CL=list(COL)
def cell(r,k): return k/8+.002,r/8+.0015,(k+1)/8-.002,(r+1)/8-.0015
def ccell(c): i=CL.index(c if c in COL else 'grey');a,b,c_,d=cell(6+i//8,i%8);m,n=(a+c_)/2,(b+d)/2;return m-.01,n-.01,m+.01,n+.01
GAR=dict(white=(1,4),cream=(1,5),tan=(1,5),brown=(1,6),dkbrown=(5,1),dkgrey=(5,0),grey=(5,2),black=(5,0),green=(5,3));DOOR=dict(red=(2,0),white=(2,1),blue=(2,2),dkbrown=(2,3),brown=(2,3),black=(5,4),teal=(5,5),green=(5,6))
def more(A):
    """rows 4 to 7 of the window sheet: arched and tall windows, glass slider, wide pictures, more garage doors and doors, plain colours"""
    d=ImageDraw.Draw(A);c=256;W=(230,229,223);K=(52,54,58)
    def sq(k,r,col): d.rectangle((k*c,r*c,k*c+c-1,r*c+c-1),fill=col);return k*c,r*c
    x,y=sq(0,4,W);TX.glass(d,x+18,y+18,x+238,y+240);[d.rectangle((x+q-3,y+18,x+q+3,y+240),fill=W) for q in(91,165)];d.rectangle((x+18,y+84,x+238,y+90),fill=W)                                        # tall window with bars
    x,y=sq(1,4,K);TX.glass(d,x+20,y+12,x+236,y+244)                                                                # tall dark strip
    x,y=sq(2,4,W);TX.glass(d,x+14,y+12,x+122,y+246,(30,36,42),(100,116,132));TX.glass(d,x+134,y+12,x+242,y+246,curtain=.5)                   # glass slider
    x,y=sq(3,4,W);d.rectangle((x+58,y+10,x+198,y+255),fill=(120,44,36));[TX.glass(d,x+a,y+16,x+a+36,y+240) for a in(12,208)];TX.glass(d,x+76,y+26,x+180,y+110)                                       # front door between glass strips
    x,y=sq(4,4,W);[TX.glass(d,x+a,y+16,x+b,y+236,curtain=q) for a,b,q in((12,66,.4),(76,180,0),(190,244,.4))]             # picture window
    x,y=sq(5,4,K);[TX.glass(d,x+a,y+12,x+a+72,y+244) for a in(10,92,174)]                                          # wide dark window
    x,y=sq(6,4,W);[d.line((x+16,y+i,x+240,y+i),fill=(170,168,160),width=5) for i in range(18,244,14)]              # louvre in a gable
    x,y=sq(7,4,(44,46,50));[TX.glass(d,x+a,y+8,x+a+118,y+200,(26,32,38),(116,132,146)) for a in(6,132)];d.rectangle((x,y+206,x+255,y+255),fill=(58,60,64))                                          # shop glass in dark frames
    for k,col in enumerate(((78,82,86),(70,54,44),(142,144,142),(48,72,56))):
        x,y=sq(k,5,col);[(d.rectangle((x+8+i*61,y+8+j*62,x+60+i*61,y+60+j*62),outline=tuple(int(v*.72) for v in col),width=3)) for i in range(4) for j in range(4)];d.rectangle((x,y,x+255,y+5),fill=(40,40,40))
        if k in(0,2): [TX.glass(d,x+14+i*61,y+14,x+54+i*61,y+54) for i in range(4)]
    for k,col in((4,(34,34,36)),(5,(48,112,118)),(6,(58,104,66))):
        x,y=sq(k,5,W);a,b=x+26,x+230;d.rectangle((a,y+22,b,y+c),fill=col);q=tuple(int(v*.7) for v in col);[d.rectangle((a+16+i*102,y+118+j*70,a+88+i*102,y+170+j*70),outline=q,width=4) for i in(0,1) for j in(0,1)];TX.glass(d,a+18,y+38,b-18,y+104)
    x,y=sq(7,5,(200,198,190));TX.glass(d,x+10,y+10,x+245,y+245,(120,128,130),(210,216,216));[d.line((x+10,y+i,x+245,y+i),fill=(200,198,190),width=6) for i in(88,166)]                              # glass garage door
    for i,n in enumerate(CL): sq(i%8,6+i//8,COL[n])
    return A
WID=dict(w=1.02,W=1.9,t=.6,d=1.05,D=1.75,G=4.9,g=2.75,s=1.85,b=2.4,S=2.75,bal=2.5);WT={**{k:v+.95 for k,v in WID.items()},'.':1.5,'S':3.0,'G':5.6}
def spread(tok,lo,hi):
    """tokens -> centre and room of each along lo..hi"""
    w=np.array([WT[t] for t in tok],float);c=np.r_[0,np.cumsum(w)]/w.sum()*(hi-lo)+lo;return [(t,(c[i]+c[i+1])/2,c[i+1]-c[i]) for i,t in enumerate(tok)]
def front(X,B,lk,y0,FW,nf,pics,rng,st):
    """puts the noted windows, doors and garages on the walls that look at the road; returns the walls used and what stands where"""
    rt=np.array([-nf[1],nf[0]]);C=[]                                                                               # rt = right-hand side for someone looking at the front
    for i,(a,b,on,e,pi,gz) in enumerate(FW):
        if on@nf<.86: continue
        s=sorted((a@rt,b@rt));C.append(dict(i=i,s0=s[0],s1=s[1],dep=(a+b)/2@nf,e=e,g=gz,on=on,busy=[[],[],[],[]],door=None))
    if not C: return set(),None
    lo,hi=min(c['s0'] for c in C),max(c['s1'] for c in C);F=lk['front'];n=len(F);E=max(c['e'] for c in C);fl=lk.get('fl') or n
    def top(c,s):
        if c['g'] is None: return c['e']
        m=(c['s0']+c['s1'])/2;return c['e']+(c['g']-c['e'])*max(0,1-abs(s-m)/((c['s1']-c['s0'])/2))
    def place(f,t,s,room,need,h):
        """best wall and nearest free spot for something of this width"""
        best=None
        for c in C:
            L=c['s1']-c['s0'];w=min(need,L-.5)
            if w<need*.62: continue
            for q in np.arange(c['s0']+w/2+.22,c['s1']-w/2-.2,.12) if L>w+.5 else [(c['s0']+c['s1'])/2]:
                if any(q+w/2+.12>p0 and q-w/2-.12<p1 for p0,p1 in c['busy'][f]): continue
                if min(top(c,q-w/2),top(c,q+w/2))<h+.12: continue
                hid=any(o is not c and o['dep']>c['dep']+.3 and o['s0']-.1<q<o['s1']+.1 for o in C);k=abs(q-s)+(50 if hid else 0)
                if best is None or k<best[0]: best=(k,c,float(q),w)
        if best is None or best[0]>max(room*1.6,4.5): return None
        best[1]['busy'][f].append((best[2]-best[3]/2,best[2]+best[3]/2));return best[1:]
    pt=lambda c,s,o:(FW[c['i']][0]+rt*(s-FW[c['i']][0]@rt))+c['on']*o
    three=lambda p,y:np.array([p[0],y,-p[1]])
    def pane(c,s,y,w,h,u,o=.05): p,q=pt(c,s-w/2,o),pt(c,s+w/2,o);X.pic(u,[three(p,y),three(q,y),three(q,y+h),three(p,y+h)],[c['on'][0],0,-c['on'][1]],B['at']);X.n['windows']+=1
    fh=min(max(E/max(fl,1),2.35),3.7) if E>fl*2.2 else 2.75;tr=dict(white=0,cream=1,brown=2,dkbrown=2,black=3,dark=3,blue=0).get(lk.get('tr','white'),0);shop=lk.get('kind')=='shop';did=[]
    order=dict(G=0,g=1,D=2,d=2,b=3,s=4,bal=4,S=5,W=5,w=6,t=6)
    for f,row in enumerate(F[:4]):
        yb=y0+f*fh
        for t,s,room in sorted(spread(row,lo,hi),key=lambda q:order.get(q[0],9)):
            if t=='.': continue
            w=WID[t];w=min(w,max(room-.25,w*.62)) if t in'GSbgW' or t=='bal' else w
            if t in 'Gg':
                if w<3.3 and t=='G': w=2.6
                r=place(f,t,s,room,w,yb-y0+2.05)
                if r:
                    c,q,w=r;g=lk.get('gdc','white');h=min(2.2 if not shop else 3.2,c['e']-.15);pane(c,q,yb+.02,w,h,pics['gar'](g) if not shop else cell(5,7));did.append('G')
                    for sg in(-1,1): X.pic(ccell('white'),[three(pt(c,q+sg*w/2,.06),yb),three(pt(c,q+sg*(w/2+.12),.06),yb),three(pt(c,q+sg*(w/2+.12),.06),yb+h+.1),three(pt(c,q+sg*w/2,.06),yb+h+.1)],[c['on'][0],0,-c['on'][1]],B['at'])
                continue
            if t in 'dD':
                r=place(f,t,s,room,w,yb-y0+2.1)
                if r:
                    c,q,w=r;yf=yb+.18 if not shop else yb+.03
                    if shop: pane(c,q,yf,max(w,1.8),2.45,cell(3,0))
                    elif t=='D' and lk.get('kind')!='house': pane(c,q,yf,w,2.2,cell(3,0))
                    elif t=='D': pane(c,q,yf,w,2.15,cell(4,3))
                    else: pane(c,q,yf,w,2.1,cell(*DOOR.get(lk.get('dc') or ('red','white','dkbrown','black','blue')[int(rng.integers(5))],(2,1))))
                    if f==0: c['door']=q;did.append('d');p=pt(c,q,.75);X.block(three(p,y0-.12),c['on'],.75,max(w/2+.45,.9),.28,'concrete',B['at'])
                continue
            if t in('s','bal'):
                r=place(f,t,s,room,w,yb-y0+2.05)
                if r:
                    c,q,w=r;pane(c,q,yb+.14,min(w,1.85),2.0,cell(4,2))
                    if t=='bal' or f:                                                                              # balcony: slab, posts and rail
                        hw=max(w/2+.25,1.4);p=pt(c,q,.7);X.block(three(p,yb+.02),c['on'],.7,hw,.09,'white',B['at'])
                        if f:
                            for y in(yb+.35,yb+1.05): X.block(three(pt(c,q,1.37),y),c['on'],.025,hw,.035,'white',B['at'])
                            for k in np.linspace(-hw+.05,hw-.05,7): X.block(three(pt(c,q+k,1.37),yb+.6),c['on'],.025,.03,.48,'white',B['at'])
                            for sg in(-1,1): X.block(three(pt(c,q+sg*(hw-.03),.7),yb+1.05),c['on'],.67,.03,.035,'white',B['at'])
                continue
            if t=='b':
                r=place(f,t,s,room,w,yb-y0+2.2)
                if r:
                    c,q,w=r;m=pt(c,q,.32);X.block(three(m,yb+1.45),c['on'],.34,w/2,.95,'white' if 'white' in(lk.get('tr','white'),) else 'cream',B['at']);n3=[c['on'][0],0,-c['on'][1]]
                    for k in(-1,0,1): p0,p1=pt(c,q+(k-.5)*w/3+.06,.68),pt(c,q+(k+.5)*w/3-.06,.68);X.pic(cell(1,tr),[three(p0,yb+.8),three(p1,yb+.8),three(p1,yb+2.25),three(p0,yb+2.25)],n3,B['at']);X.n['windows']+=1
                    X.block(three(pt(c,q,.36),yb+2.44),c['on'],.42,w/2+.1,.06,'dkgrey',B['at'])
                continue
            if t=='S':
                gh=min(2.75,max(c['e'] for c in C)-.9);r=place(f,t,s,room,w,yb-y0+gh)
                if r: c,q,w=r;pane(c,q,yb+.12,w,gh,cell(4,7) if lk.get('roof')=='flat' else cell(3,3));did.append('S');c.setdefault('sh',[]).append((q-w/2,q+w/2,gh))
                continue
            wh=dict(w=1.42,W=1.42,t=1.9)[t]
            if f and E<f*fh+1.9: wh=1.15
            yw=yb+(.86 if t!='t' else .45);yy=yw-y0;h=yy+wh;r=place(f,t,s,room,w,h)
            if r is None and f: 
                yw=y0+E+.18;r=place(f,t,s,room*2,w,yw-y0+1.1);wh=1.05                                              # window up in the gable
            if r is None: st['no room']+=1;continue
            c,q,w=r;pane(c,q,yw,w,wh,cell(int(rng.integers(2)),tr) if t=='w' else cell(4,1) if t=='t' else (cell(4,4) if tr<3 else cell(4,5)) if w>1.5 else cell(1,tr))
            if t!='t': X.pic(ccell('concrete' if B['wall'].startswith(('brk','st_')) else 'white'),[three(pt(c,q-w/2-.05,.1),yw-.09),three(pt(c,q+w/2+.05,.1),yw-.09),three(pt(c,q+w/2+.05,.1),yw),three(pt(c,q-w/2-.05,.1),yw)],[c['on'][0],0,-c['on'][1]],B['at']);X.pic(ccell('concrete'),[three(pt(c,q-w/2-.05,.1),yw),three(pt(c,q+w/2+.05,.1),yw),three(pt(c,q+w/2+.05,.0),yw+.02),three(pt(c,q-w/2-.05,.0),yw+.02)],[0,1,0],B['at'])
            if lk.get('sh') and t in'wW':
                for sg in(-1,1):
                    x0,x1=q+sg*(w/2+.05),q+sg*(w/2+.43)
                    if min(x0,x1)<c['s0']+.05 or max(x0,x1)>c['s1']-.05: continue
                    X.pic(ccell(lk['sh']),[three(pt(c,x0,.07),yw-.03),three(pt(c,x1,.07),yw-.03),three(pt(c,x1,.07),yw+wh+.03),three(pt(c,x0,.07),yw+wh+.03)],[c['on'][0],0,-c['on'][1]],B['at']);X.n['shutters']+=1
    if shop:
        for c in C:
            L=c['s1']-c['s0'];n3=[c['on'][0],0,-c['on'][1]];q4=lambda s0,s1,h0,h1,o:[three(pt(c,s0,o),y0+h0),three(pt(c,s1,o),y0+h0),three(pt(c,s1,o),y0+h1),three(pt(c,s0,o),y0+h1)]
            if lk.get('band') and L>3: X.pic(ccell(lk['band']),q4(c['s0'],c['s1'],c['e']-(.42 if lk.get('roof')=='flat' else .75),c['e']+(.42 if lk.get('roof')=='flat' else -.02),.07),n3,B['at'])
            for a,b,gh in c.get('sh',[]):
                if lk.get('awn'): p=[three(pt(c,a-.05,1.05),y0+gh-.25),three(pt(c,b+.05,1.05),y0+gh-.25),three(pt(c,b+.05,.05),y0+gh+.55),three(pt(c,a-.05,.05),y0+gh+.55)];X.pic(ccell(lk['awn']),p,[n3[0]*.6,.8,n3[2]*.6],B['at']);X.pic(ccell(lk['awn']),[p[0]-[0,.2,0],p[1]-[0,.2,0],p[1],p[0]],n3,B['at']);X.pic(ccell(lk['awn']),p[::-1],[-n3[0]*.6,-.8,-n3[2]*.6],B['at'])
                else: X.block(three(pt(c,(a+b)/2,.28),y0+gh+.3),c['on'],.28,(b-a)/2+.12,.07,'dkgrey',B['at'])
    return {c['i'] for c in C},dict(C=C,pt=pt,three=three,rt=rt,lo=lo,hi=hi)
