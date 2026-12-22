"""Detailed buildings, step 2: finish_hd.py <id>. Paints the building's own picture from the bakes: colour of each material, soft shading in corners and under eaves, splash dirt, streaks under sills and down the walls, faded and slightly different areas. No sunlight. -> out/atlas.png, model.npz"""
from rb import *
from PIL import Image
from scipy.ndimage import map_coordinates,distance_transform_edt
id=int(sys.argv[1]);D=f'{DB}/{id}/out';SP=jload(f'{DB}/{id}.json');z=np.load(f'{D}/raw.npz');MT=SP['mats'];names=[str(n) for n in z['names']];HD=jload('build/hd/hd.json');N=int(z['n']);rng=np.random.default_rng(id%99991);L3=rng.random((32,32,32))
def noise(P,f,o=0.): return map_coordinates(L3,((P*np.asarray(f)+o)%32).reshape(-1,3).T,order=1,mode='grid-wrap').reshape(P.shape[:-1])
def fbm(P,f,o=0.): return (noise(P,f,o)+.5*noise(P,np.asarray(f)*2.1,o+7)+.25*noise(P,np.asarray(f)*4.3,o+13))/1.75
sm=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
ao,pos,mat,nor=(z['b_'+k] for k in('ao','pos','mat','nor'));has=pos[...,3]>.5;iy,ix=distance_transform_edt(~has,return_distances=False,return_indices=True);ao,pos,mat,nor=(a[iy,ix] for a in(ao,pos,mat,nor));P=pos[...,:3].astype(float);P=np.c_[P[...,0].ravel()-P[...,0].mean(),P[...,1].ravel()-P[...,1].mean(),P[...,2].ravel()].reshape(N,N,3);co=z['ground'];zb=pos[...,2]-(pos[...,0]*co[0]+pos[...,1]*co[1]+co[2]);mi=np.clip(np.round(mat[...,0]).astype(int),0,len(names)-1)
MEAN=np.array([[1,1,1] if n.startswith('glass') else HD[MT[n]['det']]['mean'] if not MT[n].get('img') else [1,1,1] for n in names],float)
B=np.array([[128]*3 if n.startswith('glass') or MT[n].get('img') else MT[n]['color'] for n in names],float)/255/MEAN;dirt=np.array([0. if n.startswith('glass') else MT[n].get('dirt',1.) for n in names])[mi];vary=np.array([0. if n.startswith('glass') else MT[n].get('vary',1.) for n in names])[mi];roofm=np.array([not n.startswith('glass') and MT[n]['det']=='shingle' for n in names])[mi]
c=B[mi];A=np.zeros((N,N))
for k,n in enumerate(names):
    if not n.startswith('glass') and MT[n].get('img'):
        q=mi==k;im=np.asarray(Image.open(f"{DB}/{id}/{MT[n]['img']}").convert('RGB'),float)/255;h,w=im.shape[:2];u,v=mat[...,1][q],1-mat[...,2][q];c[q]=np.stack([map_coordinates(im[...,j],[v*h-.5,u*w-.5],order=1,mode='nearest') for j in range(3)],-1);A[q]=1
w=SP.get('weather',1.);flat=np.abs(nor[...,2]);up=nor[...,2]
f1=fbm(P,.32);f2=fbm(P,1.6,3.);st=fbm(P,(3.1,3.1,.22),5.);st2=fbm(P,(7.5,7.5,.35),9.)
c=c*(1+vary[...,None]*w*(.16*(f1-.5)+.09*(f2-.5))[...,None])                                             # faded and darker areas
c=c*(1+vary[...,None]*w*(fbm(P,.21,17.)-.5)[...,None]*np.array([.05,.0,-.09]))                                 # slightly warmer / cooler areas
wall=(1-sm(flat,.35,.7));c=c*(1-(wall*dirt*w*.10*sm(st,.52,.82))[...,None]*np.array([.93,1.,1.1]))              # long streaks down walls
s=(1-sm(zb+1.0*(fbm(P,1.4,21.)-.35),.12,.95))*wall*dirt*w;c=c*(1-s[...,None]*np.array([.20,.23,.28]))            # splash near the ground
sill=np.clip(1-ao[...,2]/.93,0,1)*wall*dirt*w;c=c*(1-(sill*(.25+.75*sm(st2,.38,.70))*.27)[...,None]*np.array([.94,1.,1.08]))   # dirt under sills, ledges and eaves
rs=roofm*w*vary;c=c*(1-(rs*.24*sm(fbm(P,(2.2,2.2,1.1),31.),.52,.8))[...,None]*np.array([1.05,1.,.95]))                 # darker patches on shingles
a1=.52+.48*np.clip(ao[...,0]/.97,0,1)**.9;a2=.60+.40*np.clip(ao[...,1]/np.where(up>.4,.98,np.where(up<-.5,.35,.80)),0,1)**.85;c=c*(a1*a2)[...,None]
at=(c*255).clip(0,255);far=np.array([1.]);sheet=np.asarray(Image.open('build/hd/windows.png').convert('RGB'),float)/255
full=at/255*np.where(A[...,None]>0,1.,MEAN[mi]);F_=np.zeros((0,))
for j,p in enumerate(z['fp']):
    S=z[f'fr{j}'];Q=int(z['q']);x=np.clip((S[...,0]*N).astype(int),0,N-1);y=np.clip((S[...,1]*N).astype(int),0,N-1);col=full[y,x];g=S[...,3]>.5;col[g]=sheet[np.clip((S[...,1][g]*sheet.shape[0]).astype(int),0,sheet.shape[0]-1),np.clip((S[...,0][g]*sheet.shape[1]).astype(int),0,sheet.shape[1]-1)]*.8+np.array([.14,.16,.19]);ok=(S[...,4]>0)[...,None]*1.;H,W=S.shape[0]//Q,S.shape[1]//Q;k=lambda a:a.reshape(H,Q,W,Q,-1).mean((1,3));m=k(ok);v=k(col*ok)/np.maximum(m,1e-6)
    if (m[...,0]>0).any(): iy,ix=distance_transform_edt(m[...,0]<=0,return_distances=False,return_indices=True);v=v[iy,ix]
    at[p[1]:p[1]+H,p[0]:p[0]+W]=v*255;A[p[1]:p[1]+H,p[0]:p[0]+W]=1
Image.fromarray(np.dstack([at,A*255]).clip(0,255).round().astype('u1')[::-1],'RGBA').save(f'{D}/atlas.png')
np.savez(f'{D}/model.npz',**{k:z[k] for k in('V','T','UV','N','gloss','lod','roof','mi','names','FV','FN','FU','FT','ppm','n')});print('painted',id)
