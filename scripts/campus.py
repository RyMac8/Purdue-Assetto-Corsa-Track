"""Purdue campus buildings: how each one is put together. Heights, steps and roof shapes come from the laser scan (2018), roof colour from the 2023 aerial photo, looks from street photos (Mapillary, looked at only).
LOOK[id] = facade for fronts.Fronts.tower, with extras: style 'classic' | 'modern' | 'mid' | 'garage' | 'glass' ..., name = letters over the door, roof = 'tile' | 'flat' | 'scan'"""
import numpy as np
from common import *
from shapely.geometry import Polygon,box
from shapely.affinity import rotate
from shapely.ops import unary_union
from shapely import contains_xy
from scipy.ndimage import median_filter,label,binary_opening
B4='st_lime'
def classic(b='brk_red',w=3.3,ww=1.55,c=(0,1),**k): return {**dict(mat=b,bmat=B4,bh=1.5,base='wall',band=B4,cornice=B4,cyc=[('win',b,w,ww,c,B4),('win',b,w,ww,c,B4),('win',b,w+.5,ww,c,B4)]),**k}
def modern(b='brk_brown',**k): return {**dict(mat=b,bmat=b,bh=4.2,band=B4,cornice=B4,cyc=[('pier',b,1.5),('bay','st_dark',5.2,3),('pier',b,1.5),('bay','st_dark',5.2,3),('win',b,3.4,1.6,(3,1),B4)]),**k}
def mid(b='brk_red',**k): return {**dict(mat=b,bmat=B4,bh=1.2,base='wall',band=B4,cornice=B4,cyc=[('win',b,3.,1.9,(3,1),B4),('win',b,3.,1.9,(3,1),B4),('pier',B4,.5)]),**k}
def garage(m='st_beige',c='brk_red',**k): return {**dict(garage=1,mat=m,col=c),**k}
def house(b='brk_red',w=3.2,ww=1.2,t='st_white',roof='charcoal',**k): return {**dict(mat=b,bmat=b,bh=.9,base='wall',band=b,cornice=t,cyc=[('win',b,w,ww,(0,0),t)],roof=roof),**k}      # fraternity and cooperative houses: brick, white windows, steep roof
def quad(b='brk_brown',**k): return {**dict(mat=b,bmat=B4,bh=1.6,base='wall',band=b,cornice=B4,cyc=[('win',b,3.6,2.1,(3,1),B4),('win',b,3.,1.2,(0,1),B4),('win',b,3.6,2.1,(3,1),B4),('pier',B4,.45)],roof='charcoal'),**k}
def slit(b='brk_dark',**k): return {**dict(mat=b,bmat=b,bh=1.2,base='wall',band=b,cornice=B4,cyc=[('pier',b,2.2),('bay','st_lightgrey',.9,1),('pier',b,2.2),('bay','st_lightgrey',.9,1)]),**k}      # blank brick with narrow upright window strips
LOOK={
# seen on street photos 2018-2021, one by one
128488701:dict(mat='brk_brown',bmat=B4,bh=3.2,base='wall',band=B4,cornice='brk_brown',cyc=[('win','brk_brown',6.2,4.6,(3,1),B4),('pier',B4,.5)],name='LAMBERT FIELDHOUSE'),
117396598:mid('brk_dark',roof='grey',name='SMITH HALL'),283275005:modern('brk_dark',bh=4.4,name='FORD DINING COURT'),
75498142:quad(),75498143:quad(),75498144:quad(name='CARY QUADRANGLE'),75498145:quad(),75498147:quad(),
866802210:dict(mat='brk_brown',bmat='st_dark',bh=4.2,band='brk_brown',cornice=B4,cyc=[('pier','brk_brown',3.),('bay',B4,1.5,1),('pier','brk_brown',.6),('bay',B4,1.5,1)],name='CHANEY-HALE HALL'),
117146482:slit('brk_dark',name='HEINE PHARMACY'),117147173:slit('brk_dark'),158620074:slit('brk_dark',cyc=[('pier','brk_dark',7.),('bay','st_dark',1.8,1)],name='BLACK CULTURAL CENTER'),
886353320:dict(mat='brk_dark',bmat='st_dark',bh=4.2,band='brk_dark',cornice='st_dark',cyc=[('win','brk_dark',3.1,1.5,(3,1),'st_grey')]*3+[('bay','st_grey',4.,3)],name='FRIEDA PARKER HALL'),
117396603:classic('brk_red',3.3,1.8,(3,1),name='BIOCHEMISTRY'),117396617:dict(mat='brk_brown',bmat='brk_brown',bh=.8,base='wall',band='brk_brown',cornice='st_dark',cyc=[('pier','brk_brown',3.4),('win','brk_brown',2.4,1.1,(0,1),'st_cream')],fl=1,name='ST. THOMAS AQUINAS'),
117146493:classic('brk_red',3.2,1.8,(3,1),name='GRISSOM HALL'),518434567:mid('brk_tan',roof='charcoal',band='brk_tan',bmat='brk_dark'),117147168:classic('brk_red',3.8,2.4,(3,1),name='HAAS HALL',roof='tile'),
300547969:house('brk_red',4.2,1.4,cyc=[('pier','st_white',.7),('win','brk_red',3.8,1.5,(0,1),'st_white')]),117146486:mid('brk_brown',cyc=[('win','brk_brown',3.4,1.7,(3,1),B4)],band=B4,roof='tile',name='STUDENT HEALTH CENTER'),
117396621:dict(mat='st_cream',bmat='brk_red',bh=3.2,base='wall',band='st_cream',cornice='st_cream',cyc=[('pier','st_cream',.7),('win','brk_red',6.,1.7,(3,1),'st_cream')],awnings='st_beige',name='UNIVERSITY BOOK STORE'),301606214:dict(mat='brk_brown',bmat='brk_brown',bh=3.4,band='brk_brown',cornice='st_white',roof='green',cyc=[('win','brk_brown',3.,1.6,(3,1),'st_white')]),
332361174:dict(mat='brk_dark',bmat='st_dark',bh=4.4,band=B4,cornice=B4,cyc=[('bay','st_grey',5.,3),('bay','st_grey',5.,3),('pier','brk_dark',1.2),('win','brk_dark',4.4,2.6,(3,1),'st_grey'),('pier','brk_dark',1.2)],name='BAILEY HALL'),
117396625:dict(mat='brk_dark',bmat='brk_dark',bh=1.2,base='wall',band='brk_dark',cornice=B4,cyc=[('win','brk_dark',3.,1.1,(0,0),B4),('bay',B4,2.6,2),('win','brk_dark',3.,1.1,(0,0),B4)]),159752228:slit('brk_dark',cyc=[('pier','brk_dark',3.),('bay','st_grey',2.4,2)]),
301840869:house('brk_brown'),301838781:house('brk_red',3.4,1.4,roof=None,cyc=[('win','brk_red',3.2,1.4,(0,0),'st_white'),('win','brk_red',3.2,1.4,(0,0),'st_white'),('pier','st_white',.6)]),301841253:house('brk_tan',3.2,1.3,'sid_navy','grey'),301837282:house('brk_brown',roof='grey'),
159752239:slit('brk_red',cyc=[('pier','brk_red',6.),('win','brk_red',3.,2.2,(3,1),'st_grey')],fl=1),301840867:house('brk_red',3.2,1.3),117396592:house('brk_dark',roof=None),301837281:house('brk_tan',3.3,1.4,roof='grey'),
159752232:slit('brk_red',cyc=[('pier','brk_red',5.),('win','brk_red',3.,1.9,(3,1),B4)],cornice=B4),301840870:house('brk_brown',3.,1.6,'st_grey','charcoal'),
301836568:dict(mat='st_offwhite',bmat='brk_dark',bh=3.1,base='wall',band='st_dark',cornice='st_dark',cyc=[('pier','st_dark',.22),('win','st_offwhite',1.9,1.1,(0,0),'st_dark'),('pier','st_dark',.22),('pier','st_offwhite',.9)],roof='charcoal'),     # half-timbered
301842864:house('brk_dark',3.8,1.,roof=None),301842865:house('brk_dark',3.8,1.,roof=None),301842866:house('brk_dark',3.8,1.,roof=None),301921258:house('sid_white',3.,1.2,'sid_navy','charcoal'),
301836567:house('brk_tan',3.4,1.,'st_cream','brown'),869993661:house('brk_red',4.,1.3,cyc=[('win','brk_red',4.,1.3,(0,1),'st_white')],fl=1,roof='grey',name='CHAPEL OF THE GOOD SHEPHERD'),301836569:dict(mat='brk_red',bmat='brk_dark',bh=2.8,base='wall',band='brk_red',cornice='st_white',roof='grey',cyc=[('win','brk_red',3.,1.1,(0,0),'st_white'),('win','brk_red',3.,1.1,(0,0),'st_white'),('win','sid_white',3.4,1.1,(0,0),'sid_navy'),('balc','st_offwhite',3.2)]),
301841254:house('brk_dark',3.2,1.4),301934831:slit('brk_tan',fl=1,cyc=[('pier','brk_tan',5.),('win','brk_tan',3.,1.6,(3,1),'st_dark')]),301840873:house('st_lime',3.2,1.4,'st_taupe','charcoal'),860826643:house('st_lime',3.4,1.2,'st_taupe','charcoal'),
# campus west, from street photos 2020-2021 where one shows them
2014483073:garage('st_cream','brk_brown'),
2012647701:mid('brk_brown',cyc=[('win','brk_brown',3.4,2.3,(3,1),'sid_red')],cornice='st_offwhite',band=B4,name='WILEY HALL'),2012647702:mid('brk_brown',cyc=[('win','brk_brown',3.4,2.3,(3,1),'sid_red')],cornice='st_offwhite',band=B4,name='TARKINGTON HALL'),2012647862:mid('brk_brown',cyc=[('win','brk_brown',3.4,2.3,(3,1),'sid_navy')],cornice='st_offwhite',band=B4,name='OWEN HALL'),
128488698:quad('brk_brown',name='WINDSOR HALLS'),128488695:quad('brk_brown'),936763597:quad('brk_brown'),
128488703:dict(mat='brk_red',bmat='brk_red',bh=3.8,band='st_offwhite',cornice='st_offwhite',cyc=[('pier','brk_red',8.),('bay','st_grey',5.,4),('pier','brk_red',5.)],fl=2,name='CORDOVA RECREATIONAL SPORTS CENTER'),
128488697:dict(mat='brk_red',bmat='brk_red',bh=3.8,band='st_offwhite',cornice='st_offwhite',cyc=[('pier','brk_red',7.),('bay','st_grey',4.,3)],fl=2),
283275002:dict(mat='st_offwhite',bmat='st_offwhite',bh=.8,base='wall',band='st_offwhite',cornice='st_offwhite',cyc=[('pier','st_offwhite',6.),('pier','st_lightgrey',.3)],fl=1),
**{i:dict(mat='brk_red',bmat=B4,bh=3.6,base='wall',band=B4,cornice='brk_red',cyc=[('pier','brk_red',2.2),('bay','st_offwhite',1.5,1)],name=n) for i,n in((2012652929,'HARRISON HALL'),(2012652930,'McCUTCHEON HALL'),(128488694,'EARHART HALL'),(128488704,'SHREVE HALL'),(128487952,'HILLENBRAND HALL'))},
327303064:dict(mat='brk_tan',bmat='brk_tan',bh=4.6,band=B4,cornice=B4,cyc=[('win','brk_tan',3.,1.9,(3,1),B4)]*4+[('bay',B4,4.5,2)],fl=3,name='KRACH LEADERSHIP CENTER'),
128488696:mid('brk_brown',name='MEREDITH HALL'),859157050:mid('brk_brown'),283274998:quad('brk_tan',name='FIRST STREET TOWERS'),283274997:quad('brk_tan'),283274999:quad('brk_tan'),
283275000:mid('brk_tan',roof='tile',name='HANLEY HALL'),283275001:house('brk_dark',5.,1.,'st_grey','grey'),184280688:modern('brk_tan',name='WILEY DINING COURT'),
2014669620:dict(mat='brk_dark',bmat='st_dark',bh=4.2,band='st_offwhite',cornice='st_dark',fl=4,cyc=[('win','brk_dark',3.2,1.9,(3,1),'st_dark'),('bay','st_offwhite',3.4,2),('win','st_offwhite',3.2,1.8,(3,1),'st_dark')],name='CONTINUUM'),
**{i:dict(mat='brk_dark',bmat='brk_dark',bh=4.,band='st_lightgrey',cornice='st_dark',fl=4,cyc=[('win','brk_dark',3.2,1.7,(3,1),'st_grey'),('win','brk_dark',3.2,1.7,(3,1),'st_grey'),('bay','st_lightgrey',3.,2),('win','st_offwhite',3.4,1.7,(3,1),'st_grey')]) for i in(2012037689,2012037636)},
803755067:dict(mat='st_grey',bmat='st_dark',bh=4.6,band='st_offwhite',cornice='st_offwhite',cyc=[('bay','st_grey',6.,4),('pier','st_offwhite',.5)],name='CONVERGENCE'),
**{i:dict(mat='st_beige',bmat='st_beige',bh=3.2,band='st_cream',cornice='sid_red',cyc=[('pier','st_beige',5.)],fl=1) for i in(283526731,283526730,283526729,256639576)},158620152:dict(mat='st_beige',bmat='st_beige',bh=3.2,band='st_cream',cornice='sid_red',cyc=[('pier','st_beige',5.)],fl=1,name='PURDUE FIRE DEPARTMENT'),
301841333:house('st_offwhite',3.4,1.4,'st_white','charcoal'),**{i:mid('brk_brown') for i in(301841838,301841839,301841840,301842867,301842868)},
**{i:house(['brk_red','brk_brown','brk_dark','brk_tan'][k%4],3.2,1.3,['st_white','st_lime'][k%2],['charcoal','charcoal','grey'][k%3]) for k,i in enumerate((301841328,301841329,301841330,301841331,301841332,301841334,301841600,301841601,301841602,301841603,301841607,301841608,301841609,301841610,301841256,301841257,220568267))},      # houses on Tower Drive and David Ross Road: no usable photo, a guess
# names, aerial photo and memory of common views
117396623:dict(mat='st_beige',bmat='st_taupe',bh=4.4,band='st_beige',cornice='st_beige',cyc=[('pier','st_beige',1.5),('bay','st_dark',1.5,1)],name='KRANNERT BUILDING'),            # concrete fins, narrow dark windows
117396581:dict(mat='st_grey',bmat='st_dark',bh=4.2,band='st_grey',cornice='st_grey',cyc=[('bay','st_grey',6.,4),('pier','st_lightgrey',.35)],name='YOUNG HALL'),                       # glass curtain wall
117396585:mid('brk_tan',name='HAWKINS HALL'),117396593:dict(mat='st_lime',bmat='st_lime',bh=5.2,band='st_lime',cornice='st_lime',fl=3,cyc=[('win','st_lime',4.,1.5,(3,1),'st_lime'),('win','st_lime',2.6,1.5,(3,1),'st_lime')],name='RAWLS HALL'),
117146490:classic('brk_red',name='PURDUE MEMORIAL UNION'),117146483:classic('brk_red',name='UNION CLUB HOTEL'),117146484:classic('brk_red',name='STEWART CENTER'),117147178:classic('brk_red',3.1,1.8),75498146:classic('brk_red',3.6,1.9,(3,1),name='HOVDE HALL'),
74151922:dict(mat='brk_dark',bmat=B4,bh=4.,base='wall',band=B4,cornice=B4,cyc=[('pier',B4,.7),('win','brk_dark',5.5,1.6,(0,1),B4),('win','brk_dark',5.5,1.6,(0,1),B4)],name='ELLIOTT HALL OF MUSIC'),
117146481:modern('brk_brown',name='NEIL ARMSTRONG HALL'),301932787:dict(mat='brk_tan',bmat=B4,bh=4.6,band=B4,cornice=B4,fl=3,cyc=[('pier','brk_tan',1.1),('win','brk_tan',3.8,2.6,(3,1),B4),('win','brk_tan',3.8,2.6,(3,1),B4),('pier','brk_tan',1.1),('bay','st_grey',6.,4)],name='WANG HALL'),508846031:modern('brk_red',name='WILMETH ACTIVE LEARNING CENTER'),117146492:modern('brk_red'),
117146480:mid('brk_red'),117146489:classic('brk_red'),158307862:classic('brk_red'),158307860:classic('brk_red'),74340895:classic('brk_red'),158307858:classic('brk_dark'),117146497:modern('brk_red'),117146495:modern('brk_brown'),
117147176:mid('brk_tan',name='BEERING HALL'),117147177:dict(mat=B4,bmat='st_taupe',bh=5.,band=B4,cornice=B4,cyc=[('pier',B4,1.),('bay','st_dark',2.,1)]),117147170:mid('brk_dark'),117146487:mid('brk_dark'),
158307997:garage(),111471105:garage('st_beige','st_beige'),283275025:garage('st_beige','brk_tan'),75498205:garage('st_beige','brk_red'),
256639574:dict(mat='brk_dark',bmat='st_dark',bh=4.4,band=B4,cornice='st_dark',cyc=[('win','brk_dark',3.4,1.9,(3,1),B4),('bay','st_grey',3.2,2),('balc','st_offwhite',3.8)],name='FUSE'),
1193765873:dict(mat='st_dark',bmat='brk_brown',bh=20.,base='wall',band='st_dark',cornice='st_lightgrey',cyc=[('bay','st_dark',6.,4),('pier','st_lightgrey',.5)]),587549840:dict(mat='st_lightgrey',bmat='st_lightgrey',bh=.7,base='wall',band='st_offwhite',cornice='st_offwhite',cyc=[('bay','st_lightgrey',3.,2)]),
886359911:modern('brk_brown',bh=4.4),
117396614:mid('brk_red',name='LILLY HALL'),117147171:classic('brk_red',4.2,2.2,(3,1),name='ARMORY'),
}
SKIP={117396615}                                                        # field house, service sheds: left plain
DROP={301837711,74144839,1122575972,1122575971,860903228}                                              # Mackey Arena is modelled in campus_marks.py; the south stand was a building site in 2023; 860903228: house torn down, cleared lot on Street View in Mar 2026
LEVEL={860822250:19.,866802210:16.5,886353320:22.,960201468:17.,
2014669620:16.5,2012037689:17.,2012037636:17.,803755067:22.,859157050:18.,1101856208:11.5,1101856209:11.5,1101856210:11.5,1101856211:11.5,1261877815:11.5,1167600633:9.,1558638275:4.,   # campus west: Continuum, Aspire, Convergence, Meredith South, Provenance, band building
1324500897:20.,1558636642:22.}                   # built after the 2018 scan: floors x 4.2 m from OpenStreetMap or counted on photos
# South campus (Dec 2026). Seen on street photos 2020-2021: Lynn, Lyles-Porter, Creighton, pathology, greenhouses, the apartment block; the others by kind of building, a guess
def works(m='st_beige',**k): return {**dict(mat=m,bmat=m,bh=1.,base='wall',band=m,cornice='st_grey',cyc=[('pier',m,5.5),('win',m,3.6,1.5,(1,0),'st_grey'),('pier',m,3.)]),**k}      # service hall: plain metal walls, few windows
def glassy(b='brk_red',**k): return {**dict(mat=b,bmat=B4,bh=4.2,band=B4,cornice=B4,cyc=[('win',b,3.4,1.7,(3,1),B4),('win',b,3.4,1.7,(3,1),B4),('bay','st_grey',4.4,3),('pier',b,1.)]),**k}
if AREA: LOOK.update({2012710221:classic('brk_dark',3.5,2.,(3,1),name='LYNN HALL'),886348186:dict(mat='brk_brown',bmat=B4,bh=4.2,base='wall',band='st_white',cornice='st_white',cyc=[('win','brk_brown',3.6,1.5,(0,1),B4)],name='LYLES-PORTER HALL'),
886346925:glassy('brk_brown',name='CREIGHTON HALL'),301832118:classic('brk_dark',3.2,1.6,(1,1),roof='tile'),970455221:dict(mat='brk_dark',bmat='st_dark',bh=4.,base='wall',band='st_beige',cornice='st_beige',cyc=[('win','brk_dark',3.4,1.7,(1,1),'st_white'),('win','st_beige',3.4,1.7,(1,1),'st_white'),('win','brk_red',3.6,1.7,(1,1),'st_white')]),
117396624:dict(mat='st_lightgrey',bmat='brk_dark',bh=1.,base='wall',band='st_lightgrey',cornice='st_lightgrey',cyc=[('bay','st_white',3.,3)]),283274991:glassy('brk_red',name='HOCKMEYER HALL'),283274992:glassy('brk_brown',name='HALL FOR DISCOVERY AND LEARNING'),693624339:modern('brk_dark',name='FLEX LAB'),
301832477:dict(mat='st_grey',bmat='brk_red',bh=6.,base='wall',band='st_grey',cornice='st_grey',cyc=[('pier','st_grey',6.),('bay','st_lightgrey',2.,1)]),864885019:works('st_beige'),945408779:works('brk_tan'),945429103:works('st_beige'),945429104:works('brk_tan'),945408781:works('st_lightgrey'),945408783:works('st_beige'),945408784:works('st_beige'),945408782:works('st_grey'),
283274993:mid('brk_red'),159752235:mid('brk_red'),1106726513:modern('brk_red',name='VETERINARY HOSPITAL'),1106726514:works('brk_red'),2012710222:mid('brk_dark'),301832121:works('brk_red'),301832276:works('st_beige'),301832273:mid('brk_red')})
if AREA: LEVEL.update({1106726513:8.,1106726514:7.,2012710222:7.5,1101856208:10.5,1101856213:10.5})

CB=campus_area()
def mine(id,t,g): return (id in LOOK or (CB.contains(g.centroid) and g.area>260 and t.get('building') in('university','school','dormitory','yes','parking','hotel','public','church','office','commercial','retail','residential','apartments')))
def red(rgb):
    """share of red tile in the photo of a roof"""
    v=rgb.astype(float);s=v.sum(1)+1;return float(((v[:,0]/s>.395)&(v[:,0]-v[:,2]>28)).mean())
def rim(g):
    """share of red tile in a band 1-4.5 m inside the roof edge: most campus roofs are a tile skirt round a flat middle"""
    import ground as GR
    if g.area<90: return 0.
    b=g.bounds;s=max(b[2]-b[0],b[3]-b[1])+2;p,e,n=GR.photo(b[0]-1,b[1]-1,240,s);r=contains_xy(g.buffer(-.8).difference(g.buffer(-4.5)),e.ravel(),n.ravel()).reshape(e.shape);q=p[r].astype(float)
    return 0. if len(q)<20 else float(((q[:,0]-q[:,2]>15)&(q[:,0]-q[:,1]>11)&(q[:,0]/np.maximum(q[:,2],1)>1.15)).mean())
def look(id,t,g,tile,yr=None):
    if id in LOOK: return dict(LOOK[id])
    r=np.random.default_rng(id%99991);k=t.get('building');n=t.get('name','');nm={'name':n.split('(')[0].strip().upper()} if n and len(n)<44 and g.area>500 else {}
    if k=='parking' or 'Garage' in n: return garage()
    b=str(r.choice(['brk_red','brk_red','brk_dark','brk_brown']))
    if tile: return {**classic(b,float(r.uniform(3.,3.6)),float(r.uniform(1.4,1.9)),[(0,1),(0,0),(3,1)][int(r.integers(3))]),**nm}
    if k in('dormitory','apartments','residential'): return {**mid(b),**nm}
    return {**(modern(b) if r.random()<.45 else mid(b)),**nm}
def masses(g,top,y0,id=0):
    """split an outline into blocks of one height each: [(polygon, edge height, middle height, spread)], heights above y0"""
    R=g.minimum_rotated_rectangle;c=np.array(R.exterior.coords);e=c[1]-c[0];th=np.degrees(np.arctan2(e[1],e[0]));o=g.centroid;q=rotate(g,-th,origin=o);b=q.bounds;st=.5;nx,ny=int((b[2]-b[0])/st)+3,int((b[3]-b[1])/st)+3;xs=b[0]-st+np.arange(nx)*st+st/2;ys=b[1]-st+np.arange(ny)*st+st/2;XX,YY=np.meshgrid(xs,ys)
    a=np.radians(th);ox,oy=o.x,o.y;X=ox+(XX-ox)*np.cos(a)-(YY-oy)*np.sin(a);Y=oy+(XX-ox)*np.sin(a)+(YY-oy)*np.cos(a);i=((X-X0)/.5).astype(int);j=((Y-Y0)/.5).astype(int);ok=(i>=0)&(j>=0)&(i<top.shape[1])&(j<top.shape[0]);H=np.full(X.shape,np.nan);H[ok]=top[j[ok],i[ok]]-y0;m=contains_xy(q,XX.ravel(),YY.ravel()).reshape(X.shape);H[~m]=np.nan
    v=H[np.isfinite(H)&(H>1.8)]
    if LEVEL.get(id): return [(g,LEVEL[id],LEVEL[id]-1.5)]          # built after the scan: the ground there may have been an empty field
    if len(v)<40: return None
    H=np.where(np.isfinite(H)&(H>1.5),H,np.nan);F=np.where(np.isfinite(H),H,np.median(v));F=median_filter(F,9);hist,ed=np.histogram(F[m],np.arange(0,70,.5));s=np.convolve(hist,[1,2,3,2,1],'same')/9.;pk=[k for k in range(1,len(s)-1) if s[k]>=s[k-1] and s[k]>s[k+1] and s[max(k-3,0):k+4].sum()>.10*m.sum()];pk.sort(key=lambda k:-s[k]);P=[]
    for k in pk:
        if all(abs(ed[k]-z)>=3.2 for z in P): P.append(ed[k]+.25)
    if not P: P=[float(np.median(v))]
    P=np.array(P[:5]);L=np.abs(F[...,None]-P).argmin(-1);out=[];done=np.zeros(m.shape,bool);n0=13
    if len(P)>1:
        for k in np.argsort(-P)[:-1]:                                                       # tall blocks first; what is left over belongs to the lowest
            z=binary_opening((L==k)&m&~done,np.ones((9,9)));l,n=label(z)
            for w in range(1,n+1):
                y=l==w
                if y.sum()*.25<60: continue
                cells=[box(xs[a0]-.26,ys[r]-.26,xs[b0]+.26,ys[r]+.26) for r in np.flatnonzero(y.any(1)) for a0,b0 in runs(y[r])];p=unary_union(cells).buffer(1.2,join_style='mitre').buffer(-1.2,join_style='mitre').simplify(1.1).intersection(q)
                p=max(getattr(p,'geoms',[p]),key=lambda s:s.area)
                if p.geom_type!='Polygon' or p.area<60: continue
                p=Polygon(p.exterior);out.append((rotate(p,th,origin=o),float(np.nanpercentile(F[y],50)),F[y]));done|=y
        rest=m&~done
    else: rest=m
    low=float(np.median(F[rest])) if rest.sum()>80 else float(P.min());ring=contains_xy(q.buffer(-1.),XX.ravel(),YY.ravel()).reshape(X.shape)&~contains_xy(q.buffer(-2.6),XX.ravel(),YY.ravel()).reshape(X.shape)&rest&np.isfinite(H);eave=float(np.median(H[ring])) if ring.sum()>20 else low
    return [(g,low,eave)]+[(p,h,None) for p,h,_ in out]
def runs(a): d=np.flatnonzero(np.diff(np.r_[0,a.astype(int),0]));return [(i,j-1) for i,j in zip(d[::2],d[1::2])]
def gables(face,g,ye,slope,wall,roof,trim,at,over=.55,w=5.6,every=10.5,window=None):
    """pointed gables on a steep roof: one wide gable on short ends, a row of smaller ones on long sides"""
    c=np.array(g.exterior.coords);c=c if g.exterior.is_ccw else c[::-1]
    for a,b in zip(c[:-1],c[1:]):
        d=b-a;l=np.linalg.norm(d)
        if l<7: continue
        d/=l;n=np.array([d[1],-d[0]]);end=l<19;L=[(l/2,min(l*.82,13.))] if end else [(l*(k+.5)/m,w) for m in [max(1,int(l/every))] for k in range(m)];s2=max(slope,.8)
        for q,w_ in L:
            h=w_/2*s2;F=lambda s,o,y:[a[0]+d[0]*s+n[0]*o,y,-(a[1]+d[1]*s+n[1]*o)];N=[n[0],0,-n[1]];back=-(h/slope+over);y0=ye-.1
            face(wall,[F(q-w_/2,.12,y0),F(q+w_/2,.12,y0),F(q,.12,y0+h)],N,at=at)
            for sg in(-1,1):
                face(roof,[F(q+sg*(w_/2+.3),.5,y0-.3*s2),F(q,.5,y0+h+.06),F(q,back,y0+h+.06),F(q+sg*(w_/2+.3),-over,y0-.3*s2)],[d[0]*sg*s2,1,-d[1]*sg*s2],at=at)
                face(trim,[F(q+sg*(w_/2+.3),.5,y0-.3*s2-.22),F(q,.5,y0+h-.18),F(q,.5,y0+h+.06),F(q+sg*(w_/2+.3),.5,y0-.3*s2)],N,at=at)
            if window and h>1.9:
                ww=1.0 if not end else 1.5;window(a+d*(q-ww/2)+n*.12,d,n,ww,y0+.35,min(y0+.35+1.5,y0+h*.72))
def hiproof(face,g,ye,mat,slope=.55,cap=7.,over=.55,flat='gravel',step=2.2):
    """tile roof over any outline: rises from the eaves inwards; wide buildings get a flat middle. Returns the ridge height"""
    from scipy.spatial import Delaunay
    o=g.buffer(over,join_style='mitre').simplify(.05);o=max(getattr(o,'geoms',[o]),key=lambda q:q.area);rin=0.
    for d in np.arange(.5,40,.5):
        if o.buffer(-d).is_empty: break
        rin=d
    cap=min(cap,rin);P=[];D=sorted({0.,*np.arange(1.6,cap-.5,1.8),cap-.05 if cap<rin else max(cap-.1,.3)})
    for d in D:
        z=o.buffer(-d,join_style='mitre') if d else o
        for p in getattr(z,'geoms',[z]):
            if p.is_empty: continue
            for r in [p.exterior,*p.interiors]: c=np.array(r.coords)[:-1];P+=[(*q,d) for q in c];l=r.length;n=int(l/step);P+=[(*r.interpolate(l*k/n).coords[0],d) for k in range(n)] if n>2 else []
    P=np.array(P);_,u=np.unique(np.round(P[:,:2],2),axis=0,return_index=True);P=P[u];t=Delaunay(P[:,:2]).simplices;ce=P[t][:,:,:2].mean(1);t=t[contains_xy(o.buffer(.02),ce[:,0],ce[:,1])];y=ye-slope*over+P[:,2]*slope;ctr=o.centroid;at=np.array([ctr.x,ye,-ctr.y])
    for a in t:
        V=np.column_stack([P[a,0],y[a],-P[a,1]]);top_=(P[a,2]>=cap-.11).all() and cap<rin-.6;n=np.cross(V[1]-V[0],V[2]-V[0])
        if abs(n[1])<1e-4: continue
        face(flat if top_ else mat,V.tolist(),[0,1,0],at=at)
    c=np.array(o.exterior.coords);c=c if o.exterior.is_ccw else c[::-1]
    for a,b in zip(c[:-1],c[1:]):
        d=b-a;l=np.linalg.norm(d)
        if l<.05: continue
        n=[d[1]/l,0,d[0]/l];y0=ye-slope*over;face('st_lime',[[a[0],y0-.28,-a[1]],[b[0],y0-.28,-b[1]],[b[0],y0+.02,-b[1]],[a[0],y0+.02,-a[1]]],n,at=at)
    return ye+cap*slope
