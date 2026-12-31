"""Kitchen 02. Run in the packed set builder, after placing the breakfast props."""
s.frame_set(1)
s['Shot']='003 • Predawn | Kitchen 02 • jacket grip and interior window'
s['Kitchen revision']=2
col=collection('15   |   Splayed interior window')
# Recess the opening into the corner. Keep the main paper window and
# camera fixed. The new left window has one continuous plane of joinery.
remove('Partition •','Pass-through •','Inner sill','Wall rail')
block('Partition • ground',-50,-20,-775,243,floor,-19,wall)
block('Partition • near',-50,-20,-775,-250,-19,580,wall)
block('Partition • jamb',146,176,154,243,-19,580,wall)
deform(get('Hearth • stone'),lambda p: Vector((-20,p.y,p.z)) if p.x<31 else p)
block('Partition • return',-49,0,-799,-775,-20,580,wall)
def canted(n,a,d,lo,hi,m,thick,edge):
    # A tapered opening supplies the drawing's receding lines in the
    # orthographic shot. Its posts, rails and reveals share the same cuts.
    def corner(y,t,z):
        f=(y+250)/404
        lift=max(0,min(1,(z+19)/174))*min(1,(580-z)/122)
        return (-20+196*f+t,y,z+(1-f)*lift*(132+.53*(z-135)))
    ps=[corner(y,t,z) for z in (lo,hi)
        for t,y in [(-30,a),(thick,a),(thick,d),(-30,d)]]
    return geo(n,ps,[(0,3,2,1),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],m,edge)
canted('Partition • apron',-250,154,-19,145,wall,0,1)
canted('Partition • head',-250,154,333,580,wall,0,1)
for y in [-242,-78,48,146]:
    canted('Pass-through • stile',y-8,y+8,141,336,post,4,1.2)
for z in (146,222,300,334):
    canted('Pass-through • rail',-250,154,z-4,z+4,post,3,1)
canted('Inner sill',-250,154,136,145,rail,9,1)
# Inset, shadowed back wall of the adjoining room, visible through the grid.
block('Inner room • shadow return',0,147,227,241,-19,465,'342937',1)
b.context.view_layer.update()

# Keep the pinch points fixed and the original limb lengths. Set the joint
# inside the padded shoulder, then solve the elbow on the two reach spheres.
rig=get('Mother • FK')
upper,lower,palm=[rig.data.bones[n+'.L'] for n in ('UpperArm','Forearm','Hand')]
old_w=palm.head_local.copy()
knuckle=palm.tail_local.copy()
old_e=lower.head_local.copy()
shoulder=Vector((654,-172,178))
wrist=Vector((595,-156,91))
reach=wrist-shoulder
direction=reach.normalized()
along=(upper.length**2+reach.length_squared-lower.length**2)/(2*reach.length)
guide=Vector((636,-245,55))-shoulder
side=(guide-direction*guide.dot(direction)).normalized()
elbow=shoulder+direction*along+side*math.sqrt(upper.length**2-along**2)
b.context.view_layer.objects.active=rig
rig.select_set(True)
b.ops.object.mode_set(mode='EDIT')
bones=rig.data.edit_bones
bones['UpperArm.L'].head=shoulder
bones['UpperArm.L'].tail=elbow
bones['Forearm.L'].tail=wrist
b.ops.object.mode_set(mode='OBJECT')
rig.select_set(False)
b.context.view_layer.update()
axis=(elbow-wrist).normalized()
old_axis=(old_e-old_w).normalized()
rotation=old_axis.rotation_difference(axis)
source=(old_w-knuckle).normalized()
align=source.rotation_difference(axis)
def shape_hand(p):
    # Rotate entire cross sections together. Keep the fingers and thumb
    # fixed where the hand closes over the hem.
    v=p-old_w
    d=source.dot(v)
    weight=ease((d+25)/26)
    radial=v-source*d
    target=wrist+axis*(1.1*d)+align@(radial*1.12)
    heel=ease((d+25)/13)*ease((5-d)/13)
    return p.lerp(target,weight)+Vector((2,-1,5))*heel
hand=get('L hand • gather')
for ob in [hand,*hand.children]:deform(ob,shape_hand)
def roll(p):
    v=rotation@(p-old_w)
    return wrist+axis*1.5+v*.87
for ob in list(s.objects):
    if ob.name.startswith('Turned cuff'):deform(ob,roll)
# Re-section the sleeve around the new elbow, keeping the original UVs,
# weights and paint. Round the bend before tapering into the turned edge.
sleeve=get('Near sleeve')
inv=sleeve.matrix_world.inverted()
path=[Vector(p) for p in [(655,-120,213),(654,-144,192),(653,-154,168),
      (654,-172,137),(655,-197,108),(653,-229,78),(645,-249,59),(633,-238,61)]]
path.extend(wrist+axis*d for d in (78,65,56,46,36,24))
radii=[14,26,29,27,26,26,26,26,25,25,25,24,22,18]
across=Vector((0,1,0))
for j,p in enumerate(path):
    t=(path[min(j+1,len(path)-1)]-path[max(j-1,0)]).normalized()
    u=t.cross(across).normalized()
    across=u.cross(t).normalized()
    if j<3:continue
    for i in range(16):
        a=tau*i/16
        r=radii[j]*(1+.045*sin(5*a+.55*j)+.041*cos(3*a-.45*j))
        sleeve.data.vertices[j*16+i].co=inv@(p+r*(u*cos(a)+across*sin(a)))
sleeve.data.update()
b.context.view_layer.update()
