"""Sculpted sections, drape and profile details for the 003 view."""
actors=[group('04   |   Mother • wadded jacket')]
blue='wool:2d3657'
trim='wool:18213e'
fold='wool:3c466a'
red='wool:5c3037'
skin='skin:7b5151'
pink='skin:956161'
hair='hair:342729'
parent=body=control('MOVE • chest',P(672,405,-54))
b.context.view_layer.update()
loft('Cotton jacket',[(231,620,662,-56,42),(254,608,690,-56,67),(288,599,712,-56,86),(335,597,725,-56,94),(391,605,739,-56,89),(427,609,744,-56,88),(459,603,749,-56,91),(486,608,752,-56,95),(621,614,782,-56,102),(667,614,785,-56,107)],blue,flute=1.7)
# A dark folded facing runs under the loose red jacket.
limning=[P(x,v,-85) for x,v in [(618,239),(610,253),(605,279),(600,312),(599,334)]]
tube('Jacket • inner facing',limning,[3,6,9,8,4],trim,2,14,1.6)
loft('Neck',[(175,579,620,-68,25),(201,578,643,-68,33),(231,597,663,-65,34),(274,627,673,-60,39)],'skin:6a4547')
loft('Standing collar',[(219,609,657,-66,36,-16),(220,605,661,-65,39,-17),(230,601,670,-64,43,-17),(240,602,679,-64,46,-15),(244,610,679,-64,43,-16)],trim)
loft('Collar piping',[(218,609,657,-66,36,-16),(221,603,663,-65,40,-17),(223,604,664,-65,40,-17)],fold,1)
actors.append(group('05   |   Mother • profile'))
parent=head=control('POSE • head',P(616,190,-67),body)
b.context.view_layer.update()
# Chin, lips, bridge and forehead share one quad cage. A tighter arc defines the nose.
face=loft('Mother | facial planes',[
 (111,555,611,-67,25),(133,518,633,-67,46),(158,511,644,-67,54),
 (175,524,646,-67,55),(187,532,645,-67,54),(197,536,641,-67,51),
 (210,540,639,-67,48),(217,541,635,-67,46),(221,538,630,-67,44),
 (222,544,627,-67,43),(222,551,625,-67,43),(225,554,619,-67,41),
 (228,555,613,-67,39),(229,559,611,-67,38),(231,558,606,-67,36),
 (235,566,601,-67,32),(242,577,590,-67,19),(245,581,586,-67,9),
 (245,583,585,-67,4)],skin,k=40)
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
# The bob is cut on a diagonal, below the eye on the near cheek.
# Crown and nape are a single loft. A separate front fall wraps over the brow.
loft('Bob | crown to turned ends',[(89,583,598,-68,10),(91,575,604,-68,22),
    (99,557,611,-68,37),(113,533,628,-68,51),(135,510,636,-68,60),
    (151,502,641,-68,63),(163,528,649,-68,62),(174,573,660,-68,58),
    (176,587,677,-68,52),(177,590,679,-68,49),(195,594,657,-68,43),
    (207,604,639,-68,30),(210,613,628,-68,12)],hair)
def fall():
    # Rows run from the part toward the cut ends. Keep narrow gaps at the cheek.
    rows=[
        [(518,133,-72),(532,119,-93),(540,114,-110),(550,111,-121),(558,113,-125),(568,120,-128)],
        [(506,148,-79),(514,141,-109),(527,133,-122),(542,129,-133),(560,128,-135),(577,135,-135)],
        [(507,154,-85),(516,159,-112),(531,160,-122),(546,161,-137),(573,161,-139),(595,158,-131)],
        [(513,160,-93),(524,174,-107),(536,181,-116),(552,186,-134),(577,187,-135),(596,176,-128)],
        [(520,166,-91),(532,181,-104),(542,188,-111),(560,192,-131),(579,192,-132),(593,183,-125)]]
    width=len(rows[0])
    o=mesh('Fringe | diagonal cut',[P(*pt) for row in rows for pt in row],
        [(i,i+width,i+width+1,i+1) for i in range((len(rows)-1)*width) if i%width<width-1],hair,2)
    o.modifiers.new('Hair thickness','SOLIDIFY').thickness=5
fall()
for i,pts in enumerate([
    [(508,147),(510,157),(520,167),(528,175)],
    [(514,150),(521,162),(534,178),(539,186),(543,192)],
    [(516,151),(531,167),(548,184),(552,189),(554,192)],
    [(519,154),(544,177),(557,190),(564,195)],
    [(516,161),(506,154),(504,145),(516,131)],
    [(583,174),(584,189),(581,200),(578,206)]]):
    ink('Cut fringe',pts,[-99,-114,-121,-133,-95,-128][i],
        [3.5,4,2,.14] if len(pts)==4 else [3,4.5,3,1.6,.1],hair,2)
for i in range(4):
    ink('Cut fringe | loose',[(527+i,125),(502+i,140),(499+i*1.6,154),
        (505+i*2,166),(515+i*2,173-i)],-103-i*2,[.14,1.4,.54+i*.34,.47,.07],hair,2)
for i in range(3):
    ink('Upswept ends',[(600+i*5,131),(628,165),(646,184+i*2),(671,178+i*2),(681-i,161+i*3)],-97-i*3,[5,17,13,5,.15],hair,2)
    ink('Flyaway',[(625,192+i*2),(640,196+i*2),(655,191+i*2),(676,170+i*3)],-119,[.12,.64,.54,.1],'line:47303a',2)
tube('Headband',[P(x,v,y) for x,v,y in [(543,127,-14),(538,119,-54),(535,118,-90),(536,119,-129),(548,125,-145),(573,147,-146),(590,169,-141),(594,175,-119)]],[3,4,5,5.8,5,4.5,3.5,2],'line:0a0714',2,12,.68)
for side in [-1,1]:
    ear_y=-67+side*59
    ell('Ear root',P(594,181,-67+side*50),(10,11,14),skin,-.05)
    ell('Ear',P(594,183,ear_y),(9,7,16.5),pink,-.05)
    ink('Helix',[(586,181),(590,168),(598,168),(603,185),(599,197),(595,198)],ear_y+side*3,[.4,1.3,1.25,1.1,1.4,.2],'line:532e39',2)
    ink('Inner ear',[(589,180),(592,173),(598,177),(599,189),(594,191)],ear_y+side*7,[.14,1,1.3,.9,.16],'line:422736',2)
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
        arc('Brow',[(540,185),(545,182),(556,179),(568,181)],[.45,1.75,2,.14],'line:422331')
        arc('Upper lid',[(541,196),(546,199),(552,197),(558,191)],[.12,.97,1.35,.11],'line:301e28')
        arc('Nostril',[(548,221),(551,220),(553,218)],[.12,.65,.12],'line:562f39')
        arc('Lip',[(557,228),(560,228),(566,225),(574,220)],[.7,1.55,1.12,.18],'line:4a2430')
        arc('Lower lip',[(560,231),(564,230),(570,224)],[.44,1.42,.12],'skin:b06360')
        for x,v,r in [(571,199,1.15),(577,195,.83),(576,202,1.18)]:
            ell('Freckle',fit(x,v),(r,.79,r*.8),'line:542933',k=8)
features()
include('arms')
actors.append(group('07   |   Mother • shawl'))
parent=shawl=control('POSE • shawl',P(650,236,-78),body)
b.context.view_layer.update()
# Three-dimensional cloth follows the shoulder, falls over the near elbow.
def seam(*xyz):
    p=P(593,350,-116)+.86*(Matrix.Rotation(.31,3,'Y')@(P(*xyz)-P(578,331,-130)))
    return (p.x,440-C*p.z-.2*p.y,p.y)
cloth=[
[(613,253,-93),(620,250,-119),(632,244,-139),(650,237,-140),(669,230,-104),(675,229,-74),(665,231,-24),(636,224,22),(615,240,19),(614,246,4)],
[(607,271,-99),(614,265,-132),(617,257,-172),(648,241,-195),(679,239,-154),(695,243,-72),(681,241,17),(641,222,104),(593,250,71),(607,269,9)],
[seam(588,301,-116),seam(592,296,-133),(605,304,-176),(639,281,-211),(694,266,-183),(725,271,-72),(708,276,45),(647,267,124),(582,312,101),(597,309,5)],
[seam(578,317,-130),seam(591,314,-131),(620,325,-178),(639,317,-227),(711,309,-204),(740,310,-74),(723,314,52),(650,308,121),(575,337,104),(591,337,3)],
[seam(579,333,-129),seam(595,335,-128),(622,354,-186),(632,353,-249),(724,377,-246),(752,367,-81),(737,347,54),(651,367,102),(566,340,109),(588,334,4)],
[seam(592,342,-120),seam(601,342,-135),(621,360,-198),(632,367,-269),(718,417,-252),(769,420,-84),(750,397,61),(639,397,101),(560,344,107),(585,336,2)],
[(610,354,-110),(621,354,-144),(621,364,-211),(631,370,-278),(717,437,-256),(784,449,-79),(752,408,58),(641,400,97),(564,350,103),(580,342,-2)]]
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
