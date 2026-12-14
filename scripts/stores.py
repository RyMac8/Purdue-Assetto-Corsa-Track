"""Looks of the shops, set by eye from viewing the street (no pictures copied); names are plain drawn lettering, not logos.
face = direction the shop front looks (east, north); None = towards the nearest street. names = signs from left to right as seen from outside."""
H=dict
STORE={
283273618:H(wall='st_offwhite',fascia=('st_tan',1.1),face=(0,-1),names=[('BETTER WORLD MARKET','#3c2a1c','#efe6d2')],glass=0),
283273619:H(pitched=1,wall='st_white',roof='metalroof',low=dict(h=1.1,wall='brk_brown'),nowin=[0,1,2,3],porch=0),
116427228:H(wall='st_grey',fascia=('st_dark',.5),names=[("McDonald's",'#ffffff','#6e7072')]),
860777066:H(pitched=1,wall='brk_red',roof='roof_grey',nowin=[0,1,2,3],porch=0),
116427250:H(wall='st_offwhite',fascia=('st_orange',.8),names=[('TRIPLE XXX FAMILY RESTAURANT','#ffffff','#b5451f')]),
71497490:H(wall='brk_brown',names=[('CHIPOTLE','#ffffff','#5a2216')]),71497488:H(wall='st_offwhite',names=[('PANDA EXPRESS','#ffffff','#b3211f')]),71497486:H(wall='brk_dark',names=[('ROLLING BOWL','#222222','#f0e2c0')]),
116427223:H(wall='brk_red',names=[("JIMMY JOHN'S",'#ffffff','#1c1c1c')]),116427263:H(wall='brk_tan',names=[('CHASE','#ffffff','#17509e')]),116427236:H(wall='brk_red',names=[("VON'S",'#ffffff','#274a3a')]),116427257:H(wall='sid_cream',names=[("HENNI'S HAIR SHOP",'#333333','#f2efe6')]),
116427259:H(wall='st_offwhite',fascia=('st_purple',.7),names=[('TACO BELL','#ffffff','#5b2a82')]),
283273601:H(wall='brk_tan',names=[('VILLAGE BOTTLE SHOPPE','#ffffff','#7a2320')]),283273595:H(wall='st_cream',fascia=('st_red',.6),names=[('LA HACIENDA','#ffffff','#2f6a3c')]),283273600:H(wall='brk_brown',names=[('LEVEE LAUNDRY & TAN','#ffffff','#2a4d7c')]),
230052559:H(wall='metalroof',names=[('CROSSFIT','#ffffff','#1c1c1c')]),283273598:H(names=[('UNIVERSAL FITNESS','#ffffff','#9b1f24')]),860684560:H(wall='st_grey',names=[('BOILER UPCYCLE','#1c1c1c','#d8c48a')]),
547374963:H(wall='st_offwhite',names=[('RIVERSIDE SKATING CENTER','#ffffff','#24476d')]),
9000001:H(wall='st_cream',fascia=('brk_red',1.2),face=(-.4,.9),names=[('GOODRICH QUALITY THEATER','#ffffff','#8c1d22')]),
9000002:H(wall='st_cream',strip=1,face=(-.5,-.86),names=[('PANERA BREAD','#ffffff','#4c5a33'),('STARBUCKS','#ffffff','#1e5a41'),('PIZZA TWIST','#ffffff','#b3351f')]),
9000003:H(wall='st_cream',strip=1,face=(-.5,-.86),names=[]),
9000004:H(wall='st_cream',strip=1,face=(-.86,-.5),names=[('LATEA BUBBLE LOUNGE','#ffffff','#3b6f86'),('COLD STONE CREAMERY','#ffffff','#8c2230')]),
9000006:H(wall='brk_tan',names=[]),
9000010:H(wall='st_white',low=dict(h=4.6,wall='brk_light'),height=23.,names=[],glass=1,storeys=7),
116427242:H(wall='brk_red',low=dict(h=3.8,wall='brk_brown')),
}
# ---- detailed fronts (fronts.py): id -> [(direction the wall faces, [modules from left to right seen from outside])]. Set by eye from street views of 2019-2021; some tenants will have changed since.
W1,D1=[(.5,.82,'shop')],[(.5,.82,'door')]
BP=dict(base=('brk_red',.75),pier='brk_red');BLK='st_black'
def mod(w,h,**k): return dict(dict(w=w,h=h,mat='st_cream',base=('blk_tan',.6),pier='brk_red',win=D1),**k)
FRONTS={
9000002:[((-.41,-.91),[mod(7,4.9,win=W1),mod(7.5,4.9,win=D1,sign=('MARINES|RECRUITING OFFICE','#f2f2f2',.55,'black',dict(panel='st_black'))),mod(7,4.9,win=W1,awn=BLK)]),
 ((-.15,-.99),[dict(w=10,h=7.3,mat='blk_tan',win=[(.17,2.,'shop'),(.5,3.1,'door'),(.83,2.,'shop')],gh=3.6,sill=.5,proj=.5,cornice='st_tan',sign=('COLD STONE|CREAMERY','#c8102e',1.05,'serif',dict(outline='#ffffff')),lamps=(.33,.67),lampup=-.6)]),
 ((-.55,-.84),[mod(3,4.9,win=[],base=('brk_red',3.4),pier=None),mod(7,4.9,sign=('THE TEESHIRT SHOPPE|CUSTOM T-SHIRTS MADE WHILE YOU WAIT','#c8501e',.62,'script')),mod(9.5,5.7,sign=('GAMESTOP','#c8102e',.95,'black',dict(outline='#1a1a1a')),win=[(.5,.86,'door')]),mod(7.5,4.9,win=W1),mod(7,4.9,awn=BLK,sign=('MAD MUSHROOM','#b01e2e',.62,'round')),mod(5.4,4.9,win=D1,sign=('AVAILABLE','#2b5fa8',.45))])],
9000003:[((-.26,-.96),[dict(w=2.6,h=6.2,mat='brk_red',win=[(.5,1.5,'arch')],gh=3.3,cornice='st_taupe'),dict(w=8.8,h=7.6,mat='st_taupe',win=[(.5,5.2,'arch')],gh=4.6,proj=.5,cornice='st_taupe',sign=('Panera|BREAD','#f4f1e6',1.05,'serif',(.5,6.15)),lamps=(.16,.84),lampup=.9)]),
 ((-.98,.21),[dict(w=10,h=5.,mat='st_cream',win=[],base=('brk_red',1.1)),dict(w=10,h=5.4,mat='st_offwhite',win=[],base=('brk_red',1.1)),dict(w=10,h=5.,mat='st_cream',win=[],base=('brk_red',1.1))])],
9000004:[((-.88,-.48),[dict(w=15,h=5.6,mat='st_white',base=('brk_red',.8),win=[(.2,.3,'shop'),(.5,.24,'door'),(.8,.3,'shop')],awn=BLK,awnd=1.6,sign=('PEPPERCORNS KITCHEN','#a81e2c',.66,'round')),dict(w=14,h=8.2,mat='st_white',base=('brk_red',4.2),win=[(.27,.4,'shop'),(.74,.4,'door')],gh=3.6,signs=[('LATEA|BUBBLE TEA LOUNGE','#4f8f2f',.95,'round',(.26,6.2)),('Great|Clips','#16181a',1.1,'round',(.74,6.2))]),dict(w=15,h=6.6,mat='st_cream',base=('blk_tan',.9),win=[(.2,.2,'shop'),(.5,.2,'door'),(.8,.2,'shop')],awn=[(.2,.25,BLK),(.5,.25,BLK),(.8,.25,BLK)],sign=('NAIL SPA','#4b3a7a',.75,'serif')),dict(w=11,h=7.8,mat='st_white',base=('brk_red',3.6),win=[(.5,.7,'door')],gh=3.2,sign=('THE UPS STORE','#5b3a1c',.75,'arial'))])],
116427259:[((-.29,-.96),[dict(w=4.2,h=7.6,mat='st_red',win=[],proj=.5,cornice=None,sign=("Wendy's",'#ffffff',1.15,'script',(.5,6.2))),dict(w=8,h=5.,mat='st_dark',win=[(.5,.8,'door')],gh=3.,cornice='st_black')]),
 ((-.96,.29),[dict(w=22,h=4.8,mat='brk_dark',win=[(.16,.2,'shop'),(.42,.2,'shop'),(.68,.2,'shop'),(.9,.1,'door')],gh=2.6,cornice='st_black',band='st_black',sign=('QUALITY IS OUR RECIPE','#d8d5cc',.48,'arial',(.5,3.75))),dict(w=5.5,h=7.6,mat='st_red',win=[(.5,.72,'shop')],gh=3.,proj=.6,cornice=None,sign=("Wendy's",'#ffffff',1.2,'script',(.5,6.1)))]),
 ((.28,.96),[dict(w=10,h=4.8,mat='brk_dark',win=[(.5,.4,'shop')],gh=2.6,cornice='st_black')]),((.96,-.29),[dict(w=10,h=4.8,mat='brk_dark',win=[(.5,.2,'shop')],gh=2.6,cornice='st_black')])],
116427228:[((-.32,-.95),[dict(w=15,h=4.9,mat='blk_grey',win=[(.2,.22,'shop'),(.5,.22,'shop'),(.8,.22,'shop')],gh=2.8,cornice='st_dark',band='st_white',sign=("McDonald's",'#ffffff',.85,'round',(.72,4.1))),dict(w=9,h=5.4,mat='blk_grey',win=[(.5,.75,'door')],gh=3.,proj=.35,cornice='st_dark')]),
 ((.95,-.32),[dict(w=13,h=5.4,mat='blk_grey',win=[(.3,.36,'shop'),(.74,.3,'door')],gh=3.,proj=.35,cornice='st_dark',signs=[("McDonald's",'#ffffff',.8,'round',(.36,4.35)),('M','#f2b705',1.6,'round',(.82,4.3))])]),((.32,.95),[dict(w=24,h=4.9,mat='blk_grey',win=[(.2,.08,'shop'),(.45,.08,'shop')],gh=2.4,cornice='st_dark',band='st_white')]),((-.95,.32),[dict(w=13,h=4.9,mat='blk_grey',win=[],cornice='st_dark',band='st_white',sign=("McDonald's",'#ffffff',.8,'round',(.5,4.1)))])],
71497490:[((.44,-.90),[dict(w=3.6,h=5.,mat='brk_tan',win=[(.5,.8,'shop')],gh=2.9,cornice='st_tan'),dict(w=5.,h=6.2,mat='st_darkred',win=[(.5,.8,'door')],gh=2.8,proj=.35,cornice=None,sign=('Chipotle|MEXICAN GRILL','#f2ece2',1.,'round',(.5,4.9))),dict(w=3.6,h=5.,mat='brk_tan',win=[(.5,.8,'shop')],gh=2.9,cornice='st_tan')]),
 ((-.51,-.86),[dict(w=8,h=5.,mat='brk_tan',win=[(.5,.85,'shop')],gh=2.9,cornice='st_tan')]),((1.,0.),[dict(w=10,h=5.,mat='brk_tan',win=[(.3,.36,'shop'),(.72,.3,'shop')],gh=2.9,cornice='st_tan')])],
116427263:[((-.52,-.86),[dict(w=7,h=5.2,mat='brk_red',win=[(.3,.28,'win'),(.7,.28,'win')],gh=2.9,sill=.9,frame='sid_green',cornice='st_tan'),dict(w=16,h=5.2,mat='stone',win=[],cornice='st_tan',sign=('CHASE','#17509e',1.,'black',(.62,4.)))]),((-.04,-1.),[dict(w=10.7,h=5.2,mat='stone',win=[(.5,.6,'door')],gh=2.9,cornice='st_tan',sign=('CHASE','#17509e',.7,'black'))]),((1.,-.02),[dict(w=14,h=5.2,mat='brk_red',win=[(.2,.16,'win'),(.5,.16,'win'),(.8,.16,'win')],gh=2.9,sill=.9,frame='sid_green',cornice='st_tan')])],
71497488:[((1.,-.02),[dict(w=10.6,h=5.,mat='brk_dark',win=[(.25,.36,'shop'),(.75,.36,'shop')],gh=2.8,cornice='st_offwhite',band='st_black',sign=('PANDA EXPRESS','#c8102e',.6,'black',(.5,4.15)))]),((.02,1.),[dict(w=8.7,h=7.2,mat='st_offwhite',win=[(.5,.62,'arch')],gh=6.,cornice=None,sign=('PANDA EXPRESS','#c8102e',.62,'black',(.5,3.6),dict(panel='st_white')))]),((-.69,.72),[dict(w=4.4,h=5.,mat='brk_dark',win=[(.5,.8,'door')],gh=2.8,cornice='st_offwhite',band='st_black')]),((-1.,.02),[dict(w=13.8,h=5.,mat='brk_dark',win=[(.2,.22,'shop'),(.5,.22,'shop'),(.8,.22,'shop')],gh=2.8,cornice='st_offwhite',band='st_black')])],
116427223:[((-.16,-.99),[dict(w=12.2,h=6.2,mat='brk_red',win=[(.25,.36,'shop'),(.72,.4,'door')],gh=3.,cornice='st_black',band='st_black',sign=("JIMMY JOHN'S|GOURMET SANDWICHES",'#f2f2f2',.72,'black',dict(panel='st_black')))]),((.99,-.15),[dict(w=17.6,h=6.2,mat='brk_red',win=[(.2,.2,'shop'),(.5,.2,'shop'),(.8,.2,'shop')],gh=3.,cornice='st_black',band='st_black')])],
9000001:[((-.96,.28),[dict(w=8,h=8.,mat='blk_tan',win=[],base=('brk_red',1.2),cornice='st_tan'),dict(w=8,h=8.6,mat='brk_red',win=[],cornice='st_tan'),dict(w=8,h=8.,mat='blk_tan',win=[],base=('brk_red',1.2),cornice='st_tan'),dict(w=8,h=8.6,mat='brk_red',win=[],cornice='st_tan')]),
 ((-.22,-.98),[dict(w=10,h=8.,mat='blk_tan',win=[],base=('brk_red',1.2),cornice='st_tan'),dict(w=10,h=8.6,mat='brk_red',win=[],cornice='st_tan')]),((.22,.98),[dict(w=18.4,h=9.4,mat='st_cream',base=('brk_red',1.),win=[(.18,.24,'shop'),(.5,.34,'door'),(.82,.24,'shop')],gh=3.6,proj=.6,awn=BLK,awnd=2.2,cornice='st_tan',sign=('GOODRICH|QUALITY THEATERS','#8c1d22',1.25,'black'))]),((.36,.93),[dict(w=13.9,h=8.2,mat='blk_tan',win=[(.3,.16,'shop'),(.7,.16,'shop')],gh=3.,base=('brk_red',1.2),cornice='st_tan')]),((.32,.95),[dict(w=12.6,h=8.2,mat='blk_tan',win=[(.3,.16,'shop'),(.7,.16,'shop')],gh=3.,base=('brk_red',1.2),cornice='st_tan')])],
}
for _k in FRONTS: STORE.setdefault(_k,H()).pop('strip',None);STORE[_k]['names']=[];STORE[_k]['glass']=0;STORE[_k].pop('fascia',None);STORE[_k]['fronts']=FRONTS[_k]
# ---- tall buildings (fronts.py tower). h = height to the roof edge where the 2018 laser scan is older than the building (floors x 3.1 m, from OpenStreetMap or counted on street photos)
_brick=lambda m,c=(0,3):[('win',m,3.5,1.7,c),('win',m,3.5,1.7,c),('balc',m,3.6)]
TOWERS={
604071163:dict(h=50.,fl=15,mat='st_white',bmat='st_dark',bh=4.6,band='st_black',cornice='st_white',cyc=[('pier','st_white',2.6),('bay','st_dark',5.6,3),('pier','st_white',2.2),('bay','st_dark',3.4,2),('pier','st_mustard',1.1),('bay','st_dark',3.4,2)]),
843163261:dict(h=31.5,fl=9,mat='st_dark',bmat='brk_brown',bh=4.4,band='st_black',cornice='st_black',cyc=[('pier','st_taupe',1.6),('bay','st_dark',3.8,2),('pier','brk_brown',2.2),('bay','st_black',3.2,2)],sign=('hub','#f2f2f2',2.6,.18)),
1424680532:dict(h=20.,fl=5,mat='brk_red',bmat='st_dark',bh=4.2,band='st_black',cornice='st_dark',cyc=[('win','brk_red',3.6,1.9,(0,3)),('bay','st_grey',3.4,2),('win','brk_red',3.6,1.9,(0,3)),('balc','st_offwhite',3.8)],sign=('VERVE','#ffffff',1.5),sides=[((.909,-.415),dict(mat='brk_tan',bmat='brk_tan',bh=.9,base='wall',fl=6,band='brk_tan',cornice='st_dark',cyc=[('win','brk_tan',4.4,1.5,(0,3),'st_dark'),('win','brk_tan',3.4,1.2,(0,3),'st_dark'),('pier','brk_tan',1.2)]))]),      # Salisbury side: tan brick with small dark windows (street pictures, March 2026)
116427242:dict(fl=4,mat='brk_red',bh=.6,base='wall',band='brk_red',cornice='st_offwhite',cyc=[('win','brk_red',3.1,1.35,(0,0)),('win','brk_red',3.1,1.35,(0,0)),('win','brk_red',3.6,1.9,(3,1))]),
116427251:dict(mat='brk_dark',bmat='st_beige',bh=4.6,arch=1,band='st_beige',cornice='st_dark',cyc=[('win','brk_dark',3.4,1.6,(0,1)),('win','brk_dark',3.4,1.6,(0,1)),('balc','brk_dark',3.8)]),
9000010:dict(mat='st_dark',bmat='st_dark',bh=5.2,band='st_black',cornice='st_black',cyc=[('pier','st_taupe',1.4),('bay','st_dark',4.,2),('pier','st_offwhite',2.),('bay','st_dark',4.,2)],sign=('RAMBLER','#f2f2f2',1.5)),
301838019:dict(mat='brk_dark',bmat='st_beige',bh=4.2,awn='st_darkred',band='st_beige',cornice='st_beige',cyc=_brick('brk_dark',(0,1))),
860826644:dict(h=19.6,fl=5,mat='brk_brown',bmat='st_dark',bh=4.2,band='st_offwhite',cornice='st_offwhite',cyc=[('win','brk_brown',3.5,1.8,(0,3)),('balc','brk_brown',3.8),('win','brk_tan',3.5,1.8,(0,3)),('bay','st_offwhite',3.2,2)],sign=('HI VINE','#ffffff',1.3,.12)),
283273587:dict(mat='st_cream',bmat='st_beige',bh=4.4,band='st_beige',cornice='st_beige',cyc=[('win','st_cream',3.5,1.7,(3,1)),('pier','st_beige',1.2),('win','st_cream',3.5,1.7,(3,1))],sign=('Hilton|Garden Inn','#b01e2e',1.7)),
555857540:dict(mat='st_beige',bmat='brk_brown',bh=4.,band='st_cream',cornice='st_cream',cyc=[('win','st_beige',3.6,1.8,(3,1)),('win','st_beige',3.6,1.8,(3,1)),('pier','st_cream',1.1)],sign=('Hampton|Inn & Suites','#1f3f7a',1.6)),
301931864:dict(mat='brk_brown',bh=.6,base='wall',band='brk_brown',cornice='st_dark',cyc=_brick('brk_brown')),301931866:dict(mat='brk_brown',bh=.6,base='wall',band='brk_brown',cornice='st_dark',cyc=_brick('brk_brown')),
860916350:dict(mat='brk_red',bmat='st_beige',cornice='st_beige',cyc=_brick('brk_red',(0,0))),302408404:dict(mat='brk_red',bmat='st_beige',awn='st_darkred',cornice='st_beige',cyc=_brick('brk_red',(0,1))),955677965:dict(mat='brk_tan',bmat='brk_brown',cornice='st_offwhite',cyc=_brick('brk_tan')),860684567:dict(mat='brk_brown',bmat='st_beige',cornice='st_beige',cyc=_brick('brk_brown',(0,1))),
886359914:dict(mat='brk_brown',bh=.6,base='wall',cornice='st_dark',cyc=_brick('brk_brown',(0,0))),
283273588:dict(garage=1,mat='blk_grey'),302408405:dict(garage=1,mat='st_beige',col='brk_red'),283275025:dict(garage=1,mat='st_beige',col='brk_tan'),
}
for _k,_v in TOWERS.items():
    _s=STORE.setdefault(_k,H())
    for _q in('names','fascia','storeys','low'): _s.pop(_q,None)
    _s.update(tower=_v,glass=0,wall=_v['mat'])
    if _v.get('h'): _s['height']=_v['h']
F3X=lambda m:[dict(w=.9,h=5.6,mat='st_black' if i%2 else 'st_orange',win=[(.5,.75,'win')] if i%6==3 else [],gh=2.6,sill=1.2,base=('stone',1.),cornice='st_black',**(dict(sign=('TRIPLE XXX|FAMILY RESTAURANT','#3a1c10',.62,'black',(.5,3.75),dict(panel='st_cream',max=4.6))) if i==m//2 else {})) for i in range(m)]
STORE[116427250]=H(wall='st_orange',glass=0,names=[],fronts=[((-.48,-.88),F3X(7)),((.88,-.48),F3X(13)),((-1,-.02),F3X(9)),((.45,.89),F3X(7))],extra='xxx')
