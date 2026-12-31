"""Create take 01 on a copy of Still 05. All curves are native Blender channels."""
import bpy as b
from math import cos,sin,sqrt,radians,pi
from mathutils import Vector,Matrix
from pathlib import Path

s=b.context.scene
root=Path(__file__).resolve().parent
dest=root/'playblasts'/'take-01'
dest.mkdir(parents=True,exist_ok=True)
(dest/'frames').mkdir(exist_ok=True)
get=b.data.objects.__getitem__
rig=get('Mother • FK')
chest=get('MOVE • chest')
head=get('POSE • head')
s.frame_start,s.frame_end,s.render.fps=1,48,24
s.render.fps_base=1
s.render.resolution_percentage=50
s.render.filepath='//frames/'
s.render.use_persistent_data=True
s.cycles.samples=6
s.cycles.use_animated_seed=False
s.cycles.use_adaptive_sampling=False
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
def key(o,f,*channels):
    for name in channels:o.keyframe_insert(data_path=name,frame=f)

# The two sleeves share a wash in the still. Keep the near elbow's patch
# off the newly exposed far sleeve at full reach.
for uv in get('Far sleeve').data.uv_layers['Gouache'].data:
    if uv.uv.x>.285:uv.uv.x=.285+.035*(uv.uv.x-.285)

# Shoulder and forearm form a two-link chain. Solve the reach to the desired
# wrist and store local FK channels. Hand and spoon share a rigid transform.
upper,fore,hand=[rig.pose.bones[n+'.R'] for n in ('UpperArm','Forearm','Hand')]
sh,el,wr=[p.bone.head_local.copy() for p in (upper,fore,hand)]
pivot=Vector((468,0,63.2785))
def elbow(w,guide):
    axis=(w-sh).normalized()
    length=(w-sh).length
    along=(upper.length**2-fore.length**2+length**2)/(2*length)
    side=(guide-sh)-axis*axis.dot(guide-sh)
    return sh+axis*along+side.normalized()*sqrt(upper.length**2-along**2)
def pose(f,dx,dy,dz,roll,tilt,twist):
    dx*=.65
    roll*=2.08
    turn=Matrix.Rotation(radians(tilt),3,'X')@Matrix.Rotation(radians(roll),3,'Y')@Matrix.Rotation(radians(twist),3,'Z')
    w=pivot+Vector((dx,dy,dz))+turn@(wr-pivot)
    e=elbow(w,el+Vector((0,.42*dy,0)))
    parent_rotation=Matrix.Identity(3)
    for pb,rotation in [(upper,(el-sh).rotation_difference(e-sh).to_matrix()),
                        (fore,(wr-el).rotation_difference(w-e).to_matrix()),(hand,turn)]:
        rest=pb.bone.matrix_local.to_3x3()
        local=rest.transposed()@parent_rotation.transposed()@rotation@rest
        pb.rotation_euler=local.to_euler('XYZ',pb.rotation_euler)
        key(pb,f,'rotation_euler')
        parent_rotation=rotation
# One uneven oval, slowing through the dense part of the porridge on the return.
beats=[(1,0,0,0,0,0,0),(5,-5,13,1.7,1.1,1,-1.6),
       (10,-19,24,2,3.2,2.3,-3.6),(15,-36,26,1.2,5.8,3.1,-4.3),
       (20,-47,17,-.8,6.7,2.4,-3.1),(24,-50,4,-2.4,6.1,1.1,-1.3),
       (29,-47,-11,-3.1,4.7,-1.6,1.1),(34,-37,-22,-2.8,2,-2.4,2.2),
       (38,-24,-26,-1.6,.1,-3,3.1),(43,-8,-20,-.6,-1.4,-2.1,2.6),
       (48,-1,-6,.3,-.8,-.6,.7)]
for beat in beats:pose(*beat)
for f,label in [(1,'Enter'),(15,'Far edge'),(24,'Turn'),(29,'Resistance'),(38,'Near edge'),(48,'Release')]:
    s.timeline_markers.new(label,frame=f)
base=chest.location.copy()
for f,lean,lift,breath in [(1,0,0,0),(10,-.32,1,.25),(21,-.98,1.9,.85),
                            (28,-1.04,1.7,1),(39,-.55,.2,.43),(48,-.1,-.48,-.12)]:
    chest.rotation_euler.y=radians(lean)
    chest.location=base+Vector((lean*.78,0,lift))
    key(chest,f,'rotation_euler','location')
for f,nod,yaw in [(1,0,0),(9,.34,-.25),(20,-.62,-.52),(29,-1.8,-.65),
                  (34,-1.72,-.52),(44,-.48,.11),(48,-.28,.14)]:
    head.rotation_euler=(0,radians(nod),radians(yaw))
    key(head,f,'rotation_euler')
# Keep the pinched seam in the left hand. Allow a delayed sway at the free edge.
wrap=get('Shawl | shoulder to bias hem')
hem=get('Bound hem')
for ob in (wrap,hem):
    if not ob.data.shape_keys:ob.shape_key_add(name='Basis')
    reach=ob.shape_key_add(name='Lift • over far elbow')
    for p in reach.data:
        pt=ob.matrix_world@p.co
        w=min(1,max(0,(690-pt.x)/72))*min(1,max(0,(pt.y+64)/59))
        w*=min(1,max(0,(207-pt.z)/93))
        p.co+=Vector((-17,3,5))*w
    for f,val in [(1,0),(5,.21),(10,.54),(15,.86),(21,1),(29,.99),(34,.89),(39,.61),(44,.19),(48,.03)]:
        reach.value=val
        key(reach,f,'value')
    flutter=ob.shape_key_add(name='Breath • trailing hem')
    for p in flutter.data:
        pt=ob.matrix_world@p.co
        weight=min(1,max(0,(pt.x-680)/85))**2
        p.co+=Vector((-1.9,-1.2,1.5))*weight
    for f,amount in [(1,0),(11,.11),(27,.96),(32,1),(42,.5),(48,.12)]:
        flutter.value=amount
        key(flutter,f,'value')

# The shadowed inside of the folded jacket becomes visible as the arm extends.
# Set it behind the elbow and follow the loose edge of the cloth.
lining=b.data.meshes.new('Fold • inner return')
rows=[(613,626,252),(598,635,281),(583,636,316),(574,629,345),(576,625,361),(599,623,380)]
verts=[]
for x1,x2,v in rows:
    for j in range(5):
        y=107+4*j
        verts.append((x1+(x2-x1)*j/4,y,(440-v-.2*y)/.979796))
lining.from_pydata(verts,[],[(i,i+1,i+6,i+5) for i in range(len(verts)-5) if i%5<4])
inside=b.data.objects.new('Jacket • inner return',lining)
wrap.users_collection[0].objects.link(inside)
inside.parent=chest
inside.matrix_parent_inverse=chest.matrix_world.inverted()
inside.modifiers.new('Cloth folds','SUBSURF').render_levels=2
pigment=b.data.materials.new('Under the folded edge')
pigment.use_nodes=True
base=pigment.node_tree.nodes.get('Principled BSDF')
base.inputs['Base Color'].default_value=(.019,.006,.012,1)
base.inputs['Specular IOR Level'].default_value=0
base.inputs['Emission Color'].default_value=(.027,.009,.017,1)
base.inputs['Emission Strength'].default_value=.86
lining.materials.append(pigment)
inside.shape_key_add(name='Basis')
inner=inside.shape_key_add(name='Lift • inner fold')
for p in inner.data:
    p.co+=Vector((-17,3,5))*min(1,max(0,(207-p.co.z)/93))
for f,val in [(1,0),(5,.21),(10,.54),(15,.86),(21,1),(29,.99),(34,.89),(39,.61),(44,.19),(48,.03)]:
    inner.value=val
    key(inner,f,'value')

# Lift the steam at different speeds without detaching its foot from the liquid.
def steam(ob,j):
    ob.shape_key_add(name='Basis')
    lift=ob.shape_key_add(name='Rise • eddy')
    drift=ob.shape_key_add(name='Drift • cross current')
    for a,d in zip(lift.data,drift.data):
        pt=ob.matrix_world@a.co
        height=pt.z*.979796+pt.y*.2+10
        k=min(1,max(0,height/59))
        a.co+=Vector((-(10+j%4*5)*k,0,(21+j%3*8)*k))
        d.co.x+=k*(9+2*(j%4))*sin(.042*height+.92*j)
    for f in (1,12,24,36,48):
        lift.value=(f-1)/47
        drift.value=.5+.49*sin(j*.87+(f-1)*.102)
        key(lift,f,'value')
        key(drift,f,'value')
    t=ob.active_material.node_tree
    noise=next(n for n in t.nodes if n.type=='TEX_NOISE')
    vec=noise.inputs[0].links[0].from_socket
    move=t.nodes.new('ShaderNodeVectorMath')
    move.operation='ADD'
    move.label='Warm air rising'
    move.location=(-825,-450)
    t.links.new(vec,move.inputs[0])
    t.links.new(move.outputs[0],noise.inputs[0])
    for f,dz in [(1,0),(48,-.19-.023*(j%4))]:
        move.inputs[1].default_value=(-.33*dz,0,dz)
        key(move.inputs[1],f,'default_value')
for j,name in enumerate(['Updraught','Dissolving crest','Trailing curl','Far curl',
                         'Rising veil','Low eddy','Returning eddy','Condensation']):
    steam(get(name),j)

# Use the evaluated shaft at soup level to drive small wake crescents.
def wake():
    rice=get('Millet congee')
    water=-10.55
    material=b.data.materials.new('Rice • broken highlights')
    material.use_nodes=True
    t=material.node_tree
    t.nodes.clear()
    light=t.nodes.new('ShaderNodeEmission')
    light.inputs[0].default_value=(.82,.61,.39,1)
    out=t.nodes.new('ShaderNodeOutputMaterial')
    t.links.new(light.outputs[0],out.inputs[0])
    data=b.data.meshes.new('Millet • eddies')
    verts,faces=[],[]
    for r,start,length,width in [(14,.43,3.86,2.6),(21,3.1,2.52,1.95),(30,-.41,2.22,1.55),(35,3.62,1.44,1.75)]:
        for j in range(25):
            a=start+length*j/24
            for sign in (-1,1):
                radius=r+sign*width*sin(j*pi/24)+.8*sin(4*a)
                verts.append((radius*cos(a),radius*sin(a),.16*sin(a*3)))
            if j:
                i=len(verts)-4
                faces.append((i,i+1,i+3,i+2))
    data.from_pydata(verts,[],faces)
    ob=b.data.objects.new('Wake • paddle',data)
    rice.users_collection[0].objects.link(ob)
    data.materials.append(material)
    ob.visible_shadow=ob.visible_diffuse=False
    for f,*_ in beats:
        s.frame_set(f)
        transform=rig.matrix_world@hand.matrix@hand.bone.matrix_local.inverted()
        p=transform@pivot
        axis=transform.to_3x3()@Vector((.385,0,.923))
        ob.location=p+axis*((water-p.z)/axis.z)
        ob.rotation_euler.z=(f-1)*.091
        k=.92-.14*cos((f-1)*pi/12)
        ob.scale=(k,k*.85,1)
        key(ob,f,'location','rotation_euler','scale')
wake()
s.frame_set(1)
s.name='003 • One stir • take 01'
b.ops.wm.save_as_mainfile(filepath=str(dest/'003-stir.blend'))
