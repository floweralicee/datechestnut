"""Package the 003 acting test and inspect decoded frames in presentation order."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageChops,ImageStat
import json,shutil,subprocess,sys

root=Path(__file__).resolve().parents[1]/'shots/003'
reel=sys.argv[1:]==['--reel']
count=120 if reel else 48
story=sys.argv[1:]==['--story']
showcase=story or sys.argv[1:]==['--showcase']
paint=root/'playblasts/take-02'
if reel:
    take,version=paint.parent/'reel','Storyboard-to-Paint-5s'
elif story:
    take,version,finish=paint.parent/'story','Storyboard-to-Paint',38
elif showcase:
    take,version,finish=paint.parent/'showcase','Breakdown',32
else:
    take,version=paint,'Take02'
png=take/'frames'
movie=take/f'DateChestnut-003-{version}.mp4'
if story:
    # Hold each packed reference for eight frames. Check for a misplaced
    # cut, incorrect scale, or missing art before duplicating either card.
    for f,art in [(1,root/'refs/shot.jpg'),(9,root/'renders/color-study-02/DateChestnut-003-Predawn.png')]:
        image=png/f'{f:04}.png'
        with Image.open(image) as still, Image.open(art) as ref:
            delta=ImageChops.difference(still.convert('RGB'),ref.convert('RGB').resize((960,540)))
            assert max(ImageStat.Stat(delta).mean)<4,(f,'Opening image mismatch')
        for j in range(f+1,f+8):
            shutil.copyfile(image,png/f'{j:04}.png')
if showcase:
    # Check the handoff, then keep the remaining preview frames untouched.
    name=f'{finish:04}.png'
    with Image.open(png/name) as a, Image.open(paint/'frames'/name) as c:
        delta=ImageChops.difference(a.convert('RGB'),c.convert('RGB'))
        assert max(hi for lo,hi in delta.getextrema())<=2,'Check frame alignment and color settings'
    for f in range(finish+1,49):
        name=f'{f:04}.png'
        shutil.copyfile(paint/'frames'/name,png/name)
for frame in range(1,count+1):
    with Image.open(png/f'{frame:04}.png') as still:
        assert still.size==(960,540)
        still.verify()
subprocess.run(['ffmpeg','-loglevel','error','-y','-framerate','24','-start_number','1',
    '-i',str(png/'%04d.png'),'-frames:v',str(count),'-an','-c:v','libx264','-crf','15',
    '-preset','medium','-vf','scale=out_color_matrix=bt709,format=yuv420p',
    '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
    '-movflags','+faststart',str(movie)],check=True)
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams',
    '-show_entries','frame=best_effort_timestamp_time','-of','json',str(movie)]))
v=info['streams'][0]
assert v['avg_frame_rate']=='24/1' and float(v['duration'])==count/24 and len(info['frames'])==count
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
    for i in range(count):
        frames.append(Image.frombytes('RGB',(960,540),player.stdout.read(960*540*3)))
    assert not player.stdout.read(1) and player.wait()==0
if reel:
    # Check every decoded hold and all 48 moving frames against the original cut.
    for f,decoded in enumerate(frames,1):
        if f<=72:
            ref=take.parent/'story/frames'/('0001.png' if f<=36 else '0009.png')
        else:
            ref=take.parent/f'showcase/frames/{f-72:04}.png'
        with Image.open(ref) as original:
            delta=ImageChops.difference(decoded,original.convert('RGB'))
            assert max(ImageStat.Stat(delta).mean)<4,(f,'Check edit timing or colors')
    samples=(1,36,37,72,73,82,91,99,104,109,116,120)
    sheet([(f'Frame {f}',frames[f-1]) for f in samples],384,3,'beats.jpg')
    sheet([(name,frames[f-1]) for name,f in [('Storyboard',1),('Concept art',37),('Clay',75),('Control mesh',89),('Paint',120)]],336,5,'stages.jpg')
    sheet([(str(f),frames[f-1].convert('L')) for f in (1,37,73,91,109,120)],320,2,'values.jpg')
    print('Verified both 36-frame holds and the complete 48-frame reveal')
    sys.exit(0)
def changes(box):
    crops=[im.crop(box).convert('L') for im in frames]
    diffs=[ImageStat.Stat(ImageChops.difference(a,c)).mean[0] for a,c in zip(crops,crops[1:])]
    print(box,'mean and peak frame change',round(sum(diffs)/47,3),round(max(diffs),3),'at',diffs.index(max(diffs))+2)
changes((0,310,196,540))
changes((350,308,579,468))
changes((260,288,378,416))
changes((494,80,690,246))
samples=(1,6,9,11,13,17,21,24,27,30,37,48) if showcase else (1,8,15,19,23,26,31,37,41,44,46,48)
if story:samples=(1,8,9,16,17,19,24,27,32,35,37,38,41,45,48)
sheet([(f'Frame {i}',frames[i-1]) for i in samples],384,3,'beats.jpg')
if showcase:
    if story:
        sheet([(name,frames[f-1]) for name,f in [('Storyboard',1),('Concept art',9),('Clay',19),('Control mesh',29),('Paint',48)]],336,5,'stages.jpg')
    else:
        sheet([('Clay',frames[2]),('Control mesh',frames[16]),('Paint',frames[-1])],480,3,'stages.jpg')
    for f in range(finish,49):
        with Image.open(paint/'frames'/f'{f:04}.png') as reference:
            diff=ImageChops.difference(frames[f-1],reference.convert('RGB'))
            assert max(ImageStat.Stat(diff).mean)<4,(f,'Check encoded finish')
sheet([(str(i+1),im.crop((340,297,632,467))) for i,im in enumerate(frames)],221,6,'contact.jpg')
if (root/'refs/shot.jpg').exists():
    board=Image.open(root/'refs/shot.jpg').convert('L').resize((320,180))
    sheet([('Panel 003',board)]+[(str(f),frames[f-1].convert('L')) for f in (1,19,23,37,48)],320,2,'values.jpg')

def compare_exits(logs):
    from PIL import ImageFont
    r=take.parent
    bg='#161625'
    fg='#f4ebdf'
    cool='#9eb6ed'
    warm='#ffb480'
    im=Image.new('RGB',(1280,715),bg)
    draw=ImageDraw.Draw(im)
    def write(x,y,t,sz,color=fg):
        draw.text((x,y),t,font=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',sz),fill=color)
    write(40,22,'003     /     The last push',34)
    write(1005,30,'48 FRAMES    •    24 FPS',17,cool)
    for j,(label,color) in enumerate([('Take 01     /     Return to rest',cool),('Take 02     /     Cut during the push',warm)]):
        x=40+610*j
        write(x,83,label,22,color)
        pic=Image.open(r/f'take-0{j+1}'/'frames/0048.png')
        im.paste(pic.crop((230,48,890,482)).resize((590,388),Image.Resampling.LANCZOS),(x,120))
    write(40,529,'Paddle travel at the surface',21)
    write(1003,531,'Pixels per frame at 540p',17,'#cbc8d9')
    for d in [0,6,12]:
        y=663-7*d
        draw.line((76,y,1230,y),fill='#39384c')
        write(40,y-9,str(d),15)
    for f in (2,8,16,24,32,40,48):
        x=76+(f-2)*25
        write(x-7,677,str(f),15)
    for j,(log,col) in enumerate(zip(logs,(cool,warm))):
        data=json.loads(next(s[s.index('['):] for s in Path(log).read_text().splitlines() if s.startswith('Shaft speed')))
        pts=[(76+i*25,663-7*v) for i,v in enumerate(data)]
        draw.line(pts,fill=col,width=3,joint='curve')
        for x,y in pts:draw.ellipse((x-2,y-2,x+2,y+2),fill=col)
        x,y=pts[-1]
        draw.ellipse((x-5,y-5,x+5,y+5),fill=col)
    im.save(r/'take-02/ending.jpg',quality=96)

if len(sys.argv)==3:
    compare_exits(sys.argv[1:])
