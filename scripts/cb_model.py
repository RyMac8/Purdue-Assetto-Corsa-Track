"""Colour-blind options: a model of the game's [COLOR] post-processing and of red-green colour blindness.

Everything here is a MODEL, not the game itself:
- The game's [COLOR] block (HUE, SATURATION, BRIGHTNESS, CONTRAST) is modelled as the usual shader maths on the finished
  sRGB picture: a hue turn around the grey axis in degrees, saturation around Rec.709 luma, contrast around mid grey,
  brightness as a multiplier. The game's real maths, the unit of HUE (degrees is a GUESS) and its sign are NOT known.
- Colour blindness is simulated with Machado, Oliveira and Fernandes (2009), the published matrices, applied in linear RGB.
  Severity 1.0 = full (protanopia, deuteranopia), 0.6 = a middle "weak" form (protanomaly, deuteranomaly).
Usage: cb_model.py search            grid search over hue and saturation, per type
       cb_model.py table             colour differences for the options in csp/../colourblind/options.ini
"""
import sys,os,numpy as np,configparser
# Machado 2009 (TVCG 15(6)), Table 1, as published on the authors' page
MAT={('protan',1.0):[[0.152286,1.052583,-0.204868],[0.114503,0.786281,0.099216],[-0.003882,-0.048116,1.051998]],
     ('protan',0.6):[[0.385450,0.769005,-0.154455],[0.100526,0.829802,0.069673],[-0.007442,-0.022190,1.029632]],
     ('deutan',1.0):[[0.367322,0.860646,-0.227968],[0.280085,0.672501,0.047413],[-0.011820,0.042940,0.968881]],
     ('deutan',0.6):[[0.498864,0.674741,-0.173604],[0.205199,0.754872,0.039929],[-0.011131,0.030969,0.980162]]}
MAT={k:np.array(v) for k,v in MAT.items()}
def lin(c): c=np.asarray(c,float);return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def srgb(c): c=np.clip(c,0,1);return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
def simulate(rgb,kind,sev=1.0):
    """rgb in 0..1 sRGB, any shape (...,3) -> what a protan/deutan person sees, as sRGB"""
    if kind=='normal': return np.asarray(rgb,float)
    return srgb(lin(rgb)@MAT[(kind,sev)].T)
L709=np.array([.2126,.7152,.0722])
def hue_matrix(deg):
    """turn colours around the grey axis by deg degrees (the classic shader hue matrix)"""
    a=np.radians(deg);c,s=np.cos(a),np.sin(a);k=1/3;q=np.sqrt(k)
    return np.array([[c+(1-c)*k,k*(1-c)-q*s,k*(1-c)+q*s],[k*(1-c)+q*s,c+k*(1-c),k*(1-c)-q*s],[k*(1-c)-q*s,k*(1-c)+q*s,c+k*(1-c)]])
def apply_filter(rgb,hue=0.,sat=1.,bri=1.,con=1.,base_sat=.98):
    """model of the game's [COLOR] block, relative to the default __Sol filter (saturation .98)"""
    x=np.asarray(rgb,float)@hue_matrix(hue).T
    y=(x@L709)[...,None];x=y+(x-y)*(sat/base_sat)
    x=(x-.5)*con+.5;x=x*bri
    return np.clip(x,0,1)
def lab(rgb):
    l=lin(rgb);M=np.array([[.4124,.3576,.1805],[.2126,.7152,.0722],[.0193,.1192,.9505]]);X=l@M.T/np.array([.95047,1.,1.08883])
    f=np.where(X>(6/29)**3,np.cbrt(X),X/(3*(6/29)**2)+4/29);return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
def dE(a,b): return float(np.linalg.norm(lab(a)-lab(b)))
# colours that matter for driving: from the build scripts (signals, chevrons, kerb blocks, paint) and sampled from track renders
C=dict(grass=(80,98,44),brick=(130,66,52),asphalt=(118,118,116),concrete=(176,174,168),paint_yellow=(214,170,40),paint_white=(222,222,218),
       sig_red=(255,60,44),sig_amber=(250,190,50),sig_green=(70,240,150),chevron_red=(206,30,30),kerb_red=(206,40,36),walk=(230,96,36),
       stop_sign=(190,30,35),tree=(64,86,36),car_red=(190,25,30))
C={k:np.array(v)/255 for k,v in C.items()}
PAIRS=[('grass','brick'),('tree','brick'),('grass','kerb_red'),('grass','chevron_red'),('sig_red','sig_green'),('sig_red','sig_amber'),
       ('sig_amber','sig_green'),('stop_sign','tree'),('car_red','grass'),('paint_yellow','paint_white'),('paint_yellow','concrete'),('walk','sig_amber')]
def scores(f,kind,sev):
    return [dE(simulate(apply_filter(C[a],**f),kind,sev),simulate(apply_filter(C[b],**f),kind,sev)) for a,b in PAIRS]
def score(f,kind,sev):
    s=np.array(scores(f,kind,sev));return float(np.mean(np.minimum(s,40))+.5*s.min())   # every pair counts; the worst pair counts extra
def options(path=os.path.join(os.path.dirname(__file__),'..','colourblind','options.ini')):
    c=configparser.ConfigParser();c.optionxform=str;c.read(path);o={}
    for s in c.sections():
        d=c[s];o[s]=dict(name=d['NAME'],hue=float(d['HUE']),sat=float(d['SATURATION']),bri=float(d['BRIGHTNESS']),con=float(d['CONTRAST']))
    return o
if __name__=='__main__':
    if sys.argv[1]=='search':
        H=np.arange(-60,61,5);S=np.arange(1.,1.81,.1)
        for kind in ('protan','deutan','both'):
            best=[]
            for h in H:
                for s in S:
                    f=dict(hue=h,sat=s);v=(score(f,'protan',1)+score(f,'protan',.6)+score(f,'deutan',1)+score(f,'deutan',.6))/4 if kind=='both' else (score(f,kind,1)+score(f,kind,.6))/2
                    best.append((v,h,s))
            best.sort(reverse=True);print(kind,'best (score, hue, sat):',[(round(v,1),int(h),round(s,1)) for v,h,s in best[:6]])
            print('   for comparison, no filter:',round(np.mean([score({},'protan' if kind!='deutan' else 'deutan',v) for v in (1,.6)]),1))
    if sys.argv[1]=='table':
        O={'off':dict(name='off',hue=0,sat=.98,bri=1,con=1)};O.update(options())
        print('colour difference (CIELAB dE76, bigger = easier to tell apart; under about 10 is hard, under 5 very hard)')
        print('%-26s'%'pair'+''.join('%-16s'%k for k in O))
        for kind,sev in [('normal',1),('protan',1),('protan',.6),('deutan',1),('deutan',.6)]:
            print(f'--- {kind} {"full" if sev==1 else "weak"}' if kind!='normal' else '--- normal vision')
            R={k:scores({x:o[x] for x in ('hue','sat','bri','con')},kind,sev) for k,o in O.items()}
            for i,(a,b) in enumerate(PAIRS): print('%-26s'%f'{a} / {b}'+''.join('%-16.0f'%R[k][i] for k in O))
