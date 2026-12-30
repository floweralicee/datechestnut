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
    wisps.inputs['Scale'].default_value=3.2 if levels[0][2]>100 else 6.3
    wisps.inputs['Distortion'].default_value=.36
    wisps.inputs['Detail'].default_value=2
    eddy=mathnode(t,'SUBTRACT',-413,-60,wisps,.24)
    mod=mathnode(t,'MULTIPLY',-255,-65,eddy,1.85*amp)
    mod.use_clamp=True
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
# A luminous wedge just inside the window. Leave the far wall in shadow.
vapor('Winter spill','c3ccf2',.65,[(415,42,201,46,0),(422,100,201,123,.35),
    (356,191,201,180,.48),(293,245,201,191,.42),(240,292,201,201,.26),(125,401,201,241,0)])
vapor('Right jamb','bac9ff',.17,[(802,-56,163,150,0),(809,69,163,141,.61),
    (804,253,163,153,.57),(764,386,163,218,.32),(735,501,163,230,0)])
vapor('Sill reflection','b5c4ef',.77,[(740,4,180,240,0),(661,142,180,414,.19),
    (535,276,180,407,.49),(425,355,180,354,.5),(335,432,179,248,0)])
vapor('Glancing ray','dee4ff',.43,[(411,66,173,36,0),(368,115,173,56,.62),
    (291,187,173,70,.3),(218,254,173,79,.1),(178,287,173,83,0)])
# The mouth is elliptical in camera. Keep steam behind the front lip.
vapor('Rice mist','ffdfcf',.86,[(389,466,-47,94,0),(390,456,-49,160,.58),
    (391,444,-51,181,.81),(389,430,-52,149,.57),(411,413,-52,154,.22),(372,383,-50,167,0)])
vapor('Condensation','dbe0ff',.58,[(378,455,9,131,0),(378,432,6,146,.63),
    (407,409,3,121,.46),(380,394,0,144,.31),(357,356,0,163,.32),
    (342,332,0,146,.24),(345,287,0,119,.28),(271,234,0,138,0)])
def plume(name,y,amp,path,h='eef0ff'):
    vapor(name,h,amp,[(x,v,y+5*sin(v*.09),r,f) for x,v,r,f in path])
plume('Updraught',-18,.43,[(365,452,24,0),(371,440,40,.45),(357,425,32,.47),
    (375,406,42,.56),(406,389,48,.63),(402,379,30,.56),(367,363,22,.64),
    (331,342,42,.59),(330,326,52,.39),(373,316,51,.24),(347,297,52,.23),
    (297,283,42,.17),(302,247,73,0)])
plume('Dissolving crest',-34,.39,[(394,450,37,0),(382,424,27,.45),
    (410,402,34,.46),(422,383,30,.33),(393,365,34,.45),(364,355,34,.41),
    (360,349,14,.33),(383,332,23,.16),(371,316,24,0)])
plume('Trailing curl',-42,.4,[(349,458,10,0),(352,443,14,.43),(371,422,13,.48),
    (356,406,15,.24),(342,399,18,.25),(355,383,24,.26),(355,376,23,.22),
    (306,348,35,.22),(299,328,44,.09),(318,310,38,0)])
plume('Far curl',38,.59,[(425,450,38,0),(449,423,47,.33),(425,402,49,.48),
    (411,383,30,.39),(440,350,45,.43),(487,328,53,.22),(491,305,67,.18),(462,271,62,0)])
# Veils on the light side of the eddies. These are wisps of water vapor.
plume('Rising veil',-62,.39,[(402,455,26,0),(391,441,28,.37),(417,423,30,.52),
    (405,405,16,.51),(397,399,11,.48),(404,389,10,.48),(413,377,14,.53),
    (408,366,28,.41),(373,343,37,.26),(393,315,44,.2),(455,284,62,0)])
plume('Low eddy',-22,.36,[(340,448,13,0),(328,434,10,.61),(342,424,16,.47),
    (352,416,18,.44),(351,407,17,.27),(301,385,28,.18),(318,362,40,0)])
plume('Returning eddy',-8,.32,[(377,414,20,0),(362,402,21,.42),(381,385,33,.47),
    (365,363,27,.48),(335,361,29,.56),(318,349,26,.58),(325,337,30,.41),
    (345,329,34,.25),(368,316,30,.13),(357,300,42,0)])
vapor('Oblique skylight','b7c3ee',.63,[(609,137,123,117,0),(491,257,123,131,.43),
    (387,348,123,155,.42),(236,458,123,147,0)])
def finish():
    s.view_layers[0].use_pass_z=True
    t=b.data.node_groups.new('003  •  Indigo print','CompositorNodeTree')
    t.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    s.compositing_node_group=t
    layer=node(t,'CompositorNodeRLayers',-870,200,'Film negative')
    kw=node(t,'CompositorNodeKuwahara',-540,200,'Soften distant type')
    unit=s.render.resolution_percentage/50
    kw.inputs['Size'].default_value=3.6*unit
    kw.inputs['Uniformity'].default_value=6
    kw.inputs['Sharpness'].default_value=.78
    link(t,layer,'Image',kw,'Image')
    depth=node(t,'ShaderNodeMapRange',-550,500,'Protect profile and fingers')
    depth.inputs[1].default_value=1530
    depth.inputs[2].default_value=1850
    depth.inputs[3].default_value=.18
    depth.inputs[4].default_value=.58
    link(t,layer,'Depth',depth,0)
    mix=node(t,'ShaderNodeMix',-255,230,'Near and far')
    mix.data_type='RGBA'
    link(t,depth,0,mix,0)
    link(t,layer,0,mix,6)
    link(t,kw,0,mix,7)
    fig=node(t,'CompositorNodeKuwahara',-480,0,'Hair and fabric')
    fig.inputs['Size'].default_value=1.35*unit
    fig.inputs['Uniformity'].default_value=16
    fig.inputs['Sharpness'].default_value=.8
    link(t,layer,0,fig,'Image')
    keep=node(t,'ShaderNodeMix',0,220,'Figure • hold the small shapes')
    keep.data_type='RGBA'
    link(t,layer,'Figure',keep,0)
    link(t,mix,2,keep,6)
    link(t,fig,0,keep,7)
    glow=node(t,'CompositorNodeGlare',230,230,'Paper halation')
    glow.inputs['Type'].default_value='Fog Glow'
    glow.inputs['Strength'].default_value=.16
    glow.inputs['Threshold'].default_value=.48
    glow.inputs['Size'].default_value=.68
    link(t,keep,2,glow,'Image')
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
    fall.inputs[4].default_value=.65
    link(t,sep,'Value',fall,0)
    vig=node(t,'ShaderNodeMix',460,200,'Cobalt shadows')
    vig.data_type='RGBA'
    vig.blend_type='MULTIPLY'
    link(t,glow,0,vig,6)
    vig.inputs[7].default_value=(.17,.31,.63,1)
    link(t,fall,0,vig,0)
    link(t,vig,2,node(t,'NodeGroupOutput',695,200),0)
if os.getenv('PASS')!='clay':finish()
