"""Close-up grain of the roads: three layers, each its own size, so the grain never repeats in step. Used by skin.py and the previews."""
import skin as SK,numpy as np
MUL=dict(multR=.27,multG=.53,multB=.31)                      # pictures 3.7 m, 1.9 m and 3.2 m wide
def grain(a,k,hp,col,n=1024,mean=128,sharp=.8):
    """photo grain with crisp stones: fine contrast raised, large patches removed so nothing repeats visibly"""
    v=SK.neutral(SK.cc(a,'Color',n),1.,hp,col);L=v.mean(2);h=L-SK.wrapblur(L,1.6);v=v*(1+sharp*h/np.maximum(L,.2))[...,None];L=v.mean(2);v=v*(np.clip(1+(L-1)*k,.30,1.9)/np.maximum(L,.05))[...,None];return SK.dds(SK.img(v/v.mean()*mean))
def details(): return {'d_road_old.dds':grain('Asphalt026A',1.45,.05,.12),'d_road_new.dds':grain('Asphalt031',1.45,.045,.12),'d_road_conc.dds':grain('Concrete034',1.5,.05,.4,sharp=.5)}
TEX=lambda n:[n+'.dds','m_'+n+'.dds','d_road_old.dds','d_road_new.dds','d_road_conc.dds','d_none.dds']
def road_props(m):
    """preview material tuple -> with the new layers"""
    p=dict(m[5]);p.update(MUL);return (*m[:5],list(p.items()),tuple((a[0],a[1],t) for a,t in zip(m[6],TEX(m[0]))))
