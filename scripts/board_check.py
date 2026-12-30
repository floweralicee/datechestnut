"""Private review sheets. Board coordinates are normalized to the 960 field.
No reference data is read by the scene builder."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
d=Path(__file__).resolve().parents[1]/'shots/003'
r=d/'renders'
board=Image.open(d/'refs/shot.jpg').convert('RGB').resize((1920,1080),Image.Resampling.LANCZOS)
def load(path):
    return Image.open(path).convert('RGB').resize(board.size,Image.Resampling.LANCZOS)
old=load(r/'still-03/003.png')
new=load(d/'build/003.png')
# Dark board contours on a white ground form the overlay. Private output only.
from PIL import ImageFilter,ImageChops
gray=board.convert('L')
edges=ImageChops.subtract(gray.filter(ImageFilter.GaussianBlur(5)),gray).point(lambda x:min(190,max(0,6*(x-8))))
def trace(pic):
    return Image.composite(Image.new('RGB',board.size,'#64f9ed'),pic,edges)
if __name__=='__main__':
    trace(new).resize((960,540),Image.Resampling.LANCZOS).save(r/'overlay.png')
    target=Image.new('RGB',(1592,1316),'#171623')
    pen=ImageDraw.Draw(target)
    font=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',21)
    for i,(title,pic) in enumerate([('003     Storyboard',board),('04     Revised staging',new),('03     Prior pose with board contours',trace(old)),('04     Revised pose with board contours',trace(new))]):
        x=20+(i%2)*788
        y=17+(i//2)*650
        pen.text((x,y),title,font=font,fill='#f5e9de')
        target.paste(pic.crop((680,110,1758,942)).resize((768,593),Image.Resampling.LANCZOS),(x,y+32))
    target.save(r/'staging.jpg',quality=96)
