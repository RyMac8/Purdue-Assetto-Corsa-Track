"""Step 14: Custom Shaders Patch extras -> build/final/west_lafayette/extension/ext_config.ini

Only extras: the track loads and drives the same in plain AC, which never reads this file.
Material names are read from the finished track files (12_merge.py, buildings.kn5), so the lists always match the build.
Every setting is marked UNTESTED until the owner has driven it in the game."""
import os,re,sys
sys.path.insert(0,'scripts');import kn5
OUT='build/final/west_lafayette';F=f'{OUT}/extension/ext_config.ini'
M=[m[0] for m in kn5.read(f'{OUT}/west_lafayette.kn5')['mats']]
if os.path.exists(f'{OUT}/buildings.kn5'): M+=[m[0] for m in kn5.read(f'{OUT}/buildings.kn5')['mats']]
for f in('lap','freeroam'):                                    # the layouts' own copies (13b_lapcut.py: lk_kerb, fr_ground_..., fr_curb ...)
    if os.path.exists(f'{OUT}/{f}.kn5'): M+=[m[0] for m in kn5.read(f'{OUT}/{f}.kn5')['mats'] if m[0].startswith(('fr_','lk_'))]
has=set(M)
def pick(*pat):
    """material names that match any of the regular expressions, in build order"""
    r=[m for m in M if any(re.fullmatch(r'(?:fr_|lk_)?'+p,m) for p in pat)];return ', '.join(dict.fromkeys(r))
ROAD=pick(r'road_\d+_\d+','asphalt','bridgeroad');GROUND=pick(r'ground_\d+_\d+')
PAVED=pick(r'road_\d+_\d+','asphalt','bridgeroad','curb','curb_yellow','kerb','sidewalk',r'paint_\w+',r'dc_\w+','concrete','gravel','rampconc','bridgeconc','found','water','retaining','stonewall')
GLASS=pick(r'rb\d+_glass');WALLS=pick(r'rb\d+')
MASONRY=pick(r'brk_\w+','bg_brick',r'st_\w+','stone','stonewall','found','retaining',r'blk_\w+','bridgeconc','concrete')
LINES=pick(r'paint_\w+');ROUGH=pick('sidewalk','concrete','curb','curb_yellow','kerb','rampconc','bridgeconc')
for name,v in dict(ROAD=ROAD,GROUND=GROUND,GLASS=GLASS,LAMPS='lampglass' in has).items(): assert v,f'no {name} materials in the build'
S=[]
add=lambda t:S.append(t.strip('\n')+'\n')
add(f'''; Custom Shaders Patch settings for West Lafayette. Written by scripts/14_csp.py from the built track: do not edit by hand.
; Extras only: plain Assetto Corsa ignores this file. Tested against CSP v0.2.11 key names; all settings UNTESTED in the game.
[INCLUDE: common/conditions.ini]
''')
add(f'''; --- Rougher masonry: brick, stone and concrete lose the plastic shine (dry look). UNTESTED
[MATERIAL_ADJUSTMENT_0]
MATERIALS = {MASONRY}
KEY_0 = ksSpecular
VALUE_0 = 0.02
KEY_1 = ksSpecularEXP
VALUE_1 = 4
''')
add(f'''; --- Walls of the modelled buildings (brick, stone, siding in one picture): low shine. UNTESTED
[MATERIAL_ADJUSTMENT_1]
MATERIALS = {WALLS}
KEY_0 = ksSpecular
VALUE_0 = 0.03
KEY_1 = ksSpecularEXP
VALUE_1 = 6
''')
add(f'''; --- Window pictures on the modelled buildings get a light real reflection, mostly at shallow angles (opaque, so no back faces needed).
; The pictures already show glass (and some include doors and frames), so the reflection stays weak: owner's first drive, 15 Dec,
; found windows and doors "a little off" with a strong mirror (0.75); lowered to 0.3. UNTESTED at this level.
[SHADER_REPLACEMENT_0_GLASS]
MATERIALS = {GLASS}
SHADER = ksPerPixelReflection
PROP_0 = fresnelC, 0.02
PROP_1 = fresnelEXP, 5
PROP_2 = fresnelMaxLevel, 0.3
PROP_3 = ksSpecular, 0.28
PROP_4 = ksSpecularEXP, 70
PROP_5 = isAdditive, 0
''')
add(f'''; --- Lit windows at night on the modelled buildings (warm interior light; every window picture lights the same, frames and glazed doors too, so kept dim). UNTESTED
[MATERIAL_ADJUSTMENT_2]
MATERIALS = {GLASS}
KEY_0 = ksEmissive
VALUE_0 = 0.3, 0.23, 0.14
VALUE_0_OFF = 0, 0, 0
CONDITION = NIGHT_SMOOTH
''')
add('''; --- Street lamps: the lamp glass glows at night and each lamp head (719 in the build) casts a downward light. UNTESTED
[MATERIAL_ADJUSTMENT_3]
MATERIALS = lampglass
KEY_0 = ksEmissive
VALUE_0 = 14, 11, 7
VALUE_0_OFF = 0, 0, 0
CONDITION = NIGHT_SMOOTH
[LIGHT_SERIES_0]
MATERIALS = lampglass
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
; the lawn material also paints driveways and gravel (grey in the picture): the colour mask keeps grass to green parts.
; GUESS on CSP's meaning (-1 = no mask, 0 and up = green parts only); if lawns come out bare, set -1 and report.
MASK_MAIN_THRESHOLD = 0.0
''')
add(f'''; --- Rain: puddles and a wet sheen on asphalt, soaking lawns, rough concrete, painted lines. UNTESTED
[RAIN_FX]
PUDDLES_MATERIALS = {ROAD}
SOAKING_MATERIALS = {GROUND}{', gravel' if 'gravel' in has else ''}
ROUGH_MATERIALS = {ROUGH}
LINES_MATERIALS = {LINES}
''')
os.makedirs(os.path.dirname(F),exist_ok=True);open(F,'w',encoding='utf-8',newline='\r\n').write('\n'.join(S))
print(F,'| sections',sum(l.startswith('[') for s in S for l in s.splitlines()),'| ground',GROUND.count(',')+1,'road',ROAD.count(',')+1,'glass',GLASS.count(',')+1,'| bytes',os.path.getsize(F))
