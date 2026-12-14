"""Virtual low race car on every street: floor clearance and roughness. Usage: 05f_racecar.py <track folder>
Car: 2.65 m wheelbase, 0.95 m front overhang, 0.9 m rear, 1.6 m track. Clearance is static (no suspension travel or downforce),
so it is compared with typical ride heights: road car 120 mm, GT3 about 60 mm, formula car about 30 mm."""
from common import *
import sys,io,contextlib
A0=sys.argv[:]
with contextlib.redirect_stdout(io.StringIO()):
    src=open('scripts/05b_bumps.py',encoding='utf8').read().split("bp=Polygon(BND)")[0];exec(src)
from shapely.geometry import Polygon,LineString
from scipy.ndimage import gaussian_filter1d as G1
bp=Polygon(BND).buffer(-3);DX=.2;WB=2.65;OFF=[];res=[];rough=[];CL=[]
def run(name,pts):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    if d[-1]<8: return
    s=np.arange(0,d[-1],DX);c=np.column_stack([G1(np.interp(s,d,pts[:,k]),8,mode='nearest') for k in(0,1)]);f=np.gradient(c,axis=0);f/=np.linalg.norm(f,axis=1)[:,None]+1e-9;n=np.column_stack([-f[:,1],f[:,0]])
    H={};gr=np.zeros(len(s),bool)
    for o in(-.8,0,.8):
        h,S=trace(c+n*o);m=np.isnan(h)
        if m.all(): return
        H[o]=np.interp(s,s[~m],h[~m]);gr|=np.char.startswith(S.astype(str),'GRAS')
    nb=int(round(WB/DX));of,orr=int(.95/DX),int(.9/DX);N=len(s);mid=(H[-.8]+H[.8])/2
    if N<nb+of+orr+3: return
    i=np.arange(orr,N-nb-of);rear,front=mid[i],mid[i+nb];worst=np.full(len(i),9.);at=np.zeros(len(i),int)
    for q in range(-orr,nb+of+1):
        line=rear+(front-rear)*q/nb
        for o in H:
            g=line-H[o][i+q]+(0 if 0<=q<=nb else .02);b=g<worst;worst[b]=g[b];at[b]=(i+q)[b]
    off=np.array([gr[q-orr:q+nb+of+1].any() for q in i]);OFF.append(off.sum());worst=np.where(off,9.,worst)   # wheels over a curb are not a road fault
    j=worst.argmin();CL.append(worst);res.append((worst[j],name,*np.round(c[at[j]])))
    wheel=H[.8];a=np.gradient(np.gradient(G1(wheel,1.2),DX),DX);v=80/3.6;g=a*v*v/9.81   # vertical g the wheel path asks for at 80 km/h
    k=np.abs(g).argmax();rough.append((abs(g[k]),name,g[k],*np.round(c[k]),np.sqrt((g**2).mean())))
run('LAP',LOOP)
for w in ways():
    g=LineString(w['g']).intersection(bp)
    for l in getattr(g,'geoms',[g]):
        if l.geom_type=='LineString': run(f"{w['name']} {w['id']}",np.array(l.coords))
C_=np.concatenate(CL)
print('positions tested',len(C_),'| left out because the line clips a curb:',sum(OFF))
for nm,h in(('road car 120 mm',.12),('GT3 60 mm',.06),('formula 30 mm',.03)): print(f'  {nm}: floor touches at {(C_<-h).mean()*100:.3f}% of positions')
print('lowest clearance needed (mm), worst streets:')
for r in sorted(res)[:22]: print('  %4.0f mm  %s (%d,%d)'%(-r[0]*1000,r[1],r[2],r[3]))
print('LAP needs %.0f mm'%(-[r for r in res if r[1]=='LAP'][0][0]*1000))
print('sharpest vertical hit at 80 km/h (g):')
for r in sorted(rough,reverse=True)[:22]: print('  %+.1f g  rms %.2f  %s (%d,%d)'%(r[2],r[5],r[1],r[3],r[4]))
print('LAP: peak %.1f g, rms %.2f g'%next((r[0],r[5]) for r in rough if r[1]=='LAP'),'| median street rms %.2f g'%np.median([r[5] for r in rough]))
