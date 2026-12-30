"""Bent sleeves, oriented palm sections and ten flexed digits in the rest pose."""
actors.append(group('06   |   Mother • hands and paddle'))
def limb(n,ps,rs,h,flat=1):
    return tube(n,[P(*p) for p in ps],rs,h,2,16,flat)
def tailor(n,ps,radii):
    # Flute the cross sections and compress on the inside of the elbow.
    ob=limb(n,ps,radii,blue)
    for i,p in enumerate(ob.data.vertices):
        j,k=divmod(i,16)
        offset=p.co+ob.location-P(*ps[j])
        angle=k*tau/16
        amt=.045*sin(5*angle+.55*j)+.041*cos(3*angle-.45*j)
        p.co+=offset*amt
    return ob
parent=body
tailor('Far sleeve',[(655,254,22),(646,272,31),(635,301,36),(622,338,42),
    (611,366,36),(599,389,32),(585,392,28),(568,392,22),(542,390,13),
    (531,389,13),(525,388,12),(520,387,10),(512,386,8)],
    [16,25,26,26,27,28,29,28,27,27,26,23,19])
tailor('Near sleeve',[(655,255,-120),(654,281,-144),(653,306,-154),(654,340,-172),
    (653,368,-191),(643,398,-225),(634,416,-243),(622,418,-232),(613,407,-212),
    (608,404,-201),(606,401,-193),(600,396,-184),(596,392,-177),(591,385,-167)],
    [14,26,29,27,26,28,29,28,29,28,29,27,26,22])
def cuff(n,wrist,inside):
    t=(inside-wrist).normalized()
    if n=='Turned cuff':wrist=wrist+t*10
    else:wrist=wrist-t*5
    def roll(label,profile,m):
        return tube(label,[wrist+t*d for d,r in profile],[r for d,r in profile],m,2,20,.91)
    roll(n,[(29,25),(27,29),(23,28),(9,25),(2,26),(1,24),(1,18),(3,17),(9,17)],trim)
    roll(n+' • facing',[(2,25),(3,26.6),(5,26.3),(6,25)],fold)
    roll(n+' • seam',[(22,27.2),(23,28.6),(24,28.6),(25,27.8)],trim)
origin=P(468,378,0)
axis=Vector((.385,0,.923)).normalized()
turn=Matrix.Rotation(math.radians(-14),3,axis)
def Q(t,r=0,d=0):return origin+axis*t+turn@Vector((axis.z*r,d,-axis.x*r))
def L(x,v,y):
    # Incline the metacarpals toward the breast under the leading edge.
    p=P(593,350,-116)+.86*(Matrix.Rotation(.31,3,'Y')@(P(x,v,y)-P(578,331,-130)))
    # Pull the wrist out from the rib cage while the fingertips stay on the fold.
    depth=max(0,min(1,(v-337)/29))
    return p+Vector((0,-27,0))*depth
joints={'R':[P(646,272,31),P(600,390,29),Q(7,35,15),Q(2,0,15)],
        'L':[P(654,284,-154),P(635,412,-244),L(576,366,-135),L(564,340,-138)]}
# Keep humerus and forearm lengths identical. Project the preferred elbow
# onto the circle shared by the shoulder and wrist reach spheres.
def solve_elbow(sh,guide,wr,upper=141,lower=112):
    direction=(wr-sh).normalized()
    length=(wr-sh).length
    along=(upper*upper+length*length-lower*lower)/(2*length)
    bend=guide-sh-direction*(guide-sh).dot(direction)
    return sh+direction*along+bend.normalized()*sqrt(upper*upper-along*along)
for chain in joints.values():
    chain[1]=solve_elbow(*chain[:3])
for side,n in zip('RL',['Right cuff','Turned cuff']):
    sh,el,wr,kn=joints[side]
    cuff(n,wr,el)
digits={'R':{},'L':{}}
def finger(side,name,ps,r):
    digits[side][name]=[ps[i] for i in (0,2,4,-1)]
    return tube(name,ps,r,skin,2,12,.94)
def palm(n,sections,u,v):
    return rings(n,[[center+u*(a*cos(i*tau/20))+v*(h*sin(i*tau/20)) for i in range(20)]
                    for center,a,h in sections],skin,2)
def sculpt(name,parts):
    # Fuse webbing, thumb root and wrist into a closed cage. Retain a light
    # subdivision surface for the final silhouette. Both hands stay independent.
    b.context.view_layer.update()
    b.ops.object.select_all(action='DESELECT')
    for part in parts:part.select_set(True)
    b.context.view_layer.objects.active=parts[0]
    b.ops.object.convert(target='MESH')
    b.ops.object.join()
    hand=b.context.object
    hand.name=name
    hand.data.remesh_voxel_size=.79
    hand.data.use_remesh_preserve_volume=True
    b.ops.object.voxel_remesh()
    for f in hand.data.polygons:f.use_smooth=True
    smooth=hand.modifiers.new('Soften webbing','SMOOTH')
    smooth.iterations=4
    smooth.factor=.57
    return hand
parent=grip=control('POSE • paddle grip',joints['R'][2],body)
b.context.view_layer.update()
tube('Stirring paddle',[Q(t) for t in (-103,-101,-91,-75,-56,-26,21,48,53,54)],
     [10,12,12,10,7.8,7.4,7.25,7.5,7.5,6],'post:754231',2,24,.95)
def stirring():
    hand=[palm('Wrist and palm',[(Q(t,r,d),a,h) for t,r,d,a,h in [
        (11,60,25,14,12),(9,43,18,14,10),(7,35,14,13,10),(6,28,9,15,12),
        (5,20,7,18,12),(3,12,13,20,9),(1,3,14,19,7),(0,-6,14,18,6),(0,-10,13,14,3)]],
        axis,turn@Vector((0,1,0)))]
    for i,(name,t,r,reach) in enumerate([('Index',14,5.3,5),('Middle',3.9,5.25,9),('Ring',-5.8,4.85,6),('Little',-14.5,4.1,1)]):
        points=[Q(t+dt,w,d) for dt,w,d in [(i*.6,5,14),(i*.2,-5,13),(.6,-12.5+i*.4,9),(.6,-13.2+i*.42,1),
            (.25-i*.48,-11+i*.45,-8),(-.6-i*.4,-6,-11.7),(-1.1-i*.36,reach-2,-11.8),(-1.5,reach,-10.7),(-2,reach+1,-10)]]
        hand.append(finger('R',name,points,[r*f for f in (1.07,1.04,1,.91,.96,.87,.82,.67,.25)]))
    hand.append(finger('R','Thumb',[Q(*p) for p in [(4,32,10),(3,26,2),(3,19,-7),(4,14,-13),
        (6,8,-17),(7,1,-20),(8,-5,-20),(9,-8,-19),(9,-9,-19)]],
        [9.4,11.6,9,7,6.3,5.9,5.6,4.5,2]))
    return sculpt('R hand • stirring',hand)
right_hand=stirring()
parent=gather=control('POSE • gather',joints['L'][2],body)
b.context.view_layer.update()
def gathering():
    # Rotate from the diagonal wrist section into the spread of the knuckles.
    rows=[]
    for x,v,y,w,h,tilt in [(590,378,-147,14,11,.9),(576,366,-135,13,11,.67),
        (571,360,-133,12,10,.41),(569,353,-134,14,10,.22),
        (570,345,-137,16,10,.08),(572,339,-141,15.5,8,-.34),
        (575,335,-142,14,7,-.56),(577,332,-143,11,5,-.7)]:
        rows.append([L(x,v,y)+.86*Vector((cos(tilt+.31)*w*cos(t),h*sin(t),sin(tilt+.31)*w*cos(t)))
                    for t in [tau*i/20 for i in range(20)]])
    hand=[rings('Holding the shawl',rows,skin,2)]
    for i,(name,x,v,u,r) in enumerate([('Index',559,334,588,5),('Middle',565,338,595,4.9),
                                    ('Ring',572,344,596,4.5),('Little',579,350,594,3.9)]):
        y=-147+i*.7
        ps=[L(*p) for p in [(x+4,v+10,y+6),(x,v+2,y+3),(x+2,v-4,y),
            (x+10,v-10,y-2),(u-10,v-14+i,y-4),(u-6,v-14+i,y-3),
            (u-4,v-12+i,y-2),(u-3,v-10+i,y+1),(u-3,v-9+i,y+2)]]
        hand.append(finger('L',name,ps,[.86*r*f for f in (1.34,1.25,1.07,.92,1,.89,.83,.69,.26)]))
    hand.append(finger('L','Thumb',[L(*p) for p in [(570,354,-132),(565,343,-128),(564,334,-126),
        (569,326,-120),(575,322,-118),(581,321,-118),(586,321,-118),(588,322,-119)]],
        [8,8.6,7,6,5.4,5,4,1.7]))
    return sculpt('L hand • gather',hand)
left_hand=gathering()
parent=body
