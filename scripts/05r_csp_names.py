"""Checks that every option in the presets and in the track's CSP config has a name CSP itself knows: against the settings files CSP installed, and for the track file
against the names written in CSP's wiki (pages Tracks - Grass FX, RainFX, Lights, General - Shader replacements), listed below.
usage: 05r_csp_names.py [game folder [track folder]]   (all model files in the track folder are read)"""
import sys,os,re,glob
G=sys.argv[1] if len(sys.argv)>1 else 'C:/Program Files (x86)/Steam/steamapps/common/assettocorsa';bad=0
def read(p,off=False):
    s='';R={}
    for l in open(p,encoding='utf-8-sig',errors='replace'):
        l=l.strip();m=re.match(r'\[(.+?)\]',l)
        if m: s=m.group(1);R.setdefault(s,{});continue
        m=re.match((r';?\s*' if off else '')+r'([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)',l)
        if m: R.setdefault(s,{}).setdefault(m.group(1),m.group(2).split(';')[0].strip())
    return R
for d in sorted(glob.glob('csp/presets/*/')):
    n=0
    for f in sorted(glob.glob(d+'*.ini')):
        K=read(f'{G}/extension/config/{os.path.basename(f)}',True)
        for s,o in read(f).items():
            for k,v in o.items():
                n+=1
                if k not in K.get(s,{}): bad+=1;print('FAIL unknown option',f,s,k)
    print(d,n,'options checked')
W=dict(GRASS_FX='GRASS_MATERIALS OCCLUDING_MATERIALS MASK_MAIN_THRESHOLD MASK_RED_THRESHOLD MASK_MIN_LUMINANCE MASK_MAX_LUMINANCE SHAPE_SIZE SHAPE_TIDY SHAPE_CUT SHAPE_WIDTH',RAIN_FX='PUDDLES_MATERIALS SOAKING_MATERIALS SMOOTH_MATERIALS ROUGH_MATERIALS LINES_MATERIALS',
 LIGHT_SERIES='MATERIALS CLUSTER_THRESHOLD OFFSET DIRECTION SPOT SPOT_SHARPNESS RANGE RANGE_GRADIENT_OFFSET COLOR SPECULAR_MULT DIFFUSE_CONCENTRATION FADE_AT FADE_SMOOTH CONDITION',MATERIAL_ADJUSTMENT='MATERIALS KEY VALUE VALUE_OFF CONDITION')
sys.path.insert(0,'scripts');import kn5
F=sys.argv[2] if len(sys.argv)>2 else 'build/final/west_lafayette';M={m[0] for f in glob.glob(F+'/*.kn5') for m in kn5.read(f)['mats']};cond=set(re.findall(r'NAME\s*=\s*(\w+)',open(f'{G}/extension/config/tracks/common/conditions.ini',encoding='utf-8').read()));n=0
for s,o in read(f'{F}/extension/ext_config.ini').items():
    if s.startswith('INCLUDE') or not s: continue
    b=re.sub(r'_\d+$','',s)
    for k,v in o.items():
        n+=1
        if re.sub(r'_\d+(?=_|$)','',k) not in W.get(b,'').split(): bad+=1;print('FAIL unknown option',s,k)
        if k.endswith('MATERIALS'):
            miss=[x for x in v.split(', ') if x and x not in M]
            if miss: bad+=1;print('FAIL material not in the track',s,miss[:5])
        if k=='CONDITION' and v not in cond: bad+=1;print('FAIL unknown condition',v)
print('track config',n,'options checked');print('names check:','ALL OK' if not bad else f'{bad} FAILED')
