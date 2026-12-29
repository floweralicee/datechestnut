"""Original dry pigment group, with bristle direction in local coordinates."""
def color(h):
    return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
def node(t,kind,x,y,name=''):
    n=t.nodes.new(kind)
    n.location=x,y
    if name:n.label=name
    return n
def link(t,a,i,b,j):t.links.new(a.outputs[i],b.inputs[j])
def mathnode(t,op,x,y,a,c):
    u=node(t,'ShaderNodeMath',x,y)
    u.operation=op
    for i,val in enumerate((a,c)):
        if isinstance(val,(float,int)):u.inputs[i].default_value=val
        else:link(t,val,0,u,i)
    return u
def field():
    g=b.data.node_groups.new('003  •  Scumble and broken normals','ShaderNodeTree')
    for name,typ in [('Grain','Vector'),('Load','Float'),('Tilt','Float')]:
        g.interface.new_socket(name=name,in_out='INPUT',socket_type='NodeSocket'+typ)
    for name,typ in [('Value','Float'),('Normal','Vector')]:
        g.interface.new_socket(name=name,in_out='OUTPUT',socket_type='NodeSocket'+typ)
    a=node(g,'NodeGroupInput',-1100,0)
    o=node(g,'NodeGroupOutput',1050,0)
    uv=node(g,'ShaderNodeTexCoord',-1100,310)
    v=node(g,'ShaderNodeVectorMath',-870,380,'Stroke direction')
    v.operation='MULTIPLY'
    link(g,uv,'Object',v,0)
    link(g,a,0,v,1)
    d=node(g,'ShaderNodeTexVoronoi',-650,440,'Broken planes')
    d.inputs['Scale'].default_value=1
    link(g,v,0,d,0)
    grey=node(g,'ShaderNodeRGBToBW',-440,450)
    link(g,d,'Color',grey,0)
    def noise(vec,idx,x,y,scale):
        n=node(g,'ShaderNodeTexNoise',x,y)
        n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=2
        link(g,vec,idx,n,0)
        return n
    wash=noise(v,0,-645,-10,.52)
    grain=noise(uv,'Object',-640,-430,.91)
    sc=mathnode(g,'MULTIPLY',-410,100,wash,2.3)
    tooth=mathnode(g,'MULTIPLY',-410,-180,grain,1.85)
    tot=mathnode(g,'ADD',-200,230,grey,sc)
    tot=mathnode(g,'ADD',0,230,tot,tooth)
    tot=mathnode(g,'SUBTRACT',185,230,tot,2.575)
    tot=mathnode(g,'MULTIPLY',365,230,tot,1)
    link(g,a,1,tot,1)
    tot=mathnode(g,'ADD',545,230,tot,1)
    link(g,tot,0,o,0)
    nor=node(g,'ShaderNodeNewGeometry',-180,-440)
    n=node(g,'ShaderNodeVectorMath',-150,-100)
    n.operation='SUBTRACT'
    n.inputs[1].default_value=(.5,)*3
    link(g,d,'Color',n,0)
    t=node(g,'ShaderNodeVectorMath',80,-100)
    t.operation='SCALE'
    link(g,n,0,t,0)
    link(g,a,2,t,'Scale')
    add=node(g,'ShaderNodeVectorMath',315,-100)
    add.operation='ADD'
    link(g,nor,'Normal',add,0)
    link(g,t,0,add,1)
    norm=node(g,'ShaderNodeVectorMath',545,-100)
    norm.operation='NORMALIZE'
    link(g,add,0,norm,0)
    link(g,norm,0,o,1)
    return g
pig=field()
# Local bristle frequency, pigment contrast, normal rotation, luminous base, diffuse response.
styles={
'earth':((.08,.14,.23),.53,.27,.18,1),
'wood':((.027,.32,.44),.60,.22,.14,.95),
'post':((.31,.30,.045),.60,.23,.19,.96),
'wool':((.13,.20,.085),.42,.24,.26,1),
'skin':((.19,.16,.20),.165,.085,.26,.83),
'hair':((.22,.23,.055),.44,.16,.21,.72),
'enamel':((.12,.16,.09),.31,.13,.18,1),
'iron':((.09,.18,.24),.45,.26,.13,.92),
'milk':((.09,.17,.23),.34,.11,.24,.82),
'pane':((.061,.16,.084),.155,.08,1,0),
'line':((.17,.17,.2),.21,.12,.65,.65),
'lit':((.17,.17,.2),.26,.1,1,.35)}
def bitmap(t,id,x,y):
    img=node(t,'ShaderNodeTexImage',x,y,id)
    img.image=b.data.images.load(str(out/'maps'/(id+'.png')),check_existing=True)
    img.image.colorspace_settings.name='Non-Color'
    if not img.image.packed_file:img.image.pack()
    return img
def mat(code):
    if ':' in code:style,h=code.split(':')
    else:style,h='earth',code
    if (m:=b.data.materials.get(code)):return m
    grain,load,tilt,em,diff=styles[style]
    m=b.data.materials.new(code)
    m.use_nodes=True
    m.diffuse_color=color(h)
    t=m.node_tree
    t.nodes.clear()
    g=node(t,'ShaderNodeGroup',-500,0)
    g.node_tree=pig
    for i,v in enumerate((grain,load,tilt)):g.inputs[i].default_value=v
    g.inputs[1].default_value=load*.74
    shade=node(t,'ShaderNodeVectorMath',-250,180,'Pigment')
    shade.operation='SCALE'
    shade.inputs[0].default_value=color(h)[:3]
    # Local dry strokes on each principal plane, never screen-space.
    coords=node(t,'ShaderNodeTexCoord',-1650,550)
    scale=node(t,'ShaderNodeVectorMath',-1410,550)
    scale.operation='SCALE'
    scale.inputs['Scale'].default_value=1/345
    link(t,coords,'Object',scale,0)
    grainmap=bitmap(t,'fibres' if style in ('wood','hair','post') else 'marks',-1160,550)
    grainmap.projection='BOX'
    grainmap.projection_blend=.35
    link(t,scale,0,grainmap,'Vector')
    mod=mathnode(t,'SUBTRACT',-860,550,grainmap,.5)
    mod=mathnode(t,'MULTIPLY',-650,550,mod,load*1.05)
    gain=mathnode(t,'ADD',-440,550,g,mod)
    gain=mathnode(t,'MAXIMUM',-215,550,gain,.21)
    link(t,gain,0,shade,'Scale')
    base=node(t,'ShaderNodeBsdfPrincipled',0,100)
    base.inputs['Specular IOR Level'].default_value=.06 if style in ('enamel','iron') else .009
    base.inputs['Roughness'].default_value=.73
    base.inputs['Emission Strength'].default_value=em
    link(t,shade,0,base,'Emission Color')
    link(t,g,1,base,'Normal')
    if diff:
        link(t,shade,0,base,'Base Color')
    else:
        base.inputs['Base Color'].default_value=(0,0,0,1)
    out=node(t,'ShaderNodeOutputMaterial',355,100)
    link(t,base,0,out,0)
    return m
