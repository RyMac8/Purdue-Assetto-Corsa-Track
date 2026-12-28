"""Pavement edges and lane lines measured on the unrolled 0.15 m photo (land_strips.py) -> data/expand/land/edges.pkl
{road: s (every 3 m), l, r = pavement edges, marks = lines with colour, offset, width and dash}; offsets from the first centre line (roads_a.pkl)"""
from land import *
import pickle
from land_strips import DS,DO,HALF,SO
from scipy.ndimage import median_filter as MF
ST=3.;OFF=np.arange(-HALF+DO/2,HALF,DO);NC=len(OFF)
LINED={1,2,3,5,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26}               # Kerber Road, 550 West, Division Road, 750 West and 125 North carry no paint on the photo
def path(E,lo,hi,stiff=1.,step=2,c0=None,pull=0.):
    """best continuous line through a score picture; lo, hi = allowed columns per row"""
    n,m=E.shape;C=np.arange(m);big=1e5;lo=np.clip(np.asarray(lo,float),1,m-3);hi=np.clip(np.maximum(hi,lo+1),2,m-2);ok=(C[None]>=lo[:,None])&(C[None]<=hi[:,None]);e=np.where(ok,E-(0 if c0 is None else pull*abs(C[None]-c0[:,None])*DO),-big);S_=e[0].copy();B=np.zeros((n,m),'i2')
    for i in range(1,n):
        best=S_.copy();b=C.copy()
        for d in range(1,step+1):
            for g in(-d,d):
                q=np.full(m,-big*9.);q[max(g,0):m+min(g,0)]=S_[max(-g,0):m-max(g,0)]-stiff*d;u=q>best;best=np.where(u,q,best);b=np.where(u,np.clip(C-g,0,m-1),b)
        S_=e[i]+best;B[i]=b
    j=int(S_.argmax());o=np.zeros(n,int)
    for i in range(n-1,-1,-1): o[i]=j;j=B[i,j]
    return o
def rows(v,q): n=len(v)//q;return v[:n*q].reshape(n,q,*v.shape[1:])
def paved(v,one):
    """share of road colour per 3 m and column; the road / verge direction in colour space is learnt every 900 m, so shadows count little"""
    a=np.log(rows(v,int(ST/DS)).astype('f4')+6);a=np.median(a,1);n=len(a);T=np.zeros((n,NC),'f4');w=np.zeros(n);L=300;ctr=abs(OFF)<1.8;out=(OFF>12.5)|((OFF<-12.5) if not one else False)
    for i in range(0,max(n-L//2,1),L//2):
        j=slice(i,min(i+L,n));x,y=a[j][:,ctr].reshape(-1,3),a[j][:,out].reshape(-1,3);y=y[y[:,0]>2.2];mx,my=np.median(x,0),np.median(y,0);S_=np.cov(x.T)+np.cov(y.T)+np.eye(3)*2e-4;g=np.linalg.solve(S_,mx-my);p=(a[j]@g-(my@g))/((mx-my)@g+1e-9);k=np.minimum(np.arange(len(p))+1,np.arange(len(p))[::-1]+1)[:,None];T[j]+=np.clip(p,-.5,1.5)*k;w[j]+=k[:,0]
    return T/w[:,None]
def side(T,h0,far,sg):
    """pavement edge on one side: inside looks like road all the way from the lane, outside like verge"""
    t=T if sg>0 else T[:,::-1];k=int(1.2/DO);cs=np.cumsum(np.pad(np.clip(t,0,1),((0,0),(1,0))),1);m=NC//2;c=np.arange(NC);inn=(cs[:,c]-cs[:,np.maximum(c-k,0)])/k;outw=(cs[:,np.minimum(c+k,NC)]-cs[:,c])/k;run=(cs[:,c]-cs[:,[m+10]])/np.maximum(c-m-10,1);E=GF((inn-outw)+.8*np.minimum(run-.75,0)*2,(1.5,1.));lo=np.full(len(t),m+int(2.2/DO));hi=np.full(len(t),m+int(far/DO));hi=np.minimum(hi,NC-3)
    p=path(E*6,lo,hi,1.2,4,None);v=OFF[p]-DO/2;return v*sg if sg>0 else -v,np.take_along_axis(E,p[:,None],1)[:,0]
def ridge(a):
    """narrow bright stripe: brighter than 0.3-0.5 m beside it on both sides, and than the wider surrounding"""
    c=GF1(a,.7,axis=1);R=lambda s:np.roll(c,s,1);L=(R(3)+R(4)+R(5))/3;Q=(R(-3)+R(-4)+R(-5))/3;o=c-np.maximum(L,Q);o[:,:8]=o[:,-8:]=0;return o
def lines(k,r,v,l,rr,one):
    q=int(ST/DS);n=len(v)//q;f=v[:n*q].astype('f4');W=np.clip(ridge(f.min(2)),-3,12);Y=np.clip(ridge((f[...,0]+f[...,1])/2-1.*f[...,2]),-3,10);w=rows(W,q).mean(1);y=rows(Y,q).mean(1)+.25*np.clip(rows(W,q).mean(1),-3,4);col=lambda o:(np.asarray(o)+HALF)/DO-.5;s=(np.arange(n)+.5)*ST;Wq,Yq=rows(W>3.5,q).mean(1),rows(Y>2.5,q).mean(1);at_=lambda A,p:np.max([A[np.arange(n),np.clip(p+d,0,NC-1)] for d in(-1,0,1)],0);M=[]
    if one:                                                                        # one direction: first the dashed line between the two through lanes (dashes repeat every 12.19 m), then yellow on its left, white on its right
        t=np.arange(n*q)*DS;P_=np.zeros((n*q,NC),'f4')
        for T_ in(12.19,):
            e=np.exp(-2j*np.pi*t/T_)[:,None].astype('c8');z=(W-GF1(W,48,axis=0))*e;P_=np.maximum(P_,np.hypot(GF1(z.real,72,axis=0),GF1(z.imag,72,axis=0)))
        D_=rows(P_,q).mean(1);D_=GF1(D_,1.,axis=1);d=path(D_*6,col(np.full(n,-5.)),col(np.full(n,5.)),1.5,2,np.full(n,NC/2),.15);do=GF1(MF(OFF[d],21,mode='nearest'),3,mode='nearest');c=col(do);qd=D_[np.arange(n),d]
        g=np.log(np.clip(f[...,:],8,255));yb=np.clip(ridge(((g[...,0]+g[...,1])/2-g[...,2])*150),-2,8);y=GF1(rows(yb,q).mean(1),2.,axis=0)
        yy=path(y*2,np.maximum(c-15./DO,2),c-3.0/DO,1.2,3,c-3.7/DO,.10);ww=path(GF1(w,1.,axis=0),c+3.1/DO,np.minimum(c+9.6/DO,col(rr+.1)),1.2,3,col(rr-3),.15);sm=lambda p,k:GF1(MF(OFF[p],k,mode='nearest'),1.3,mode='nearest')
        near=lambda A,o,w_:np.max([np.take_along_axis(A,np.clip(np.round(c[:,None]+(o+e)/DO).astype(int),0,NC-1),1)[:,0] for e in np.arange(-w_,w_+.05,.1)],0);y1,y2,w1=(GF1(x,2.5) for x in(near(y,-3.75,.45),near(y,-7.35,.6),near(GF1(w,1.,axis=0),-3.65,.35)));sc=np.column_stack([y1*1.0,y2*1.0+.45*np.clip(w1,0,2)-.1]);S_=sc[0];Bk=np.zeros((n,2),int)      # state 0: yellow beside the lane, 1: a left turn lane in between
        for i in range(1,n): u=np.array([[S_[0],S_[1]-4.5],[S_[0]-4.5,S_[1]]]);Bk[i]=u.argmax(1);S_=u.max(1)+sc[i]
        st=np.zeros(n,int);st[-1]=int(S_.argmax())
        for i in range(n-1,0,-1): st[i-1]=Bk[i,st[i]]
        return dict(left=st,ys=np.column_stack([y1,y2,w1]),d=do,y=sm(yy,7),w=sm(ww,5),q=[qd,at_(rows(yb>1.5,q).mean(1),yy),at_(Wq,ww)])
    yy=path(GF1(y,1.5,axis=0),col(np.maximum(l+2.4,-6.5)),col(np.minimum(rr-2.4,6.5)),2.,2);yo=GF1(MF(OFF[yy],9,mode='nearest'),2,mode='nearest');a=path(GF1(w,1.,axis=0),col(l-.1),col(np.minimum(l+2.6,yo-2.6)),1.2,3);b=path(GF1(w,1.,axis=0),col(np.maximum(rr-2.6,yo+2.6)),col(rr+.1),1.2,3);g=lambda p:GF1(MF(OFF[p],5,mode='nearest'),1.2,mode='nearest');return dict(y=yo,a=g(a),w=g(b),q=[at_(Yq,yy),at_(Wq,a),at_(Wq,b)])
def islands(T,l,r):
    """grass or stone inside the pavement: medians and splitters, as (row, column) masks turned into outlines"""
    from scipy.ndimage import label,find_objects,binary_opening as BO
    t=GF(np.clip(T,0,1).astype('f4'),(1.,1.5));m=(t<.42)&(OFF[None]>l[:,None]+1.2)&(OFF[None]<r[:,None]-1.2);m=BO(m,np.ones((3,8)));L,k=label(m);o=[]
    for i,b in enumerate(find_objects(L),1):
        g=L[b]==i;n=g.sum(1)
        if g.shape[0]<4 or np.median(n)*DO<.9: continue
        a=np.array([OFF[b[1]][np.where(w)[0][0]]-DO/2 if w.any() else np.nan for w in g]);z=np.array([OFF[b[1]][np.where(w)[0][-1]]+DO/2 if w.any() else np.nan for w in g]);w=np.isfinite(a);o.append(dict(s=(np.arange(b[0].start,b[0].stop)[w]+.5)*ST,a=GF1(MF(a[w],3),1.),b=GF1(MF(z[w],3),1.)))
    return o
def run(a):
    k,r=a;v=np.load(f'{SO}/{k}.npy');n=int(len(v)*DS/ST);s=(np.arange(n)+.5)*ST;one=r['one'];h=np.interp(s,r['s'],r['h'])
    if n<8: return k,None
    T=paved(v,one and r['part']=='bypass');far=(12.5 if r['part']=='bypass' else 13. if k in(10,13,2) else 9.5) if not r['ring'] else 5.
    b,eb=side(T,h,far if not one or r['part']=='bypass' else 7.5,1);a_,ea=side(T,h,19. if one and r['part']=='bypass' else far if not one else 7.5,-1);sm=lambda x,k:GF1(MF(x,k,mode='nearest'),1.3,mode='nearest');o=dict(s=s,l=sm(a_,7),r=sm(b,7),ql=ea,qr=eb,T=T.astype('f2'))
    o['isl']=islands(T,o['l'],o['r']) if not r['ring'] else []
    if k in LINED and not(one and r['part']!='bypass'): o['L']=lines(k,r,v,o['l'],o['r'],one)
    return k,o
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor as PP
    R=pickle.load(open(f'{D}/roads_a.pkl','rb'))['main'];E={}
    with PP(6) as ex:
        for k,o in ex.map(run,[(k,dict(one=r['one'],part=r['part'],s=r['s'],h=r['h'],ring=r['ring'])) for k,r in enumerate(R)]):
            if o is None: continue
            L=o.get('L');o['marks']=[dict(s=o['s'],o=L[n],col='yellow' if n=='y' else 'white',q=q) for n,q in zip(('d','y','w') if 'd' in L else ('y','a','w'),L['q'])] if L else [];E[k]=o
            print(k,R[k]['name'][:20],'islands',len(o['isl']),'was %.1f'%np.median(R[k]['h']),'width now',np.round(np.percentile(o['r']-o['l'],[5,50,95]),1),'clear edge %.0f%% %.0f%%'%(100*(o['ql']>.35).mean(),100*(o['qr']>.35).mean()),'paint seen',[round(float((m['q']>.15).mean()),2) for m in o['marks']],'left turn lanes from-to m: '+' '.join('%d-%d'%(a*3,b*3) for a,b in np.where(np.diff(np.r_[0,L['left'],0]))[0].reshape(-1,2)) if L and 'd' in L else '',flush=True)
    pickle.dump(E,open(f'{D}/edges.pkl','wb'))
