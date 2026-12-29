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
assert s.camera and s.render.fps==24 and s.frame_end==1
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
assert -45<tip.z<8 and (tip.x-dish.location.x)**2+(tip.y-dish.location.y)**2<(dish.dimensions.x*.42)**2
assert b.data.objects['Thumb pad'].parent==b.data.objects['Stirring paddle'].parent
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
