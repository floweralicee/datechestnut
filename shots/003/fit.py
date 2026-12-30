"""Rest-pose fitting. Work against the evaluated surfaces in world coordinates."""
from mathutils.bvhtree import BVHTree
def evaluated_surface(ob):
    b.context.view_layer.update()
    obj=ob.evaluated_get(b.context.evaluated_depsgraph_get())
    return BVHTree.FromPolygons([obj.matrix_world@p.co for p in obj.data.vertices],
                               [tuple(f.vertices) for f in obj.data.polygons])
def tension():
    # Retain a low-resolution cage below the sculpted ridges.
    b.context.view_layer.objects.active=wrap
    b.ops.object.modifier_apply(modifier='Sculpt cage')
    key=wrap.shape_key_add(name='Basis')
    pull=wrap.shape_key_add(name='Pinch • tension')
    for point in pull.data:
        p=wrap.matrix_world@point.co
        x=p.x-603
        v=440-C*p.z-.2*p.y-346
        if x<=9 or p.y>-143:continue
        r=math.hypot(x,v)
        t=math.atan2(v,x)
        gain=min(1,(x-9)/23)*min(1,(-p.y-143)/37)*math.exp(-((r-43)/49)**2)
        point.co.y-=gain*(6+7*cos(11*t+.013*r)+2*sin(19*t))
    pull.value=1
    sub=wrap.modifiers.new('Bias folds','SUBSURF')
    sub.levels=sub.render_levels=1
    wrap.modifiers.move(1,0)
tension()
def settle(ob,prop,inner,outer):
    tree=evaluated_surface(prop)
    for v in ob.data.vertices:
        p=ob.matrix_world@v.co
        q,normal,_,d=tree.find_nearest(p)
        if d>=outer:continue
        # Compression under the fingertips. Keep a trace of clearance at the surface.
        t=min(1,(outer-d)/(outer-inner))
        t=t*t*(3-2*t)
        v.co+=(q+normal*.08-p)*t
    ob.data.update()
settle(right_hand,b.data.objects['Stirring paddle'],1.95,3.95)
def pinch():
    # Find the outer cloth layer along the normal to the back of the hand.
    tree=evaluated_surface(wrap)
    for v in left_hand.data.vertices:
        p=left_hand.matrix_world@v.co
        if p.x<590 or p.y>-116:continue
        q=tree.ray_cast(Vector((p.x,-250,p.z)),Vector((0,1,0)))[0]
        if q and -146<q.y<-104:
            v.co.y-=max(0,p.y-q.y+.4)
    left_hand.data.update()
pinch()
settle(left_hand,wrap,1.25,3.2)
# Raise the pad of the thumb to the bound edge.
def pad():
    tree=evaluated_surface(b.data.objects['Selvedge'])
    for v in left_hand.data.vertices:
        p=left_hand.matrix_world@v.co
        if p.y<-111:continue
        q,n,_,d=tree.find_nearest(p)
        if d<10:
            t=min(1,(10-d)/6)*min(1,(p.y+111)/3)
            v.co+=(q+n*.18-p)*t*t*(3-2*t)
    left_hand.data.update()
pad()
def inside():
    tree=evaluated_surface(wrap)
    for v in left_hand.data.vertices:
        p=left_hand.matrix_world@v.co
        if p.x<593 or p.y<-115:continue
        q=tree.ray_cast(Vector((p.x,-80,p.z)),Vector((0,-1,0)))[0]
        if q and q.y>-118:v.co.y+=max(0,q.y+.44-p.y)
    left_hand.data.update()
inside()
def placket():
    tree=evaluated_surface(b.data.objects['Cotton jacket'])
    def at(v,y):
        return tree.ray_cast(P(440,v,y),Vector((1,0,0)))[0]
    pts=[at(v,-64+2*sin(v/30)) for v in range(252,579,6)]
    tube('Jacket • overlap',pts,2.6,trim,2)
    tube('Jacket • topstitch',[p+Vector((0,-6,0)) for p in pts],.85,fold)
    for v in (265,315,365,415,465,515,565):
        p=at(v,-55)+Vector((-2,0,0))
        ell('Jacket • cloth button',p,(3.2,4.9,4.9),trim)
        tube('Jacket • tab',[p+Vector((0,y,z)) for y,z in [(0,0),(-9,.5),(-19,2),(-25,3)]],[1,2,2,1],fold)
parent=body
placket()
parent=None
