"""Branch pictures for the trees, rendered from CC0 leaf photos (ambientCG LeafSet024, LeafSet010, LeafSet019): blender -b -P scripts/blender_leaves.py -> data/leafcells/<col>_<row>.png (transparent)"""
import bpy,numpy as np,os,sys,math
A=os.path.abspath('data/cc0');OUT=os.path.abspath('data/leafcells');os.makedirs(OUT,exist_ok=True);N=int(os.environ.get('RES',1024))
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=int(os.environ.get('SPP',96));sc.cycles.use_denoising=False;sc.cycles.transparent_max_bounces=48
try:
    P=bpy.context.preferences.addons['cycles'].preferences;P.compute_device_type='OPTIX';P.get_devices()
    for d in P.devices: d.use=d.type=='OPTIX'
    sc.cycles.device='GPU'
except Exception as e: print('no gpu',e)
sc.render.film_transparent=True;sc.render.resolution_x=sc.render.resolution_y=N;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.87,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=1.0
L=bpy.data.lights.new('sun','SUN');L.energy=3.4;L.angle=.06;lo=bpy.data.objects.new('sun',L);lo.rotation_euler=(math.radians(38),math.radians(-18),0);sc.collection.objects.link(lo)
c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=2.;co=bpy.data.objects.new('c',c);co.location=(0,-6,0);co.rotation_euler=(math.pi/2,0,0);sc.collection.objects.link(co);sc.camera=co
def leafmat(name):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();n=t.nodes.new;l=t.links.new
    im=n('ShaderNodeTexImage');im.image=bpy.data.images.load(f'{A}/{name}/{name}_2K-JPG_Color.jpg');op=n('ShaderNodeTexImage');op.image=bpy.data.images.load(f'{A}/{name}/{name}_2K-JPG_Opacity.jpg');op.image.colorspace_settings.name='Non-Color'
    at=n('ShaderNodeAttribute');at.attribute_name='tint';mx=n('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1.;l(im.outputs[0],mx.inputs[6]);l(at.outputs['Color'],mx.inputs[7])
    d=n('ShaderNodeBsdfDiffuse');tr=n('ShaderNodeBsdfTranslucent');g=n('ShaderNodeMixShader');g.inputs[0].default_value=.38;l(mx.outputs[2],d.inputs[0]);l(mx.outputs[2],tr.inputs[0]);l(d.outputs[0],g.inputs[1]);l(tr.outputs[0],g.inputs[2])
    tp=n('ShaderNodeBsdfTransparent');h=n('ShaderNodeMixShader');l(op.outputs[0],h.inputs[0]);l(tp.outputs[0],h.inputs[1]);l(g.outputs[0],h.inputs[2]);o=n('ShaderNodeOutputMaterial');l(h.outputs[0],o.inputs[0]);return m
def twigmat():
    m=bpy.data.materials.new('twig');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.065,.045,.03,1);b.inputs['Roughness'].default_value=.9;return m
MT={k:leafmat(k) for k in('LeafSet024','LeafSet010','LeafSet019')};TW=twigmat()
# where one leaf sits in the photo: centre u, v (from the top), half width, half height, angle of the stem
G=1/500;C24=[(84,82),(249,82),(415,82),(83,250),(250,250),(414,250),(81,417),(248,417)];LEAF={'LeafSet024':[(x*G,y*G,62*G,82*G,0.) for x,y in C24],'LeafSet010':[(134*G,118*G,101*G,104*G,0.),(368*G,118*G,90*G,104*G,0.),(130*G,372*G,94*G,122*G,0.),(374*G,372*G,80*G,122*G,0.)],'LeafSet019':[(249*G,84*G,106*G,50*G,0.),(242*G,230*G,208*G,74*G,0.),(243*G,404*G,224*G,84*G,0.)]}
def mesh(name,V,F,U,T,mat):
    V=np.asarray(V,float).reshape(-1,3);me=bpy.data.meshes.new(name);me.from_pydata(V.tolist(),[],np.asarray(F).reshape(-1,4).tolist());uv=me.uv_layers.new(name='uv');uv.data.foreach_set('uv',np.asarray(U,float).ravel());a=me.color_attributes.new('tint','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.asarray(T,float).ravel());me.materials.append(mat);o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);return o
def twig(P,r0,r1):
    cu=bpy.data.curves.new('t','CURVE');cu.dimensions='3D';cu.bevel_depth=1.;cu.bevel_resolution=1;s=cu.splines.new('POLY');s.points.add(len(P)-1)
    for i,p in enumerate(P): s.points[i].co=(*p,1);s.points[i].radius=r0+(r1-r0)*i/(len(P)-1)
    cu.materials.append(TW);o=bpy.data.objects.new('t',cu);sc.collection.objects.link(o)
unit=lambda v:v/(np.linalg.norm(v)+1e-9)
def cluster(seed,kind,size,n,tint,dark,droop=.25):
    """a bough: limbs fanning out from the middle, twigs on the limbs, leaves on the twigs, hanging a little"""
    r=np.random.default_rng(seed);V=[];F=[];U=[];T=[];ends=[]
    for i in range(17):
        a=i*2*np.pi/17+r.normal()*.16;d=unit(np.array([np.cos(a),r.normal()*.5,np.sin(a)]));ln=r.uniform(.55,.98);p=np.array([r.normal()*.07,0,-.08+r.normal()*.07])+d*.03;Q=[p.copy()]
        for k in range(7): d=unit(d+r.normal(size=3)*.16+[0,0,-.03*k]);p=p+d*ln/7;Q.append(p.copy())
        twig(Q,.008,.0025)
        for k in range(1,8):
            for _ in range(4):
                e=unit(unit(Q[k]-Q[k-1])+r.normal(size=3)*.75);q=Q[k].copy();R=[q.copy()]
                for j in range(4): e=unit(e+r.normal(size=3)*.2+[0,0,-.06]);q=q+e*r.uniform(.04,.075);R.append(q.copy())
                if np.hypot(q[0],q[2])>.95+.03*np.sin(5*np.arctan2(q[2],q[0])+seed): continue
                twig(R,.0035,.0015);ends+=[(np.array(R[j]),e) for j in range(1,5)]
    for i in range(n):
        p,e=ends[r.integers(len(ends))];p=p+r.normal(size=3)*[.022,.022,.018];s=size*r.uniform(.7,1.2);cu,cv,hw,hh,_=LEAF[kind][r.integers(len(LEAF[kind]))];m=max(hw,hh)
        up=unit(e*.5+r.normal(size=3)*.8+[0,0,-droop]);nn=unit(r.normal(size=3)*.55+[0,-.35,.85]);sd=unit(np.cross(up,nn));nn=np.cross(sd,up);tip=p+up*2*s*hh/m;wd=sd*s*hw/m;mid=(p+tip)/2+nn*s*.10
        if max(abs(tip[0]),abs(tip[2]))>.97: continue
        b=len(V);V+=[p-wd,p+wd,mid+wd,mid-wd,tip+wd,tip-wd];F+=[[b,b+1,b+2,b+3],[b+3,b+2,b+4,b+5]];u=lambda x,y:(x,1-y);x0,x1,y0,y1=cu-hw,cu+hw,cv-hh,cv+hh;U+=[u(x0,y1),u(x1,y1),u(x1,cv),u(x0,cv),u(x0,cv),u(x1,cv),u(x1,y0),u(x0,y0)]
        g=np.array(tint)*r.uniform(.78,1.2)*[1+r.normal()*.10,1+r.normal()*.04,1+r.normal()*.08]*dark;T+=[[*np.clip(g,0,2),1]]*6
    mesh('leaves',V,F,U,T,MT[kind])
def spray(seed,tint,dark):
    """one flat evergreen bough, trunk end at the left, tip at the right"""
    r=np.random.default_rng(seed);V=[];F=[];U=[];T=[];kind='LeafSet019';twig([(-1,0,0),(-.3,.0,.01),(.4,0,0),(.96,0,-.02)],.016,.003)
    def put(p,d,ln,lift):
        cu,cv,hw,hh,_=LEAF[kind][r.integers(1,3)];d=unit(d);sd=unit(np.cross(d,[0,1.,0]));sd=unit(sd+np.array([0,r.normal()*.35,0]));wd=sd*ln*hh/hw/2*1.15;q=p+d*ln;b=len(V);V.extend([p-wd,p+wd,q+wd,q-wd]);F.append([b,b+1,b+2,b+3]);f=r.random()<.5;y0,y1=(cv-hh,cv+hh) if f else (cv+hh,cv-hh);x0,x1=cu-hw,cu+hw;U.extend([(x1,1-y0),(x1,1-y1),(x0,1-y1),(x0,1-y0)]);g=np.array(tint)*r.uniform(.72,1.15)*dark*[1+r.normal()*.06,1,1+r.normal()*.08];T.extend([[*g,1]]*4)
    for lay in(0,1,2):
        for x in np.arange(-.96,.94,.055):
            for s in(1,-1):
                ln=(.92*(1-(x+1)/2)**.75+.10)*r.uniform(.78,1.);ang=math.radians(r.uniform(48,64));d=np.array([math.cos(ang),r.normal()*.12,s*math.sin(ang)]);p=np.array([x+r.normal()*.012,.05*lay+r.normal()*.02,0]);m=max(1,int(ln/.26))
                tipz=min(ln,.95/max(abs(d[2]),.1));twig([p,p+unit(d)*tipz*.6],.004,.0015)
                for k in range(m):
                    q=p+unit(d)*tipz*k/m
                    for t in(-.5,0,.5) if lay<2 else (0,):
                        e=unit(d);e=np.array([e[0]*math.cos(t)-e[2]*math.sin(t),e[1],e[0]*math.sin(t)+e[2]*math.cos(t)]);l=min(.34,tipz*.55+.06);z=q+e*l
                        if abs(z[2])<.97 and z[0]<.985: put(q,e,l,0)
    mesh('needles',V,F,U,T,MT[kind])
JOBS=[('0_0',lambda:cluster(1,'LeafSet024',.034,5200,(.80,.86,.62),1.)),('0_1',lambda:cluster(2,'LeafSet024',.034,5200,(.62,.74,.52),.62)),('1_0',lambda:cluster(3,'LeafSet010',.045,3300,(.78,.86,.75),1.)),('1_1',lambda:cluster(4,'LeafSet010',.045,3400,(.62,.74,.62),.62)),('2_0',lambda:cluster(5,'LeafSet024',.026,6800,(1.,.98,.60),1.05,.45)),('2_1',lambda:cluster(6,'LeafSet024',.026,6800,(.78,.84,.5),.62,.45)),('3_0',lambda:spray(7,(.80,.88,.9),.95)),('3_1',lambda:spray(8,(.66,.78,.8),.60))]
for nm,f in JOBS:
    if len(sys.argv)>1 and '--' in sys.argv and nm not in sys.argv[sys.argv.index('--')+1:]: continue
    for o in list(sc.collection.objects):
        if o not in(lo,co): bpy.data.objects.remove(o)
    f();sc.render.filepath=f'{OUT}/{nm}.png';bpy.ops.render.render(write_still=True);print('CELL',nm,flush=True)
