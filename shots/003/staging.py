"""Arrange the physical set against the board after binding surface marks.
The scene builder has no dependency on private reference images."""
def place_set():
    def place(ob,pivot,dest,scale=(1,1,1)):
        ob.matrix_world=Matrix.Translation(dest)@Matrix.Diagonal((*scale,1))@Matrix.Translation(-Vector(pivot))@ob.matrix_world
    b.context.view_layer.update()
    for o in list(s.objects):
        if o.type!='MESH' or o.parent:continue
        n=o.name
        # Match the sill height and narrow the negative space above the mother's crown.
        if n.startswith(('Winter paper','Jamb','Rail','Sill','Mortise','Old fretwork','Lattice','Crosspiece')):
            place(o,P(588,279,230),P(593,280,230),(.98,1,.89))
        elif n.startswith(('Dried chilli','Stalk','Raffia')):
            place(o,P(211,0,165),P(219,0,165),(.82,1,1.16))
        elif n.startswith(('Vacuum flask','Rolled edge','Bail','Peony','Pollen','Leaf')) or n=='Occlusion':
            place(o,(111,-90,0),(127,-284,-19),(1.01,1,1.32))
        elif n.startswith(('Cup lid','Enamel mug','Cobalt rim','Chipped glaze','Handle')) or n=='Occlusion.001':
            place(o,(220,-84,0),(236,-128,-19),(1.10,1.1,1.14))
        elif n.startswith(('Chopstick','Bamboo jar')) or n=='Occlusion.003':
            place(o,(298,142,0),(404,198,-19),(.79,.81,.84))
        elif n in ('Stoneware','Occlusion.002'):
            place(o,(358,166,0),(341,139,-19),(1,.98,.89))
        elif n.startswith(('Mantou','Stoneware.001','Occlusion.004')):
            # Keep the spare serving bowl in the set, outside 003's frame.
            o.location.x+=248
            o.location.z-=19
        elif n.startswith(('Lid •','Bridge handle','Occlusion.005')):
            place(o,(437,-339,0),(451,-278,-19),(.91,.75,.95))
        elif n.startswith(('Recess •','Cast iron','Millet','Socket •')):
            place(o,(421,1,0),(392,1,-19),(1.01,.74,.91))
        elif n.startswith('Left ledge'):
            place(o,(112,-106,0),(112,-165,-19),(1,1.7,1))
        elif n.startswith(('Back worktop','Counter apron','Mud brick','Clay stove')):
            o.location.z-=19
        elif n.startswith(('Ember haze','Long breath','Curl','Hearth glow')):
            o.location+=Vector((-29,0,-19))
    b.context.view_layer.update()
place_set()
