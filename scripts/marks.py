"""The user's hand-marked road edges (read off their marked-up picture) against the built road."""
import sys;sys.path.insert(0,'scripts')
from common import *
import pickle
from shapely.geometry import Point,LineString
from over import pic
from PIL import Image,ImageDraw
PN=dict(TR=(397,2,-340,-103,50),BL=(4.5,392,-232,-985,60),BR=(397,392,-40,-970,60))
M=[('TR','Wiggins north',[(417,114),(480,116),(560,121),(650,124),(745,125)]),('TR','Wiggins south',[(403,172),(450,174),(500,173),(560,176),(620,180),(700,183),(752,184)]),('TR','Chauncey west',[(757,235),(759,300),(763,350),(764,391)]),
('BR','Tapawingo south',[(397,685),(440,664),(500,636),(560,609),(620,583),(680,563),(700,558),(740,543),(792,527)]),
('BL','roundabout island',[(211+57*math.cos(a),700+56*math.sin(a)) for a in np.linspace(0,6.283,25)]),('BL','roundabout NW',[(117,640),(140,634),(165,615),(180,597),(196,572)]),('BL','roundabout NE',[(287,613),(293,629),(303,642),(313,650)]),('BL','splitter north',[(214,608),(235,605),(252,612)]),('BL','splitter east',[(303,683),(340,688),(378,693),(340,698),(306,712),(303,683)]),('BL','roundabout SW',[(85,707),(95,722),(101,745),(101,760)])]
def world(p,xy): x,y,e,n,h=PN[p];k=2*h/392;return np.array([(e-h+(a-x)*k,n+h-(b-y)*k) for a,b in xy])
if __name__=='__main__':
    r=pickle.load(open('data/shapes.pkl','rb'))['road'];im={p:pic(PN[p][2],PN[p][3],PN[p][4]) for p in PN}
    for p,nm,xy in M:
        w=world(p,xy);d=np.array([r.boundary.distance(Point(*q))*(1 if r.contains(Point(*q)) else -1) for q in w]);print('%-20s'%nm,'my road reaches past (+) / stops short of (-) the mark, m:',np.round(d,1))
        e,n,h=PN[p][2:];k=450/h;ImageDraw.Draw(im[p]).line([((a-e)*k+450,(n-b)*k+450) for a,b in w],fill=(60,255,60),width=4)
    S=Image.new('RGB',(1804,1804));S.paste(im['TR'],(0,0));S.paste(im['BL'],(904,0));S.paste(im['BR'],(0,904));S.save('data/marks.jpg',quality=88)
