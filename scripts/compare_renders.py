"""Build review sheets locally. No changes to the reference art or renders."""
from pathlib import Path
import sys
from PIL import Image,ImageDraw,ImageOps,ImageFont
d=Path(__file__).resolve().parents[1]/'shots/003'
r=d/'renders'
f=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',19)
def sheet(name,items,width=720):
    h=width*9//16
    canvas=Image.new('RGB',(width*2+66,((len(items)+1)//2)*(h+56)+20),'#141321')
    draw=ImageDraw.Draw(canvas)
    for i,(title,file) in enumerate(items):
        x=22+(width+22)*(i%2)
        y=18+(h+56)*(i//2)
        draw.text((x,y),title,font=f,fill='#f2ded1')
        shot=ImageOps.contain(Image.open(file).convert('RGB'),(width,h),Image.Resampling.LANCZOS)
        canvas.paste(shot,(x+(width-shot.width)//2,y+30))
    canvas.save(r/(name+'.jpg'),quality=95)
if sys.argv[1:] in (['--kitchen'],['--kitchen2']):
    revised=sys.argv[1]=='--kitchen2'
    r=d/'work'/('kitchen-02' if revised else 'kitchen-01')
    hero=r/'Shot003-0001.png'
    board=d/'refs/shot.jpg'
    prior=d/'playblasts/take-02/frames/0001.png'
    if revised:prior=d/'work/kitchen-01/Shot003-0001.png'
    prior_label='Kitchen 01    /    Previous set' if revised else 'Take 02    /    Previous set'
    sheet('comparison',[('003    /    Storyboard',board),('Kitchen    /    Profile',hero),
                        (prior_label,prior),('Kitchen    /    End of push',r/'preview/0048.png')])
    small=Image.new('L',(640,180))
    for i,path in enumerate([board,hero]):
        with Image.open(path) as im:
            small.paste(im.convert('L').resize((320,180),Image.Resampling.LANCZOS),(320*i,0))
    small.save(r/'thumbnail.png')
    sheet('motion',[(f'Frame {i}',r/f'preview/{i:04}.png') for i in (1,8,15,19,23,26,32,37,41,45,47,48)],384)
    sys.exit(0)
beauty=d/'build/003.png'
im=Image.open(beauty).convert('L')
im.resize((320,180),Image.Resampling.LANCZOS).save(r/'thumbnail.png')
im.resize((960,540),Image.Resampling.LANCZOS).save(r/'values.png')
prior=r/'still-04/003.png'
baseline=('04    /    Previous lighting',prior) if prior.exists() else ('01    /    Original volume study',r/'blockout.png')
if prior.exists():sheet('revision',[baseline,('05    /    Predawn',beauty)],864)
sheet('review',[('003    /    Storyboard',d/'refs/shot.jpg'),('003    /    Color reference only',d/'refs/key.png'),baseline,('05    /    Predawn',beauty)])
study=r/'color-study-02/DateChestnut-003-Predawn.png'
if study.exists():
    sheet('painting',[('003    /    Predawn color study',study),('05    /    Blender',beauty)],960)
sheet('passes',[('01    /    Clay',r/'clay.png'),('02    /    Kitchen',r/'kitchen.png'),('03    /    Values',r/'values.png'),('04    /    Integrated still',beauty)],576)
# Matched neutral renders for each pose, separate from the beauty comparison.
pose=d/'build/pose'
previous=prior.parent/'pose'
if (previous/'wrap.png').exists() and (pose/'wrap.png').exists():
    detail=Image.new('RGB',(1300,1015),'#141321')
    draw=ImageDraw.Draw(detail)
    for j,(head,folder) in enumerate([('04    /    Neutral',previous),('05    /    Neutral',pose)]):
        x=20+j*640
        draw.text((x,14),head,font=f,fill='#f2ded1')
        for k,(name,box) in enumerate([('side',(0,100,700,523)),('grip',(76,100,572,452)),('wrap',(36,85,532,437))]):
            width=620 if k==0 else 304
            tile=Image.open(folder/(name+'.png')).crop(box)
            tile=tile.resize((width,round(tile.height*width/tile.width)),Image.Resampling.LANCZOS)
            detail.paste(tile,(x+(316 if k==2 else 0),52 if not k else 438))
    for j,target in enumerate([prior,beauty]):
        shot=Image.open(target)
        factor=shot.width/960
        crop=shot.crop(tuple(round(v*factor) for v in (408,290,718,460)))
        detail.paste(crop.resize((620,340),Image.Resampling.LANCZOS),(20+640*j,665))
    detail.save(r/'hands.jpg',quality=96)
