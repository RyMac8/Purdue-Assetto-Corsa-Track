"""Runs inside Blender in the background: blender -b --factory-startup -P build_blender.py -- <spec.json> <out folder> [picture size] [samples]
Makes the geometry from the spec, gives every surface its own place in one picture, and bakes colour x soft corner shading x light dirt into it (never sunlight: the game moves the sun).
Writes <out>/model.npz and <out>/atlas.png"""
import bpy,sys,os,json,math,time,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from geo import Geo
from mathutils.bvhtree import BVHTree
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:];SP=json.load(open(A[0],encoding='utf8'));OUT=A[1];N=int(A[2]) if len(A)>2 else SP.get('picture',2048);SPP=int(A[3]) if len(A)>3 else 24;t0=time.time();MT=json.load(open(f'{OUT}/mats.json'));g=Geo(SP);F=g.F
bad=sorted({f['mat'] for f in F}-set(MT))
if bad: print('MISSING MATERIALS',bad);sys.exit(3)
# ---- charts
C={}
for i,f in enumerate(F):
    if 'size' in f: f['cu']=f['uv']*f['size']
    elif f['fit']: w=np.linalg.norm(f['V'][1]-f['V'][0]);h=np.linalg.norm(f['V'][3]-f['V'][0]);f['cu']=f['uv']*[w,h]
    else: f['cu']=f['uv']
    k=f['chart'] if not f['fit'] else f"fit{i}";c=C.setdefault(k,dict(F=[],lo=np.full(2,1e9),hi=np.full(2,-1e9),d=0.));c['F'].append(i);c['lo']=np.minimum(c['lo'],f['cu'].min(0));c['hi']=np.maximum(c['hi'],f['cu'].max(0));c['d']=max(c['d'],MT[f['mat']]['dens'])
FP=SP.get('far_px_per_m',10.)
for j,w in enumerate(g.far): C[f'far{j}']=dict(F=[],lo=np.array([0,w['y0']]),hi=np.array([w['L'],w['y1']]),d=None,far=j)
K=list(C.values());D=np.array([c['hi']-c['lo'] for c in K]);PAD=SP.get('pad',2)
def pack(s):
    S=[]
    for c,d in zip(K,D): q=s*c['d'] if c['d'] else FP;w,h=max(2,math.ceil(d[0]*q)),max(2,math.ceil(d[1]*q));r=h>w;S.append(((h if r else w)+2*PAD,(w if r else h)+2*PAD,r))
    sky=[[0,0,N]];P=[None]*len(K)                                        # skyline: x, height, width
    for i in sorted(range(len(K)),key=lambda i:(-S[i][1],-S[i][0])):
        w,h,r=S[i];best=None
        for a in range(len(sky)):
            x=sky[a][0]
            if x+w>N: break
            y=0;b=a;left=w
            while left>0: y=max(y,sky[b][1]);left-=sky[b][2];b+=1
            if y+h<=N and (best is None or y<best[0]): best=(y,x,a)
        if best is None: return None
        y,x,a=best;P[i]=(x,y,r);new=[[x,y+h,w]];rest=[];e=x+w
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
lo,hi=4.,SP.get('max_px_per_m',220.)
print('geometry',round(time.time()-t0,1),'s',flush=True)
for _ in range(12):
    m=(lo+hi)/2;p=pack(m)
    if p: lo=m;PK=p
    else: hi=m
PPM=lo
def place(c,p,uv):
    q=PPM*c['d'] if c['d'] else FP;a=(uv-c['lo'])*q
    if p[2]: a=np.c_[a[:,1],(c['hi']-c['lo'])[0]*q-a[:,0]]
    return (a+np.array(p[:2])+PAD)/N
for c,p in zip(K,PK):
    for i in c['F']: F[i]['at']=place(c,p,F[i]['cu'])
# ---- mesh
V=np.vstack([f['V'] for f in F]);of=np.r_[0,np.cumsum([len(f['V']) for f in F])];T=np.vstack([f['T']+o for f,o in zip(F,of)]);TF=np.repeat(np.arange(len(F)),[len(f['T']) for f in F]);UA=np.vstack([f['at'] for f in F]);UM=np.vstack([f['uv'] if f['fit'] else f['uv']/np.array(MT[f['mat']]['size']) for f in F]);names=sorted({f['mat'] for f in F});MI=np.array([names.index(f['mat']) for f in F])[TF]
e=V[T];nn=np.cross(e[:,1]-e[:,0],e[:,2]-e[:,0]);ar=np.linalg.norm(nn,axis=1)/2;print('zero-size triangles',int((ar<1e-7).sum()));ok=ar>1e-7;T,TF,MI,nn,ar=T[ok],TF[ok],MI[ok],nn[ok],ar[ok];nn=nn/(2*ar[:,None])
print('packed',round(time.time()-t0,1),'s',flush=True);bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=SPP;sc.cycles.use_denoising=False
try:
    P_=bpy.context.preferences.addons['cycles'].preferences;P_.compute_device_type='OPTIX';P_.get_devices()
    for d in P_.devices: d.use=d.type=='OPTIX'
    sc.cycles.device='GPU'
except Exception as x: print('no gpu',x)
me=bpy.data.meshes.new('b');me.from_pydata(V.tolist(),[],T.tolist())
def uvl(n,U): l=me.uv_layers.new(name=n);l.data.foreach_set('uv',U[T.ravel()].astype('f4').ravel())
uvl('m',UM);uvl('a',UA);G=np.array(SP['ground'],float);M=np.c_[G[:,:2],np.ones(len(G))];co=np.linalg.lstsq(M,G[:,2],rcond=None)[0] if len(G)>2 else np.array([0,0,G[0,2]]);zb=V[:,2]-np.c_[V[:,:2],np.ones(len(V))]@co;at=me.attributes.new('zb','FLOAT','POINT');at.data.foreach_set('value',zb.astype('f4'))
me.polygons.foreach_set('material_index',MI.astype('i4'));im=bpy.data.images.new('atlas',N,N,alpha=False);im.generated_color=(.3,.3,.3,1)
for n in names:
    q=MT[n];m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();nw=nt.nodes.new;ln=nt.links.new
    uv=nw('ShaderNodeUVMap');uv.uv_map='m';tx=nw('ShaderNodeTexImage');tx.image=bpy.data.images.load(os.path.abspath(q['file']));ln(uv.outputs[0],tx.inputs[0]);col=tx.outputs[0]
    ao=nw('ShaderNodeAmbientOcclusion');ao.samples=16;ao.inputs['Distance'].default_value=SP.get('ao_distance',1.2);k=.30 if not q['gloss'] else .55;mr=nw('ShaderNodeMapRange');mr.inputs['From Min'].default_value=0;mr.inputs['From Max'].default_value=1;mr.inputs['To Min'].default_value=k;mr.inputs['To Max'].default_value=1.;ln(ao.outputs['AO'],mr.inputs['Value']);f=mr.outputs[0]
    def mul(a,b): x=nw('ShaderNodeMath');x.operation='MULTIPLY';ln(a,x.inputs[0]);(ln(b,x.inputs[1]) if hasattr(b,'links') else setattr(x.inputs[1],'default_value',b));return x.outputs[0]
    if q['dirt']>0 and not q['fit']:                                            # splash dirt near the ground, faint streaks running down, uneven fading
        a=nw('ShaderNodeAttribute');a.attribute_name='zb';gp=nw('ShaderNodeNewGeometry');ns=nw('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=1.7;ns.inputs['Detail'].default_value=5;ln(gp.outputs['Position'],ns.inputs['Vector']);ad=nw('ShaderNodeMath');ad.operation='MULTIPLY_ADD';ln(ns.outputs[0],ad.inputs[0]);ad.inputs[1].default_value=.9;ln(a.outputs['Fac'],ad.inputs[2])
        r=nw('ShaderNodeMapRange');r.inputs['From Min'].default_value=.35;r.inputs['From Max'].default_value=1.25;r.inputs['To Min'].default_value=1-.38*q['dirt'];r.inputs['To Max'].default_value=1.;ln(ad.outputs[0],r.inputs['Value']);f=mul(f,r.outputs[0])
        mp=nw('ShaderNodeMapping');mp.inputs['Scale'].default_value=(6,6,.35);ln(gp.outputs['Position'],mp.inputs[0]);n2=nw('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=1.;n2.inputs['Detail'].default_value=3;ln(mp.outputs[0],n2.inputs['Vector']);r2=nw('ShaderNodeMapRange');r2.inputs['From Min'].default_value=.3;r2.inputs['From Max'].default_value=.7;r2.inputs['To Min'].default_value=1-.20*q['dirt'];r2.inputs['To Max'].default_value=1+.08*q['dirt'];ln(n2.outputs[0],r2.inputs['Value']);f=mul(f,r2.outputs[0])
    vm=nw('ShaderNodeVectorMath');vm.operation='SCALE';ln(col,vm.inputs[0]);ln(f,vm.inputs['Scale']);em=nw('ShaderNodeEmission');ln(vm.outputs[0],em.inputs[0]);o=nw('ShaderNodeOutputMaterial');ln(em.outputs[0],o.inputs[0]);bt=nw('ShaderNodeTexImage');bt.image=im;u2=nw('ShaderNodeUVMap');u2.uv_map='a';ln(u2.outputs[0],bt.inputs[0]);nt.nodes.active=bt;bt.select=True;me.materials.append(m)
ob=bpy.data.objects.new('b',me);sc.collection.objects.link(ob);c=V[:,:2].mean(0);R=60.;q=[(c[0]+i*R,c[1]+j*R) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))];gm=bpy.data.meshes.new('g');gm.from_pydata([(x,y,float(co@[x,y,1])) for x,y in q],[],[(0,1,2,3)]);sc.collection.objects.link(bpy.data.objects.new('g',gm))
me.uv_layers.active=me.uv_layers['a'];me.uv_layers['a'].active_render=True;bpy.context.view_layer.objects.active=ob;ob.select_set(True);sc.render.bake.margin=PAD+1;sc.render.bake.use_selected_to_active=False;bpy.ops.object.bake(type='EMIT',margin=PAD+1);print('baked',round(time.time()-t0,1),'s, pixels per metre %.0f'%PPM)
px=np.empty(N*N*4,'f4');im.pixels.foreach_get(px);px=px.reshape(N,N,4)
# ---- far version: plain walls that carry a small straight-on picture of the full model
bv=BVHTree.FromPolygons(V.tolist(),T.tolist());FV=[];FT=[];FU=[];FN=[]
for j,w in enumerate(g.far):
    c=C[f'far{j}'];p=PK[list(C).index(f'far{j}')];d=(c['hi']-c['lo'])*FP;W,H=max(2,math.ceil(d[0]))+2*PAD,max(2,math.ceil(d[1]))+2*PAD;S=np.zeros((H,W,3));OK=np.zeros((H,W),bool);n=Vector(w['n'])
    for b in range(H):
        for a in range(W):
            q=w['o']+w['u']*np.clip((a-PAD+.5)/FP,.02,w['L']-.02);q=np.array([q[0],q[1],np.clip(w['y0']+(b-PAD+.5)/FP,w['y0']+.02,w['y1']-.02)]);h=bv.ray_cast(Vector(q)+n*1.2,-n,4.)
            if h[0] is None: continue
            t=T[h[2]];A_,B_,C_=V[t];M=np.c_[B_-A_,C_-A_];s=np.linalg.lstsq(M,np.array(h[0])-A_,rcond=None)[0];uv=UA[t[0]]+s[0]*(UA[t[1]]-UA[t[0]])+s[1]*(UA[t[2]]-UA[t[0]]);x,y=np.clip((uv*N).astype(int),0,N-1);r=3;S[b,a]=px[max(y-r,0):y+r+1,max(x-r,0):x+r+1,:3].mean((0,1)) if False else px[y,x,:3];OK[b,a]=True
    if OK.any(): S[~OK]=S[OK].mean(0)
    X0,Y0=p[0],p[1]
    if p[2]: S=np.transpose(S,(1,0,2))[::-1]
    px[Y0:Y0+S.shape[0],X0:X0+S.shape[1],:3]=S
    P=np.array(w['P']);uv=place(c,p,np.c_[(P-w['o'])@w['u'],P[:,2]]);o=sum(map(len,FV));FV.append(P);FU.append(uv);FN.append(np.tile(w['n'],(len(P),1)));FT+=[[o,o+i,o+i+1] for i in range(1,len(P)-1)]
im.pixels.foreach_set(px.ravel());im.filepath_raw=os.path.abspath(f'{OUT}/atlas.png');im.file_format='PNG';im.save()
gl=np.array([MT[f['mat']]['gloss'] for f in F])[TF];lod=np.array([f['lod'] for f in F])[TF];roof=np.array([f['lod']==0 and not str(f['chart']).startswith('wall_') for f in F])[TF]&(nn[:,2]>.2)
np.savez(f'{OUT}/model.npz',V=V,T=T,UV=np.c_[UA[:,0],1-UA[:,1]],N=nn,gloss=gl,lod=lod,roof=roof,FV=np.vstack(FV) if FV else np.zeros((0,3)),FN=np.vstack(FN) if FV else np.zeros((0,3)),FU=np.vstack(FU)*[1,-1]+[0,1] if FV else np.zeros((0,2)),FT=np.array(FT).reshape(-1,3),ppm=PPM)
json.dump(dict(solid=g.solid,posts=g.posts,tris=[int((lod<=k).sum()) for k in(2,1)]+[int(len(FT)+roof.sum())],charts=len(K),px_per_m=PPM,seconds=time.time()-t0),open(f'{OUT}/model.json','w'));print('triangles near, middle, far',[int((lod<=k).sum()) for k in(2,1)],int(len(FT)+roof.sum()),'| charts',len(K),'|',round(time.time()-t0,1),'s')
