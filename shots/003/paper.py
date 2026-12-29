def printed(code,id,contrast):
    m=mat(code).copy()
    m.name='Ink • '+id
    t=m.node_tree
    n=next(q for q in t.nodes if q.label=='Pigment')
    pic=bitmap(t,id,-1030,-300)
    ink=mathnode(t,'MULTIPLY',-695,-325,pic,contrast)
    value=mathnode(t,'ADD',-490,-318,ink,1-contrast*.9)
    gain=mathnode(t,'MULTIPLY',-290,-288,value,1.)
    link(t,n.inputs['Scale'].links[0].from_node,0,gain,1)
    link(t,gain,0,n,'Scale')
    return m
def texture(o,uv):
    layer=o.data.uv_layers.new(name='Printing plate')
    for l in o.data.loops:layer.data[l.index].uv=uv[l.vertex_index]
rng=random.getstate()
stocks=[printed(c,'press'+str(i),.92) for i,c in enumerate(['766466','a48677','95796d','847582'])]
for row,v in enumerate([450,336,204,80,-52]):
    x=-100+R(-50,40)
    while x<994:
        w=R(141,224)
        h=R(190,260)
        y=278-row*3-R(0,2)
        drift=R(-10,13)
        angle=R(-10,10)
        vs=[]
        uv=[]
        fs=[]
        torn=random.choice([1,1,2,12,18])
        for j in range(7):
            for k in range(7):
                u,a=k/6,j/6
                wear=torn*max(0,1-(u+a)*3.8)
                vs.append(P(x+w*u+drift*a+R(-1,1)+wear,v-h*a+angle*u+R(-1.5,1.5)-wear,y+R(-1,1)-wear*.85))
                uv.append((u,a))
                z=j*7+k
                if j*k:fs.append((z-8,z-7,z,z-1))
        texture(mesh('Pasted broadsheet',vs,fs,random.choice(stocks),0),uv)
        x+=w-R(7,21)
random.setstate(rng)
mug=b.data.objects['Enamel mug']
mug.data.materials[0]=printed('enamel:bbb1a2','cup',.97)
uv=[]
for q in mug.data.vertices:
    x,y,z=q.co+mug.location-Vector((220,-84,0))
    uv.append((max(.002,min(.998,.52+math.atan2(x,-y)/2.42)),max(.001,min(.999,(z-2)/57))))
texture(mug,uv)
