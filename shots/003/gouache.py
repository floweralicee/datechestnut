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
    return m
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
