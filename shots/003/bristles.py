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
sweep(locks,[(503,143),(518,117),(540,94),(572,78)],'b27851 f1ae69 ce8750 633737',9,2,.91,1.1,.64)
sweep(locks,[(536,98),(570,78),(590,73),(611,77),(631,90),(643,110),(656,143),(669,159),(686,165),(697,157)],'a7bfe1 889cc6 7d80a6 6579a0 c1c5de',15,3.1,.80,1.3,.55)
sweep(locks,[(623,205),(643,204),(668,192),(689,174)],'262130 271d25 322531 503539',14,1.5,.77,1.4,.74)
sweep('Mother |',[(533,165),(537,170),(541,183),(540,195),(537,202)],'fca65e ffb973 f79a52',5.3,1.65,.95,.28,.58)
sweep('Mother |',[(561,222),(581,233),(594,227)],'f49b5e ffb973 f79a52',4.6,1.3,.91,.24,.58)
sweep(('Shawl','Bound hem','Cotton jacket'),[(657,217),(679,224),(704,255),(725,301),(734,351),(748,396),(762,433)],'727695 5b5b82 475580 969bc1',15,2.9,.48,1.24,.79)
sweep(('Shawl','Selvedge','Cotton jacket'),[(620,235),(603,260),(598,300),(590,329)],'b5593b f79554 f4ac75',13,2.7,.7,1,.89)
sweep(('Near sleeve','Turned cuff','Far sleeve','Right cuff'),[(498,349),(520,348),(534,348),(550,348)],'eeaf7b 8987a1 97634e',14,2.4,.68,1,.85)
sweep(('Dried chilli',),[(182,0),(187,92),(183,178),(180,239)],'602738 492336',9,3.2,.56,1,1.2)
for x,v,u in [(70,308,155),(90,265,131),(184,396,253),(335,411,491),(287,478,408)]:
    sweep(('Vacuum','Rolled edge','Cup lid','Enamel','Cast iron','Lid • plank'),[(x,v),(u,v-10)],'ab866c 7b7086 f5ad6b' if x>255 else '968699 746881 a28e8b',8,1.8,.76,1,.8)
for x in [369,809]:
    sweep(('Jamb','Jamb rub'),[(x,38),(x,282)],'3f3b4f 504457 282233 62586e',16,3,.6,2,1.27)
for y in [36,279]:
    sweep(('Rail','Sill'),[(366,y),(810,y)],'3e3849 312b3b 656378',23,3,.54,1.73,1.7)
# Soft variation across the broad planes, direction follows the cut and fall of the cloth.
for target,region,pal,n,angle,extent,width,amount in [
    (('Peony','Leaf','Pollen'),(71,345,156,454),'a9564a f4aa79 723b48 fcd496',230,-.8,7,1.9,.35),
    ('Dried chilli',(170,0,248,270),'842a27 321c28 b94c32',270,1.35,14,1.75,.38),
    (locks,(510,85,653,153),'261c21 513238 37252d 453847',270,.83,30,4,.32),
    (locks,(612,159,687,194),'342729 251c29 543832 452b26',130,.17,27,1.6,.54),
    ('Shawl',(585,220,754,443),'682e31 632a30 401e2a 7f4037 82352f',780,1.15,15,3.3,.26),
    ('Pasted',(42,15,937,414),'604548 796054 41405f 54495a 403547',2100,1.57,40,7,.19),
    (('Clay stove','Back worktop','Left ledge'),(1,395,945,540),'312433 524052 674038 432c33',1300,-.18,24,6,.26),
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
