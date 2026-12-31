"""Package the 003 acting test and inspect decoded frames in presentation order."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageChops,ImageStat
import json,subprocess

root=Path(__file__).resolve().parents[1]/'shots/003'
take=root/'playblasts/take-01'
png=take/'frames'
movie=take/'DateChestnut-003-2s.mp4'
for frame in range(1,49):
    with Image.open(png/f'{frame:04}.png') as still:
        assert still.size==(960,540)
        still.verify()
subprocess.run(['ffmpeg','-loglevel','error','-y','-framerate','24','-start_number','1',
    '-i',str(png/'%04d.png'),'-frames:v','48','-an','-c:v','libx264','-crf','15',
    '-preset','medium','-vf','scale=out_color_matrix=bt709,format=yuv420p',
    '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
    '-movflags','+faststart',str(movie)],check=True)
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams',
    '-show_entries','frame=best_effort_timestamp_time','-of','json',str(movie)]))
v=info['streams'][0]
assert v['avg_frame_rate']=='24/1' and float(v['duration'])==2 and len(info['frames'])==48
assert all(abs(float(f['best_effort_timestamp_time'])-i/24)<.00001 for i,f in enumerate(info['frames']))
print('Verified',movie.name,v['width'],v['height'],v['nb_frames'],v['duration'])

def sheet(tiles,width,cols,filename):
    height=round(width*tiles[0][1].height/tiles[0][1].width)
    canvas=Image.new('RGB',(width*cols,(height+20)*((len(tiles)+cols-1)//cols)),'#171724')
    pen=ImageDraw.Draw(canvas)
    for i,(label,image) in enumerate(tiles):
        x,y=i%cols*width,i//cols*(height+20)
        canvas.paste(image.resize((width,height),Image.Resampling.LANCZOS),(x,y+20))
        pen.text((x+6,y+3),label,fill='#f9e6ce')
    canvas.save(take/filename,quality=95)

# Decode at the presentation rate and retain the whole action for visual checks.
frames=[]
with subprocess.Popen(['ffmpeg','-loglevel','error','-re','-i',str(movie),
    '-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE) as player:
    for i in range(48):
        frames.append(Image.frombytes('RGB',(960,540),player.stdout.read(960*540*3)))
    assert not player.stdout.read(1) and player.wait()==0
def changes(box):
    crops=[im.crop(box).convert('L') for im in frames]
    diffs=[ImageStat.Stat(ImageChops.difference(a,c)).mean[0] for a,c in zip(crops,crops[1:])]
    print(box,'mean and peak frame change',round(sum(diffs)/47,3),round(max(diffs),3),'at',diffs.index(max(diffs))+2)
changes((0,310,196,540))
changes((350,308,579,468))
changes((260,288,378,416))
changes((494,80,690,246))
sheet([(f'Frame {i}',frames[i-1]) for i in (1,7,13,19,22,24,29,33,37,41,45,48)],384,3,'beats.jpg')
sheet([(str(i+1),im.crop((340,297,632,467))) for i,im in enumerate(frames)],221,6,'contact.jpg')
if (root/'refs/shot.jpg').exists():
    board=Image.open(root/'refs/shot.jpg').convert('L').resize((320,180))
    sheet([('Panel 003',board)]+[(str(f),frames[f-1].convert('L')) for f in (1,19,22,37,48)],320,2,'values.jpg')
