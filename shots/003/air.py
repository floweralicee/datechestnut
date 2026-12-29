"""Soft cross sections for local convection, plus a depth-biased finish."""
group('03c  |   Steam')
def vapor(n,h,amp,levels):
    m=b.data.materials.new(n)
    m.use_nodes=True
    t=m.node_tree
    t.nodes.clear()
    dens=node(t,'ShaderNodeAttribute',-670,190)
    dens.attribute_name='Density'
    tex=node(t,'ShaderNodeTexCoord',-850,-110)
    wisps=node(t,'ShaderNodeTexNoise',-610,-75)
    link(t,tex,'Generated',wisps,0)
    wisps.inputs['Scale'].default_value=4.6
    wisps.inputs['Detail'].default_value=2
    mod=mathnode(t,'MULTIPLY',-370,-65,wisps,amp)
    val=mathnode(t,'MULTIPLY',-160,165,mod,1)
    link(t,dens,'Fac',val,1)
    a=node(t,'ShaderNodeBsdfTransparent',-180,-50)
    c=node(t,'ShaderNodeEmission',-180,-220)
    c.inputs[0].default_value=color(h)
    mix=node(t,'ShaderNodeMixShader',70,100)
    for j,x in enumerate((val,a,c)):link(t,x,0,mix,j)
    link(t,mix,0,node(t,'ShaderNodeOutputMaterial',350,100),0)
    vs,fs,weights=[],[],[]
    for j,(x,v,y,r,f) in enumerate(levels):
        for i in range(13):
            u=i/6-1
            vs.append(P(x+u*r,v,y+8*u*u))
            weights.append(f*(1-u*u)**3)
            z=len(vs)-1
            if i*j:fs.append((z-14,z-13,z,z-1))
    o=mesh(n,vs,fs,m,2)
    d=o.data.attributes.new('Density','FLOAT','POINT')
    d.data.foreach_set('value',weights)
    o.visible_shadow=o.visible_diffuse=False
vapor('Ember haze','ffa65e',.55,[(397,443,-44,85,0),(391,425,-49,117,.68),(376,410,-48,99,.5),(395,393,-48,91,.39),(376,362,-48,76,.15),(354,326,-48,66,0)])
vapor('Long breath','ffd6b4',.31,[(371,434,2,26,0),(378,414,2,38,.48),(370,392,2,24,.55),(363,381,2,17,.56),(357,366,2,17,.45),(366,352,2,21,.44),(392,336,2,29,.3),(360,312,2,27,.27),(321,294,2,31,.18),(318,282,2,48,0)])
vapor('Curl','f9cda2',.19,[(421,435,22,31,0),(432,411,22,23,.41),(413,389,22,17,.67),(391,374,22,9,.54),(399,357,22,10,.55),(434,345,22,27,.24),(436,315,22,39,.11),(389,298,22,27,0)])
vapor('Cold air','aebce7',.12,[(510,427,120,285,0),(519,360,120,335,.43),(545,272,120,302,.62),(595,164,120,352,.23),(586,50,120,240,0)])
vapor('Hearth glow','ff9846',.24,[(427,475,-52,172,0),(403,441,-63,183,.42),(402,388,-52,126,.34),(420,350,-58,156,.16),(422,293,-52,106,0)])
def finish():
    s.view_layers[0].use_pass_z=True
    t=b.data.node_groups.new('003  •  Indigo print','CompositorNodeTree')
    t.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    s.compositing_node_group=t
    layer=node(t,'CompositorNodeRLayers',-870,200,'Film negative')
    kw=node(t,'CompositorNodeKuwahara',-540,200,'Soften distant type')
    kw.inputs['Size'].default_value=2.65*s.render.resolution_percentage/50
    link(t,layer,'Image',kw,'Image')
    depth=node(t,'ShaderNodeMapRange',-550,500,'Protect profile and fingers')
    depth.inputs[1].default_value=1530
    depth.inputs[2].default_value=1850
    depth.inputs[3].default_value=.045
    depth.inputs[4].default_value=.29
    link(t,layer,'Depth',depth,0)
    mix=node(t,'ShaderNodeMix',-255,230,'Near and far')
    mix.data_type='RGBA'
    link(t,depth,0,mix,0)
    link(t,layer,0,mix,6)
    link(t,kw,0,mix,7)
    glow=node(t,'CompositorNodeGlare',-25,230,'Warm halation')
    glow.inputs['Type'].default_value='Fog Glow'
    glow.inputs['Strength'].default_value=.17
    glow.inputs['Threshold'].default_value=.32
    glow.inputs['Size'].default_value=.68
    link(t,mix,2,glow,'Image')
    xy=node(t,'CompositorNodeImageCoordinates',-545,-205)
    link(t,layer,0,xy,0)
    sep=node(t,'ShaderNodeVectorMath',-330,-170)
    sep.operation='DISTANCE'
    link(t,xy,'Normalized',sep,0)
    sep.inputs[1].default_value=(.53,.48,0)
    fall=node(t,'ShaderNodeMapRange',-80,-170,'Corner wash')
    fall.inputs[1].default_value=.13
    fall.inputs[2].default_value=.72
    fall.inputs[3].default_value=.07
    fall.inputs[4].default_value=.88
    link(t,sep,'Value',fall,0)
    vig=node(t,'ShaderNodeMix',215,200,'Cobalt shadows')
    vig.data_type='RGBA'
    vig.blend_type='MULTIPLY'
    link(t,glow,0,vig,6)
    vig.inputs[7].default_value=(.17,.31,.63,1)
    link(t,fall,0,vig,0)
    link(t,vig,2,node(t,'NodeGroupOutput',495,200),0)
if os.getenv('PASS')!='clay':finish()
