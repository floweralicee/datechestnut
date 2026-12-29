"""Build review sheets locally. No changes to the reference art or renders."""
from pathlib import Path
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
beauty=d/'build/003.png'
im=Image.open(beauty).convert('L')
im.resize((320,180),Image.Resampling.LANCZOS).save(r/'thumbnail.png')
im.resize((960,540),Image.Resampling.LANCZOS).save(r/'values.png')
prior=r/'still-01/003.png'
baseline=('01    /    First still',prior) if prior.exists() else ('01    /    Original volume study',r/'blockout.png')
if prior.exists():sheet('revision',[baseline,('02    /    Painted color shapes',beauty)],864)
sheet('review',[('003    /    Storyboard',d/'refs/shot.jpg'),('003    /    Predawn key',d/'refs/key.png'),baseline,('02    /    Painted color shapes',beauty)])
sheet('passes',[('01    /    Clay',r/'clay.png'),('02    /    Kitchen',r/'kitchen.png'),('03    /    Values',r/'values.png'),('04    /    Integrated still',beauty)],576)
