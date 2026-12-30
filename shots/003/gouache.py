"""Bind the brush swatches once, before posing. All coordinates travel with geometry."""
import json
boxes=json.loads((out/'maps/washes.json').read_text())
surfaces={
    'Rouge':('Mother |',),
    'Soot':('Bob |','Fringe','Cut fringe','Upswept','Temple'),
    'Wrap':('Shawl |','Selvedge','Bound hem'),
    'Jacket':('Far sleeve','Near sleeve','Turned cuff','Right cuff','Cotton jacket'),
    'Palm':('R hand',),'Gather':('L hand',),
    'Paddle':('Stirring paddle',),
    'Glaze':('Vacuum flask',),
    'Bamboo':('Bamboo jar',),'China':('Enamel mug','Cup lid','Handle'),'Stoneware':('Stoneware',),
    'Ice':('Winter paper',),'Ash':('Clay stove',),'Rice':('Millet congee',),
    'Board':('Lid • plank',)}
b.context.view_layer.update()
def raking_light():
    # Let a sliver of skylight break across upward and window-facing edges.
    g=b.data.node_groups.new('003  •  Light on the brush edge','ShaderNodeTree')
    for name,kind in [('Paint','Color'),('Normal','Vector'),('Strength','Float')]:
        g.interface.new_socket(name=name,in_out='INPUT',socket_type='NodeSocket'+kind)
    g.interface.new_socket(name='Paint',in_out='OUTPUT',socket_type='NodeSocketColor')
    a=node(g,'NodeGroupInput',-920,120)
    geo=node(g,'ShaderNodeNewGeometry',-920,-80)
    def ramp(y,axis,lo,hi):
        dot=node(g,'ShaderNodeVectorMath',-660,y)
        dot.operation='DOT_PRODUCT'
        link(g,a,'Normal',dot,0)
        if axis:dot.inputs[1].default_value=axis
        else:link(g,geo,'Incoming',dot,1)
        fade=node(g,'ShaderNodeMapRange',-420,y)
        fade.clamp=True
        fade.inputs[1].default_value=lo
        fade.inputs[2].default_value=hi
        link(g,dot,'Value',fade,0)
        return fade
    edge=ramp(100,None,.41,.04)
    light=ramp(-240,(-.34,.36,.87),.09,.77)
    strength=mathnode(g,'MULTIPLY',-160,80,edge,light)
    strength=mathnode(g,'MULTIPLY',45,80,strength,1)
    link(g,a,'Strength',strength,1)
    add=node(g,'ShaderNodeMix',260,215,'Pearl')
    add.data_type='RGBA'
    add.blend_type='ADD'
    link(g,strength,0,add,0)
    link(g,a,0,add,6)
    add.inputs[7].default_value=color('dce4ff')
    link(g,add,2,node(g,'NodeGroupOutput',510,185),0)
    return g
edge_group=raking_light()
mask=s.view_layers[0].aovs.add()
mask.name='Figure'
mask.type='VALUE'
def wash(id):
    m=mat({'Rouge':'skin:9e5547','Soot':'hair:2e2229','Wrap':'wool:602736','Jacket':'wool:242742','Gather':'skin:a05a48','Palm':'skin:ae5e4c','Paddle':'post:743628','Glaze':'enamel:712a2f','Ice':'pane:7896be','Ash':'685053','Rice':'milk:a77952','Board':'wood:453036','Stoneware':'enamel:44313a','China':'enamel:a39783','Bamboo':'post:604233'}[id]).copy()
    m.name='Gouache | '+id
    t=m.node_tree
    flat=next(n for n in t.nodes if n.label=='Pigment')
    uv=node(t,'ShaderNodeUVMap',-955,-570,'Bind UV')
    uv.uv_map='Gouache'
    p=bitmap(t,id,-687,-520)
    p.image.colorspace_settings.name='sRGB'
    p.extension='EXTEND'
    link(t,uv,0,p,0)
    if id=='China':
        # The cup lettering uses its original cylindrical UVs.
        printed=bitmap(t,'cup',-1100,-960)
        plate=node(t,'ShaderNodeUVMap',-1470,-960)
        plate.uv_map='Printing plate'
        link(t,plate,0,printed,0)
        ink=mathnode(t,'MULTIPLY',-826,-860,printed,.74)
        ink=mathnode(t,'ADD',-608,-861,ink,.34)
        stamp_col=node(t,'ShaderNodeVectorMath',-375,-635)
        stamp_col.operation='SCALE'
        link(t,p,0,stamp_col,0)
        link(t,ink,0,stamp_col,'Scale')
        link(t,stamp_col,0,flat,0)
    else:link(t,p,0,flat,0)
    base=t.nodes.get('Principled BSDF')
    base.inputs['Emission Strength'].default_value=.86 if id!='Ice' else 1.
    base.inputs['Specular IOR Level'].default_value=0
    matte=node(t,'ShaderNodeVectorMath',-203,-194,'Bounce only')
    matte.operation='SCALE'
    link(t,flat,0,matte,0)
    matte.inputs['Scale'].default_value=.16 if id not in ('Soot','Wrap','Palm','Gather') else .08
    if id!='Ice':link(t,matte,0,base,'Base Color')
    exposure={'Soot':.2,'Wrap':.034,'Jacket':.088,'Palm':.14,'Gather':.12,
              'Rouge':.019,'Paddle':.075,'China':.054,'Glaze':.044,'Bamboo':.024,'Stoneware':.03}
    if id in exposure:
        rim=node(t,'ShaderNodeGroup',0,490)
        rim.node_tree=edge_group
        link(t,flat,0,rim,0)
        link(t,base.inputs['Normal'].links[0].from_node,1,rim,1)
        rim.inputs[2].default_value=exposure[id]
        link(t,rim,0,base,'Emission Color')
    if id in ('Soot','Rouge','Palm','Gather','Paddle','Wrap','Jacket'):
        write=node(t,'ShaderNodeOutputAOV',330,580)
        write.aov_name=mask.name
        write.inputs['Value'].default_value=1
    return m
# Keep editable base swatches even after Blender discards unused materials.
for code in ('hair:211f2d','skin:895854','wool:482330','enamel:876f76',
             'iron:554c59','pane:cad4f1','wood:584342','post:745346'):
    mat(code).use_fake_user=True
paints={id:wash(id) for id in surfaces}
for o in list(s.objects):
    if o.type!='MESH':continue
    for id,targets in surfaces.items():
        if not o.name.startswith(targets):continue
        x,y,w,h=boxes[id]
        uv=[]
        for vert in o.data.vertices:
            p=o.matrix_world@vert.co
            uv.append(((p.x-x)/w,1-(440-C*p.z-.2*p.y-y)/h))
        if id=='China' and not o.data.uv_layers.get('Printing plate'):
            layer=o.data.uv_layers.new(name='Printing plate')
            for l in layer.data:l.uv=(.01,.01)
        layer=o.data.uv_layers.new(name='Gouache')
        for l in o.data.loops:layer.data[l.index].uv=uv[l.vertex_index]
        o.data.materials[0]=paints[id]
        break
