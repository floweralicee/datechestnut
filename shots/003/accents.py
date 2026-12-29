"""Trace paint along evaluated surfaces once, then parent the new meshes.
No render-time projection. The profile accents are for this camera."""
from mathutils.bvhtree import BVHTree
from collections import defaultdict
random.seed(753)
strokes=defaultdict(lambda:([],[]))
deps=b.context.evaluated_depsgraph_get()
vs,fs,owners=[],[],[]
for o in list(s.objects):
    if o.type!='MESH' or o.hide_render:continue
    e=o.evaluated_get(deps)
    g=e.data
    i=len(vs)
    vs.extend([e.matrix_world@v.co for v in g.vertices])
    fs.extend([tuple(i+q for q in f.vertices) for f in g.polygons])
    owners.extend([o]*len(g.polygons))
surface=BVHTree.FromPolygons(vs,fs)
ray=Vector((0,C,-.2))
def paint(target,pts,width,h,rag=.16):
    pts=[Vector(p) for p in pts]
    count=len(pts)-1
    prev=None
    offset=R(.28,.6)
    for j in range(count):
        v=pts[j+1]-pts[j]
        bvec=Vector((-v.y,v.x)).normalized()
        k=max(2,int(v.length/1.75))
        for i in range(k+int(j==count-1)):
            t=i/k
            a=pts[j]+t*v
            r=(width[j]*(1-t)+width[j+1]*t) if type(width)==list else width*sin(pi*(j+t)/count)**.55
            pair=[]
            for sign in [-1,1]:
                x,y=a+bvec*(sign*r*.5+rag*R(-1,1))
                p,normal,f,_=surface.ray_cast(P(x,y)-ray*860,ray)
                if p is None or not owners[f].name.startswith(target):break
                pair.append((p-ray*offset,owners[f]))
            if len(pair)==2 and pair[0][1]==pair[1][1]:
                o=pair[0][1]
                u,w=strokes[(o,h)]
                q=len(u)
                if prev==o and (pair[0][0]-u[q-2]).length<17:
                    w.append((q-2,q,q+1,q-1))
                u.extend(p for p,_ in pair)
                prev=o
            else:prev=None
def strokeset(target,h,items):
    for width,pts in items:paint(target,pts,width,h)
locks=('Bob','Cut fringe','Fringe','Temple','Upswept','Headband')
strokeset(locks,'lit:5c739d',[(2.8,[(524,110),(536,95),(554,82),(567,75),(584,70),(600,71),(614,76),(631,92)]),(1.8,[(618,80),(636,97),(646,118),(652,134),(662,150),(673,156),(684,158),(693,150)]),(2,[(649,131),(662,154),(675,161),(685,159),(693,150)])])
strokeset(locks,'line:36324f',[(5,[(541,94),(565,78),(586,72),(607,79)]),(3,[(529,108),(542,100),(556,109)]),(2,[(616,157),(629,173),(649,183),(667,180)]),(2,[(639,127),(654,153),(674,164),(684,161)]),(1,[(608,107),(621,124),(627,144),(637,158)])])
strokeset('Headband','line:55546c',[(1.5,[(531,100),(540,98),(552,104),(570,117),(586,134),(599,151)])])
strokeset(locks,'line:3e2832',[(5,[(508,137),(526,129),(543,132),(554,138)]),(3,[(511,138),(522,140),(535,150)]),(1.3,[(548,130),(572,147),(591,153)]),(2,[(524,120),(533,115),(549,118),(562,129)]),(2,[(613,184),(630,192),(652,194)])])
strokeset(locks,'lit:d47b4e',[(2.9,[(507,125),(504,136),(506,146),(513,150),(533,154)]),(1.8,[(510,132),(517,121),(524,111),(533,104)]),(1,[(511,141),(517,147),(544,156)])])
strokeset(('Mother |','Lower lip'),'lit:ffb475',[(2.5,[(526,147),(531,161),(539,174),(541,188),(538,201),(545,203)]),(1.6,[(548,206),(551,212),(557,219),(576,232),(583,233),(590,229)]),(1.2,[(557,216),(560,216),(563,214)])])
strokeset('Shawl','line:491d31',[(8,[(600,349),(609,328),(619,285),(632,257)]),(5,[(609,368),(610,349),(615,332)]),(7,[(624,364),(648,373),(686,398),(711,406),(743,414)]),(4,[(649,231),(670,254),(689,279)]),(3,[(603,304),(608,275),(624,245)])])
strokeset('Shawl','line:8d373b',[(6,[(605,337),(617,294),(631,256)]),(3,[(630,346),(648,362),(671,377)]),(4,[(620,248),(635,234),(653,230)]),(3,[(646,282),(670,295),(676,306)])])
strokeset(('Shawl','Selvedge'),'lit:ce704c',[(3.7,[(593,327),(597,296),(603,264),(613,243),(630,231)]),(1.5,[(599,297),(606,263),(622,242)])])
strokeset(('Shawl','Bound hem','Cotton jacket'),'line:756181',[(4,[(665,218),(692,238),(709,270),(728,310),(737,352),(752,401),(764,442)]),(2,[(675,229),(693,244),(709,275),(715,289)])])
for j in range(230):
    x=R(598,751)
    v=R(230,420)
    a=random.choice([.6,2.1,2.3])
    paint('Shawl',[(x,v),(x+5*cos(a),v+5*sin(a)),(x+12*cos(a),v+12*sin(a))],R(.4,1.9),random.choice(['line:6d2c3b','line:833344','line:622335']),.34)
sleeves=('Standing collar','Far sleeve','Near sleeve','Right cuff','Turned cuff','Cotton jacket')
strokeset(sleeves,'line:465175',[(5,[(484,354),(503,356),(539,360),(559,357)]),(3,[(503,357),(508,372),(503,390)]),(3,[(556,382),(560,359),(571,348),(584,345)]),(6,[(563,390),(574,404),(589,413),(606,415)]),(4,[(650,374),(644,398),(636,411)]),(2,[(585,237),(603,219),(630,205),(647,201)])])
strokeset(sleeves,'line:15192d',[(6,[(600,408),(627,405),(641,392)]),(6,[(568,386),(590,390),(611,379)]),(4,[(508,384),(515,397),(530,404)]),(3,[(534,389),(515,383),(504,368)]),(4,[(575,415),(604,433),(621,431),(647,413)]),(4,[(598,247),(621,227),(641,225)])])
strokeset(('Right cuff','Far sleeve','Turned cuff'),'lit:e79269',[(2.1,[(483,352),(497,354),(521,358),(531,359)]),(1.8,[(556,374),(563,353),(578,344)])])
strokeset(('Stirring paddle','Grip','Thumb','Wrist','Gathering'),'lit:f6a766',[(3.4,[(474,310),(484,312),(494,317)]),(2.5,[(478,310),(467,334),(456,357)]),(1.8,[(442,374),(429,399),(414,429)]),(2,[(440,374),(441,362),(447,355),(455,354)]),(1.3,[(458,362),(463,363),(478,373)]),(1.7,[(576,340),(582,333),(592,327),(598,328)])])
strokeset('Stirring paddle','line:653636',[(4,[(492,316),(481,339),(473,357)]),(2,[(452,380),(434,412),(425,431)])])
strokeset(('Enamel','Cobalt','Cup lid','Handle','Rolled edge','Vacuum'),'line:9491a6',[(2,[(86,282),(91,274),(113,272),(132,274)]),(2.5,[(130,281),(133,295),(142,308),(152,314)]),(1.5,[(73,318),(99,322),(135,321),(154,317)]),(2,[(189,395),(201,389),(224,387),(246,391)]),(2,[(244,403),(249,419),(247,446)])])
strokeset(('Enamel','Cobalt','Cup lid','Vacuum','Rolled edge'),'lit:f5b281',[(1.7,[(248,401),(252,403),(250,430)]),(1,[(149,318),(153,326),(153,342)]),(1.6,[(124,299),(133,299),(135,297)])])
for j in range(60):
    x=R(75,150)
    v=R(318,467)
    paint(('Vacuum','Rolled edge'),[(x,v),(x+R(-2,2),v+R(4,18))],R(1,3),random.choice(['line:713638','line:562837']))
for a in [-94,-36,24,88]:
    paint('Lid • plank',[(437+a-60,538),(437+a-5,500),(437+a+55,455)],[2,2,1.7],'line:1b121f')
    paint('Lid • plank',[(437+a-57,538),(437+a-2,500),(437+a+58,455)],[.5,1.1,.7],'wood:966044')
for i in range(95):
    x=R(287,580)
    v=R(456,521)
    paint('Lid • plank',[(x,v),(x+R(-27,28),v+R(-2,2))],R(.4,1.6),random.choice(['wood:8c5943','wood:392534']))
strokeset(('Lid • plank','Bridge handle','Lid • charred'),'lit:e08c52',[(3,[(288,494),(307,484),(348,474),(387,470),(430,469)]),(1.8,[(398,478),(398,467),(411,465),(435,468)])])
strokeset(('Cast iron','Recess'),'lit:f4a75e',[(1.7,[(312,426),(337,415),(360,411),(400,409),(435,409),(470,411)]),(1.8,[(317,437),(337,443),(371,447),(427,450)])])
parent=None
env_marks=group('03b  |   Scuffs and reflected light')
actors.append(group('07b  |   Brush accents'))
tints={}
for (owner,h),(u,w) in strokes.items():
    if not w:continue
    if owner.parent and not owner.name.startswith(('Shawl','Stirring','Grip')):continue
    col=actors[-1] if owner.parent else env_marks
    parent=owner
    if h not in tints:
        tint=mat(h).copy()
        tint.name='Drag • '+h
        tint.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=(.15 if owner.parent else .31) if h.startswith('lit') else (.22 if owner.parent else .42)
        tints[h]=tint
    mark=mesh('Dab | '+owner.name,u,w,tints[h],0,smooth=False)
    mark.visible_shadow=False
    mark.visible_diffuse=False
parent=None
