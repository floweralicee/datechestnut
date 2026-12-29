"""Shot 003. Reference-space blocking in cm. Y points into the set."""
from pathlib import Path
import bpy as b, math as m, random
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
out=Path(__file__).parent/'build'
out.mkdir(exist_ok=True)
s=b.context.scene
s.unit_settings.scale_length=.01
s.render.engine='CYCLES'
s.cycles.samples=12
s.render.resolution_x,s.render.resolution_y=960,540
s.render.resolution_percentage=100
s.render.fps=24
s.frame_end=72
s.world=b.data.worlds.new('Winter sky')
s.world.color=(.055,.075,.16)
s.view_settings.view_transform='AgX'
random.seed(75)
def group(name):
    global col
    col=b.data.collections.new(name)
    s.collection.children.link(col)
def finish(n,h,bevel=0):
    o=b.context.object
    o.name=n
    for c in list(o.users_collection):c.objects.unlink(o)
    col.objects.link(o)
    a=b.data.materials.get(h)
    if not a:
        a=b.data.materials.new(h)
        a.use_nodes=True
        rgba=tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
        a.diffuse_color=rgba
        bs=a.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value=rgba
        bs.inputs['Roughness'].default_value=.85
        if h=='809cef':
            bs.inputs['Emission Color'].default_value=rgba
            bs.inputs['Emission Strength'].default_value=.87
    o.data.materials.append(a)
    if bevel:
        mod=o.modifiers.new('Rounded edges','BEVEL')
        mod.width=bevel
        mod.segments=3
    return o
def box(n,p,d,h):
    b.ops.mesh.primitive_cube_add(location=p)
    o=b.context.object
    o.dimensions=d
    b.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(n,h,min(.7,min(d)*.12))
def oval(n,p,d,h,angle=0):
    b.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=p)
    o=finish(n,h)
    o.scale=d
    o.rotation_euler.y=m.radians(angle)
    for face in o.data.polygons:face.use_smooth=True
    return o
def rod(n,p,q,r,h):
    v=Vector(q)-Vector(p)
    b.ops.mesh.primitive_cylinder_add(vertices=40,radius=r,depth=v.length,location=(Vector(p)+Vector(q))/2)
    o=finish(n,h,min(.55,r*.13))
    o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
    return o
def disc(n,x,y,z,r,d,h):return rod(n,(x,y,z),(x,y,z+d),r,h)
def shape(n,points,y,w,h,edge=2):
    # Solid profiled forms, modeled to the storyboard camera
    mesh=b.data.meshes.new(n)
    k=len(points)
    verts=[(x,depth,250+(.19*-depth)-v) for depth in (y-w/2,y+w/2) for x,v in points]
    mesh.from_pydata(verts,[],[list(range(k)),list(reversed(range(k,2*k)))]+[(i,i+k,(i+1)%k+k,(i+1)%k) for i in range(k)])
    o=b.data.objects.new(n,mesh)
    s.collection.objects.link(o)
    b.context.view_layer.objects.active=o
    b.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    b.ops.object.mode_set(mode='EDIT')
    b.ops.mesh.select_all(action='SELECT')
    b.ops.mesh.normals_make_consistent(inside=False)
    b.ops.object.mode_set(mode='OBJECT')
    return finish(n,h,edge)
group('01 | Set and window')
dark='332939';wood='754335';paper='b8a288'
box('Wall',(270,184,80),(720,6,490),'775652')
box('Return wall',(-9,0,70),(8,400,450),'775652')
box('Counter',(275,48,-55),(640,175,102),wood)
box('Countertop',(275,48,-3),(640,175,6),'795647')
box('Window',(340,175,128),(258,6,144),'809cef')
for x in [212,245,437,468]:box('Lattice',(x,170,128),(5,6,145),dark)
for z in [58,74,193,210]:box('Lattice',(340,170,z),(260,6,4),dark)
for x,dx in [(212,1),(468,-1)]:
    for z,dz in [(74,1),(193,-1)]:rod('Corner',(x,169,z+29*dz),(x+33*dx,169,z),2,dark)
group('02 | Pasted newspaper')
verts=[]
faces=[]
for i in range(11):
    for j in range(5):
        x=18+52*i
        z=2+62*j
        y=180-random.random()*2
        box('Aged sheet',(x,y,z),(54,0.18,65),random.choice([paper,'958677','a39588','a89076']))
        for k in range(5):
            for t in range(32):
                if random.random()<.12:continue
                left=x-24+k*10
                bottom=z-29+t*1.85
                width=random.uniform(5,9)
                height=1.2 if t>29 else .52
                a=len(verts)
                verts.extend([(left+dx,y-.16,bottom+dz) for dx,dz in [(0,0),(width,0),(width,height),(0,height)]])
                faces.append((a,a+1,a+2,a+3))
mesh=b.data.meshes.new('Newsprint')
mesh.from_pydata(verts,[],faces)
o=b.data.objects.new('Newsprint',mesh)
s.collection.objects.link(o)
b.context.view_layer.objects.active=o
finish('Newspaper ink','544846')
group('03 | Kitchen props')
for z,r,d,h in [(0,24,82,'a33328'),(81,23,6,dark),(87,17,10,wood),(97,13,15,'a4927c')]:disc('Thermos',61,15,z,r,d,h)
for k in range(6):
    a=k*m.pi/3
    oval('Floral enamel',(61+10*m.cos(a),-9,49+10*m.sin(a)),(5,1.5,6),'dfad91')
disc('Cup',127,14,0,15,31,'dcd6c4')
disc('Enamel lip',127,14,31,16,2,dark)
disc('Chopstick holder',170,23,0,12,39,wood)
for x in range(157,190,7):rod('Chopstick',(170,23,26),(x,24,random.randint(62,75)),1.4,'af723d')
for i in range(8):oval('Pepper',(126+(-1)**i*7,146,204-i*17),(6,6,17),'a3211c',(-1)**i*27)
disc('Stove',242,-116,-96,119,95,'684637')
disc('Hearth',242,-116,-1,120,3,'856451')
disc('Pot',259,-51,2,50,6,dark)
disc('Porridge',259,-51,8,46,1,'f0c481')
disc('Wooden lid',257,-181,2,93,9,wood)
box('Lid handle',(257,-181,13),(27,7,6),dark)
oval('Bowl',(516,46,14),(46,37,21),wood)
for i in range(5):oval('Bun',(494+i*11,35+(i%2)*14,33+(i%2)*8),(13,13,13),'ddbf85')
group('04 | Mother - volume study')
skin='de8d5e';hair='261e29';blue='26345a';red='8c3232'
oval('Coat',(408,-38,19),(59,42,110),blue,-12)
oval('Collar',(380,-45,123),(32,30,15),blue,-29)
rod('Neck',(355,-42,161),(385,-42,119),18,skin)
shape('Shawl',[(388,108),(421,119),(448,155),(471,260),(431,243),(356,200),(338,221),(352,156)],-49,84,red,5)
oval('Hair',(353,-35,179),(46,39,39),hair,16)
shape('Profile',[(306,74),(349,55),(378,75),(366,106),(341,132),(332,130),(325,121),(315,118),(317,111),(309,101)],-54,43,skin,4)
shape('Bob',[(293,77),(310,60),(336,42),(362,39),(380,54),(393,81),(402,83),(391,101),(367,111),(346,94),(316,91)],-53,55,hair,4)
rod('Hairband',(309,-82,203),(345,-82,177),3,'101220')
oval('Ear',(348,-79,168),(6,3,8),skin,-18)
rod('Brow',(318,-77,160),(330,-77,165),1.5,hair)
rod('Lid',(320,-77,156),(327,-77,158),1.2,hair)
rod('Mouth',(328,-77,143),(334,-77,145),.8,'7c3435')
oval('Sleeve',(361,-106,50),(25,18,29),blue,18)
oval('Tucked arm',(370,-106,43),(32,16,17),blue,20)
oval('Fingers',(343,-112,71),(6,4,10),skin,18)
group('05 | Stir - rotating forearm')
b.ops.object.empty_add(type='PLAIN_AXES',location=(352,-56,51))
ctrl=b.context.object
ctrl.name='Stir | elbow pivot'
def attach(o):
    o.parent=ctrl
    o.matrix_parent_inverse=ctrl.matrix_world.inverted()
attach(oval('Far sleeve',(328,-56,51),(38,15,16),blue,-8))
attach(oval('Hand',(282,-56,54),(22,10,10),skin))
attach(rod('Paddle',(256,-58,6),(288,-58,85),4,'bc7b45'))
for i in range(4):attach(oval('Grip',(268+i*4,-66,55-i),(3,4,7),skin,15))
for f in range(1,74,3):
    a=(f-1)*m.tau/72
    ctrl.rotation_euler=(0,.043*m.sin(a*2),.27*m.sin(a))
    ctrl.keyframe_insert(data_path='rotation_euler',frame=f)
s.frame_set(1)
group('06 | Predawn')
def light(n,p,target,power,color,size):
    b.ops.object.light_add(type='AREA',location=p)
    o=b.context.object
    o.name=n
    o.data.energy=power*10000
    o.data.color=color
    o.data.size=size
    o.rotation_euler=(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler()
light('Sky',(287,138,162),(366,-46,125),155,(.32,.47,1),145)
light('Stove',(254,-95,36),(325,-75,154),48,(1,.29,.067),68)
light('Bounce',(60,-290,210),(295,65,95),100,(.4,.49,1),300)
b.ops.object.camera_add(location=(275,-950,275))
s.camera=cam=b.context.object
cam.rotation_euler=(Vector((275,0,95))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO'
cam.data.ortho_scale=550
cam.data.clip_end=3000
for a in b.context.screen.areas:
    if a.type=='VIEW_3D':
        a.spaces.active.region_3d.view_perspective='CAMERA'
        a.spaces.active.shading.color_type='MATERIAL'
        a.spaces.active.overlay.show_overlays=False
s.render.filepath='//003.png'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out/'003.blend'))
b.ops.render.render(write_still=True)
