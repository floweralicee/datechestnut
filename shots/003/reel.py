"""Five-second edit. Keep both stills visible before the complete moving reveal."""
from pathlib import Path
import bpy as b
import sys

base=Path(__file__).resolve().parent/'playblasts'
dest=base/'reel'
cards=base/'story/frames'
moving=base/'showcase/frames'
cuts=[('Storyboard',1,36,[cards/'0001.png']),
      ('Concept art',37,36,[cards/'0009.png']),
      ('Clay to paint',73,48,[moving/f'{i:04}.png' for i in range(1,49)])]
if '--verify' not in sys.argv:
    (dest/'frames').mkdir(parents=True,exist_ok=True)
    b.ops.wm.read_factory_settings(use_empty=True)
    scene=b.context.scene
    scene.name='003 • Storyboard to paint'
    scene.frame_start,scene.frame_end=1,120
    r=scene.render
    r.fps,r.fps_base=24,1
    r.resolution_x,r.resolution_y,r.resolution_percentage=960,540,100
    r.use_sequencer=True
    r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGB'
    r.filepath='//frames/'
    scene.view_settings.view_transform='Standard'
    scene.view_settings.look='None'
    editor=scene.sequence_editor_create()
    for label,start,length,paths in cuts:
        assert all(p.is_file() for p in paths),label
        strip=editor.strips.new_image(label,str(paths[0]),1,start)
        for path in paths[1:]:
            strip.elements.append(path.name)
        strip.frame_final_duration=length
        strip.directory=b.path.relpath(str(paths[0].parent)+'/',start=str(dest))
        scene.timeline_markers.new(label,frame=start)
    scene.timeline_markers.new('Control mesh',frame=87)
    scene.timeline_markers.new('Painted shot',frame=104)
    scene.frame_set(1)
    b.ops.wm.save_as_mainfile(filepath=str(dest/'003-reel.blend'),relative_remap=False)
else:
    scene=b.context.scene
    assert (scene.frame_start,scene.frame_end,scene.render.fps,scene.render.fps_base)==(1,120,24,1)
    editor=scene.sequence_editor
    assert len(editor.strips)==3
    for label,start,length,paths in cuts:
        strip=editor.strips[label]
        assert (strip.frame_final_start,strip.frame_final_duration)==(start,length)
        directory=Path(b.path.abspath(strip.directory)).resolve()
        assert [directory/e.filename for e in strip.elements]==paths
        assert all(p.is_file() for p in paths)
        print('Verified',label,start,start+length-1)
