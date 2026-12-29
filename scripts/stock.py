"""Create local scalar masks for the paper, bristles and enamel lettering."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from math import pi, sin, cos
import os, random
out=Path(__file__).resolve().parents[1]/'shots/003/build/maps'
out.mkdir(parents=True,exist_ok=True)
random.seed(335)
R=random.uniform
font_path=os.getenv('CJK_FONT','/System/Library/Fonts/STHeiti Light.ttc')
def font(n):return ImageFont.truetype(font_path,n)
def drag(d,x,y,a,l,w,v):
    dx,dy=cos(a),sin(a)
    for j in range(int(w*1.7)):
        off=R(-w,w)/2
        start=R(-.65,-.18)*l
        end=R(.2,.61)*l
        d.line((x+dx*start-dy*off,y+dy*start+dx*off,x+dx*end-dy*off,y+dy*end+dx*off),fill=max(0,min(255,int(v+R(-23,23)))),width=random.choice([1,2,3,4]))
for mode in ['marks','fibres']:
    tile=Image.new('L',(1024,1024),125)
    d=ImageDraw.Draw(tile)
    for length,amount in [(126,910),(65,1900),(29,3400),(13,5000)]:
        for i in range(amount):
            x,y=R(-75,1099),R(-75,1099)
            a=random.choice([-.72,-.12,.54,1.38])+R(-.24,.24)
            if mode=='fibres':a=R(-.13,.13)
            drag(d,x,y,a,R(.32,1.12)*length,R(.065,.25)*length,R(48,214))
    tile.filter(ImageFilter.GaussianBlur(.65)).save(out/(mode+'.png'))
# Invented village news copy for set dressing only.
copy='开春以来各生产队组织社员修整农具积肥送肥平整土地全力做好春耕准备工作广大群众因地制宜互相帮助经过一冬的努力新修的水渠已经通到村西田边农田基本建设传来好消息小学校的同学们利用课余时间参加集体劳动为生产队送去一筐筐草木灰北方地区天气寒冷要做好防寒保暖工作'
for i in range(4):
    t=Image.new('L',(640,880),223)
    d=ImageDraw.Draw(t)
    top=24
    if i==0:
        d.text((20,14),'农村简报',font=font(58),fill=48)
        d.text((354,45),'一九七四年十一月',font=font(19),fill=92)
        top=95
    for j in range(3):
        h=random.choice([190,270,320])
        d.line((16,top,624,top),fill=49,width=3)
        title=random.choice(['修好水利  备战春耕','大力开展冬季积肥工作','团结互助  搞好生产','村里的新气象','丰收以后','边远山区办起了小学校','社员们的好帮手'])
        d.text((320,top+22),title,anchor='mm',font=font(random.choice([25,33,38])),fill=60)
        for col in range(4):
            x=20+col*152
            d.line((x-6,top+52,x-6,top+h-12),fill=98,width=1)
            if col==0 and (i+j)%3==0:
                d.rectangle((x,top+55,x+140,top+h-10),fill=141)
                for k in range(65):
                    y=top+R(57,h-18)
                    xx=R(0,108)
                    d.line((x+xx,y,x+xx+R(7,26),y+5),fill=random.randrange(88,170),width=4)
                continue
            p=random.randrange(len(copy))
            for y in range(top+48,top+h-19,16):
                d.text((x,y),(copy*2)[p:p+11],font=font(13),fill=random.randint(65,120))
                p=(p+11)%len(copy)
        top+=h
    t.filter(ImageFilter.GaussianBlur(1)).save(out/f'press{i}.png')
t=Image.new('L',(384,256),236)
d=ImageDraw.Draw(t)
for i,c in enumerate('曹县棉麻公司十五周年'):
    d.text((35+35*i,63-25*sin(pi*i/9)),c,font=font(32),anchor='mm',fill=42)
d.text((192,132),'纪  ☆  念',font=font(47),fill=68,anchor='mm')
d.text((192,199),'1970 年',font=font(45),fill=70,anchor='mm')
t.save(out/'cup.png')
