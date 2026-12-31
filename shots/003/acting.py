"""Create take 02 on a copy of Still 05. All curves are native Blender channels."""
import bpy as b
from math import cos,sin,sqrt,radians,pi
from mathutils import Vector,Matrix
from pathlib import Path

s=b.context.scene
root=Path(__file__).resolve().parent
dest=root/'playblasts'/'take-02'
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
# Grip offsets in shot units and wrist angles in degrees. Ease into a small
# circle. Let the shoulder load before the blade catches on the second push.
# Keys past the cut give the visible last frames a through tangent.
beats=[
    (1,0,0,0,0,0,0),
    (5,3,-3,1.6,-1.3,-.5,.6),
    (8,5,-1,2.8,-2.2,-.1,1),
    (11,3,7,3.1,-1.9,.75,-.2),
    (15,-6,19,2.5,1.6,2.3,-2.7),
    (19,-21,24,.4,7.7,3.1,-4),
    (23,-29,13,-2.6,11.2,1.9,-3),
    (26,-28,-4,-3.6,10.4,-.8,-.7),
    (30,-18,-22,-2.4,6,-2.5,2.5),
    (34,-3,-27,.1,.7,-3,3.8),
    (37,5,-22,2.3,-2.4,-2.3,3),
    (39,6,-16,3.2,-3.5,-1.2,2),
    (41,4,-7,2.4,-3.9,.1,.6),
    (43,-2,4,.7,-2,1.2,-.7),
    (45,-12,14,-1.8,2.2,2.4,-2.5),
    (48,-33,21,-6.5,13.5,3.6,-4.6),
    (51,-45,14,-8.2,20,2.3,-4.9)]
for beat in beats:pose(*beat)
for f,label in [(1,'Settle'),(8,'Draw back'),(19,'Round the far side'),(26,'Pull through'),
                (37,'Gather'),(41,'Catch'),(45,'Drive'),(48,'Cut on force')]:
    s.timeline_markers.new(label,frame=f)
base=chest.location.copy()
# The ribs change direction before the forearm. Lean into the last stroke.
for f,lean,lift,shift in [(1,0,0,0),(7,.55,1,1.2),(12,.12,1.9,.2),
        (20,-1.42,.5,-2.1),(24,-1.54,-.6,-2.6),(31,-.67,.3,-1),
        (36,.71,2.4,1.4),(39,.6,2.5,1.6),(42,-.34,1.1,-.7),
        (46,-2.18,-.6,-5),(49,-3.25,-1.4,-8.5),(52,-3.44,-1.6,-9)]:
    chest.rotation_euler.y=radians(lean)
    chest.location=base+Vector((shift,0,lift))
    key(chest,f,'rotation_euler','location')
for f,nod,yaw in [(1,0,0),(9,.62,.23),(15,.28,-.25),(24,-1.42,-.64),
                  (27,-1.57,-.62),(34,-.56,.14),(39,.18,.29),(43,.44,.03),
                  (48,-.9,-.53),(52,-1.8,-.8)]:
    head.rotation_euler=(0,radians(nod),radians(yaw))
    key(head,f,'rotation_euler')
lift_keys=[(1,0),(8,0),(12,.13),(16,.48),(20,.85),(24,.96),
           (27,.89),(31,.6),(35,.19),(39,.04),(42,.19),(45,.55),(48,1)]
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
        p.co+=Vector((-20,3,5))*w
    for f,val in lift_keys:
        reach.value=val
        key(reach,f,'value')
    flutter=ob.shape_key_add(name='Breath • trailing hem')
    for p in flutter.data:
        pt=ob.matrix_world@p.co
        weight=min(1,max(0,(pt.x-680)/85))**2
        p.co+=Vector((3.3,-1.4,2.4))*weight
    for f,amount in [(1,.1),(10,0),(20,.45),(27,.8),(36,.44),(41,.07),(46,.33),(51,1)]:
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
    p.co+=Vector((-20,3,5))*min(1,max(0,(207-p.co.z)/93))
for f,val in lift_keys:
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

# Clear a little space around the grip as the fast stroke displaces the vapor.
for name,extent in [('Updraught',19),('Dissolving crest',22),('Rising veil',23),
                    ('Condensation',12),('Rice mist',11)]:
    ob=get(name)
    if not ob.data.shape_keys:ob.shape_key_add(name='Basis')
    displaced=ob.shape_key_add(name='Drift • last push')
    for p in displaced.data:
        pt=ob.matrix_world@p.co
        height=pt.z*.979796+pt.y*.2+10
        p.co.x-=extent*max(0,1-abs(height-53)/76)
    for f,val in [(1,0),(17,.12),(25,.57),(37,.23),(42,.31),(49,1)]:
        displaced.value=val
        key(displaced,f,'value')
    if name in ('Rice mist','Condensation'):
        for d in ob.data.attributes['Density'].data:d.value*=.78

# Use the evaluated shaft at soup level to drive small wake crescents.
def wake():
    rice=get('Millet congee')
    water=-10.55
    material=b.data.materials.new('Rice • broken highlights')
    material.use_nodes=True
    t=material.node_tree
    t.nodes.clear()
    light=t.nodes.new('ShaderNodeEmission')
    light.inputs[0].default_value=(1.1,.85,.58,1)
    out=t.nodes.new('ShaderNodeOutputMaterial')
    t.links.new(light.outputs[0],out.inputs[0])
    data=b.data.meshes.new('Millet • eddies')
    verts,faces=[],[]
    for r,start,length,width in [(14,.43,3.86,3.3),(21,3.1,2.52,2.45),(30,-.41,2.22,1.55),(35,3.62,1.44,1.75)]:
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
    trail=None
    # Let the wake spread behind the shaft. Stretch along the stroke as
    # the paddle gathers speed, compressing the cross-axis of each arc.
    for f,*_ in beats:
        s.frame_set(f)
        transform=rig.matrix_world@hand.matrix@hand.bone.matrix_local.inverted()
        p=transform@pivot
        axis=transform.to_3x3()@Vector((.385,0,.923))
        at=p+axis*((water-p.z)/axis.z)
        if trail is None:trail=(f,at)
        speed=(at-trail[1])/max(1,f-trail[0])
        trail=(f,at)
        ob.location=at-speed*.73
        ob.rotation_euler.z=(f-1)*.084+max(0,f-41)*.081
        k=min(1,speed.length/9)
        ob.scale=(.74+.52*k,.8-.17*k,1)
        key(ob,f,'location','rotation_euler','scale')
wake()
s.frame_set(1)
s.name='003 • One stir • take 02'
b.ops.wm.save_as_mainfile(filepath=str(dest/'003-stir.blend'))
