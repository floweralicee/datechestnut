"""Export a small, appendable material library from a packed 003 working file.
Run in a disposable Blender process. No film geometry or shot UV maps are written.
"""
import bpy as b
from pathlib import Path
dst=Path(__file__).resolve().parents[1]/'assets/materials'
dst.mkdir(parents=True,exist_ok=True)
path=dst/'Predawn-05.blend'
data=set()
for name in ('003  •  Scumble and broken normals','003  •  Light on the brush edge'):
    group=b.data.node_groups[name]
    group.asset_mark()
    data.add(group)
for title,key in [('Bob','hair'),('Cheek','skin'),('Wrap','wool'),('Enamel','enamel'),
                  ('Iron','iron'),('Window','pane'),('Lid','wood'),('Bamboo','post')]:
    m=next(mat for mat in b.data.materials if mat.name.startswith(key+':') and mat.use_fake_user).copy()
    m.name='Predawn • '+title
    m.asset_mark()
    data.add(m)
b.data.libraries.write(str(path),data,fake_user=True,compress=True)
with b.data.libraries.load(str(path),link=False) as (src,_):
    assert len(src.materials)==8 and len(src.node_groups)==2
    assert sorted(src.images)==['fibres.png','marks.png']
    assert not src.objects and not src.scenes
    print('PAINT LIBRARY',path,src.materials,src.node_groups,src.images)
