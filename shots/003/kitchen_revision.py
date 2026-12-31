"""Extend the packed Take 02 set. All changes happen in a new shot version."""
import bpy as b
import math, random, os
from math import sin,cos,tau,pi
from mathutils import Vector,Matrix
from pathlib import Path
s=b.context.scene
s.frame_set(1)
shot=Path(__file__).resolve().parent
revision2=os.getenv('PASS')=='kitchen2'
dest=shot/'work'/('kitchen-02' if revision2 else 'kitchen-01')
dest.mkdir(exist_ok=True,parents=True)
assert Path(b.data.filepath).name=='003-stir.blend'
get=s.objects.__getitem__
s.name='003 • Winter kitchen'
rng=random.Random(75)
rand=rng.uniform

def collection(name):
    c=b.data.collections.new(name)
    s.collection.children.link(c)
    return c

def paint(name,base,h,glow):
    m=b.data.materials[base].copy()
    m.name=name
    rgb=tuple(((v/255+.055)/1.055)**2.4 for v in bytes.fromhex(h))
    m.diffuse_color=(*rgb,1)
    t=m.node_tree
    next(n for n in t.nodes if n.label=='Pigment').inputs[0].default_value=rgb
    next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength'].default_value=glow
    return m

def geo(name,points,faces,m,edge=0,sub=0):
    me=b.data.meshes.new(name)
    c=sum(map(Vector,points),Vector())/len(points)
    me.from_pydata([Vector(p)-c for p in points],[],faces)
    me.update()
    ob=b.data.objects.new(name,me)
    col.objects.link(ob)
    ob.location=c
    me.materials.append(b.data.materials[m] if isinstance(m,str) else m)
    if edge:
        mod=ob.modifiers.new('Soft corner','BEVEL')
        mod.width=edge
        mod.segments=3
        mod.harden_normals=True
    if sub:
        for p in me.polygons:p.use_smooth=True
        mod=ob.modifiers.new('Soft surface','SUBSURF')
        mod.levels=mod.render_levels=sub
    return ob

def block(n,x1,x2,y1,y2,z1,z2,m,e=1):
    assert x1<x2 and y1<y2 and z1<z2,n
    ps=[(x,y,z) for z in (z1,z2) for x,y in [(x1,y1),(x2,y1),(x2,y2),(x1,y2)]]
    return geo(n,ps,[(0,3,2,1),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],m,e)
def rows(n,loops,m,sub=1,cap=True):
    k=len(loops[0])
    end=(len(loops)-1)*k
    faces=[(j+i,j+(i+1)%k,j+k+(i+1)%k,j+k+i) for j in range(0,end,k) for i in range(k)]
    if cap:faces.extend([tuple(reversed(range(k))),tuple(range(end,end+k))])
    return geo(n,sum(loops,[]),faces,m,sub=sub)
def turn(n,x,y,profile,m,k=48):
    return rows(n,[[(x+r*cos(i*tau/k),y+r*sin(i*tau/k),z) for i in range(k)] for r,z in profile],m)
def line(n,path,width,m):
    curve=b.data.curves.new(n,'CURVE')
    curve.dimensions='3D'
    curve.bevel_depth=width
    curve.bevel_resolution=2
    sp=curve.splines.new('POLY')
    sp.points.add(len(path)-1)
    for v,p in zip(sp.points,path):v.co=(*p,1)
    ob=b.data.objects.new(n,curve)
    col.objects.link(ob)
    curve.materials.append(m if not isinstance(m,str) else b.data.materials[m])
    return ob
def strip(ob):
    for c in list(ob.children):strip(c)
    b.data.objects.remove(ob,do_unlink=True)
def remove(*names):
    for ob in [o for o in s.objects if not o.parent]:
        if ob.name.startswith(names):strip(ob)
def move(ob,src,dst,scale=(1,1,1)):
    ob.matrix_world=Matrix.Translation(dst)@Matrix.Diagonal((*scale,1))@Matrix.Translation(-Vector(src))@ob.matrix_world
def attach(ob,owner):
    ob.parent=owner
    ob.matrix_parent_inverse=owner.matrix_world.inverted()
    return ob
def ease(t):
    t=min(1,max(0,t))
    return t*t*(3-2*t)

# Reuse the packed, surface-space pigment networks of the original shot.
wall=paint('Plaster • blue ash','403646','44425b',.31)
stone=paint('Stone • ground slate','403646','46405a',.31)
dust=paint('Stone • worn edge','403646','696077',.34)
post=paint('Elm • blue shadow','post:4c4658','342d40',.35)
rail=paint('Elm • rubbed grain','wood:494353','675461',.25)
ink='iron:2a2230'
floor=-343
col=collection('10   |   Room • plaster and posts')
remove('Plaster','Pasted broadsheet','Diagonal brace','Rubbed sill','Side upright','Side rail','Corner upright','Old timber')
# Exterior wall is pierced by the original lattice. The inner opening looks
# across the worktop into the adjoining sleeping space.
block('Wall • under window',0,1190,243,272,floor,116,wall)
block('Wall • over window',0,1190,243,272,337,580,wall)
for x1,x2 in [(0,374),(812,1190)]:
    block('Wall • return',x1,x2,243,272,115,338,wall)
block('Wall • behind mother',1145,1175,-777,243,floor,580,wall)
block('Wall • unbroken plaster',0,1175,-800,-775,floor,580,wall)
block('Partition • base',0,30,-775,243,floor,93,wall)
block('Partition • header',0,30,-775,243,335,580,wall)
for a,z in [(-775,-424),(162,243)]:
    block('Partition • end',0,30,a,z,92,336,wall)
for y in [-424,-282,-135,13,162]:
    block('Pass-through • stile',9,43,y-7,y+7,87,345,post,2)
for z in [91,222,337]:
    block('Pass-through • rail',9,48,-440,177,z-6,z+6,rail,1.8)
block('Inner sill',4,68,-445,175,79,91,rail,2)
block('Inner room • shadow',-408,-392,-755,285,floor,580,'342937')
for y in (-752,248):
    block('Inner room • end',-405,0,y,y+14,floor,574,wall)
block('Kang • platform',-389,-93,-629,206,floor,-105,'49343a',4)
for i in range(4):
    block('Folded quilt',-352+i*4,-172,-273,-85,-105+21*i,-82+21*i,'wool:18213e' if i%2 else 'wool:482330',10)
for x in (47,184,903,1123):
    block('Timber upright',x-13,x+13,211,245,-19 if x<558 else floor,576,post,2)
    block('Upright • exposed grain',x-11,x-9,210,212,6,438,rail,.6)
for z in (108,344,433):
    block('Wall rail',30,185,216,243,z-6,z+6,rail)
block('Window head',30,1145,211,245,433,465,post,3)
block('Wall plate',551,1145,221,244,-338,-289,post)
block('Threshold • base',0,1180,-800,275,floor-20,floor-1,stone)
for j in range(9):
    for i in range(7):
        x=28+179*i-82*(j%2)
        block('Worn flagstone',max(0,x),min(x+178,1170),-785+j*116,-670+j*116,floor-6,floor,stone,1.5)
block('Ceiling',0,1175,-800,272,576,591,post)
for y in range(-700,243,210):
    block('Rafter',18,1165,y,y+26,545,578,rail,2)
# An enclosing wall behind camera stays editable. Clip only the space
# between it and the board's fixed orthographic viewing position.
s.camera.data.clip_start=960
s.camera.data.passepartout_alpha=1
s.camera.data.show_passepartout=True
# Worn pasted scraps kept away from the face.
for j,(x,z,w,h) in enumerate([(863,272,62,91),(929,262,56,100),(933,168,51,64),(131,53,57,64),(301,202,70,95)]):
    vs=[]; fs=[]
    for r in range(6):
        for k in range(6):
            vs.append((x+w*(k/5-.5)+rand(-1,1),241-rand(0,1),z+h*(r/5-.5)+rand(-2,2)))
            q=r*6+k
            if k*r:fs.append((q-7,q-6,q,q-1))
    paper=geo('Paper scrap',vs,fs,'Ink • press'+str(j%4))
    uv=paper.data.uv_layers.new(name='Printing plate')
    for l in paper.data.loops:uv.data[l.index].uv=(l.vertex_index%6/5,l.vertex_index//6/5)
# Join the individual chili stems to a tied strand at the window corner.
block('Pepper peg',183,221,151,225,365,376,rail,2)
for ob in [o for o in s.objects if not o.parent]:
    if ob.name.startswith(('Dried chilli','Stalk','Raffia')):
        move(ob,(219,163,85),(207,149,94),(1,1,.72))
b.context.view_layer.update()
for ob in [o for o in s.objects if not o.parent]:
    if ob.name.startswith('Stalk'):
        p=ob.matrix_world@(sum([v.co for v in list(ob.data.vertices)[:10]],Vector())/10)
        line('Tied stem',[p,(209,158,p.z+2)],1.1,post)
for z in (360,364,368,372):
    line('Hemp loop',[(207+5*cos(i*tau/18),160+5*sin(i*tau/18),z) for i in range(19)],1.7,rail)

col=collection('11   |   Brick hearth • open firebox')
remove('Clay stove','Left ledge','Back worktop','Counter apron','Mud brick','Socket •','Draining bowl','Stoneware.001','Mantou','Occlusion.004')
# One continuous level surface with a true circular, editable recess.
top=block('Hearth • stone',30,558,-493,242,-43,-19,stone,0)
cut=turn('Hearth • socket',392,1,[(111,-100),(111,-96),(111,14),(111,18)],stone,96)
cut.hide_render=True
cut.display_type='WIRE'
cut.hide_set(True)
mod=top.modifiers.new('Wok aperture','BOOLEAN')
mod.object=cut
mod.operation='DIFFERENCE'
bev=top.modifiers.new('Hand rounded lip','BEVEL')
bev.width=2.2
bev.segments=3
for ob in [o for o in s.objects if not o.parent]:
    if ob.name.startswith(('Recess •','Cast iron','Millet')):
        move(ob,(392,1,0),(392,1,0),(1,1.01/.74,1))
    if ob.name.startswith(('Lid •','Bridge handle')) or ob.name=='Occlusion.005':
        move(ob,(451,-278,-19),(430,-296,-19),(.88,1.23,.92))
    if ob.name.startswith(('Enamel mug','Cobalt rim','Chipped glaze','Cup lid','Handle')) or ob.name=='Occlusion.001':
        ob.location+=Vector((-5,-39,0))
    if ob.name.startswith('Chopstick') and ob.name not in ('Chopstick','Chopstick.003','Chopstick.007'):
        strip(ob)
# Keep the lid's shadow inside its footprint.
get('Occlusion.005').scale.y*=.77
block('Hearth • lintel fill',31,552,-486,-113,-74,-42,stone)
block('Hearth • lintel fill',31,552,115,237,-74,-42,stone)
block('Hearth • lintel fill',31,276,-114,116,-74,-42,stone)
block('Hearth • lintel fill',508,552,-114,116,-74,-42,stone)
block('Firebox • lintel',30,552,-488,237,-119,-72,stone,2)
block('Hearth • front wall',32,494,-487,-448,floor,-43,stone,1)
block('Hearth • back wall',32,494,189,234,floor,-43,stone,1)
for a,z in [(-487,-139),(59,234)]:
    block('Hearth • cheek',429,533,a,z,floor,-44,'392c35')
block('Firebox • inner wall',226,270,-159,83,floor,-118,'342937')
for j in range(7):
    bottom=floor+j*43
    for a,z in [(-488,-139),(59,235)] if j<5 else [(-488,235)]:
        y=a
        while y<z-1:
            end=min(z,y+(76 if j%2 and y==a else 125))
            if z-end<40:end=z
            block('Fired clay • stretcher',531,554,y+.9,end-.9,bottom,bottom+42,rng.choice(['392c35','49343a','4d373a']),2)
            y=end
    for i in range(5):
        block('Fired clay • end',31+104*i,134+104*i,-491,-467,bottom,bottom+42,'49343a',1.7)
for x in (338,370,417):
    block('Hearth • banked log',x,x+26,-120,44,floor+2,floor+33,post,5)
for i in range(43):
    x,y=rand(46,530),rand(-473,226)
    if math.hypot(x-392,y-1)<135:continue
    line('Worn stone',[(x,y,-18.9),(x+rand(4,19),y+rand(-3,4),-18.85)],rand(.12,.57),rng.choice([dust,'392b36']))
# Footed bowls and three pleated buns on the far side of the stove.
col=collection('12   |   Breakfast • ceramics and bamboo')
china=paint('China • cloud glaze','enamel:786979','838092',.36)
flour=paint('Mantou • flour','milk:857a70','918189',.36)
bamboo=paint('Bamboo • split cane','post:745346','99644a',.42)
get('Stoneware').data.materials[0]=china
turn('China • blue rim',341,139,[(32,19),(33,20),(33,22),(31,22)],'enamel:272a4a')
turn('Serving plate',257,172,[(23,-19),(32,-19),(33,-15),(60,-11),(66,-6),(66,-4),(62,-4),(54,-10),(38,-11),(2,-11)],china)
b.context.view_layer.update()
for n in ('Stoneware','Occlusion.002','China • blue rim'):
    move(get(n),(341,139,-19),(352,169,-19),(.79,.79,.82))
for j,(x,y) in enumerate([(231,170),(274,152),(270,193)]):
    loops=[]
    for r,z,a in [(11,-10.8,0),(18,-10.6,.3),(21,-4,.45),(20,6,1),(17,13,1.5),(9,19,1.8),(4,20,1),(1,17,0)]:
        row=[]
        for i in range(60):
            t=i*tau/60
            pleat=sin(10*t+j+z*.048)
            r1=r+a*pleat
            row.append((x+r1*cos(t),y+r1*sin(t),z+a*.44*pleat))
        loops.append(row)
    rows('Mantou • pleated',loops,flour)
for z in (-13,-9,32,36,39):
    turn('Cane binding',404,198,[(16.5,z-2),(18,z-1),(18,z+1),(16,z+1)],bamboo)
for j in range(12):
    for d in (-1,1):
        path=[]
        for i in range(31):
            t=tau*j/12+d*i*.042
            r=17.1+.26*sin(.5*i+d)
            path.append((404+cos(t)*r,198+sin(t)*r,-10+1.42*i))
        line('Woven cane',path,.56,bamboo)
# Ground the wire handle in a second socket on the far side of the flask.
line('Bail • far hinge',[(143,-244,174),(151,-249,170),(160,-252,165)],2.4,'iron:98848a')
turn('Mug • blue enamel',231,-167,[(35,51),(38.6,51.8),(38.7,54.1),(37,55)],'enamel:272a4a')
# Colour variation in the window corner. Keep the steam reading from the wok.
for name,k in [('Sill reflection',.73),('Winter spill',.86),('Low eddy',.67),('Returning eddy',.58),('Rice mist',.93)]:
    for v in get(name).data.attributes['Density'].data:v.value*=k

col=collection('13   |   Mother • shoulder and stance')
body=get('MOVE • chest')
wrap=get('Shawl | shoulder to bias hem')
hem=get('Bound hem')
# Grade the back of the garment, tapering to zero before the grip. Carry
# every shape key and dry brush mark along with the revised hem.
def deform(ob,fn):
    mat=ob.matrix_world.copy()
    inv=mat.inverted()
    data=ob.data
    layers=[k.data for k in data.shape_keys.key_blocks] if data.shape_keys else []
    for layer in [data.vertices]+layers:
        for v in layer:v.co=inv@fn(mat@v.co)
    data.update()
def crop(p):
    x,y,z=p
    back=ease((x-636)/84)
    w=back*ease((191-z)/179)
    return Vector((x-9*w,y+13*w*ease((-y-139)/102),z+54*w))
for ob in [wrap,hem,*wrap.children,*hem.children]:
    deform(ob,crop)
# The old isolated profile-only lining sat outside the garment when seen
# across the stove. Use a dark lining on the actual solidified cloth.
strip(get('Jacket • inner return'))
wrap.data.materials.append(b.data.materials['Under the folded edge'])
woven=next(m for m in wrap.modifiers if m.type=='SOLIDIFY')
woven.material_offset=1
woven.material_offset_rim=1
# Pad the shoulder under the neckline. Finish the cotton jacket at the hip.
indigo=paint('Wadding • midnight blue','wool:18213e','283254',.54)
def oval(n,levels,m,owner=None):
    loops=[[(x+a*cos(i*tau/32),y+c*sin(i*tau/32),z) for i in range(32)] for x,y,z,a,c in levels]
    ob=rows(n,loops,m,2)
    return attach(ob,owner) if owner else ob
oval('Shoulder • lining',[(655,-58,138,42,70),(656,-60,167,42,91),(650,-62,182,36,62),(640,-63,195,24,38)],indigo,body)
# Fill the neckline from the bound perimeter to the standing collar.
# The perimeter uses the same topology as the packed, subdivided Take 02 cage.
madder=paint('Jacket • madder facing','wool:482330','432134',.48)
neck=[9,146,8,137,7,128,6,119,5,110,4,101,3,92,2,83,1,71,0]
rim=[wrap.matrix_world@wrap.data.vertices[i].co for i in neck]
neckline=[]
for i,p in enumerate(rim):
    t=i/(len(rim)-1)
    a=2.41-t*4.93
    q=Vector((639+25*cos(a),-65+27*sin(a),211+13*cos(a)))
    neckline.append([p+Vector((0,0,-2)),p.lerp(q,.17),p.lerp(q,.68)+Vector((0,0,2)),q])
def panel(n,grid,m):
    k=len(grid[0])
    ob=geo(n,sum(grid,[]),[(i,i+1,i+1+k,i+k) for i in range(k*(len(grid)-1)) if (i+1)%k],m,sub=2)
    ob.modifiers.new('Folded cloth','SOLIDIFY').thickness=2.2
    return attach(ob,body)
panel('Back neck • turn under',neckline,madder)
# Connect the far lapel to the front opening in depth. It lifts with the
# original shoulder keys so the opening holds when the wrist pushes forward.
lapel=panel('Jacket • folded front',[
    [(614,10,198),(614,-9,207),(603,-52,211),(613,-76,209)],
    [(601,10,167),(592,-14,172),(598,-57,184),(607,-85,186)],
    [(589,9,124),(578,-21,136),(593,-61,149),(603,-87,153)],
    [(582,6,106),(574,-25,111),(589,-70,119),(601,-91,121)],
    [(579,5,100),(578,-24,102),(590,-74,108),(602,-92,109)]],madder)
b.context.view_layer.update()
lapel.shape_key_add(name='Basis')
fold=lapel.shape_key_add(name='Follow sleeve')
for p in fold.data:
    q=lapel.matrix_world@p.co
    p.co+=Vector((-20,3,5))*min(1,max(0,(q.y+64)/59))*min(1,max(0,(207-q.z)/93))
for frame in (1,8,12,16,20,24,27,31,35,39,42,45,48):
    s.frame_set(frame)
    fold.value=wrap.data.shape_keys.key_blocks['Lift • over far elbow'].value
    fold.keyframe_insert(data_path='value',frame=frame)
s.frame_set(1)
# Finish the unlit side of the haircut and wrap the band around the crown.
# Reflect in the physical sagittal plane rather than in the camera image.
fringe=get('Fringe | diagonal cut')
far=fringe.copy()
far.data=fringe.data.copy()
far.name='Fringe • temple return'
fringe.users_collection[0].objects.link(far)
b.context.view_layer.update()
def temple(p):
    x,y,z=p
    return Vector((x+7,-67-.86*(y+67),z-9))
deform(far,temple)
far.data.flip_normals()
band=get('Headband')
for v in band.data.vertices:
    v.co.y+=(0,0,0,5,11,8,7,0)[v.index//12]
attach(line('Band • far side',[(543,-14,322),(552,-12,324),(565,-11,319),(580,-12,306),(590,-13,291),(594,-15,278)],3.5,'line:0a0714'),get('POSE • head'))
# The elbow patch belongs only on the near sleeve.
for loop in get('Cotton jacket').data.uv_layers['Gouache'].data:
    if loop.uv.x<.59:loop.uv.x=.59+.18*(loop.uv.x-.59)
for mark in wrap.children:
    if mark.name.startswith('Bristle'):
        # Retire the old floating shoulder highlights. Keep the attached wash.
        mark.hide_render=True
        mark.hide_set(True)
def hip(p):
    if p.z<-52:p.z=-52+(p.z+52)*.32
    return p
for ob in list(s.objects):
    if ob.name.startswith(('Cotton jacket','Jacket • overlap','Jacket • topstitch','Jacket • cloth','Jacket • tab')):
        deform(ob,hip)
# The stance supports the existing chest control. Keep feet planted while
# the original torso animation leans into the stroke.
pants=paint('Trousers • washed cotton','wool:18213e','252a45',.47)
shoe=paint('Cloth shoes','wool:18213e','171323',.42)
oval('Waistband',[(691,-58,-143,55,74),(687,-58,-113,72,96),(683,-55,-60,68,84),(680,-54,-46,46,63)],pants)
for j,d in enumerate((-1,1)):
    y=-58+d*52
    x=680+d*23
    oval('Trouser leg',[(x+9,y,-318,26,27),(x+9,y,-310,34,32),(x+10,y,-297,35,34),(x+2,y,-292,30,29),(x+4,y,-273,36,36),(x-6,y,-215,36,36),(x-13,y,-194,39,38),(x-7,y,-189,38,39),(688,y,-139,51,43),(692,y,-100,58,47),(688,y,-73,52,43)],pants)
    oval('Shoe • stitched sole',[(x-12,y,floor,49,23),(x-12,y,floor,55,27),(x-12,y,floor+5,55,27),(x-12,y,floor+8,52,25)],'post:675258')
    oval('Shoe • canvas',[(x-12,y,-338,52,26),(x-12,y,-331,54,26),(x-19,y,-322,50,25),(x+4,y,-318,36,23),(x+9,y,-301,24,20)],shoe)

s.frame_set(1)
s.render.filepath='//preview/'
s.cycles.samples=16
s.cycles.use_denoising=True
s.render.resolution_percentage=50
s['Shot']='003 • Predawn | Take 02 motion | kitchen revision 01'
s['Review']='Frame 1 to 48 at 24 fps. Profile camera. F12 for the painted preview.'
# Make the cooking utensils, lid and their contact shadows easy to move together.
b.context.view_layer.update()
for name,p,prefixes,shadow in [
    ('Flask',(127,-284,-19),('Vacuum flask','Rolled edge','Bail'),'Occlusion'),
    ('Mug',(231,-167,-19),('Enamel mug','Cobalt','Cup lid','Handle','Chipped glaze','Mug •'),'Occlusion.001'),
    ('Bowl',(352,169,-19),('Stoneware','China •'),'Occlusion.002'),
    ('Chopsticks',(404,198,-19),('Chopstick','Bamboo jar','Woven cane','Cane binding'),'Occlusion.003'),
    ('Lid',(430,-296,-19),('Lid •','Bridge handle'),'Occlusion.005'),
    ('Mantou',(257,172,-19),('Mantou •','Serving plate'),None)]:
    root=b.data.objects.new('Set • '+name,None)
    col.objects.link(root)
    root.location=p
    root.empty_display_size=17
    b.context.view_layer.update()
    for ob in list(s.objects):
        if not ob.parent and (ob.name.startswith(prefixes) or ob.name==shadow):
            attach(ob,root)
wild=collection('14   |   Lift away • near wall and ceiling')
for ob in list(s.objects):
    if ob.name.startswith(('Wall • unbroken','Ceiling','Rafter')):
        wild.objects.link(ob)
        col0=next(c for c in ob.users_collection if c!=wild)
        col0.objects.unlink(ob)
        ob.hide_set(True)
    if ob.name.startswith(('Bristle |','Dab |')) or ob.users_collection[0].name.startswith('03c'):
        ob.hide_set(True)
    if ob.type=='LIGHT':ob.hide_set(True)
for area in b.context.screen.areas:
    if area.type=='VIEW_3D':
        v=area.spaces.active
        v.clip_end=5000
        v.region_3d.view_location=(474,0,120)
        v.region_3d.view_distance=1130
        v.region_3d.view_perspective='CAMERA'
        v.overlay.show_overlays=False
        v.shading.color_type='MATERIAL'
if revision2:
    script=shot/'jacket_grip.py'
    exec(compile(script.read_text(),str(script),'exec'))
filename='DateChestnut-003-Kitchen-v2.blend' if revision2 else 'DateChestnut-003-Kitchen.blend'
b.ops.wm.save_as_mainfile(filepath=str(dest/filename))
