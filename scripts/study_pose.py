"""Neutral model checks from the saved file. Never save over the shot."""
from pathlib import Path
import bpy as b, os
from mathutils import Vector
s=b.context.scene
frame=int(os.getenv('POSE_FRAME','1'))
assert s.frame_start<=frame<=s.frame_end
s.frame_set(frame)
folder=Path(b.data.filepath).parent/('pose' if s.frame_end==1 else f'pose-{frame:02}')
folder.mkdir(parents=True,exist_ok=True)
s.render.use_compositing=False
s.render.engine='CYCLES'
s.render.resolution_x=700
s.render.resolution_y=620
s.render.resolution_percentage=100
s.cycles.samples=4
s.view_settings.view_transform='AgX'
s.world.color=(.45,.46,.52)
def clay(n,col):
    m=b.data.materials.new(n)
    m.use_nodes=True
    m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*col,1.)
    return m
mats=[clay('Wadding',(.3,.36,.48)),clay('Hands',(.81,.52,.35)),clay('Wood',(.26,.13,.065)),clay('Shawl',(.47,.15,.15)),clay('Bob',(.12,.105,.14))]
for c in s.collection.children:
    if not c.name.startswith(('04','05','06','07','00','09')):c.hide_render=True
for o in s.objects:
    if o.type!='MESH':continue
    if o.name.startswith(('Bristle','Dab |')):o.hide_render=True
    if not o.data.materials:continue
    idx=0
    if o.name.startswith(('Ear','Neck','Mother |','Grip','Wrist','Thumb','Holding','Gathering','L hand','R hand','Nail','Hand.')):idx=1
    if o.name.startswith('Stirring'):idx=2
    if o.name.startswith(('Shawl','Selvedge','Bound','Pinch','Jacket • inner return')):idx=3
    if o.name.startswith(('Temple','Fringe','Bob','Cut fringe','Headband','Upswept','Flyaway')):idx=4
    o.data.materials[0]=mats[idx]
def angle(n,center,direction,span):
    cam=s.camera
    if s.frame_end>1 and n in ('grip','back-of-hand'):
        rig=s.objects['Mother • FK']
        hand=rig.pose.bones['Hand.R']
        center=rig.matrix_world@hand.matrix@hand.bone.matrix_local.inverted()@Vector(center)
    cam.data.ortho_scale=span
    cam.location=Vector(center)+Vector(direction).normalized()*1450
    cam.rotation_euler=(Vector(center)-cam.location).to_track_quat('-Z','Y').to_euler()
    lamp=b.data.lights.new('Check','AREA')
    lamp.energy=2700000
    lamp.size=450
    source=b.data.objects.new('Check',lamp)
    s.collection.objects.link(source)
    source.location=Vector(center)+Vector(direction).normalized()*380+Vector((-270,90,380))
    source.rotation_euler=(Vector(center)-source.location).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(folder/(n+'.png'))
    b.ops.render.render(write_still=True)
    b.data.objects.remove(source,do_unlink=True)
angle('side',(596,-65,125),(0,-1,.2),426)
angle('front',(589,-54,125),(-1,-.26,.32),425)
angle('above',(585,-56,109),(-.1,-.3,1),470)
angle('grip',(464,0,73),(-.33,-1,.48),135)
angle('back-of-hand',(465,0,74),(-.5,1,.28),137)
angle('wrap',(592,-166,124),(-.67,-1,.1),178)
if s.get('Kitchen revision',0)>=2:
    # A cutaway lets us see the thumb and the inside of the wrist without
    # moving the figure or persisting another camera in the scene.
    s.camera.data.clip_start=1396
    angle('inside-grip',(585,-142,107),(-.9,1,.14),155)
