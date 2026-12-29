group('01   |   Papered wall and lattice')
dark='post:2c2330'
wood='wood:684337'
box('Plaster',(465,300,156),(1200,20,685),'403646')
box('Winter paper',P(588,157,247),(459,5,247),'pane:788fcc')
for x in (366,811):
    box('Jamb',P(x,159,228),(15,28,254),dark)
    box('Jamb rub',P(x+5,157,212),(2,2,243),'post:675258')
for v in (36,279):
    box('Rail',P(588,v,229),(458,30,14),'wood:312538')
box('Sill',P(586,286,211),(478,59,9),'wood:4e3d44')
for f in (1,-1):
    for h in (1,-1):
        def A(x,v):return (x if f==1 else 1177-x,v if h==1 else 315-v)
        for pts in [[(373,107),(425,107),(425,43)],[(425,107),(460,60),(460,43)],[(374,76),(394,75),(405,64),(402,43)]]:
            ink('Mortise', [A(*p) for p in pts],235,3,'post:50425b',sub=0,k=6)
        for pts in [[(374,87),(401,89),(418,65),(413,43)],[(394,75),(390,62),(382,62),(382,71),(395,67),(395,55),(403,57),(398,65)]]:
            ink('Old fretwork',[A(*p) for p in pts],234,1.55,'post:5b5066',sub=2)
    x=425 if f==1 else 752
    ink('Lattice',[(x,107),(x,208)],235,2.6,'post:514560',sub=0)
for v in (60,255):
    ink('Crosspiece',[(460,v),(717,v)],235,2.4,'wood:50455e',sub=0)
box('Corner upright',(20,228,180),(34,74,550),dark)
box('Old timber',(54,265,180),(27,32,560),'post:3b3034')
group('02   |   Hearth and lid')
for i in range(6):
    box('Back worktop',(477,49+i*43,-12),(1150,42.9,24),'wood:58434a')
box('Left ledge',(112,-106,-14),(365,275,28),'wood:58434a')
box('Counter apron',(474,150,-165),(1100,245,290),'342937')
# Recessed cauldron and masonry surround
for j in range(4):
    for i in range(12):
        a=(i+.5*(j%2))*pi/6
        box('Mud brick',(395+208*sin(a),-182+236*cos(a),-37-j*46),(112,73,43),random.choice(['4d373a','49343a','392c35']),3,-a)
# slab boundaries flare toward the lens
def slab(z,m):
    vs=[(x,y,z+h) for h in (-18,0) for x,y in [(-12,-620),(928,-620),(515,178),(250,178)]]
    return mesh('Clay stove',vs,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],m,bevel=3,smooth=False)
slab(1,'695053')
lathe('Recess • soot',399,1,[(148,1),(149,3),(136,6),(118,6)],'392b36',wobble=.007)
lathe('Cast iron wok',399,1,[(114,-37),(122,7),(129,9),(129,13),(127,16),(120,16),(119,9),(115,5),(95,-30),(0,-48)],'iron:302532',wobble=.005)
lathe('Millet congee',399,1,[(114,5),(118,8),(105,8.7),(73,8.2),(36,9),(3,9)],'milk:bd874c',wobble=.004)
for i in range(50):
    a,r=R(0,tau),sqrt(R(.06,1))*110
    ell('Millet',(399+r*cos(a),1+r*sin(a),9),(R(1,4),2,1),random.choice(['milk:f9bf74','milk:b76a3b']),k=8)
lathe('Lid • plank wood',437,-330,[(148,1),(151,2),(151,15),(147,19),(123,22),(48,27),(2,27)],'wood:583b38',wobble=.008)
lathe('Lid • charred binding',437,-330,[(151,6),(152,7),(152,10),(151,11)],'iron:2a2230')
for x in (-113,-59,-4,53,107):
    r=sqrt(144**2-x*x)
    tube('Board seam',[(437+x+.23*y,-330+y,27.5-9*(x*x+y*y)/21600) for y in [-r,-.7*r,0,.7*r,r]],1.6,'wood:2e2029')
tube('Bridge handle',[(400,-326,25),(398,-326,37),(404,-327,41),(453,-342,42),(459,-344,40),(460,-344,24)],5,'wood:352331',flat=1.7)
group('03   |   Household things')
# Thermos
tx,ty=111,-143
lathe('Vacuum flask',tx,ty,[(35,0),(42,2),(44,7),(44,146),(43,155),(28,168),(25,174),(25,184)],'enamel:7a3033',wobble=.006)
for z,r,h in [(1,44,9),(148,45,6),(168,28,6),(175,25,22)]:
    lathe('Rolled edge',tx,ty,[(r-1,z),(r+1,z+1),(r,z+h),(r-3,z+h+1)],'iron:777078' if z>=168 else 'iron:382834')
tube('Bail',[(73,-168,149),(88,-197,129),(151,-201,79),(174,-172,77),(154,-142,145)],2.5,'iron:302635')
for x,z,r in [(99,92,18),(127,53,13),(91,49,7)]:
    for j in range(6):
        a=j*pi/3+.26
        xx=x+.77*r*cos(a)
        yy=ty-sqrt(44**2-(xx-tx)**2)
        ell('Peony',(xx,yy-1,z+r*.81*sin(a)),(r*.48,2,r*.69),'enamel:ca8579' if j%3 else 'enamel:e4b398',pi/2-a,k=10)
    ell('Pollen',(x,ty-44,z),(r*.39,2,r*.36),'enamel:e3a059')
for x,z,a in [(90,64,.85),(132,84,-.9),(125,113,.88),(102,32,-.85)]:
    ell('Leaf',(x,ty-42,z),(5,2,12),'enamel:697063',a)
x,y=220,-84
lathe('Enamel mug',x,y,[(22,0),(29,2),(30,6),(32,61),(31,62),(28,58),(27,6),(4,5)],'enamel:bbb1a2')
lathe('Cobalt rim',x,y,[(31,57),(34,59),(34,63),(30,63),(29,59)],'enamel:272a4a')
tube('Handle',[(195,y,50),(171,y,54),(168,y,22),(179,y,10),(196,y,14)],4,'enamel:9e99a0')
lathe('Cup lid',x,y,[(34,61),(35,64),(31,66),(14,70),(5,70),(6,77),(2,78)],'enamel:aea9a2')
x,y=284,124
lathe('Bamboo jar',x,y,[(17,0),(21,3),(22,67),(19,70),(16,68),(17,5)],'post:614032')
for i in range(8):
    tube('Chopstick',[(x-7+2*i,y,33),(x-27+8*i+R(-2,2),y+R(-14,16),R(109,143))],2.3,random.choice(['post:9d623d','post:865039','post:bc7e49']),0,7)
for x,y,r in [(349,211,46),(906,131,72),(365,185,31)]:
    lathe('Stoneware',x,y,[(r*.42,0),(r*.41,6),(r*.72,9),(r,39),(r,45),(r*.92,46),(r*.89,38),(r*.68,14),(0,10)],'enamel:6f5352',wobble=.018)
    if r>40:
        for i in range(4):
            ell('Mantou',(x+cos(i*1.6)*r*.45,y+sin(i*1.6)*r*.43,44+(i%2)*9),(r*.42,23,r*.41),'milk:b09a82',i*.42)
random.seed(24)
ink('Raffia',[(205,-50),(213,85),(209,278)],174,3,wood)
for i in range(20):
    x,v,y=R(194,224),-42+i*14,R(130,163)
    d=(-1)**i
    ink('Stalk',[(211,v-12),(x,v)],y,2,'post:674434',sub=0)
    ink('Dried chilli',[(x,v-4),(x,v),(x+d*4,v+12),(x+d*15,v+31),(x+d*20,v+43),(x+d*27,v+44)],y,[2,10,10,6,3,.2],random.choice(['post:91252a','post:782331','post:ac3926']),2,8)
include('paper')
