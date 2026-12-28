"""Step 14: Custom Shaders Patch extras -> build/final/west_lafayette/extension/ext_config.ini

Only extras: the track loads and drives the same in plain AC, which never reads this file.
Material names are read from the finished track files (12_merge.py, buildings.kn5), so the lists always match the build.
Every setting is marked UNTESTED until the owner has driven it in the game."""
import os,re,sys
sys.path.insert(0,'scripts');import kn5
OUT=sys.argv[1] if len(sys.argv)>1 else 'build/final/west_lafayette';F=f'{OUT}/extension/ext_config.ini'
M=[m[0] for m in kn5.read(f'{OUT}/west_lafayette.kn5')['mats']]
if os.path.exists(f'{OUT}/buildings.kn5'): M+=[m[0] for m in kn5.read(f'{OUT}/buildings.kn5')['mats']]
for f in('lap','freeroam'):                                    # the layouts' own copies (13b_lapcut.py: lk_kerb, fr_ground_..., fr_curb ...)
    if os.path.exists(f'{OUT}/{f}.kn5'): M+=[m[0] for m in kn5.read(f'{OUT}/{f}.kn5')['mats'] if m[0].startswith(('fr_','lk_'))]
for f in('south','bypass','country'):                          # the bigger free roam map (16_expand.py), if it is there
    if os.path.exists(f'{OUT}/{f}.kn5'): M+=[m[0] for m in kn5.read(f'{OUT}/{f}.kn5')['mats'] if m[0] not in M]
has=set(M);LANDROAD=r'road_(?:conc|shoulder|asph|asph2|lanes|chip|minor|path)'
def pick(*pat):
    """material names that match any of the regular expressions, in build order"""
    r=[m for m in M if any(re.fullmatch(r'(?:fr_|lk_)?'+p,m) for p in pat)];return ', '.join(dict.fromkeys(r))
ROAD=pick(r'road_\d+_\d+','asphalt','bridgeroad',LANDROAD);GROUND=pick(r'ground_\d+_\d+',r'land_-?\d+_-?\d+')
PAVED=pick(LANDROAD,'road_gravel',r'ln_\w+','la_water',r'road_\d+_\d+','asphalt','bridgeroad','curb','curb_yellow','kerb','sidewalk',r'paint_\w+',r'dc_\w+','concrete','gravel','rampconc','bridgeconc','found','water','retaining','stonewall')
GLASS=pick(r'rb\d+_glass');WALLS=pick(r'rb\d+')
MASONRY=pick(r'brk_\w+','bg_brick',r'st_\w+','stone','stonewall','found','retaining',r'blk_\w+','bridgeconc','concrete')
SMOOTH=pick(r'rb\d+_glass',r'hd_gl\w*','galvanised','steel','metalroof','metalwall');LINES=pick(r'paint_\w+',r'ln_(?:white|yellow|arrow)');ROUGH=pick('sidewalk','concrete','curb','curb_yellow','kerb','rampconc','bridgeconc')
for name,v in dict(ROAD=ROAD,GROUND=GROUND,GLASS=GLASS,LAMPS='lampglass' in has).items(): assert v,f'no {name} materials in the build'
S=[]
add=lambda t:S.append(t.strip('\n')+'\n')
add(f'''; Custom Shaders Patch settings for West Lafayette. Written by scripts/14_csp.py from the built track: do not edit by hand.
; Extras only: plain Assetto Corsa ignores this file. Key names checked against the CSP wiki and CSP v0.2.11's own files; settings UNTESTED in the game.
[INCLUDE: common/conditions.ini]
''')
# shine, reflection and brightness of brick, siding, glass and so on are set in the track files themselves (15_materials.py), so plain Assetto Corsa
# and CSP start from the same look. Nothing is repeated here: a second set of numbers would only hide the first.
# Lit windows: three shares of the buildings, so that a street at night is not one even row of light. A building keeps its share on every build.
import zlib
share=lambda n:zlib.crc32(n.encode())%100
gl=GLASS.split(', ');HD=pick(r'hd_gl\w*');k=0
for title,names,col in(('warm light, about 45 of 100 buildings',[n for n in gl if share(n)<45],'0.34, 0.25, 0.14'),('cooler and dimmer light, about 20 of 100',[n for n in gl if 45<=share(n)<65],'0.15, 0.16, 0.17'),('glass of the detailed buildings: one shared material, so a dim glow for all',HD.split(', ') if HD else [],'0.12, 0.09, 0.055')):
    if not names: continue
    add(f'''; --- Windows at night: {title}; the other buildings stay dark. UNTESTED
[MATERIAL_ADJUSTMENT_{k}]
MATERIALS = {', '.join(names)}
KEY_0 = ksEmissive
VALUE_0 = {col}
VALUE_0_OFF = 0, 0, 0
CONDITION = NIGHT_SMOOTH
''');k+=1
LAMPS=pick('lampglass')
add(f'''; --- Street lamps: the lamp glass glows at night and each lamp head (719 in the build) casts a downward light. UNTESTED
[MATERIAL_ADJUSTMENT_{k}]
MATERIALS = {LAMPS}
KEY_0 = ksEmissive
VALUE_0 = 14, 11, 7
VALUE_0_OFF = 0, 0, 0
CONDITION = NIGHT_SMOOTH
[LIGHT_SERIES_0]
MATERIALS = {LAMPS}
CLUSTER_THRESHOLD = 1.5
OFFSET = 0, -0.4, 0
DIRECTION = 0, -1, 0
SPOT = 150
SPOT_SHARPNESS = 0.3
RANGE = 22
RANGE_GRADIENT_OFFSET = 0.2
COLOR = 1, 0.78, 0.55, 10
SPECULAR_MULT = 0.5
DIFFUSE_CONCENTRATION = 0.6
FADE_AT = 300
FADE_SMOOTH = 50
CONDITION = NIGHT_SMOOTH
''')
# traffic and walk signals: not lit. A plain glow would show red and green at once; a timed sequence needs a script (not done).
add(f'''; --- Grass on lawns only: grows on the ground materials, never under road, kerb, sidewalk, paint, gravel or paving. UNTESTED
[GRASS_FX]
GRASS_MATERIALS = {GROUND}
OCCLUDING_MATERIALS = {PAVED}
; The lawn material also paints driveways and gravel (grey in the picture). These four keep the tufts to green parts (names and meaning: CSP wiki, "Tracks - Grass FX";
; higher = patchier; grass everywhere would be -1, 0, -1, 1). The values are my choice for mown lawns, seen nowhere yet.
MASK_MAIN_THRESHOLD = 0.05
MASK_RED_THRESHOLD = 0.05
MASK_MIN_LUMINANCE = 0.01
MASK_MAX_LUMINANCE = 0.5
; mown lawn: a little smaller than standard (1.0 = standard; higher = taller and sparser), tidy and cut level
SHAPE_SIZE = 0.8
SHAPE_TIDY = 0.6
SHAPE_CUT = 0.5
''')
add(f'''; --- Rain: puddles and a wet sheen on asphalt, soaking lawns, rough concrete, drops on glass and metal, painted lines. UNTESTED
; CSP v0.2.11 switches Rain FX off itself ("not available yet" in its log): these lines wait for a version that has it.
[RAIN_FX]
PUDDLES_MATERIALS = {ROAD}
SOAKING_MATERIALS = {GROUND}{', gravel' if 'gravel' in has else ''}
ROUGH_MATERIALS = {ROUGH}
SMOOTH_MATERIALS = {SMOOTH}
LINES_MATERIALS = {LINES}
''')
os.makedirs(os.path.dirname(F),exist_ok=True);open(F,'w',encoding='utf-8',newline='\r\n').write('\n'.join(S))
print(F,'| sections',sum(l.startswith('[') for s in S for l in s.splitlines()),'| ground',GROUND.count(',')+1,'road',ROAD.count(',')+1,'glass',GLASS.count(',')+1,'| bytes',os.path.getsize(F))
