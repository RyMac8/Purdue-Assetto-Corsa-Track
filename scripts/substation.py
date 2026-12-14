"""Electric substation on Stadium Avenue, campus west. Positions and heights from the 2018 laser scan (USGS, public domain), look from the 2023 aerial photo (Indiana GIO, CC0); small parts are typical shapes, not copies."""
import numpy as np
from PIL import Image,ImageDraw
def build(tube,boxy,wire,mat,TX,gz,B,ST,solid):
    n=256;im=Image.new('RGB',(n,n),(212,215,216));d=ImageDraw.Draw(im)
    for i in range(0,n,16): d.line((i,0,i,n),fill=(186,190,192),width=3);d.line((i+3,0,i+3,n),fill=(230,232,233),width=2)
    MW=mat('metalwall',im);XF=mat('xfmrgrey',TX.flat((140,148,146),.04),ksSpecular=.12,ksSpecularEXP=20.);IN=mat('insulator',TX.flat((96,70,58),.03),ksSpecular=.35,ksSpecularEXP=60.);AN=mat('antenna',TX.flat((214,216,214),.02));o=lambda x,y,h=0.:np.array([x,float(gz((x,y))[0])+h,-y]);up=np.array([0,1.,0])
    def lattice(x,y,h,a=.55,b=.24):
        """tapered steel column of four legs with diagonals"""
        z=o(x,y);k=int(h/1.25);c=[(-1,-1),(1,-1),(1,1),(-1,1)];P=[[z+up*h*i/k+np.array([u,0,v])*(a+(b-a)*i/k) for u,v in c] for i in range(k+1)]
        for j in range(4):
            tube(ST,P[0][j]-up*.3,P[k][j],.05,.04,4)
            for i in range(k): tube(ST,P[i][(j+i)%4],P[i+1][(j+i+1)%4],.022,.022,3)
        boxy(XF,z+up*.05,(1,0),a+.25,a+.25,.2);solid.append((x,y,z[1],.75))
    for x,s in((-1988.,-1),(-1938.9,1)):                                                         # tall gantries where the lines come in
        for y in(411.,418.8): lattice(x,y,8.9);z=o(x,y);tube(ST,z+up*8.9,z+up*11.6,.05,.02,5)
        z=o(x,415.)[1]+8.6;A,C=np.array([x,z,-409.8]),np.array([x,z,-419.8])
        for u,v in((-.24,0),(.24,0),(-.24,-.5),(.24,-.5)): tube(ST,A+[u,v,0],C+[u,v,0],.045,.045,4)
        for i in range(10): q=np.array([0,0,-1.])*i;tube(ST,A+q+[-.24,-.5*(i%2),0],A+q+[-.24,-.5*((i+1)%2),-1.],.02,.02,3);tube(ST,A+q+[.24,-.5*(i%2),0],A+q+[.24,-.5*((i+1)%2),-1.],.02,.02,3)
        for y in(412.4,415.,417.6):
            p=np.array([x-s*.25,z-.5,-y]);e=p+[-s*1.5,-.55,0];tube(IN,p,e,.09,.09,6);xb=-1976.5 if s<0 else -1950.4;wire(e,np.array([xb,o(xb,y)[1]+6.9,-y]),.5);p=np.array([x+s*.25,z-.2,-y]);tube(IN,p,p+[s*1.4,.1,0],.09,.09,6)
    for x0,x1 in((-1976.6,-1969.6),(-1957.1,-1950.4)):                                           # bus frames
        h=o((x0+x1)/2,415)[1]+6.85;xs=(x0,(x0+x1)/2,x1)
        for x in xs:
            for y in(409.5,414.8,420.):
                if x==xs[1] and y==414.8: continue
                z=o(x,y);tube(ST,z-up*.2,[x,h,-y],.11,.11,6);solid.append((x,y,z[1],.14))
            tube(ST,[x,h,-409.5],[x,h,-420.],.10,.10,4)
            for y in(411.2,417.4): tube(IN,[x,h-.1,-y],[x,h-1.35,-y],.08,.08,6)
        for y in(409.5,414.8,420.): tube(ST,[x0,h,-y],[x1,h,-y],.10,.10,4)
        for y in(411.2,417.4): tube(ST,[x0-.6,h-1.4,-y],[x1+.6,h-1.4,-y],.035,.035,5)
        for x in(x0-2.6,x1+2.4):                                                                  # low bus on insulators
            for y in(411.5,414.7,417.9): z=o(x,y);tube(ST,z-up*.2,z+up*2.7,.07,.07,6);tube(IN,z+up*2.7,z+up*4.2,.10,.08,6);solid.append((x,y,z[1],.1))
            z=o(x,414.7)[1]+4.28;tube(ST,[x,z,-410.9],[x,z,-418.5],.045,.045,6)
    for x in(-1982.7,-1944.5):                                                                   # breakers
        z=o(x,415.);boxy(XF,z+up*1.55,(1,0),.55,1.35,.75);solid.append((x,415.,z[1],.9))
        for a in(-.45,.45):
            for b in(-1.1,1.1): tube(ST,z+[a,-.1,b],z+[a,.85,b],.05,.05,4)
            for b in(-.9,0,.9): tube(IN,z+[a,2.3,b],z+[a*1.7,4.2,b],.10,.06,6)
    for x in(-1973.6,-1954.4):                                                                   # transformers, with their overhead duct to the control building
        z=o(x,403.9);boxy(XF,z+up*.1,(1,0),3.1,2.5,.25);boxy(XF,z+up*1.75,(1,0),1.7,1.2,1.4);solid.append((x,403.9,z[1],2.6))
        for a in(-2.35,2.35):
            for i in range(7): boxy(XF,z+np.array([a,1.75,-.9+i*.3]),(1,0),.45,.05,1.15)
        tube(XF,z+[-1.5,3.75,.85],z+[1.5,3.75,.85],.34,.34,10);tube(ST,z+[-1.1,3.1,.85],z+[-1.1,3.5,.85],.05,.05,4);tube(ST,z+[1.1,3.1,.85],z+[1.1,3.5,.85],.05,.05,4)
        for a in(-1.,0,1.): tube(IN,z+[a,3.1,-.6],z+[a*1.25,5.4,-.95],.13,.07,7)
        h=o(x,400)[1]+5.6;boxy(XF,[x,h,-399.6],(1,0),.8,2.9,.16)
        for a in(-.7,.7): z=o(x+a,400.9);tube(ST,z-up*.2,[x+a,h,-400.9],.07,.07,4)
    def shed(x0,x1,y0,y1,ht,ov=.25):
        c=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)];zb=min(o(*p)[1] for p in c)-.4
        for (a,b),(e,f) in zip(c,c[1:]+c[:1]):
            l=np.hypot(e-a,f-b);V=np.array([[a,zb,-b],[e,zb,-f],[e,ht,-f],[a,ht,-b]]);nn=np.array([f-b,0,e-a])/l;B.add(MW,V,np.tile(nn,(4,1)),np.array([[0,ht-zb],[l,ht-zb],[l,0],[0,0]])/4.8,[[0,1,2],[0,2,3]])
        boxy(AN,[(x0+x1)/2,ht+.09,-(y0+y1)/2],(1,0),(x1-x0)/2+ov,(y1-y0)/2+ov,.11)
    top=o(-1963,399)[1]+3.85;shed(-1975.8,-1960.2,390.6,396.9,top);shed(-1960.2,-1951.4,390.9,396.7,top-.35);boxy(ST,[-1972.,o(-1972,397.2)[1]+1.05,-396.95],(0,1),.06,.5,1.05);boxy(ST,[-1956.,o(-1956,397.2)[1]+1.05,-396.75],(0,1),.06,.5,1.05)
    for x in np.arange(-1974.5,-1951.5,3.2): solid.append((x,393.8,o(x,393.8)[1],3.1))
    shed(-2007.,-2003.1,385.8,394.8,max(o(-2005,390)[1],o(-2005,394)[1])+3.1,.15);solid+=[(-2005.,y,o(-2005,y)[1],1.95) for y in(387.8,390.3,392.8)]
    z=o(-2005.,397.6);tube(AN,z-up*.3,z+up*31.4,.48,.2,12);solid.append((-2005.,397.6,z[1],.5))            # phone mast, 32 m
    for k in range(3):
        t=k*2*np.pi/3+.5;u,v=np.array([np.cos(t),0,np.sin(t)]),np.array([-np.sin(t),0,np.cos(t)]);q=z+up*30.
        tube(ST,q,q+u*1.3,.06,.06,4);tube(ST,q+u*1.3-v*1.6,q+u*1.3+v*1.6,.05,.05,4)
        for a in(-1.4,-.5,.5,1.4): boxy(AN,q+u*1.5+v*a,(u[0],-u[2]),.08,.15,1.0)
    return dict(gantries=2,frames=2,transformers=2)
