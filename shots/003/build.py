"""003 | Before the house wakes. Screen coordinates are in a 960 x 540 field."""
import bpy as b, os, math, random
from mathutils import Vector, Matrix
from math import sin,cos,pi,tau,sqrt
from pathlib import Path
here=Path(__file__).resolve().parent
out=here/'build'
out.mkdir(exist_ok=True)
review=here/'renders'
review.mkdir(exist_ok=True)
def include(f):
    path=here/(f+'.py')
    exec(compile(path.read_text(),str(path),'exec'),globals())
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.name='003 • Before the house wakes'
s.unit_settings.scale_length=.00265
s.render.engine='CYCLES'
s.render.resolution_x,s.render.resolution_y=1920,1080
s.render.resolution_percentage=int(os.getenv('SIZE','50'))
s.render.compositor_device='CPU'
s.render.fps=24
s.frame_end=1
s.cycles.samples=int(os.getenv('SAMPLES','12'))
s.cycles.max_bounces=2
s.cycles.diffuse_bounces=1
s.cycles.transparent_max_bounces=38
s.cycles.use_denoising=True
s.cycles.seed=75
s.render.image_settings.color_mode='RGB'
s.view_settings.view_transform='Standard'
s.world=b.data.worlds.new('Winter')
s.world.color=(.018,.022,.045)
random.seed(1975)
R=random.uniform
C=sqrt(.96)
def P(x,v,y=0):return Vector((x,y,(440-v-.2*y)/C))
def group(name):
    global col
    col=b.data.collections.new(name)
    s.collection.children.link(col)
    return col
def obj(n,d):
    o=b.data.objects.new(n,d)
    col.objects.link(o)
    return o
def control(n,p,par=None):
    o=obj(n,None)
    o.empty_display_size=10
    o.location=p
    bind(o,par)
    return o
def bind(o,par):
    if par:
        b.context.view_layer.update()
        o.parent=par
        o.matrix_parent_inverse=par.matrix_world.inverted()
def mesh(n,vs,fs,m,sub=0,bevel=0,smooth=True):
    data=b.data.meshes.new(n)
    center=sum(map(Vector,vs),Vector())/len(vs)
    data.from_pydata([Vector(v)-center for v in vs],[],fs)
    data.update()
    o=obj(n,data)
    o.location=center
    if m:data.materials.append(mat(m) if isinstance(m,str) else m)
    if bevel:
        mod=o.modifiers.new('Rubbed edge','BEVEL')
        mod.width=bevel
        mod.segments=2
        mod.harden_normals=True
    if sub:
        mod=o.modifiers.new('Sculpt cage','SUBSURF')
        mod.levels=mod.render_levels=sub
    if smooth:
        for f in data.polygons:f.use_smooth=True
    if parent:
        o.parent=parent
        o.matrix_parent_inverse=parent.matrix_world.inverted()
    return o
def box(n,p,d,m,edge=1,rot=0):
    x,y,z=[a/2 for a in d]
    vs=[Vector(p)+Matrix.Rotation(rot,3,'Z')@Vector((i*x,j*y,k*z)) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    return mesh(n,vs,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],m,bevel=edge,smooth=False)
def rings(n,rows,m,sub=1,smooth=True,caps=True,flip=False):
    k=len(rows[0])
    end=k*(len(rows)-1)
    fs=[(a+i,a+(i+1)%k,a+k+(i+1)%k,a+k+i) for a in range(0,end,k) for i in range(k)]
    if caps:fs.extend([list(reversed(range(k))),list(range(end,end+k))])
    if flip:fs=[tuple(reversed(f)) for f in fs]
    return mesh(n,sum(rows,[]),fs,m,sub,smooth=smooth)
def lathe(n,x,y,profile,m,k=48,sub=1,wobble=0,ys=1):
    return rings(n,[[(x+cos(a)*r*(1+wobble*sin(5*a+z*.03)),y+ys*r*sin(a),z+wobble*r*sin(3*a+.2)) for a in [i*tau/k for i in range(k)]] for r,z in profile],m,sub)
def ell(n,p,d,m,rot=0,k=16):
    x,y,z=d
    return rings(n,[[Vector(p)+Matrix.Rotation(rot,3,'Y')@Vector((x*cos(t)*cos(a),y*cos(t)*sin(a),z*sin(t))) for a in [i*tau/k for i in range(k)]] for t in [(i/10-.5)*pi for i in range(1,10)]],m,1)
def tube(n,ps,r,m,sub=1,k=10,flat=1):
    ps=list(map(Vector,ps))
    rows=[]
    side=Vector((0,1,0))
    for j,p in enumerate(ps):
        t=(ps[min(j+1,len(ps)-1)]-ps[max(j-1,0)]).normalized()
        if abs(t.dot(side))>.998:side=Vector((1,0,0))
        u=t.cross(side).normalized()
        side=u.cross(t).normalized()
        w=r[j] if isinstance(r,(tuple,list)) else r
        rows.append([p+w*(u*cos(i*tau/k)+side*flat*sin(i*tau/k)) for i in range(k)])
    return rings(n,rows,m,sub,flip=True)
def ink(n,ps,y,r,m,*args,**kw):return tube(n,[P(x,v,y) for x,v in ps],r,m,*args,**kw)
def loft(n,sections,m,sub=2,k=28,flute=0):
    # Top to bottom sections: screen level, left, right, depth, half thickness, crossfall.
    rows=[]
    for v,l,h,y,r,*slope in sections:
        rows.append([P((l+h)/2+(h-l)*.5*cos(a),v+sum(slope)*cos(a)+flute*sin(7*a),y+r*sin(a)*(1+.018*sin(6*a))) for a in [i*tau/k for i in range(k)]])
    return rings(n,rows,m,sub,flip=True)
def area(n,p,target,power,colr,size):
    d=b.data.lights.new(n,'AREA')
    o=obj(n,d)
    o.location=p
    d.energy=power*6
    d.color=colr
    d.size=size
    o.rotation_euler=(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    return o
parent=None
include('pigment')
group('00   |   Photography')
s.camera=cam=obj('003 • Profile',b.data.cameras.new('960 field'))
center=P(480,270)
cam.location=center+Vector((0,-C,.2))*1600
cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO'
cam.data.ortho_scale=960
cam.data.clip_end=5000
include('kitchen')
include('mother')
include('gouache')
include('accents')
include('bristles')
# Capture coordinates before subdivision, posing and set placement.
def bind_grain():
    import numpy as np
    for ob in s.objects:
        if ob.type!='MESH' or ob.name.startswith('Bristle |'):continue
        data=ob.data
        rest=np.empty(len(data.vertices)*3,dtype=np.float32)
        data.vertices.foreach_get('co',rest)
        data.attributes.new('PaintBound','FLOAT','POINT').data.foreach_set('value',np.ones(len(data.vertices),dtype=np.float32))
        data.attributes.new('PaintRest','FLOAT_VECTOR','POINT').data.foreach_set('vector',rest)
bind_grain()
include('rig')
# Author the head directly in the panel's bowed pose.
include('air')
include('staging')
parent=None
lights=group('08   |   Cold glass · banked coals')
area('Blue hour',P(570,130,174),P(604,214,-44),280000,(.30,.47,1),280)
area('Window bounce',P(513,239,65),P(456,380,0),73000,(.50,.63,1),126)
area('Sky on fringe',P(478,153,-93),P(541,143,-102),5400,(.71,.77,1),49)
area('Grazing light',P(540,277,-195),P(600,306,-160),4900,(.74,.73,1),54)
area('Window edge',P(727,112,-42),P(644,172,-119),154000,(.35,.52,1),104)
area('Kettle rim',P(244,202,101),P(144,331,-140),65500,(.56,.59,1),124)
area('Room fill',P(460,70,-399),P(460,250),102000,(.39,.45,.92),570)
area('Stove mouth',P(383,402,-83),P(530,259,-55),4600,(1,.61,.46),100)
area('Fire on cheek',P(492,278,-100),P(570,215,-72),3900,(1,.52,.39),65)
area('Embers under rim',P(343,408,-163),P(355,474,-278),1200,(1,.53,.34),90)
for a in b.context.screen.areas:
    if a.type=='VIEW_3D':
        v=a.spaces.active
        v.region_3d.view_perspective='CAMERA'
        v.region_3d.view_camera_zoom=12
        v.shading.color_type='MATERIAL'
        v.overlay.show_overlays=False
        v.clip_end=5000
def render(path):
    s.render.filepath=str(path)
    b.ops.render.render(write_still=True)
mode=os.getenv('PASS','beauty')
if mode=='clay':
    grey=b.data.materials.new('Slip')
    grey.use_nodes=True
    for o in s.objects:
        if o.type=='MESH' and o.data.materials:o.data.materials[0]=grey
        if o.name.startswith(('Dab |','Bristle |')) or o.users_collection[0].name.startswith('03c'):o.hide_render=True
    for l in b.data.lights:
        l.color=(1,1,1)
        l.energy*=.29
    s.view_settings.view_transform='AgX'
    s.world.color=(.12,)*3
    render(review/'clay.png')
elif mode=='set':
    for c in actors:c.hide_render=True
    render(review/'kitchen.png')
else:
    s.render.filepath='//003.png'
    b.context.preferences.filepaths.save_version=1
    b.ops.wm.save_as_mainfile(filepath=str(out/'003.blend'))
    b.ops.render.render(write_still=True)
