"""Build the two-second clay / control cage / painted take reveal in Blender."""
import bpy as b
import os
from pathlib import Path
import numpy as np

s=b.context.scene
source=Path(b.data.filepath).parent
story=os.getenv('PASS')=='story'
dest=source.parent/('story' if story else 'showcase')
(dest/'frames').mkdir(parents=True,exist_ok=True)
assert (s.frame_start,s.frame_end,s.render.fps)==(1,48,24)
assert all((source/'frames'/f'{i:04}.png').is_file() for i in range(1,49))
s.name='003 • From board to paint' if story else '003 • From clay to paint'
s.frame_set(1)
s.render.filepath='//frames/'
s.render.resolution_percentage=50
s.cycles.samples=16
s.cycles.use_animated_seed=False
s.cycles.use_denoising=True
s.render.use_compositing=True
s.render.use_persistent_data=True
s.view_settings.view_transform='Standard'
s.view_settings.look='None'
s.view_settings.exposure=0
s.world.color=(.15,.16,.18)
for l in b.data.lights:
    l.color=(1,1,1)
    l.energy*=.34
# Broad modeling light from the open side of the set.
from mathutils import Vector
light=b.data.lights.new('Softbox • clay','AREA')
light.energy=690000
light.size=440
key=b.data.objects.new(light.name,light)
s.collection.objects.link(key)
key.location=(240,-440,463)
key.rotation_euler=(Vector((568,-64,198))-key.location).to_track_quat('-Z','Y').to_euler()
s.view_layers[0].use_pass_z=False
aov=s.view_layers[0].aovs.add()
aov.name='Cage'
aov.type='VALUE'

def node(t,kind,x,y,name=''):
    n=t.nodes.new(kind)
    n.location=(x,y)
    n.label=name
    return n
def wire(t,source,sink,idx):
    if hasattr(source,'is_output'):t.links.new(source,sink.inputs[idx])
    else:sink.inputs[idx].default_value=source
def mathop(t,action,u,v,x,y):
    n=node(t,'ShaderNodeMath',x,y)
    n.operation=action
    wire(t,u,n,0)
    wire(t,v,n,1)
    return n.outputs[0]

def face_distances(ob):
    # Discontinuous corner UVs measure distance from each of the four
    # boundaries of the actual bind-pose quad. Preserve through subdivision.
    mesh=ob.data
    co=np.empty(3*len(mesh.vertices),np.float32)
    mesh.vertices.foreach_get('co',co)
    points=co.reshape(-1,3)*np.abs(np.asarray(ob.scale))
    a=np.full((len(mesh.loops),2),8,dtype=np.float32)
    indices=np.array([p.loop_start for p in mesh.polygons if p.loop_total==4],int)
    if not len(indices):return False
    loops=indices[:,None]+np.arange(4)
    verts=np.empty(len(mesh.loops),np.int32)
    mesh.loops.foreach_get('vertex_index',verts)
    corners=points[verts[loops]]
    lengths=np.linalg.norm(np.roll(corners,-1,axis=1)-corners,axis=2)
    dims=np.maximum(.5,(lengths[:,:2]+lengths[:,2:])/2)
    square=np.array(((0,0),(1,0),(1,1),(0,1)))
    for key,basis in [('Cage A',square),('Cage B',1-square)]:
        a[loops]=dims[:,None,:]*basis
        layer=mesh.uv_layers.new(name=key,do_init=False)
        layer.data.foreach_set('uv',a.ravel())
    for mod in ob.modifiers:
        if mod.type=='SUBSURF':mod.uv_smooth='NONE'
    return True

mats={}
def clay(value,width,weight):
    k=value,width,weight
    if k in mats:return mats[k]
    m=b.data.materials.new('Porcelain • '+str(len(mats)+1))
    mats[k]=m
    m.use_nodes=True
    m.diffuse_color=(value*.96,value*.98,value,1)
    t=m.node_tree
    base=t.nodes.get('Principled BSDF')
    base.inputs['Base Color'].default_value=m.diffuse_color
    base.inputs['Roughness'].default_value=.83
    base.inputs['Specular IOR Level'].default_value=.13
    base.inputs['Emission Color'].default_value=m.diffuse_color
    base.inputs['Emission Strength'].default_value=.64 if value==.74 else .047
    if not weight:return m
    pair=[]
    for j,name in enumerate(('Cage A','Cage B')):
        uv=node(t,'ShaderNodeUVMap',-1220,560-220*j)
        uv.uv_map=name
        pair.append(uv.outputs[0])
    mn=node(t,'ShaderNodeVectorMath',-1000,540)
    mn.operation='MINIMUM'
    for j,coord in enumerate(pair):wire(t,coord,mn,j)
    xy=node(t,'ShaderNodeSeparateXYZ',-800,520)
    wire(t,mn.outputs[0],xy,0)
    edge=mathop(t,'MINIMUM',xy.outputs[0],xy.outputs[1],-595,510)
    ramp=node(t,'ShaderNodeMapRange',-405,510,'Feather control edges')
    ramp.clamp=True
    for j,c in enumerate([edge,.09*width,width,weight,0.]):wire(t,c,ramp,j)
    write=node(t,'ShaderNodeOutputAOV',-137,480)
    write.aov_name=aov.name
    wire(t,ramp.outputs[0],write,'Value')
    return m

for o in s.objects:
    if o.type!='MESH' or o.hide_render:continue
    n=o.name
    if n.startswith(('Bristle |','Dab |','Wake •','Occlusion')) or o.users_collection[0].name.startswith('03c'):
        o.hide_render=True
        continue
    actor=o.users_collection[0].name.startswith(('04','05','06','07'))
    value,width,strength=(.51,1.15,.9) if actor else (.35,.89,.49)
    if n.startswith(('Bob','Fringe','Upswept','Cut fringe','Headband','Temple','Flyaway')):
        value=.265
    if n.startswith(('Mother |','Neck','Ear','R hand','L hand')):value=.62
    if n.startswith(('Mother |','Ear')):width,strength=.73,.64
    if n.startswith(('R hand','L hand')):width,strength=.22,.18
    if n.startswith(('Cut fringe','Lip','Lower lip','Brow','Upper lid','Nostril','Helix','Inner ear','Flyaway','Freckle','Jacket •','Chipped','Millet.','Stalk','Raffia','Headband')):
        strength=0
    if n.startswith(('Pasted','Dried chilli','Plaster','Side upright','Old timber','Crosspiece','Chopstick','Lattice','Mortise','Old fretwork','Rail','Jamb','Diagonal','Sill','Collar piping')):
        width,strength=.6,.065
    if n.startswith(('Vacuum','Enamel','Cup lid','Bail','Lid • plank','Cast iron','Bamboo')):width,strength=1.02,.5
    if n.startswith(('Shawl |','Far sleeve','Near sleeve')):width=1.18
    if n.startswith(('Standing collar','Right cuff','Turned cuff','Bound hem','Selvedge','Stirring paddle')):width,strength=.68,.51
    if n.startswith('Winter paper'):value=.74
    if n.startswith(('Lip','Brow','Upper lid','Nostril','Headband')):value=.14
    if strength and not face_distances(o):strength=0
    o.data.materials.clear()
    o.data.materials.append(clay(value,width,strength))

# The source frame is a live image sequence in the saved compositor.
t=b.data.node_groups.new('003 • Animated material reveal','CompositorNodeTree')
t.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
s.compositing_node_group=t
layer=node(t,'CompositorNodeRLayers',-1380,510,'Clay and original quad edges')
film=node(t,'CompositorNodeImage',60,-330,'Painted animation • Take 02')
film.image=b.data.images.load(str(source/'frames/0001.png'),check_existing=False)
film.image.source='SEQUENCE'
film.image.filepath=b.path.relpath(film.image.filepath,start=str(dest))
film.frame_start=1
film.frame_offset=0
film.frame_duration=48
film.use_auto_refresh=True
def mix(f,a,c,x,y,name,mode='MIX'):
    n=node(t,'ShaderNodeMix',x,y,name)
    n.data_type='RGBA'
    n.blend_type=mode
    for i,v in [(0,f),(6,a),(7,c)]:wire(t,v,n,i)
    return n.outputs[2]
image=layer.outputs['Image']
blue=mix(1.,image,(.09,.17,.32,1),-900,645,'Slate clay','MULTIPLY')
mesh=mix(layer.outputs['Cage'],blue,(.48,.76,1.,1),-640,630,'Control topology')
coords=node(t,'CompositorNodeImageCoordinates',-1380,-85)
wire(t,image,coords,0)
xy=node(t,'ShaderNodeSeparateXYZ',-1160,-85)
wire(t,coords.outputs['Normalized'],xy,0)
slant=mathop(t,'MULTIPLY',xy.outputs[1],-.115,-968,-193)
along=mathop(t,'ADD',xy.outputs[0],slant,-755,-69)
def sweep(start,end,x,y,label):
    p=node(t,'ShaderNodeValue',x,y,label)
    for frame,d in [(start,-.15),(end,1.04)]:
        p.outputs[0].default_value=d
        p.outputs[0].keyframe_insert(data_path='default_value',frame=frame)
    offset=mathop(t,'SUBTRACT',p.outputs[0],along,x+193,y)
    mask=node(t,'ShaderNodeMapRange',x+386,y)
    mask.clamp=True
    mask.interpolation_type='SMOOTHSTEP'
    wire(t,offset,mask,0)
    wire(t,-.008,mask,1)
    wire(t,.008,mask,2)
    return mask.outputs[0]
grid,paint=((22,27),(32,38)) if story else ((6,15),(20,32))
to_grid=sweep(*grid,-600,245,'01 • Clay to wire')
to_paint=sweep(*paint,-600,-180,'02 • Wire to paint')
one=mix(to_grid,image,mesh,56,535,'Gray to control mesh')
two=mix(to_paint,one,film.outputs['Image'],352,350,'Paint reveal')
markers=[(17 if story else 1,'Gray clay'),(grid[1],'Control mesh'),(paint[1],'Painted shot')]
if story:
    shot=source.parents[1]
    def card(path,name,y):
        art=node(t,'CompositorNodeImage',35,y,name)
        art.image=b.data.images.load(str(path),check_existing=False)
        art.image.pack()
        fit=node(t,'CompositorNodeScale',270,y,'Fill camera frame')
        fit.inputs['Type'].default_value='Render Size'
        fit.inputs['Frame Type'].default_value='Crop'
        wire(t,art.outputs['Image'],fit,0)
        return fit.outputs[0]
    def cut(frame,x,y):
        switch=node(t,'ShaderNodeValue',x,y,'Cut • '+str(frame))
        for i,value in [(frame-1,0.),(frame,1.)]:
            switch.outputs[0].default_value=value
            switch.outputs[0].keyframe_insert(data_path='default_value',frame=i)
        return switch.outputs[0]
    board=card(shot/'refs/shot.jpg','Panel 003',-790)
    study=card(shot/'renders/color-study-02/DateChestnut-003-Predawn.png','Predawn study',-1280)
    intro=mix(cut(9,485,-580),board,study,695,-670,'Board to concept')
    two=mix(cut(17,710,510),intro,two,960,330,'Cut to moving model')
    markers[:0]=[(1,'Storyboard'),(9,'Concept art')]
for layer_anim in t.animation_data.action.layers:
    for strip in layer_anim.strips:
        for bag in strip.channelbags:
            for curve in bag.fcurves:
                for pt in curve.keyframe_points:pt.interpolation='LINEAR'
wire(t,two,node(t,'NodeGroupOutput',1220 if story else 620,350),0)
for frame,title in markers:
    s.timeline_markers.new(title,frame=frame)
s.frame_set(1)
filename='003-story.blend' if story else '003-breakdown.blend'
b.ops.wm.save_as_mainfile(filepath=str(dest/filename),relative_remap=False)
