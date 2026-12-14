"""Windows and doors as small 3D models (frames, glass, blinds, rooms behind), rendered straight on: blender -b -P scripts/blender_windows.py -> data/wincells/<row>_<col>.png
The street mirrored in the glass is a picture of this track itself (data/reflect.png, made by skin.py)."""
import bpy,numpy as np,os,sys,math
OUT=os.path.abspath('data/wincells');os.makedirs(OUT,exist_ok=True);N=int(os.environ.get('RES',512));bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=128;sc.cycles.use_denoising=True
try:
    P=bpy.context.preferences.addons['cycles'].preferences;P.compute_device_type='OPTIX';P.get_devices()
    for d in P.devices: d.use=d.type=='OPTIX'
    sc.cycles.device='GPU'
except Exception as e: print('no gpu',e)
sc.render.resolution_x=sc.render.resolution_y=N;sc.render.image_settings.file_format='PNG';sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.80,.90,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.75
L=bpy.data.lights.new('sun','SUN');L.energy=1.9;L.angle=.03;lo=bpy.data.objects.new('sun',L);lo.rotation_euler=(math.radians(48),math.radians(-22),0);sc.collection.objects.link(lo)
c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=1.;co=bpy.data.objects.new('c',c);co.location=(.5,-4,.5);co.rotation_euler=(math.pi/2,0,0);sc.collection.objects.link(co);sc.camera=co
lin=lambda c:tuple(((v/255)/12.92 if v<11 else ((v/255+.055)/1.055)**2.4) for v in c)
MC={}
def mat(col,rough=.5,emit=0.):
    k=(col,rough,emit)
    if k in MC: return MC[k]
    m=bpy.data.materials.new('m');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*lin(col),1);b.inputs['Roughness'].default_value=rough
    if emit: b.inputs['Emission Color'].default_value=(*lin(col),1);b.inputs['Emission Strength'].default_value=emit
    MC[k]=m;return m
def glassmat(seed,k):
    m=bpy.data.materials.new('glass');m.use_nodes=True;t=m.node_tree;t.nodes.clear();n=t.nodes.new;l=t.links.new;r=np.random.default_rng(seed);co_=n('ShaderNodeTexCoord');mp=n('ShaderNodeMapping');mp.inputs['Location'].default_value=(r.uniform(0,.6),.0,0);mp.inputs['Scale'].default_value=(.5,.92,1);im=n('ShaderNodeTexImage');im.image=bpy.data.images.load(os.path.abspath('data/reflect.png'),check_existing=True);im.extension='MIRROR'
    cb=n('ShaderNodeCombineXYZ');sp=n('ShaderNodeSeparateXYZ');g=n('ShaderNodeNewGeometry');l(g.outputs['Position'],sp.inputs[0]);l(sp.outputs[0],cb.inputs[0]);l(sp.outputs[2],cb.inputs[1]);l(cb.outputs[0],mp.inputs[0]);l(mp.outputs[0],im.inputs[0]);e=n('ShaderNodeEmission');l(im.outputs[0],e.inputs[0]);e.inputs[1].default_value=1.05;tr=n('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.80,.87,.86,1);x=n('ShaderNodeMixShader');x.inputs[0].default_value=k;l(tr.outputs[0],x.inputs[1]);l(e.outputs[0],x.inputs[2]);o=n('ShaderNodeOutputMaterial');l(x.outputs[0],o.inputs[0]);return m
def box(x0,x1,z0,z1,y0,y1,m,bev=.0):
    """front face at y0 (towards the viewer is minus)"""
    V=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)];F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)];me=bpy.data.meshes.new('b');me.from_pydata(V,[],F);me.materials.append(m);o=bpy.data.objects.new('b',me);sc.collection.objects.link(o)
    if bev: b=o.modifiers.new('v','BEVEL');b.width=bev;b.segments=2
    return o
def frame(x0,x1,z0,z1,w,y0,y1,m,bev=.004,bottom=None):
    b=w if bottom is None else bottom;box(x0,x0+w,z0,z1,y0,y1,m,bev);box(x1-w,x1,z0,z1,y0,y1,m,bev);box(x0+w,x1-w,z1-w,z1,y0,y1,m,bev);box(x0+w,x1-w,z0,z0+b,y0,y1,m,bev)
def room(x0,x1,z0,z1,y,col=(120,112,100),deep=1.):
    for a in((x0-.6,x1+.6,z0-.7,z1+.3,y+deep,y+deep+.02),(x0-.62,x0-.6,z0-.7,z1+.3,y,y+deep),(x1+.6,x1+.62,z0-.7,z1+.3,y,y+deep),(x0-.6,x1+.6,z0-.72,z0-.7,y,y+deep),(x0-.6,x1+.6,z1+.3,z1+.32,y,y+deep)): box(*a,mat(col,.9))
def curtain(x0,x1,z0,z1,y,col,seed):
    r=np.random.default_rng(seed);n=60;X=np.linspace(x0,x1,n);ph=np.cumsum(r.uniform(.4,1.1,n));Y=y+.018*np.sin(ph);V=[(a,b,z) for z in(z0,z1) for a,b in zip(X,Y)];F=[(i,i+1,n+i+1,n+i) for i in range(n-1)];me=bpy.data.meshes.new('c');me.from_pydata(V,[],F);me.materials.append(mat(col,.9));sc.collection.objects.link(bpy.data.objects.new('c',me))
def blinds(x0,x1,z0,z1,y,col):
    z=z1
    while z>z0: o=box(x0,x1,-.011,.011,-.001,.001,mat(col,.6));o.location=(0,y,z);o.rotation_euler=(math.radians(-38),0,0);z-=.024
def plane(x0,x1,z0,z1,y,m): me=bpy.data.meshes.new('g');me.from_pydata([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[],[(0,1,2,3)]);me.materials.append(m);sc.collection.objects.link(bpy.data.objects.new('g',me))
def window(col,tr,muntin,seed):
    """double-hung window with casing, sill, two sashes"""
    m=mat(col,.45);box(-.05,.105,-.05,1.05,-.02,.10,m,.004);box(.895,1.05,-.05,1.05,-.02,.10,m,.004);box(.105,.895,.905,1.05,-.024,.10,m,.004);box(-.05,1.05,.055,.085,-.06,.10,m,.005);box(-.05,1.05,-.05,.055,-.015,.10,m,.003)
    frame(.105,.895,.49,.905,.030,.030,.055,m);frame(.105,.895,.085,.515,.030,.005,.030,m,bottom=.045)
    if muntin: box(.489,.511,.52,.88,.032,.05,m,.002)
    plane(.13,.87,.515,.88,.045,glassmat(seed,.30));plane(.13,.87,.125,.49,.02,glassmat(seed,.30));room(.1,.9,.08,.9,.09)
    if tr=='curtain': curtain(.10,.36,.05,.95,.13,(214,206,190),seed);curtain(.64,.90,.05,.95,.13,(214,206,190),seed+1)
    if tr=='blinds': blinds(.11,.89,.36,.90,.11,(226,222,210))
    if tr=='blindsfull': blinds(.11,.89,.09,.90,.11,(222,218,206))
    if tr=='shade': box(.11,.89,.60,.90,.11,.115,mat((224,216,196),.9))
def door(col,seed):
    t=mat((230,228,221),.45);m=mat(col,.4);frame(-.02,1.02,-.2,1.02,.115,-.03,.08,t);box(.095,.905,-.2,.905,.03,.08,m)
    for i in(0,1):
        for a,b in((.06,.24),(.30,.50)): x=.15+i*.37;frame(x,x+.33,a,b,.022,.018,.04,m,.006);box(x+.045,x+.285,a+.045,b-.045,.022,.04,m,.008)
    frame(.15,.85,.58,.86,.03,.012,.04,m,.006);plane(.18,.82,.61,.83,.028,glassmat(seed,.5));box(.86,.885,.40,.425,-.03,.03,mat((196,172,110),.25),.008);box(.08,.92,-.02,.02,-.05,.03,mat((150,146,138),.7))
def shop(seed,two=True,fr=(66,68,70)):
    m=mat(fr,.35);frame(0,1,0,1,.035,-.03,.05,m,.003,bottom=.12);room(0,1,0,1,.06,(150,146,138),2.2);r=np.random.default_rng(seed)
    if two: box(.478,.522,.12,.965,-.03,.05,m,.003);box(.43,.44,.36,.60,-.07,-.055,mat((170,172,174),.3),.003);box(.56,.57,.36,.60,-.07,-.055,mat((170,172,174),.3),.003)
    for k in range(3): z=.62+.0*k;box(-.3,1.3,.97,.985,.5+k*.6,.6+k*.6,mat((255,250,235),.5,5.))
    for k in range(5):
        x=r.uniform(-.1,.85);h=r.uniform(.25,.5);box(x,x+r.uniform(.15,.3),-.2,h,.9,1.2,mat((int(r.integers(90,150)),int(r.integers(90,140)),int(r.integers(85,130))),.7))
    plane(.035,.965,.12,.965,.01,glassmat(seed,.30))
def patio(seed):
    m=mat((216,213,204),.45);frame(0,1,0,1,.06,-.03,.05,m);box(.475,.525,.06,.94,-.02,.05,m,.004);room(0,1,0,1,.08);curtain(.05,.20,.0,1.,.12,(210,204,190),seed);curtain(.80,.95,0.,1.,.12,(210,204,190),seed+3);plane(.06,.94,.06,.94,.02,glassmat(seed,.36))
def garage():
    m=mat((222,220,212),.5);box(-.1,1.1,-.1,1.1,.02,.06,m)
    for j in range(4):
        for i in range(4): x=.045+i*.235;z=.045+j*.238;frame(x,x+.205,z,z+.190,.018,.008,.03,m,.006);box(x+.032,x+.173,z+.032,z+.158,.012,.03,m,.008)
    for j in range(1,4): box(-.1,1.1,.018+j*.238,.026+j*.238,.012,.03,mat((120,118,112),.8))
def office(seed): m=mat((64,66,69),.35);frame(0,1,0,1,.045,-.02,.05,m,.003);room(0,1,0,1,.08,(110,112,112),1.6);box(-.2,1.2,.93,.945,.5,.6,mat((255,250,235),.5,3.));blinds(.04,.96,.70,.96,.10,(190,190,184)) if seed%2 else None;plane(.045,.955,.045,.955,.01,glassmat(seed,.42))
T=[(232,231,225),(226,222,208),(92,80,66),(60,62,64)];TR=['blinds','curtain','blindsfull','shade','curtain','blindsfull','none','blinds']
JOBS=[((r,k),lambda r=r,k=k:window(T[k],TR[r*4+k],r==1,10+r*4+k)) for r in(0,1) for k in range(4)]+[((2,k),lambda k=k,q=q:door(q,30+k)) for k,q in enumerate([(120,44,36),(232,230,222),(52,66,84),(72,54,40)])]+[((3,0),lambda:shop(41)),((3,1),lambda:patio(42)),((3,2),garage),((3,3),lambda:office(45))]
for (r,k),f in JOBS:
    for o in list(sc.collection.objects):
        if o not in(lo,co): bpy.data.objects.remove(o)
    f();sc.render.filepath=f'{OUT}/{r}_{k}.png';bpy.ops.render.render(write_still=True);print('CELL',r,k,flush=True)
