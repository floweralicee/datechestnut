"""Plant dry marks at sampled silhouette changes. Every bundle has a mesh parent."""
random.seed(174)
clouds=defaultdict(lambda:([],[],[]))
def stamp(o,p,dx,dy,width,h,alpha):
    vs,fs,cs=clouds[o]
    n=len(vs)
    v=Vector((dx,0,-dy/C))
    w=Vector((-dy,0,-dx/C)).normalized()*width*.5
    rgb=color(h)
    for a in (-.56,-.42,.06,.39,.54):
        for sign in (1,-1):
            k=R(.3,.84) if abs(a)>.5 else R(.76,1.16)
            vs.append(p+v*(a+R(-.055,.055))+sign*w*k)
            cs.extend((*rgb[:3],alpha*(.19 if abs(a)>.5 else R(.6,1))))
    for i in range(n,n+8,2):fs.append((i,i+1,i+3,i+2))
def pick(x,y):
    p,normal,f,_=surface.ray_cast(P(x,y)-860*ray,ray)
    if p is None:return None,None
    return owners[f],p
def sweep(target,points,palette,length,thick,opacity,spread,step=.95):
    # Snap guides to the boundary in the cage's rest pose, then roughen the silhouette.
    swatches=palette.split()
    for (x,y),(u,v) in zip(points,points[1:]):
        d=math.hypot(u-x,v-y)
        dx,dy=(u-x)/d,(v-y)/d
        for j in range(max(1,int(d/step))):
            a=R(-.3,.3)+j*step
            base=x+a*dx,y+a*dy
            old=None
            for k in range(-11,13):
                hit,p=pick(base[0]-dy*k,base[1]+dx*k)
                if hit and hit.name.startswith(target):
                    if old is None or old[0] is None:
                        old=(hit,p)
                        if k!=-11:break
                    else:old=(hit,p)
                elif old:break
            if not old:continue
            o,p=old
            p-=ray*R(.46,2.6)
            p+=Vector((-dy,0,-dx/C))*R(-spread,spread)
            l=R(.2,1.12)*length
            stamp(o,p,l*(dx+R(-.09,.09)),l*(dy+R(-.09,.09)),R(.24,thick),random.choice(swatches),R(.36,1)*opacity)
sweep(locks,[(502,153),(518,132),(540,116),(570,99)],'ced8ff dfe3ff 9daacc aab1d3',9,2,.91,1.1,.64)
sweep(locks,[(537,116),(572,94),(590,88),(607,95),(622,110),(633,128),(644,153),(654,164),(667,171),(680,163)],'a7bfe1 889cc6 7d80a6 6579a0 c1c5de',15,3.1,.80,1.3,.55)
sweep(locks,[(623,205),(643,204),(668,192),(689,174)],'262130 271d25 322531 503539',14,1.5,.77,1.4,.74)
sweep('Mother |',[(539,206),(540,214),(540,220)],'f4ccc1 c59e9d e1b8ae',5.3,1.65,.95,.28,.58)
sweep('Mother |',[(564,233),(581,244),(594,237)],'dda195 e6aea1 bd8581',4.6,1.3,.91,.24,.58)
sweep(('Shawl','Bound hem','Cotton jacket'),[(657,217),(679,224),(704,255),(725,301),(734,351),(748,396),(762,433)],'727695 5b5b82 475580 969bc1',12,2.4,.37,.94,.79)
sweep(('Shawl','Selvedge','Cotton jacket'),[(620,235),(603,260),(598,300),(590,329)],'bb9aa8 f6d8dd ebced6',8,1.32,.6,.36,.69)
sweep(('Near sleeve','Turned cuff','Far sleeve','Right cuff'),[(494,361),(514,362),(541,363),(557,361)],'dadbff b8c2ee 919ccc',14,2.4,.68,1,.85)
sweep(('Dried chilli',),[(182,0),(187,92),(183,178),(180,239)],'602738 492336',9,3.2,.56,1,1.2)
for x,v,u in [(70,308,155),(90,265,131),(184,396,253),(335,411,491),(287,478,408)]:
    sweep(('Vacuum','Rolled edge','Cup lid','Enamel','Cast iron','Lid • plank'),[(x,v),(u,v-10)],'837986 76788b bba69e' if x>255 else '968699 746881 a28e8b',8,1.8,.76,1,.8)
for x in [369,809]:
    sweep(('Jamb','Jamb rub'),[(x,38),(x,282)],'3f3b4f 504457 282233 62586e',16,3,.6,2,1.27)
for y in [36,279]:
    sweep(('Rail','Sill'),[(366,y),(810,y)],'3e3849 312b3b 656378',23,3,.54,1.73,1.7)
# Silver breaks along the edges facing the window.
sweep(locks,[(508,144),(531,119),(559,101),(584,89),(599,89),(619,105),(635,134),(646,159),(657,171),(680,166)],'fffaff e7edff d7e1ff',7,1.91,1,.35,.37)
sweep(('Shawl','Standing collar','Collar piping'),[(653,203),(673,220),(698,249),(714,277)],'ffe3ef f1cfde ced5ff',8,2.1,.98,.46,.47)
sweep(('Far sleeve','Right cuff'),[(504,360),(533,360),(552,363),(568,356)],'eeeaff c0d3ff b9c4e9',8,1.71,.92,.29,.57)
sweep('R hand',[(452,366),(463,354),(474,357),(491,362),(502,370)],'ffe6ce e3c5b8 f7d4cc',4,1.45,.86,.16,.6)
sweep('L hand',[(572,357),(578,342),(589,336),(599,339)],'ffe4d5 dfa795 f4c3ab',4,1.28,.85,.24,.5)
# Soft variation across the broad planes, direction follows the cut and fall of the cloth.
for target,region,pal,n,angle,extent,width,amount in [
    ('Dried chilli',(170,0,248,270),'842a27 321c28 b94c32',270,1.35,14,1.75,.38),
    (locks,(510,85,653,153),'261c30 393343 242333 453847',270,.83,24,2,.18),
    (locks,(612,159,687,194),'342739 251c29 413844 292438',130,.17,27,1.3,.32),
    ('Shawl',(585,220,754,443),'682e31 632a30 401e2a 7f4037 82352f',720,1.15,15,2,.1),
    ('Pasted',(42,15,937,414),'604548 796054 41405f 54495a 403547',920,1.57,40,7,.075),
    (('Clay stove','Back worktop','Left ledge'),(1,395,945,540),'312439 52455a 685867 432c33',1070,-.18,13,3.8,.1),
    (('Lid • plank','Bridge handle'),(280,463,590,529),'3e2932 654547 80513e 32212d',390,-.53,24,2.3,.25)]:
    for j in range(n):
        x,y=R(region[0],region[2]),R(region[1],region[3])
        o,p=pick(x,y)
        if o and o.name.startswith(target):
            t=angle+R(-.29,.29)
            l=R(2,extent)
            stamp(o,p-ray*R(.5,2.1),cos(t)*l,sin(t)*l,R(.36,width),random.choice(pal.split()),R(.28,1)*amount)
chalk=b.data.materials.new('Dry edge • pigment by stroke')
chalk.use_nodes=True
t=chalk.node_tree
t.nodes.clear()
attr=node(t,'ShaderNodeVertexColor',-500,170)
attr.layer_name='Daub'
lit=node(t,'ShaderNodeEmission',-201,90)
link(t,attr,0,lit,0)
clear=node(t,'ShaderNodeBsdfTransparent',-200,-100)
mix=node(t,'ShaderNodeMixShader',40,150)
link(t,attr,1,mix,0)
link(t,clear,0,mix,1)
link(t,lit,0,mix,2)
link(t,mix,0,node(t,'ShaderNodeOutputMaterial',290,130),0)
for owner,(verts,faces,cs) in clouds.items():
    col=actors[-1] if owner.parent else env_marks
    parent=owner
    o=mesh('Bristle | '+owner.name,verts,faces,chalk,0,smooth=False)
    o.visible_shadow=o.visible_diffuse=False
    c=o.data.color_attributes.new('Daub','FLOAT_COLOR','POINT')
    c.data.foreach_set('color',cs)
parent=None
