"""Sculpted sections, drape and profile details for the 003 view."""
actors=[group('04   |   Mother • wadded jacket')]
blue='wool:2d3657'
trim='wool:18213e'
fold='wool:3c466a'
red='wool:5c3037'
skin='skin:995844'
pink='skin:ba6251'
hair='hair:342729'
parent=body=control('MOVE • chest',P(672,405,-54))
b.context.view_layer.update()
loft('Cotton jacket',[(218,624,665,-56,42),(244,597,693,-56,77),(288,590,718,-56,98),(337,592,740,-56,105),(391,604,742,-56,90),(433,601,751,-56,93),(458,605,747,-56,91),(477,598,756,-56,98),(621,606,788,-56,108),(667,614,785,-56,107)],blue,flute=2)
loft('Neck',[(161,582,625,-68,24),(197,568,645,-68,35),(232,601,664,-65,37),(267,620,675,-63,38)],'skin:90493d')
loft('Standing collar',[(202,595,651,-65,40,-17),(205,584,660,-65,44,-17),(223,587,672,-64,48,-22),(240,598,688,-64,52,-22),(244,609,683,-64,45,-22)],trim)
loft('Collar piping',[(201,591,652,-65,41,-17),(205,586,661,-65,45,-17),(208,587,663,-65,45,-17)],fold,1)
for collar in ('Standing collar','Collar piping'):
    b.data.objects[collar].location+=Vector((4,0,-9))
actors.append(group('05   |   Mother • profile'))
parent=head=control('POSE • head',P(616,190,-67),body)
b.context.view_layer.update()
# Chin, lips, bridge and forehead share one quad cage. A tighter arc defines the nose.
face=loft('Mother | facial planes',[
 (92,552,611,-67,25),(112,519,641,-67,48),(146,521,651,-67,56),
 (164,531,649,-67,57),(174,538,649,-67,56),(182,540,645,-67,54),
 (193,542,642,-67,50),(198,538,639,-67,49),(201,534,636,-67,47),
 (203,540,634,-67,46),(204,547,632,-67,46),(208,550,627,-67,45),
 (212,550,620,-67,42),(214,555,616,-67,41),(217,555,611,-67,39),
 (220,560,606,-67,35),(231,574,593,-67,20),(234,579,587,-67,10),
 (235,582,585,-67,4)],skin,k=40)
# Refine the alae independently of cheek volume.
for i,p in enumerate(face.data.vertices):
    j,q=divmod(i,40)
    if j in range(6,12):
        p.co.x+=max(0,1-abs(q-20)/8)*min(1,abs(q-20)*.66)*[1,4,9,11,8,3][j-6]
for _ in range(7):
    co=[p.co.copy() for p in face.data.vertices]
    for i,p in enumerate(face.data.vertices):
        j,q=divmod(i,40)
        if 4<=j<=16 and abs(q-20)>1:
            w=min(1,(abs(q-20)-1)/4)*.62
            p.co=p.co.lerp((co[i-40]+co[i+40])/2,w)
face.shape_key_add(name='Basis')
smile=face.shape_key_add(name='Chin • soften')
for i,v in enumerate(smile.data):
    if i//40>=15:v.co.z+=1.6
loft('Bob | crown to turned ends',[(71,579,605,-68,13),(75,564,617,-68,34),(89,542,636,-68,49),(116,512,648,-68,61),(139,508,659,-68,65),(156,552,665,-68,61),(164,579,680,-68,52),(166,588,694,-68,49),(169,592,696,-68,42),(190,599,674,-68,40),(205,612,646,-68,24),(208,621,634,-68,9)],hair)
ink('Fringe',[(513,128),(519,128),(547,133),(581,153),(598,155)],-118,[3,13,22,17,4],hair,2,14,1.15)
ink('Temple',[(552,108),(599,126),(624,164),(641,184),(666,184)],-102,[6,30,22,15,.1],hair,2,14)
for i in range(3):
    ink('Upswept ends',[(601+i*5,121),(624+i*4,166),(654,180+i*3),(682,169+i*3),(696-i,156+i*3)],-104+i*3,[5,17,14,6,.25],hair,2)
for i,pts in enumerate([[(504,124),(515,141),(554,150),(582,164)],[(513,122),(522,144),(548,151),(572,167)],[(516,122),(508,147),(529,147),(544,159)],[(507,130),(505,145),(516,151),(531,152)],[(511,129),(507,133),(503,137),(503,132)]]):
    ink('Cut fringe',pts,-138+i,[3,6,4,.25] if i<4 else [4,2,1,.1],hair,2)
for i in range(3):
    ink('Flyaway',[(510,133),(519,142),(537,149),(551+i*4,157+i*2)],-150,[1,1.6,1,.1],'line:311e24',2)
    ink('Flyaway',[(624,178+i*3),(641,184+i*3),(661,183+i*3),(683+i*2,172+i*2)],-142,[.1,.8,.6,.1],'line:69443b',2)
tube('Headband',[P(x,v,y) for x,v,y in [(527,111,-26),(527,104,-64),(532,99,-109),(541,101,-135),(559,112,-148),(588,140,-149),(608,164,-133),(618,189,-116)]],[5,6,8,8,8,8,7,3],'line:060412',2,10,.67)
ell('Ear',P(605,166,-141),(10,6.5,15),pink,-.27)
ink('Helix',[(598,163),(601,155),(609,157),(611,170),(606,176)],-148,[.2,1.5,1.6,1,.2],'line:833b37',2)
ink('Inner ear',[(600,163),(606,165),(604,171)],-148,[.1,2,.2],'line:723132')
# Fit the lids and expression to the evaluated cheek from both sides.
def features():
    from mathutils.bvhtree import BVHTree
    b.context.view_layer.update()
    ob=face.evaluated_get(b.context.evaluated_depsgraph_get())
    cage=BVHTree.FromPolygons([ob.matrix_world@p.co for p in ob.data.vertices],
                              [tuple(f.vertices) for f in ob.data.polygons])
    for sign in (1,-1):
        ray=Vector((0,C,-.2))*sign
        def fit(x,v):
            p=cage.ray_cast(P(x,v)-ray*400,ray)[0]
            if p is None:raise ValueError((x,v))
            return p-ray*.26
        def arc(n,pts,width,m):
            path=[]
            radii=[]
            for i,(start,end) in enumerate(zip(pts,pts[1:])):
                for t in (0,.33,.67):
                    path.append(fit(*Vector(start).lerp(Vector(end),t)))
                    radii.append(width[i]*(1-t)+width[i+1]*t)
            tube(n,path+[fit(*pts[-1])],radii+[width[-1]],m,2,9,.8)
        arc('Brow',[(542,174),(546,171),(557,168),(568,170)],[.45,1.95,2.15,.14],'line:422331')
        arc('Eye fold',[(544,180),(551,177),(559,176)],[.1,.53,.11],'line:824035')
        arc('Lid light',[(546,183),(552,182),(558,179.5)],[.24,1.64,.18],'skin:d08c71')
        arc('Upper lid',[(544,182),(549,181),(555,179.8),(562,176)],[.24,1.06,1.56,.12],'line:2d1925')
        arc('Downward gaze',[(547,182),(549,184.7),(551,183.5),(552,181)],[.65,1.63,1.85,1.1],'line:301a21')
        arc('Nostril',[(546,202),(549,201.8),(551,200)],[.22,.93,.12],'line:883733')
        arc('Lip',[(553,212.6),(556,213),(562,212),(568,210)],[.69,1.26,.98,.14],'line:712835')
        arc('Lower lip',[(557,215.5),(559,215.7),(564,214)],[.44,1.27,.12],'skin:db7162')
        for x,v,r in [(580,180,1.15),(586,176,.73),(585,184,1.18)]:
            ell('Freckle',fit(x,v),(r,.79,r*.8),'skin:9d4a3a',k=8)
features()
include('arms')
actors.append(group('07   |   Mother • shawl'))
parent=shawl=control('POSE • shawl',P(650,236,-78),body)
b.context.view_layer.update()
# Three-dimensional cloth follows the shoulder, falls over the near elbow.
cloth=[
[(608,246,-97),(610,242,-112),(621,231,-127),(642,225,-132),(663,217,-114),(674,218,-74),(665,221,-24),(635,218,24),(612,232,19),(609,237,4)],
[(598,269,-108),(600,262,-125),(611,254,-168),(645,231,-185),(677,234,-163),(700,238,-75),(692,237,19),(641,205,104),(585,233,79),(592,255,9)],
[(588,301,-116),(592,296,-133),(609,291,-179),(642,272,-215),(687,261,-194),(720,261,-76),(710,265,54),(640,270,123),(574,294,91),(583,304,13)],
[(578,317,-130),(591,314,-131),(616,312,-168),(640,303,-223),(700,301,-224),(740,310,-84),(726,315,63),(622,316,122),(565,313,94),(575,312,7)],
[(579,333,-129),(595,335,-128),(615,339,-188),(637,330,-236),(714,371,-251),(754,358,-81),(730,347,59),(635,359,117),(555,326,107),(571,314,3)],
[(592,342,-120),(601,342,-135),(612,347,-191),(633,346,-244),(721,418,-241),(767,426,-84),(751,397,61),(639,393,106),(561,337,107),(575,320,0)],
[(597,346,-125),(605,347,-150),(613,356,-197),(632,353,-246),(727,437,-238),(780,454,-79),(752,407,58),(641,400,97),(564,343,103),(578,327,-2)]]
def drape(rows,n,m):
    w=len(rows[0])
    o=mesh(n,[P(*p) for row in rows for p in row],[(j,j+w,j+w+1,j+1) for j in range((len(rows)-1)*w) if (j+1)%w],m,2)
    o.modifiers.new('Woven edge','SOLIDIFY').thickness=2.5
    return o
wrap=drape(cloth,'Shawl | shoulder to bias hem',red)
limb('Bound hem',cloth[-1],[2]*10,'wool:542033')
limb('Selvedge',[r[0] for r in cloth],[2,3,3,3,3,3,1],'wool:a84338')
parent=None
include('fit')
