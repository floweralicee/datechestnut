"""Open a saved shot with -Y and report dependencies, framing and shape checks."""
import bpy as b, os
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view as project
from pathlib import Path
s=b.context.scene
review=Path(__file__).resolve().parents[1]/'shots/003/renders'
review.mkdir(exist_ok=True)
assert not b.data.libraries
assert all(i.packed_file for i in b.data.images if i.source=='FILE' and i.users)
print('PACKED',[(i.name,len(i.packed_files)) for i in b.data.images if i.source=='FILE'])
print('OBJECTS',len(s.objects),'MATERIALS',len(b.data.materials))
assert s.camera and s.render.fps==24 and s.frame_end in (1,48)
s.frame_set(1)
deps=b.context.evaluated_depsgraph_get()
def points(prefix):
    for o in s.objects:
        if o.type=='MESH' and o.name.startswith(prefix):
            ob=o.evaluated_get(deps)
            for p in ob.data.vertices:yield ob.matrix_world@p.co
def bounds(prefix):
    xs=[project(s,s.camera,p).x*960 for p in points(prefix)]
    return min(xs),max(xs)
gap=bounds('Chopstick')[0]-bounds(('Bail','Vacuum flask'))[1]
print('Chopstick clearance in 960 field',gap)
assert gap>10
tip=min(points('Stirring paddle'),key=lambda p:p.z)
print('Blade tip',tuple(tip))
dish=b.data.objects['Millet congee']
rim=max(p.z for p in points('Millet congee'))
bottom=min(p.z for p in points('Cast iron wok'))
assert bottom<tip.z<rim
assert ((tip.x-dish.location.x)/dish.dimensions.x)**2+((tip.y-dish.location.y)/dish.dimensions.y)**2<.42**2
from mathutils.bvhtree import BVHTree
def surface(name):
    ob=b.data.objects[name].evaluated_get(deps)
    pts=[ob.matrix_world@p.co for p in ob.data.vertices]
    return BVHTree.FromPolygons(pts,[tuple(f.vertices) for f in ob.data.polygons]),pts
def contact(prop,part,max_gap=None):
    outside,_=surface(prop)
    skin,pts=surface(part)
    assert not outside.overlap(skin),(prop,part,'crossing')
    if max_gap is not None:
        gap=min(outside.find_nearest(p)[3] for p in pts)
        print('Clearance',prop,part,round(gap,3))
        assert gap<max_gap,(prop,part,gap)
wrap='Shawl | shoulder to bias hem'
right='R hand • stirring'
left='L hand • gather'
contact('Stirring paddle',right,.3)
contact(wrap,left,.5)
contact('Selvedge',left,.7)
for part in ('Near sleeve','Far sleeve','Turned cuff'):
    for prop in (wrap,'Bound hem'):contact(prop,part)
rig=b.data.objects['Mother • FK']
assert len(rig.pose.bones)==36
for stem in ('UpperArm','Forearm'):
    lengths=[rig.data.bones[stem+'.'+side].length for side in 'RL']
    print(stem,lengths)
    assert abs(lengths[0]-lengths[1])<.001
# Measure bends in a shared space. Bone-local vectors have different bases.
from math import degrees
def on_board(p):
    uv=project(s,s.camera,p)
    return Vector((960*uv.x,540*(1-uv.y)))

def check_gather():
    # A valid pinch can still hide a severely flexed wrist in profile.
    arm=rig.pose.bones['Forearm.L']
    hand=rig.pose.bones['Hand.L']
    a,w,k=[rig.matrix_world@p for p in (arm.head,hand.head,hand.tail)]
    bend=degrees((w-a).angle(k-w))
    elbow,wrist,knuckle=map(on_board,(a,w,k))
    profile=degrees((wrist-elbow).angle(knuckle-wrist))
    assert bend<23 and profile<23,('Jacket wrist',s.frame_current,bend,profile)
    assert elbow.y>wrist.y>knuckle.y and elbow.x>wrist.x>knuckle.x
    if s.frame_current==1:
        print('Jacket wrist in space / on board',round(bend,1),round(profile,1))

def check_partition():
    # Measure the screen span of each rail separately. A wide bounding
    # box for the whole group can conceal posts stacked end-on.
    rails=[o for o in s.objects if o.name.startswith('Pass-through • rail')]
    posts=[o for o in s.objects if o.name.startswith('Pass-through • stile')]
    assert len(rails)==len(posts)==4
    centers=sorted(on_board(o.matrix_world.translation).x for o in posts)
    assert all(b-a>38 for a,b in zip(centers,centers[1:])),centers
    for rail in rails:
        p=[on_board(rail.matrix_world@v.co) for v in rail.data.vertices]
        start,end=min(p,key=lambda v:v.x),max(p,key=lambda v:v.x)
        assert start.x<0 and 170<end.x<190 and start.y<end.y,(rail.name,start,end)
    print('Interior posts in board space',centers)

revised=s.get('Kitchen revision',0)>=2
if revised:
    check_partition()
    check_gather()
for side in 'RL':
    forearm=rig.data.bones['Forearm.'+side]
    hand=rig.data.bones['Hand.'+side]
    bend=degrees((forearm.tail_local-forearm.head_local).angle(hand.tail_local-hand.head_local))
    print('Rest wrist bend',side,round(bend,1))
# Exercise individual controls in memory only. Restore the rest pose before all renders.
def paint_signature(name):
    ob=b.data.objects[name].evaluated_get(deps)
    mesh=ob.data
    rest=mesh.attributes['PaintRest']
    assert mesh.attributes['PaintBound'].data[0].value>.99
    uv=mesh.uv_layers['Gouache']
    assert len(rest.data)==len(mesh.vertices) and len(uv.data)==len(mesh.loops)
    import numpy as np
    xyz=np.empty(len(rest.data)*3,dtype=np.float32)
    st=np.empty(len(uv.data)*2,dtype=np.float32)
    rest.data.foreach_get('vector',xyz)
    uv.data.foreach_get('uv',st)
    assert np.ptp(xyz)>.1 and np.ptp(st)>.02
    return xyz.tobytes(),st.tobytes()
showcase=any(a.name=='Cage' for a in s.view_layers[0].aovs)
check_paint=not showcase and any(a.name=='Figure' for a in s.view_layers[0].aovs)
if showcase:
    tree=s.compositing_node_group
    assert any(l.from_socket.name=='Cage' for l in tree.links)
    images=[n.image for n in tree.nodes if n.bl_idname=='CompositorNodeImage']
    clip=next(n for n in tree.nodes if n.bl_idname=='CompositorNodeImage' and n.image.source=='SEQUENCE')
    assert clip.frame_duration==48
    if s.timeline_markers.get('Storyboard'):
        assert {i.name for i in images if i.source=='FILE'}=={'shot.jpg','DateChestnut-003-Predawn.png'}
        assert [s.timeline_markers[n].frame for n in ('Storyboard','Concept art','Gray clay','Control mesh','Painted shot')]==[1,9,17,27,38]
    assert clip.frame_start==1 and clip.frame_offset==0 and not clip.use_cyclic
    path=Path(b.path.abspath(clip.image.filepath))
    assert all(path.with_name(f'{i:04}.png').is_file() for i in range(1,49))
    for name in (left,right,wrap,'Stirring paddle','Far sleeve','Mother | facial planes'):
        ob=s.objects[name]
        assert all(ob.data.uv_layers.get(k) for k in ('Cage A','Cage B'))
        assert all(m.uv_smooth=='NONE' for m in ob.modifiers if m.type=='SUBSURF')
    print('SHOWCASE Quad coordinates, edge mask and 48 source frames checked')
if check_paint:
    for name in [left,right]:
        tip=b.data.objects['Bristle | '+name]
        assert any(mod.type=='ARMATURE' and mod.object==rig for mod in tip.modifiers)
        assert all(v.groups for v in tip.data.vertices)
    tree=s.compositing_node_group
    assert sum(n.bl_idname=='CompositorNodeKuwahara' for n in tree.nodes)==2
    assert any(l.from_socket.name=='Figure' for l in tree.links)
    print('PAINT Figure mask, two filters, testing rest coordinates and UVs')
def test_joint(bone,parts):
    pb=rig.pose.bones[bone]
    original=pb.matrix_basis.copy()
    before=[list(points(n)) for n in parts]
    if check_paint:paint={n:paint_signature(n) for n in parts}
    try:
        pb.rotation_euler.x+=.075
        b.context.view_layer.update()
        for n,ps in zip(parts,before):
            delta=max((a-c).length for a,c in zip(ps,points(n)))
            print('Control',bone,n,round(delta,3))
            assert delta>.15
            if check_paint:assert paint_signature(n)==paint[n],('Paint changed',bone,n)
        if bone=='Hand.R':contact('Stirring paddle',right,.3)
    finally:
        pb.matrix_basis=original
        b.context.view_layer.update()
test_joint('Hand.R',['Stirring paddle',right])
test_joint('Forearm.L',['Near sleeve','Turned cuff',left])
for side,part in [('L',left),('R',right)]:
    for digit in ['Thumb','Index','Middle','Ring','Little']:
        test_joint(digit+'2.'+side,[part])
if s.frame_end==48:
    assert s.render.fps_base==1 and s.frame_start==1
    layers=[wrap,'Bound hem']
    if s.objects.get('Hearth • stone'):
        # The revised lining shares the solidified jacket's contact surface.
        cloth=s.objects[wrap]
        shell=next(m for m in cloth.modifiers if m.type=='SOLIDIFY')
        assert shell.show_render and shell.material_offset==1
        assert cloth.data.materials[1].name=='Under the folded edge'
        assert s.objects['Hearth • stone'].modifiers['Wok aperture'].object
        assert s.objects['Vacuum flask'].location.x<s.objects['Enamel mug'].location.x<s.objects['Lid • plank wood'].location.x
        assert abs(dish.dimensions.x-dish.dimensions.y)<2
        assert (s.objects['China • blue rim'].matrix_world.translation.xy-s.objects['Stoneware'].matrix_world.translation.xy).length<1
        assert all(s.objects['Set • '+p].children for p in ('Flask','Mug','Bowl','Chopsticks','Lid','Mantou'))
        assert len([o for o in s.objects if o.name.startswith('Chopstick')])==3
        assert len([o for o in s.objects if o.name.startswith('Mantou • pleated')])==3
        layers.extend(['Jacket • folded front','Back neck • turn under'])
        contact('Jacket • folded front',left)
        for a,c in [('Stoneware','Recess • soot'),('Serving plate','Stoneware'),('Lid • plank wood','Recess • soot'),('Bail','Enamel mug')]:
            contact(a,c)
        for ob in s.objects:
            if ob.name.startswith('Tied stem'):
                assert all(p.co.x>173 and p.co.z>80 for p in ob.data.splines[0].points)
        assert max(440-.979796*p.z-.2*p.y for p in points(wrap))<403
    else:
        layers.append('Jacket • inner return')
    strokes=[]
    waterline=[]
    for frame in range(1,49):
        s.frame_set(frame)
        if revised:check_gather()
        paddle,vertices=surface('Stirring paddle')
        low=min(vertices,key=lambda pt:pt.z)
        wrist=rig.pose.bones['Hand.R'].head
        print('STIR',frame,*[round(x,3) for x in (*low,*wrist)],flush=True)
        strokes.append(tuple(low))
        # Measure the shaft where it enters the food. The lowest vertex
        # changes with wrist angle and can give a misleading speed spike.
        pb=rig.pose.bones['Hand.R']
        matrix=rig.matrix_world@pb.matrix@pb.bone.matrix_local.inverted()
        center=matrix@Vector((468,0,63.2785))
        axis=matrix.to_3x3()@Vector((.385,0,.923))
        hit=center+axis*((-10.55-center.z)/axis.z)
        uv=project(s,s.camera,hit)
        waterline.append(Vector((960*uv.x,540*(1-uv.y))))
        assert bottom<low.z<rim-5
        assert max(((p.x-dish.location.x)/dish.dimensions.x)**2+
                   ((p.y-dish.location.y)/dish.dimensions.y)**2
                   for p in vertices if p.z<rim+10)<.47**2
        assert not paddle.overlap(surface('Cast iron wok')[0])
        for side in 'RL':
            for stem in ('UpperArm','Forearm'):
                pb=rig.pose.bones[stem+'.'+side]
                assert abs((pb.tail-pb.head).length-pb.bone.length)<.001
        contact('Stirring paddle',right,.3)
        contact(wrap,left,.5)
        contact('Selvedge',left,.7)
        for sleeve in ('Near sleeve','Turned cuff','Far sleeve'):
            for cloth in layers:contact(cloth,sleeve)
    travel=[(q-p).length for p,q in zip(waterline,waterline[1:])]
    print('Shaft speed at soup level (pixels/frame in 960 field)',[round(dx,2) for dx in travel])
    if s.timeline_markers.get('Cut on force'):
        assert max(travel[:7])<max(travel[9:24])<max(travel[-4:])
        assert travel[-1]>.8*max(travel) and waterline[-1].x<waterline[-2].x
        assert waterline[-1].x<min(p.x for p in waterline[:37])
        print('Take 02 • eased start and exit in motion verified')
    print('Motion checked',len(strokes), 'blade extremes',[(min(a),max(a)) for a in zip(*strokes)])
    s.frame_set(1)
if os.getenv('ANGLES'):
    s.render.use_compositing=False
    s.render.resolution_x=660
    s.render.resolution_y=640
    s.render.resolution_percentage=100
    s.cycles.samples=6
    for c in s.collection.children:
        if not c.name.startswith(('04','05','06','07','08','00')):c.hide_render=True
    s.world.color=(.11,.105,.14)
    for n,center,scale,angle in [('face',(595,-64,305),252,-.55),('grip',(463,0,79),125,-.39),('side',(590,-64,180),514,-.28)]:
        v=Vector(center)
        cam=s.camera
        cam.data.ortho_scale=scale
        cam.location=v+Matrix.Rotation(angle,3,'Z')@Vector((0,-1400,250))
        cam.rotation_euler=(v-cam.location).to_track_quat('-Z','Y').to_euler()
        s.render.filepath=str(review/(n+'.png'))
        b.ops.render.render(write_still=True)
