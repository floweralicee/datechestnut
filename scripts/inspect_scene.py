"""Read-only inventory. Run blender -b -Y scene.blend -P scripts/inspect_scene.py."""
import bpy as b, collections
for s in b.data.scenes:
    print('SCENE',s.name,s.render.engine,s.cycles.samples,s.cycles.use_denoising,s.cycles.adaptive_threshold,s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure, s.camera, s.compositing_node_group)
    print('LAYERS',[(l.name,l.use_pass_z,[a.name for a in l.aovs]) for l in s.view_layers])
    print('TYPES',collections.Counter(o.type for o in s.objects))
    for o in s.objects:
        if o.type=='LIGHT':print('LIGHT',o.name,o.data.type,round(o.data.energy,2),tuple(round(c,2) for c in o.data.color),o.hide_render)
print('ACTIVE',b.context.scene.name)
print('MODS',collections.Counter(m.node_group.name for o in b.data.objects for m in o.modifiers if m.type=='NODES' and m.node_group))
print('IMAGES',[(i.name,i.size[:],bool(i.packed_file)) for i in b.data.images if i.users])
for t in list(b.data.node_groups)+[m.node_tree for m in b.data.materials if m.node_tree]:
    print('TREE',t.name,t.type,t.users,collections.Counter(n.type if not getattr(n,'node_tree',None) else n.node_tree.name for n in t.nodes))
    for n in t.nodes:
        if n.type in ('GROUP','KUWAHARA','TEX_IMAGE','TEX_COORD','NORMAL_MAP','ATTRIBUTE','UVMAP','TEX_NOISE','R_LAYERS','SET_MATERIAL'):
            print('   ',n.name,n.label,getattr(n,'layer',''),getattr(n,'variation',''),getattr(n,'attribute_name',''),getattr(n,'image',''),[(i.name,i.default_value) for i in n.inputs if not i.is_linked and isinstance(getattr(i,'default_value',None),(int,float,str))],[(o.name,l.to_node.name,l.to_socket.name) for o in n.outputs for l in o.links])
