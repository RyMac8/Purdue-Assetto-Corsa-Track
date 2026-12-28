"""The town and South campus as seen from kilometres away: one coarse sheet a little below the real ground, with a picture taken straight from above of the finished ground -> build/land/town.pkl
Free roam stops drawing the detailed town ground beyond about 1.3 km; this sheet is what stays."""
import os;os.environ['SKIP']='^(?!1GRASS|1ROAD|1PAVED)';os.environ['REACH']='9000'
from land_kit import *
import land_check as LC
from scipy.ndimage import minimum_filter as MNF
F=['build/final/west_lafayette/west_lafayette.kn5','x/south/build/final/west_lafayette/west_lafayette.kn5'];ST=40.;PX=3.
def top(b,w,h):
    """picture from straight above, colours only"""
    from eye import Near
    import moderngl
    s=Near(F,[((b[0]+b[2])/2,(b[1]+b[3])/2,0)],cap=128);x0,x1,z0,z1=b[0],b[2],-b[3],-b[1];M=np.zeros((4,4));M[0,0]=2/(x1-x0);M[0,3]=-(x0+x1)/(x1-x0);M[1,2]=-2/(z1-z0);M[1,3]=(z0+z1)/(z1-z0);M[2,1]=-1/500.;M[3,3]=1
    fb=s.x.framebuffer([s.x.texture((w*2,h*2),4)],s.x.depth_renderbuffer((w*2,h*2)));fb.use();fb.clear(0,0,0,0)
    for m in s.ms: m['near']=m['far']=0
    s.x.enable(moderngl.DEPTH_TEST);s.x.disable(moderngl.CULL_FACE);s.draw(M,np.eye(4),np.array([(x0+x1)/2,200.,(z0+z1)/2]),np.array([0,1.,0]),fb,False,raw=1)
    a=np.frombuffer(fb.color_attachments[0].read(),'u1').reshape(h*2,w*2,4)[::-1];return a
if __name__=='__main__':
    S=pickle.load(open(f'{D}/shapes.pkl','rb'));hv=S['have'];g=hv.buffer(45);x0,y0,x1,y1=[np.floor(v/ST)*ST for v in g.bounds];x1+=ST;y1+=ST;nx,ny=int((x1-x0)/ST),int((y1-y0)/ST);w,h=1024,1024
    m_=np.load(f'{D}/mesh.npz');t_=m_['tri'];V_=np.column_stack([m_['q'][:,0],m_['z'],-m_['q'][:,1]]);c_=m_['q'][t_].mean(1);t_=t_[(c_[:,0]>x0-60)&(c_[:,0]<x1+60)&(c_[:,1]>y0-60)&(c_[:,1]<y1+60)&(m_['lab']>=0)];A=np.vstack([t for f in F for t,n in LC.tris([f])[0]]+[V_[t_]]);print('ground triangles',len(A));f=10.;X,Y=np.meshgrid(np.arange(x0,x1+.1,f),np.arange(y0,y1+.1,f));zl=LC.drop(np.vstack([V_[t_]]),np.column_stack([X.ravel(),Y.ravel()]))[0].reshape(X.shape);z=LC.drop(A,np.column_stack([X.ravel(),Y.ravel()]))[0].reshape(X.shape);z=np.fmin(z,zl);n_=np.isnan(z);z[n_]=np.nan
    zz=np.where(n_,1e9,z);k=int(ST/f);lo=MNF(zz,2*k+1,mode='nearest')[::k,::k]-1.2;lo[lo>1e8]=np.nan
    from scipy.ndimage import distance_transform_edt as EDT
    q=EDT(np.isnan(lo),return_distances=False,return_indices=True);lo=lo[tuple(q)]
    a=top((x0,y0,x1,y1),w,h);im=a[...,:3].astype('f4');ok=a[...,3]>0;q=EDT(~ok,return_distances=False,return_indices=True);im=im[tuple(q)];im=Image.fromarray(im.astype('u1')).resize((w,h),Image.LANCZOS);im.save('data/expand/v_town.jpg',quality=88);print('seen from above %.0f%%'%(100*ok.mean()))
    O=Out(1e6);O.mat('town_far',O.tex('town_far.dds',im),mesh=dict(shadow=False),ksAmbient=.40,ksDiffuse=.40,ksSpecular=0.)
    GX,GY=np.meshgrid(x0+np.arange(nx+1)*ST,y0+np.arange(ny+1)*ST);V=np.column_stack([GX.ravel(),lo.ravel(),-GY.ravel()]);uv=np.column_stack([(GX.ravel()-x0)/(x1-x0),1-(GY.ravel()-y0)/(y1-y0)]);prepare(g);T=[]
    gy,gx=np.gradient(lo,ST);N=np.column_stack([-gx.ravel(),np.ones(lo.size),gy.ravel()]);N/=np.linalg.norm(N,axis=1)[:,None]
    for j in range(ny):
        for i in range(nx):
            if not g.intersects(box(x0+i*ST,y0+j*ST,x0+(i+1)*ST,y0+(j+1)*ST)): continue
            a_=j*(nx+1)+i;T+=[[a_,a_+1,a_+nx+2],[a_,a_+nx+2,a_+nx+1]]
    T=np.array(T);c=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);T[c[:,1]<0]=T[c[:,1]<0][:,::-1];u,ix=np.unique(T,return_inverse=True);O.add('town_far',V[u],N[u],uv[u],ix.reshape(-1,3),at=(-1000,0));O.save('town')
