"""Apex markers on the lap (owner's request, 17 Dec 2026): at the apex of every lap corner a flexible apex post like the ones on
race track kerbs (owner's photo, 17 Dec 2026: a thin orange post with reflective bands on a black base; first made as road
cones, changed to posts the same day), so the clipping points can be seen while driving. They are only seen, not solid: cars
drive through them (the mesh name does not start with a digit, so the game gives it no collision). Lap only (lap.kn5).
Runs after 13c_ailine.py, because the apex is taken from the racing line as written: in each corner the point where the line
comes closest to the inside, and the post stands on the inside edge there (the road edge, or 0.3 m off the barrier where a
barrier is the inside). If lap.kn5 already has the markers, they are replaced (same material, new shape and picture).
Usage: 13d_apex.py [track folder] [--dry]   (writes lap.kn5 and data/apex.json; --dry: work them out and write nothing)"""
import sys,json,pickle,struct;sys.path.insert(0,'scripts')
import numpy as np,corners as CN,kn5
from kn5io import load,save,mesh,matof
from kn5write import dds
from shapely.geometry import LineString,Point
from shapely.ops import unary_union
from shapely import contains_xy,prepare
from PIL import Image
A=[a for a in sys.argv[1:] if not a.startswith('--')];D=A[0] if A else 'build/final/west_lafayette';DRY='--dry' in sys.argv
H,R,RB,TH,SG=1.0,.045,.12,.04,20                 # post height to the top of the dome, post radius, base radius and base height (m), segments
                                                 # (guess: common apex posts are 75-110 cm tall and about 8 cm across; 1 m and 9 cm so they read at speed)
# ---------------------------------------------------------------- the racing line and the corners
b=open(f'{D}/lap/ai/fast_lane.ai','rb').read();n=struct.unpack_from('<i',b,4)[0];Y=np.frombuffer(b,np.dtype([('p','<f4',3),('l','<f4'),('i','<i4')]),n,16)['p'].astype(float)
Q=np.column_stack([Y[:,0],-Y[:,2]]);F=np.roll(Q,-1,0)-np.roll(Q,1,0);F/=np.linalg.norm(F,axis=1)[:,None]
road=pickle.load(open('data/shapes.pkl','rb'))['road'];prepare(road)
walls=unary_union([LineString(l) for l in json.load(open('data/closures.json'))]+[LineString(json.load(open('data/divider.json')))])
s,P,hd,c,v=CN.lap();CO=CN.corners(s,P,hd,c,v);NP=len(P)
cones=[]
for k,co in enumerate(CO):
    left=co['turn']>0;seg=LineString([P[i%NP] for i in range(co['start']-5,co['end']+6)]);hc=np.array([np.cos(hd[co['apex']%NP]),np.sin(hd[co['apex']%NP])])
    cand=[i for i in range(n) if seg.distance(Point(Q[i]))<9 and np.dot(F[i],hc)>-.2 and np.hypot(*(Q[i]-P[co['apex']%NP]))<60]
    cand=[i for i in cand if np.dot(F[i],np.array([np.cos(hd[co['start']%NP]),np.sin(hd[co['start']%NP])]))>-.5 or np.dot(F[i],np.array([np.cos(hd[co['end']%NP]),np.sin(hd[co['end']%NP])]))>-.5]
    assert cand,f'turn {k+1}: no racing line found'
    best=None
    for i in cand:
        nI=np.array([-F[i,1],F[i,0]])*(1 if left else -1)          # towards the inside
        for d in np.arange(0,14,.05):
            p=Q[i]+nI*d
            if not contains_xy(road,*p): kind='edge';break
            if walls.distance(Point(p))<.3: kind='barrier';break
        else: continue
        if best is None or d<best[0]: best=(d,i,p,kind)
    d,i,p,kind=best;cones.append(dict(turn=k+1,x=float(p[0]),y=float(p[1]),line_to_edge=float(d),at=kind,line_index=int(i),side='left' if left else 'right'))
    print('turn %2d (%s): apex cone at (%.1f, %.1f), %s %.2f m from the racing line'%(k+1,'left' if left else 'right',*p,'the inside edge is' if kind=='edge' else 'barrier on the inside,',d))
# ---------------------------------------------------------------- the ground under them (top drivable surface)
K=[kn5.read(f'{D}/{f}') for f in('west_lafayette.kn5','lap.kn5')];C=np.array([[q['x'],q['y']] for q in cones]);Z=np.full(len(C),np.nan)
for k_ in K:
    for nd in k_['nodes']:
        if nd['cls']!=2 or not nd['name'].startswith(('1ROAD','1KERB','1PAVED','1GRASS')): continue
        V=np.frombuffer(k_['raw'],'<f4',nd['nv']*11,nd['v']).reshape(-1,11)[:,:3];e=np.column_stack([V[:,0],-V[:,2]])
        if not ((e.min(0)[None]-1<=C)&(C<=e.max(0)[None]+1)).all(1).any(): continue
        T=np.frombuffer(k_['raw'],'<u2',nd['ni'],nd['i']).reshape(-1,3);t=e[T];h=V[T][:,:,1]
        for j,(x,y) in enumerate(C):
            m=(t[:,:,0].min(1)<=x)&(t[:,:,0].max(1)>=x)&(t[:,:,1].min(1)<=y)&(t[:,:,1].max(1)>=y)
            for tt,hh in zip(t[m],h[m]):
                a,b_,c_=tt;v0,v1,v2=b_-a,c_-a,np.array([x,y])-a;den=v0[0]*v1[1]-v0[1]*v1[0]
                if abs(den)<1e-12: continue
                l1=(v2[0]*v1[1]-v2[1]*v1[0])/den;l2=(v0[0]*v2[1]-v0[1]*v2[0])/den
                if min(1-l1-l2,l1,l2)>=-1e-6: z=(1-l1-l2)*hh[0]+l1*hh[1]+l2*hh[2];Z[j]=z if np.isnan(Z[j]) else max(Z[j],z)
assert np.isfinite(Z).all(),'no ground under cones at turns %s'%[cones[j]['turn'] for j in np.nonzero(~np.isfinite(Z))[0]]
# ---------------------------------------------------------------- the cone mesh
TOP=H-R                                                      # where the post's round top starts, above the ground
def vpost(h): return .9*(1-(h-TH)/(TOP-TH))                  # picture row for a height on the post: 0 at the top of the tube, 0.9 at the base
def cone(x,y,z):
    """rows of 11 floats (position, normal, uv, tangent) and triangles: a turned shape (lathe) from a profile of
    (radius, height, picture row): black round base with a bevel, orange tube, round orange top"""
    prof=[[(RB,0,.98),(RB*.9,TH,.98)],[(RB*.9,TH,.98),(R,TH,.98)],[(R,TH,.9),(R,TOP,0)]]
    dome=[(R*np.cos(a_),TOP+R*np.sin(a_),.02*(1-a_/(np.pi/2))) for a_ in np.linspace(0,np.pi/2,6)];dome[-1]=(0.,H,0.)
    prof+=list(zip(dome[:-1],dome[1:]))
    Vs=[];T=[]
    def add(p,nrm,uv): Vs.append([p[0],p[1],-p[2],nrm[0],nrm[1],-nrm[2],uv[0],uv[1],1,0,0]);return len(Vs)-1
    for (r0,h0,v0),(r1,h1,v1) in prof:                       # one band of quads per profile piece, normal at right angles to it
        nr,nh=h1-h0,-(r1-r0);ln=np.hypot(nr,nh);nr,nh=nr/ln,nh/ln
        if nh<-.5: nr,nh=-nr,-nh
        row0=[];row1=[]
        for j in range(SG+1):
            a_=2*np.pi*j/SG;ca,sa=np.cos(a_),np.sin(a_);nm=(nr*ca,nh,nr*sa)
            row0.append(add((x+r0*ca,z+h0,y+r0*sa),nm,(j/SG,v0)));row1.append(add((x+r1*ca,z+h1,y+r1*sa),nm,(j/SG,v1)))
        for j in range(SG): T+=[[row0[j],row1[j+1],row0[j+1]],[row0[j],row1[j],row1[j+1]]]
    return np.array(Vs,'<f4'),np.array(T)
def picture():
    """orange post with a white reflective band and a silver one near the top (top of the picture = top of the tube),
    black at the bottom for the base. Band heights are a guess from the owner's photo."""
    im=np.zeros((256,32,3));im[:]=(240,84,14);v=np.linspace(0,1,256)
    for (a_,b2),c_ in(((.13,.25),(238,238,232)),((.33,.42),(200,202,204))): im[(v>=vpost(TOP-a_*(TOP-TH)))&(v<vpost(TOP-b2*(TOP-TH)))]=c_
    im[v>.9]=(24,24,24);im*=1+np.random.default_rng(5).normal(0,.02,im.shape[:2])[...,None]
    return Image.fromarray(np.clip(im,0,255).astype('u1'))
L=load(f'{D}/lap.kn5');old=[k_ for k_,d in enumerate(L['root']['kids']) if d['name']=='apex_cones']
if old:                                                      # markers already there: keep the material, swap the picture and the shape
    mi=[k_ for k_,m in enumerate(L['mats']) if m['name']=='lap_apex_cone'];tx=[k_ for k_,t in enumerate(L['tex']) if t[0]=='lap_apex_cone.dds']
    assert len(old)==1 and len(mi)==1 and len(tx)==1,'apex markers half there: run from 12_merge.py';mi=mi[0];L['tex'][tx[0]][1]=dds(picture())
    del L['root']['kids'][old[0]];print('replacing the apex markers already in lap.kn5')
else:
    mk=[m for m in L['mats'] if m['name']=='lk_kerb'];assert mk,'the kerb material is not in lap.kn5'
    L['tex'].append(['lap_apex_cone.dds',dds(picture())]);L['mats'].append(dict(mk[0],name='lap_apex_cone',tex=[['txDiffuse',0,'lap_apex_cone.dds']]));mi=len(L['mats'])-1
VV=[];TT=[];o=0
for q,z in zip(cones,Z):
    V_,T_=cone(q['x'],q['y'],float(z));VV.append(V_);TT.append(T_+o);o+=len(V_);q['ground']=float(z)
VV=np.vstack(VV);TT=np.vstack(TT);fn=np.cross(VV[TT[:,1],:3]-VV[TT[:,0],:3],VV[TT[:,2],:3]-VV[TT[:,0],:3])
cen=VV[TT,:3].mean(1);nav=VV[TT,3:6].mean(1);flip=(fn*nav).sum(1)<0;TT[flip]=TT[flip][:,::-1]     # every face looks outwards
L['root']['kids'].append(mesh('apex_cones',VV,TT.ravel(),mi,shadow=1))
if DRY: print('dry run: %d posts, %d triangles, nothing written'%(len(cones),len(TT)));sys.exit()
save(L,f'{D}/lap.kn5')
json.dump(cones,open('data/apex.json','w'),indent=1);print('%d apex posts in lap.kn5 (%d triangles, seen only, no collision)'%(len(cones),len(TT)))
