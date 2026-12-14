"""Store fronts with depth: recessed glass in aluminium frames, brick piers, awnings, cornices, raised letters. Used by 09_houses.py; the looks are in stores.py ('mods')."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
FONT=dict(arial='arialbd.ttf',black='ariblk.ttf',serif='georgiab.ttf',impact='impact.ttf',round='trebucbd.ttf',light='segoeui.ttf',script='georgiaz.ttf')
class Fronts:
    OUT=.30;GL=.09                                                              # wall face and glass, metres in front of the building outline
    def __init__(s,face,gz,TX): s.face,s.gz,s.TX=face,gz,TX;s.im=Image.new('RGBA',(2048,4096),(128,128,128,0));s.d=ImageDraw.Draw(s.im);s.sp=[0,0,0];s.n=0;s.seen={}
    def f(s,q,o,y,n): z=q+n*o;return [z[0],y,-z[1]]
    def box(s,m,a,b,n,o0,o1,y0,y1,top=None,skip=''):
        """bar from a to b along the wall, o0-o1 in front of it"""
        u=(b-a)/np.linalg.norm(b-a);F=s.f;N=[n[0],0,-n[1]];U=[u[0],0,-u[1]]
        s.face(m,[F(a,o1,y0,n),F(b,o1,y0,n),F(b,o1,y1,n),F(a,o1,y1,n)],N)
        if 't' not in skip: s.face(top or m,[F(a,o0,y1,n),F(b,o0,y1,n),F(b,o1,y1,n),F(a,o1,y1,n)],[0,1,0])
        if 'b' not in skip: s.face(m,[F(a,o0,y0,n),F(b,o0,y0,n),F(b,o1,y0,n),F(a,o1,y0,n)],[0,-1,0])
        if 'e' not in skip:
            for q,k in((a,-1),(b,1)): s.face(m,[F(q,o0,y0,n),F(q,o1,y0,n),F(q,o1,y1,n),F(q,o0,y1,n)],[U[0]*k,0,U[2]*k])
        if 'k' in skip: return
        s.face(m,[F(a,o0,y0,n),F(b,o0,y0,n),F(b,o0,y1,n),F(a,o0,y1,n)],[-N[0],0,-N[2]]) if o0>.5 or 'K' in skip else None
    def wall(s,m,a,u,n,s0,s1,y0,y1,o,holes=()):
        """flat wall s0-s1 along the front with rectangular openings (s0,s1,y0,y1)"""
        xs=sorted({s0,s1,*[np.clip(q,s0,s1) for h in holes for q in h[:2]]});ys=sorted({y0,y1,*[np.clip(q,y0,y1) for h in holes for q in h[2:4]]})
        for i in range(len(ys)-1):
            run=None
            for j in range(len(xs)-1):
                c=((xs[j]+xs[j+1])/2,(ys[i]+ys[i+1])/2);hole=any(h[0]<c[0]<h[1] and h[2]<c[1]<h[3] for h in holes)
                if not hole: run=[xs[j],xs[j+1]] if run is None else [run[0],xs[j+1]]
                if (hole or j==len(xs)-2) and run is not None: p,q=a+u*run[0],a+u*run[1];s.face(m,[s.f(p,o,ys[i],n),s.f(q,o,ys[i],n),s.f(q,o,ys[i+1],n),s.f(p,o,ys[i+1],n)],[n[0],0,-n[1]]);run=None
    def glass(s,a,u,n,h,o,kind='shop',fr='st_black',reveal=None):
        """opening h=(s0,s1,y0,y1) filled with glass in a frame, set back behind the wall face o"""
        s0,s1,y0,y1=h;p,q=a+u*s0,a+u*s1;g=s.GL;N=[n[0],0,-n[1]];U=np.array([u[0],0,-u[1]]);r=reveal or fr
        for z,k in((p,1),(q,-1)): s.face(r,[s.f(z,g,y0,n),s.f(z,o,y0,n),s.f(z,o,y1,n),s.f(z,g,y1,n)],(U*k).tolist())
        s.face(r,[s.f(p,g,y1,n),s.f(q,g,y1,n),s.f(q,o,y1,n),s.f(p,o,y1,n)],[0,-1,0]);s.face('trim' if kind=='win' else r,[s.f(p,g,y0,n),s.f(q,g,y0,n),s.f(q,o,y0,n),s.f(p,o,y0,n)],[0,1,0])
        w=s1-s0;H=y1-y0;c=s.TX.cell(3,3);e=.055;k=max(1,int(round(w/1.35)))                   # only the clear glass inside the frame of the picture cell
        u0,v0,u1,v1=c;U0,U1,V0,V1=u0+(u1-u0)*.06,u1-(u1-u0)*.06,v0+(v1-v0)*.06,v1-(v1-v0)*.06;s.face('atlas',[s.f(p,g,y0,n),s.f(q,g,y0,n),s.f(q,g,y1,n),s.f(p,g,y1,n)],N,[[U0,V1],[U1,V1],[U1,V0],[U0,V0]]);s.n+=1
        bar=lambda a0,a1,b0,b1,d=.05:s.box(fr,a+u*a0,a+u*a1,n,g,g+d,b0,b1,skip='')
        bar(s0,s1,y0,y0+e*1.6);bar(s0,s1,y1-e,y1)
        for i in range(k+1): x=s0+(w-e)*i/k;bar(x,x+e,y0,y1)
        if H>2.5: bar(s0,s1,y0+2.15,y0+2.15+e)
        if kind=='door':                                                                     # pair of doors with handles in the middle of the opening
            m=(s0+s1)/2
            for x in(m-.95,m-.03,m+.89): bar(x,x+.07,y0,y0+2.2,.07)
            bar(m-.95,m+.96,y0,y0+.22,.07);bar(m-.95,m+.96,y0+2.13,y0+2.2,.07)
            for x in(m-.15,m+.11): s.box('trim',a+u*x,a+u*(x+.035),n,g+.10,g+.135,y0+.9,y0+1.35)
    def arch(s,a,u,n,c,w,y0,y1,o,fr='trim',k=10):
        """round-headed window drawn proud of the wall"""
        r=w/2;N=[n[0],0,-n[1]];yc=y1-r*.62;P=[(c-r,y0),(c+r,y0)]+[(c+r*np.cos(t),yc+r*.62*np.sin(t)) for t in np.linspace(0,np.pi,k)];cell=s.TX.cell(3,3);u0,v0,u1,v1=cell;uv=[[u0+(u1-u0)*(.06+.88*(x-c+r)/w),v1-(v1-v0)*(.06+.88*(y-y0)/(y1-y0))] for x,y in P];s.face('atlas',[s.f(a+u*x,o+.015,y,n) for x,y in P],N,uv);Q=P[1:]+[P[0],P[1]]
        for (x0,z0),(x1,z1) in zip(Q[:-1],Q[1:]):
            d=np.array([x1-x0,z1-z0]);l=np.linalg.norm(d);t=np.array([-d[1],d[0]])/l*.10;s.face(fr,[s.f(a+u*x,o+.05,y,n) for x,y in((x0,z0),(x1,z1),(x1-t[0],z1-t[1]),(x0-t[0],z0-t[1]))],N)
        for i in(1,2,3): x=c-r+w*i/4;s.box(fr,a+u*(x-.03),a+u*(x+.03),n,o+.015,o+.05,y0,yc+r*.62*np.sqrt(max(0,1-((x-c)/r)**2))-.03)
        for y in np.arange(y0+1.2,y1-.5,1.2): s.box(fr,a+u*(c-r),a+u*(c+r),n,o+.015,o+.05,y,y+.06)
    def awning(s,m,a,u,n,s0,s1,y,o,depth=1.1,drop=.75):
        p,q=a+u*s0,a+u*s1;F=lambda z,d,h:s.f(z,d,h,n);U=np.array([u[0],0,-u[1]]);top=[F(p,o,y),F(q,o,y),F(q,o+depth,y-drop),F(p,o+depth,y-drop)]
        s.face(m,top,[n[0],1,-n[1]]);s.face(m,top,[-n[0],-1,n[1]]);val=[F(p,o+depth,y-drop),F(q,o+depth,y-drop),F(q,o+depth,y-drop-.22),F(p,o+depth,y-drop-.22)];s.face(m,val,[n[0],0,-n[1]]);s.face(m,val,[-n[0],0,n[1]])
        for z,k in((p,-1),(q,1)):
            for w in(1,-1): s.face(m,[F(z,o,y),F(z,o+depth,y-drop),F(z,o+depth,y-drop-.22),F(z,o,y-drop-.22)],(U*k*w).tolist())
    def letters(s,txt,col,h,font='arial',k=110,outline=None):
        """text on a see-through ground; returns its cell and width in metres. 'A|b' = second line at half size"""
        key=(txt,col,round(h,2),font,outline)
        if key in s.seen: return s.seen[key]
        k=min(k,105/h);L=txt.split('|');k=min(k,900/max(1.,max(len(t)*(1 if i==0 else .46) for i,t in enumerate(L))*h*.62));z=[int(h*k)]+[int(h*k*.46)]*(len(L)-1);F=[ImageFont.truetype(FONT[font],q) for q in z];w=int(max(s.d.textlength(t,font=f) for t,f in zip(L,F)))+8;H=int(sum(z)*1.12)+6
        if w>2040: return s.letters(txt,col,h,font,k*2000/w,outline)
        if s.sp[0]+w+4>2048: s.sp[0]=0;s.sp[1]+=s.sp[2]+4;s.sp[2]=0
        x,y=s.sp[0],s.sp[1];assert y+H<4096,'letters picture full';s.sp[0]+=w+4;s.sp[2]=max(s.sp[2],H);rgb=tuple(int(col[i:i+2],16) for i in(1,3,5));s.d.rectangle((x,y,x+w,y+H),fill=rgb+(0,));yy=y+2
        for t,f,q in zip(L,F,z): s.d.text((x+w/2,yy+q*.56),t,font=f,fill=rgb+(255,),anchor='mm',stroke_width=max(0,int(q*.05)) if outline else 0,stroke_fill=tuple(int(outline[i:i+2],16) for i in(1,3,5))+(255,) if outline else None);yy+=q*1.12
        s.seen[key]=((x/2048,y/4096,(x+w)/2048,(y+H)/4096),w/k,H/k);return s.seen[key]
    def sign(s,a,u,n,c,y,o,spec):
        """spec: text, colour, height[, font][, dict(panel=material, outline=colour)]; y = middle of the sign"""
        t,col,h,*r=spec;font=next((q for q in r if isinstance(q,str)),'arial');kw=next((q for q in r if isinstance(q,dict)),{});cell,w,H=s.letters(t,col,h,font,outline=kw.get('outline'));mw=kw.get('max',99)
        if w>mw: H*=mw/w;w=mw
        if kw.get('panel'): s.box(kw['panel'],a+u*(c-w/2-.25),a+u*(c+w/2+.25),n,o,o+.14,y-H/2-.15,y+H/2+.15);o+=.14
        u0,v0,u1,v1=cell;p,q=a+u*(c-w/2),a+u*(c+w/2);s.face('letters',[s.f(p,o+.035,y-H/2,n),s.f(q,o+.035,y-H/2,n),s.f(q,o+.035,y+H/2,n),s.f(p,o+.035,y+H/2,n)],[n[0],0,-n[1]],[[u0,v1],[u1,v1],[u1,v0],[u0,v0]])
    def lamp(s,a,u,n,x,y,o):
        c=a+u*x;s.box('st_black',c-u*.03,c+u*.03,n,o,o+.42,y,y+.05);s.box('st_black',c-u*.13,c+u*.13,n,o+.30,o+.56,y-.14,y,'st_black')
    def front(s,a,b,n,T,mods):
        """a -> b left to right seen from outside; T = roof edge of the building behind; mods fill the length by their share w"""
        l=np.linalg.norm(b-a);u=(b-a)/l;tot=sum(m['w'] for m in mods);x=0.
        for m in mods:
            w=m['w']*l/tot;s0,s1=x,x+w;x+=w;g=s.gz([a+u*q+n*.9 for q in np.linspace(s0+.2,s1-.2,5)]);y0=float(np.min(g));yf=float(np.median(g));top=yf+m['h'] if 'h' in m else T+.45;o=s.OUT+m.get('proj',0.);M=m.get('mat','st_white');H=[]
            gh=m.get('gh',2.9);gy=m.get('gy',.0);kb=m.get('base');wins=m.get('win',[(.5,.8,'door')]);G=[]
            for c,r,kind in wins:
                ww=min(r*w,w-.5) if r<=1 else min(r,w-.5);c_=s0+np.clip(c*w,ww/2+.2,w-ww/2-.2);G.append(((c_-ww/2,c_+ww/2,yf+(.05 if kind=='door' else m.get('sill',.55)),yf+gh),kind))
            H=[h for h,_ in G if _!='arch'];zb=yf+kb[1] if kb else None
            if kb and kb[1]<gh+5:
                s.wall(kb[0],a,u,n,s0,s1,y0-.4,zb,o+.03,H);s.wall(M,a,u,n,s0,s1,zb,top,o,H);
                cut=sorted([max(h[0],s0),min(h[1],s1)] for h in H if h[2]<zb-.02<h[3]);e0=s0
                for c0,c1 in cut+[[s1,s1]]:
                    if c0-e0>.02: s.face('trim',[s.f(a+u*e0,o,zb,n),s.f(a+u*c0,o,zb,n),s.f(a+u*c0,o+.03,zb,n),s.f(a+u*e0,o+.03,zb,n)],[0,1,0])
                    e0=max(e0,c1)
            else: s.wall(M,a,u,n,s0,s1,y0-.4,top,o,H)
            for h,kind in G:
                if kind=='arch': s.arch(a,u,n,(h[0]+h[1])/2,h[1]-h[0],yf+.1,h[3],o+.03,m.get('frame','st_black'))
                else: s.glass(a,u,n,h,o+(.03 if kb and h[2]<zb else 0),kind,m.get('frame','st_black'),M)
            for z,k in((s0,-1),(s1,1)):                                                          # ends, back of the parapet, top
                q=a+u*z;s.face(M,[s.f(q,-.5,y0-.4 if m.get('proj') or z in(0.,) or abs(z-l)<.01 else T-.1,n) if 0 else s.f(q,-.02,y0-.4,n),s.f(q,o,y0-.4,n),s.f(q,o,top,n),s.f(q,-.02,top,n)],[u[0]*k,0,-u[1]*k])
                if top>T: s.face(M,[s.f(q,-.6,T-.3,n),s.f(q,-.02,T-.3,n),s.f(q,-.02,top,n),s.f(q,-.6,top,n)],[u[0]*k,0,-u[1]*k])
            if top>T: s.face(M,[s.f(a+u*s0,-.6,T-.3,n),s.f(a+u*s1,-.6,T-.3,n),s.f(a+u*s1,-.6,top,n),s.f(a+u*s0,-.6,top,n)],[-n[0],0,n[1]])
            s.face('trim',[s.f(a+u*s0,-.6,top,n),s.f(a+u*s1,-.6,top,n),s.f(a+u*s1,o,top,n),s.f(a+u*s0,o,top,n)],[0,1,0]);cr=m.get('cornice','trim')
            if cr: s.box(cr,a+u*(s0-.05),a+u*(s1+.05),n,o,o+.22,top-.18,top+.06);s.box(cr,a+u*s0,a+u*s1,n,o,o+.11,top-.42,top-.18)
            if m.get('band'): s.box(m['band'],a+u*s0,a+u*s1,n,o,o+.05,yf+gh+.35,yf+gh+.50)
            if m.get('pier'):
                for z in m.get('pierat',(0,1)): c=s0+.28+(w-.56)*z;s.box(m['pier'],a+u*(c-.28),a+u*(c+.28),n,o,o+.16,y0-.4,yf+m.get('pierh',gh+.5))
            if m.get('awn'):
                A=m['awn'] if isinstance(m['awn'],list) else [(.5,.9,m['awn'])]
                for c,r,mm in A: s.awning(mm,a,u,n,s0+w*(c-r/2),s0+w*(c+r/2),yf+gh+m.get('awnup',.45),o+.03,m.get('awnd',1.15))
            for sg in m.get('signs',[m['sign']] if m.get('sign') else []):
                at=next((q for q in sg if isinstance(q,tuple)),(.5,None));sp=[q for q in sg if not isinstance(q,tuple)];z0=yf+gh+(.65 if m.get('awn') else .35);yy=yf+at[1] if at[1] is not None else (z0+top-(.45 if cr else .1))/2;kw=next((q for q in sp if isinstance(q,dict)),None);sp=sp if kw else sp+[{}];kw=sp[-1] if kw is None else kw;kw.setdefault('max',w*.9);s.sign(a,u,n,s0+w*at[0],yy,o+.0,sp)
            for z in m.get('lamps',()): s.lamp(a,u,n,s0+w*z,yf+gh+m.get('lampup',1.0),o)
    # ---- tall buildings: ground floor, then bays of piers, dark window strips, sash windows or balconies up to the cornice
    def pane(s,a,u,n,x0,x1,y0,y1,o,cell,inner=False):
        u0,v0,u1,v1=cell
        if inner: u0,u1,v0,v1=u0+(u1-u0)*.06,u1-(u1-u0)*.06,v0+(v1-v0)*.06,v1-(v1-v0)*.06
        p,q=a+u*x0,a+u*x1;s.face('atlas',[s.f(p,o,y0,n),s.f(q,o,y0,n),s.f(q,o,y1,n),s.f(p,o,y1,n)],[n[0],0,-n[1]],[[u0,v1],[u1,v1],[u1,v0],[u0,v0]]);s.n+=1
    def tower(s,a,b,n,T,sp,rnd):
        for v_,q_ in sp.get('sides',[]):                                           # a side that looks different from the others, chosen by the way it faces
            if v_[0]*n[0]+v_[1]*n[1]>.9: sp={**sp,**q_};break
        l=np.linalg.norm(b-a);u=(b-a)/l;g=s.gz([a+u*q+n*1.2 for q in np.linspace(.2,l-.2,6)]);y0=float(np.min(g));yf=float(np.median(g));bh=sp.get('bh',4.2);yb=yf+bh;fl=sp.get('fl') or max(1,round((T-yb)/3.15));fh=(T-yb-sp.get('par',.5))/fl;C=s.TX.cell;N=[n[0],0,-n[1]]
        if sp.get('garage'):
            s.wall('st_black',a,u,n,0,l,y0-.4,T,.04);k=max(2,round((T-yf)/3.1));h=(T-yf)/k
            for i in range(k+1): y=yf+i*h;s.box(sp['mat'],a,b,n,.0,.30,max(y-.45,y0-.4),min(y+.75,T+.25) if i else yf+.9)
            m=max(1,round(l/8.5))
            for i in range(m+1): x=np.clip(l*i/m,.35,l-.35);s.box(sp.get('col',sp['mat']),a+u*(x-.35),a+u*(x+.35),n,.0,.36,y0-.4,T+.25,skip='b')
            return
        bm=sp.get('bmat',sp['mat'])
        if l>4 and sp.get('base','glass')=='glass':
            m=max(1,round(l/5.2));w=l/m;H=[(w*i+.45,w*(i+1)-.45,yf+(.05 if i%3==1 else .5),yb-.75) for i in range(m)];s.wall(bm,a,u,n,0,l,y0-.4,yb,.30,H)
            for i,h in enumerate(H):
                if sp.get('arch'): s.wall(bm,a,u,n,h[0],h[1],h[2],h[3],.28);s.arch(a,u,n,(h[0]+h[1])/2,min(h[1]-h[0],3.4),yf+.5,h[3]+.1,.29,'st_black')
                else: s.glass(a,u,n,h,.30,'door' if i%3==1 else 'shop','st_black',bm)
                if sp.get('awn') and i%2==0: s.awning(sp['awn'],a,u,n,h[0],h[1],yb-.5,.31,1.,.7)
        else: s.wall(bm,a,u,n,0,l,y0-.4,yb,.30)
        for z,k in((0.,-1),(l,1)): q=a+u*z;s.face(bm,[s.f(q,0,y0-.4,n),s.f(q,.3,y0-.4,n),s.f(q,.3,yb,n),s.f(q,0,yb,n)],[u[0]*k,0,-u[1]*k])
        s.box(sp.get('band','trim'),a,b,n,0,.40,yb-.12,yb+.16);cyc=sp['cyc'];W=sum(c[2] for c in cyc);R=max(1,round(l/W));k_=l/(R*W);x=0.;i=0
        for r in range(R):
            for c in cyc:
                w=c[2]*k_;x0,x1=x,x+w;x+=w;i+=1;t,m=c[0],c[1]
                if t=='pier': s.box(m,a+u*x0,a+u*x1,n,0,.28,yb,T+.4,skip='b')
                elif t=='bay':
                    s.wall(m,a,u,n,x0,x1,yb,T+.4,.05);q=c[3]
                    for f in range(fl):
                        for j in range(q): v=w/q;s.pane(a,u,n,x0+v*j+.18,x0+v*(j+1)-.18,yb+f*fh+.75,yb+f*fh+fh-.45,.08,C(3,1) if rnd.random()<.5 else C(0,3),True)
                elif t in('win','balc'):
                    s.wall(m,a,u,n,x0,x1,yb,T+.4,.05)
                    for f in range(fl):
                        y=yb+f*fh;cx=(x0+x1)/2
                        if t=='win': hw=min(w*.5-.3,c[3]/2);s.pane(a,u,n,cx-hw,cx+hw,y+.85,y+fh-.55,.09,C(*c[4]));s.box(c[5] if len(c)>5 else 'trim',a+u*(cx-hw-.08),a+u*(cx+hw+.08),n,.05,.16,y+.74,y+.85,skip='b')
                        else:
                            hw=min(w/2-.2,1.5);s.pane(a,u,n,cx-hw*.8,cx+hw*.8,y+.1,y+2.35,.08,C(3,1));s.box('found',a+u*(cx-hw),a+u*(cx+hw),n,.05,1.35,y-.12,y+.04)
                            for z in(.10,.55,1.0): s.box('st_black',a+u*(cx-hw),a+u*(cx+hw),n,1.29,1.33,y+z,y+z+.05,skip='tb')
                            for z in np.linspace(cx-hw,cx+hw-.04,9): s.box('st_black',a+u*z,a+u*(z+.03),n,1.30,1.32,y+.04,y+1.05,skip='tbe')
                            for z in(cx-hw,cx+hw-.04): s.box('st_black',a+u*z,a+u*(z+.04),n,.05,1.33,y+1.0,y+1.05,skip='')
        cr=sp.get('cornice','trim');s.box(cr,a-u*.1,b+u*.1,n,0,.55,T+.1,T+.45);s.box(cr,a,b,n,0,.36,T-.15,T+.1);s.face(cr,[s.f(a,-.5,T+.45,n),s.f(b,-.5,T+.45,n),s.f(b,.0,T+.45,n),s.f(a,.0,T+.45,n)],[0,1,0])
        if sp.get('sign') and l>10: q=sp['sign'];s.sign(a,u,n,l*(q[3] if len(q)>3 else .5),(T-1.6) if len(q)<5 else yf+q[4],.31,[q[0],q[1],q[2],'round'])
