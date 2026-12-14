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
