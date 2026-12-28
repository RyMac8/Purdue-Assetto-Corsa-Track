"""Detailed buildings, step 1, inside Blender: blender -b --factory-startup -P build_hd.py -- <spec.json> <out> [picture] [samples]
Geometry from the spec, one place per surface in the building's own picture (never turned, so siding and brick courses run level), and three bakes: corner shading, shading from above (eaves, porches), what sits just above (sills); place in metres; material. finish_hd.py paints with them.
Window glass has no place there: it shows the shared sheet of interiors."""
import bpy,sys,os,json,math,time,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from hdgeo import Geo
from mathutils.bvhtree import BVHTree
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:];SP=json.load(open(A[0],encoding='utf8'));OUT=A[1];N=int(A[2]) if len(A)>2 else SP.get('picture',1024);SPP=int(A[3]) if len(A)>3 else 48;t0=time.time();MT=SP['mats'];g=Geo(SP);F=g.F
bad=sorted({f['mat'] for f in F if not f['mat'].startswith('glass')}-set(MT))
if bad: print('MISSING MATERIALS',bad);sys.exit(3)
isg=[f['mat'].startswith('glass') for f in F];C={}
for i,f in enumerate(F):
    if isg[i]: continue
    if 'size' in f: f['cu']=f['uv']*f['size']
    elif f['fit']: f['cu']=f['uv']*[np.linalg.norm(f['V'][1]-f['V'][0]),np.linalg.norm(f['V'][3]-f['V'][0])]
    else: f['cu']=f['uv']
    k=f['chart'] if not f['fit'] else f"fit{i}";c=C.setdefault(k,dict(F=[],lo=np.full(2,1e9),hi=np.full(2,-1e9),d=0.,c=0.));c['F'].append(i);c['lo']=np.minimum(c['lo'],f['cu'].min(0));c['hi']=np.maximum(c['hi'],f['cu'].max(0));c['d']=max(c['d'],MT[f['mat']].get('dens',4.) if f['fit'] else MT[f['mat']].get('udens',1.));c['c']=max(c['c'],0. if f['fit'] else MT[f['mat']].get('course',0.))
FP=SP.get('far_px_per_m',6.)
for j,w in enumerate(g.far): C[f'far{j}']=dict(F=[],lo=np.array([0,w['y0']]),hi=np.array([w['L'],w['y1']]),d=None,far=j,c=0.)
K=list(C.values());D=np.array([c['hi']-c['lo'] for c in K]);PAD=SP.get('pad',2)
def pack(s):
    S=[]
    for c,d in zip(K,D): q=s*c['d'] if c['d'] else FP;S.append((max(2,math.ceil(d[0]*q))+2*PAD,max(2,math.ceil(d[1]*q))+2*PAD+math.ceil(c['c']*s)))
    sky=[[0,0,N]];P=[None]*len(K)
    for i in sorted(range(len(K)),key=lambda i:(-S[i][1],-S[i][0])):
        w,h=S[i];best=None
        for a in range(len(sky)):
            x=sky[a][0]
            if x+w>N: break
            y=0;b=a;left=w
            while left>0: y=max(y,sky[b][1]);left-=sky[b][2];b+=1
            if y+h<=N and (best is None or y<best[0]): best=(y,x,a)
        if best is None: return None
        y,x,a=best;P[i]=(x,y);new=[[x,y+h,w]];rest=[];e=x+w
        for q in sky:
            if q[0]+q[2]<=x or q[0]>=e: rest.append(q)
            else:
                if q[0]<x: rest.append([q[0],q[1],x-q[0]])
                if q[0]+q[2]>e: rest.append([e,q[1],q[0]+q[2]-e])
        sky=sorted(rest+new);m=[sky[0]]
        for q in sky[1:]:
            if q[1]==m[-1][1]: m[-1][2]+=q[2]
            else: m.append(q)
        sky=m
    return P
lo,hi=4.,SP.get('max_px_per_m',48.);PK=pack(hi)
if PK: lo=hi
else:
    for _ in range(9):
        m=(lo+hi)/2;p=pack(m)
        if p: lo=m;PK=p
        else: hi=m
PPM=lo
def place(c,p,uv):
    q=PPM*c['d'] if c['d'] else FP;o=np.array(p,float)+PAD
    if c['c']: k=c['c']*PPM;o[1]+=(-(o[1]-c['lo'][1]*PPM))%k                      # courses line up between all walls
    return ((uv-c['lo'])*q+o)/N
for c,p in zip(K,PK):
    for i in c['F']: F[i]['at']=place(c,p,F[i]['cu'])
gi=0
for i,f in enumerate(F):
    if isg[i]:                                                                 # tile of the shared window sheet: glass0 = any, glass17 = that one
        t=f['mat'][5:];t=int(t) if t else 0;x,y=t%8,t//8;f['at']=np.zeros((len(f['V']),2));f['gt']=np.c_[(x+.04+.92*f['uv'][:,0])/8,(y+.04+.92*(1-f['uv'][:,1]))/4]
V=np.vstack([f['V'] for f in F]);of=np.r_[0,np.cumsum([len(f['V']) for f in F])];T=np.vstack([f['T']+o for f,o in zip(F,of)]);TF=np.repeat(np.arange(len(F)),[len(f['T']) for f in F]);UA=np.vstack([f['at'] for f in F]);GU=np.vstack([f.get('gt',np.zeros((len(f['V']),2))) for f in F]);UF=np.vstack([f['uv'] if f['fit'] else np.zeros_like(f['uv']) for f in F]);names=sorted({f['mat'] for f in F});MI=np.array([names.index(f['mat']) for f in F])[TF]
e=V[T];nn=np.cross(e[:,1]-e[:,0],e[:,2]-e[:,0]);ar=np.linalg.norm(nn,axis=1)/2;ok=ar>1e-7;T,TF,MI,nn,ar=T[ok],TF[ok],MI[ok],nn[ok],ar[ok];nn=nn/(2*ar[:,None]);print('zero-size triangles',int((~ok).sum()),'charts',len(K),'packed',round(time.time()-t0,1),'s',flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.use_denoising=False
try:
    P_=bpy.context.preferences.addons['cycles'].preferences;P_.compute_device_type='OPTIX';P_.get_devices()
    for d in P_.devices: d.use=d.type=='OPTIX'
    sc.cycles.device='GPU'
except Exception as x: print('no gpu',x)
G=np.array(SP['ground'],float);M=np.c_[G[:,:2],np.ones(len(G))];co=np.linalg.lstsq(M,G[:,2],rcond=None)[0] if len(G)>2 else np.array([0,0,G[0,2]])
me=bpy.data.meshes.new('b');me.from_pydata(V.tolist(),[],T.tolist())
for n,U in(('a',UA),('f',UF)): l=me.uv_layers.new(name=n);l.data.foreach_set('uv',U[T.ravel()].astype('f4').ravel())
def fattr(n,a): x=me.attributes.new(n,'FLOAT','FACE');x.data.foreach_set('value',np.asarray(a,'f4'))
fattr('mi',MI);O=V.mean(0)
m=bpy.data.materials.new('m');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();nw=nt.nodes.new;ln=nt.links.new;ge=nw('ShaderNodeNewGeometry');sep=nw('ShaderNodeCombineXYZ')
def ao(dist,up,own):
    a=nw('ShaderNodeAmbientOcclusion');a.samples=8;a.inputs['Distance'].default_value=dist
    if up: v=nw('ShaderNodeVectorMath');v.operation='SCALE';ln(ge.outputs['True Normal'],v.inputs[0]);v.inputs['Scale'].default_value=own;w=nw('ShaderNodeVectorMath');w.operation='ADD';ln(v.outputs[0],w.inputs[0]);w.inputs[1].default_value=(0,0,up);z=nw('ShaderNodeVectorMath');z.operation='NORMALIZE';ln(w.outputs[0],z.inputs[0]);ln(z.outputs[0],a.inputs['Normal'])
    return a.outputs['AO']
for k,a in enumerate((ao(.55,0,1),ao(3.5,1.,1.),ao(.5,1.,.55))): ln(a,sep.inputs[k])
at=nw('ShaderNodeAttribute');at.attribute_name='mi';uf=nw('ShaderNodeUVMap');uf.uv_map='f';su=nw('ShaderNodeSeparateXYZ');ln(uf.outputs[0],su.inputs[0]);cm=nw('ShaderNodeCombineXYZ');ln(at.outputs['Fac'],cm.inputs[0]);ln(su.outputs[0],cm.inputs[1]);ln(su.outputs[1],cm.inputs[2]);em=nw('ShaderNodeEmission');o=nw('ShaderNodeOutputMaterial');ln(em.outputs[0],o.inputs[0]);bt=nw('ShaderNodeTexImage');u2=nw('ShaderNodeUVMap');u2.uv_map='a';ln(u2.outputs[0],bt.inputs[0]);nt.nodes.active=bt;bt.select=True;me.materials.append(m)
sN=nw('ShaderNodeSeparateXYZ');ln(ge.outputs['True Normal'],sN.inputs[0]);nz=nw('ShaderNodeCombineXYZ');[ln(sN.outputs[q],nz.inputs[q]) for q in range(3)]
ob=bpy.data.objects.new('b',me);sc.collection.objects.link(ob);c=V[:,:2].mean(0);R=90.;q=[(c[0]+i*R,c[1]+j*R) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))];gm=bpy.data.meshes.new('g');gm.from_pydata([(x,y,float(co@[x,y,1])) for x,y in q],[],[(0,1,2,3)]);sc.collection.objects.link(bpy.data.objects.new('g',gm))
me.uv_layers.active=me.uv_layers['a'];me.uv_layers['a'].active_render=True;bpy.context.view_layer.objects.active=ob;ob.select_set(True);sc.render.bake.use_selected_to_active=False;out={}
for n,src,spp in(('ao',sep.outputs[0],SPP),('pos',ge.outputs['Position'],1),('mat',cm.outputs[0],1),('nor',nz.outputs[0],1)):
    im=bpy.data.images.new(n,N,N,alpha=True,float_buffer=True);im.colorspace_settings.name='Non-Color';im.generated_color=(0,0,0,0);bt.image=im;ln(src,em.inputs[0]);sc.cycles.samples=spp;bpy.ops.object.bake(type='EMIT',margin=0,use_clear=True);px=np.empty(N*N*4,'f4');im.pixels.foreach_get(px);out[n]=px.reshape(N,N,4).copy()
print('baked',round(time.time()-t0,1),'s, pixels per metre %.1f'%PPM)
# ---- far version: what a straight look at every wall meets
bv=BVHTree.FromPolygons(V.tolist(),T.tolist());FV=[];FT=[];FU=[];FN=[];FR=[];Q_=3
for j,w in enumerate(g.far):
    c=C[f'far{j}'];p=PK[list(C).index(f'far{j}')];d=(c['hi']-c['lo'])*FP;W,H=max(2,math.ceil(d[0]))+2*PAD,max(2,math.ceil(d[1]))+2*PAD;S=np.full((H*Q_,W*Q_,5),-1.);n=Vector(w['n'])
    for b in range(H*Q_):
        for a in range(W*Q_):
            q=w['o']+w['u']*np.clip(((a+.5)/Q_-PAD)/FP,.02,w['L']-.02);r=(q[0]+n[0]*2.2,q[1]+n[1]*2.2,float(np.clip(w['y0']+((b+.5)/Q_-PAD)/FP,w['y0']+.02,w['y1']-.02)));h=bv.ray_cast(r,-n,SP.get('far_reach',5.))
            if h[0] is None or abs(nn[h[2]][2])>.9: continue
            t=T[h[2]];x=np.array(h[0]);A_,B_,C_=V[t];v0,v1,v2=B_-A_,C_-A_,x-A_;d00,d01,d11,d20,d21=v0@v0,v0@v1,v1@v1,v2@v0,v2@v1;de=d00*d11-d01*d01;s=(d11*d20-d01*d21)/de;s2=(d00*d21-d01*d20)/de;g_=names[MI[h[2]]].startswith('glass');U=GU if g_ else UA;uv=U[t[0]]*(1-s-s2)+U[t[1]]*s+U[t[2]]*s2;S[b,a]=(*uv,MI[h[2]],float(g_),1.)
    FR.append((p,W,H,S));P=np.array(w['P']);uv=place(c,p,np.c_[(P-w['o'])@w['u'],P[:,2]]);o=sum(map(len,FV));FV.append(P);FU.append(uv);FN.append(np.tile(w['n'],(len(P),1)));FT+=[[o,o+i,o+i+1] for i in range(1,len(P)-1)]
lod=np.array([f['lod'] for f in F])[TF];roof=np.array([f['lod']==0 and not str(f['chart']).startswith('wall_') for f in F])[TF]&(nn[:,2]>.2);gl=np.array(isg)[TF];UV=np.c_[UA[:,0],1-UA[:,1]];gv=np.unique(T[gl]);UV[gv]=GU[gv]
np.savez(f'{OUT}/raw.npz',V=V,T=T,UV=UV,N=nn,gloss=gl.astype(float),lod=lod,roof=roof,mi=MI,names=np.array(names),FV=np.vstack(FV) if FV else np.zeros((0,3)),FN=np.vstack(FN) if FV else np.zeros((0,3)),FU=np.vstack(FU)*[1,-1]+[0,1] if FV else np.zeros((0,2)),FT=np.array(FT).reshape(-1,3),ppm=PPM,n=N,ground=co,**{'b_'+k:v for k,v in out.items()},fp=np.array([p for p,_,_,_ in FR]).reshape(-1,2),**{f'fr{j}':S for j,(_,_,_,S) in enumerate(FR)},q=Q_)
json.dump(dict(solid=g.solid,posts=g.posts,tris=[int((lod<=k).sum()) for k in(2,1)]+[int(len(FT)+roof.sum())],charts=len(K),px_per_m=PPM,seconds=time.time()-t0),open(f'{OUT}/model.json','w'));print('triangles near, middle, far',[int((lod<=k).sum()) for k in(2,1)],int(len(FT)+roof.sum()),'|',round(time.time()-t0,1),'s')
