from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
out=Path('Assets/Game/Art/Entry30')
out.mkdir(exist_ok=True)
def label(x,y,t,size,color='white'):
    draw.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',size),anchor='mm',fill=color)
im=Image.new('RGB',(1024,200),'#223b85')
draw=ImageDraw.Draw(im)
for x,w in [(7,814),(838,1016)]:
    draw.rectangle((x,7,w,192),outline='white',width=6)
label(411,69,'БЕРЕЖКОВСКАЯ',80)
label(411,150,'НАБЕРЕЖНАЯ',45)
label(927,94,'4',149)
im.save(out/'Street.png')
im=Image.new('RGB',(480,600),'#b2afa6')
draw=ImageDraw.Draw(im)
label(240,41,'ИНФОРМАЦИЯ',37,'#393837')
for i,col in enumerate(['#a29186','#647e76','#644448','#847063','#57444a','#938273','#a8a798','#525b60']):
    x,y=24+i%3*146,78+i//3*162
    draw.rectangle((x,y,x+137,y+155),fill='#e4dfd1')
    draw.rectangle((x+7,y+6,x+130,y+30+i%3*16),fill=col)
    for k in range(5+i%3):
        draw.line((x+11,y+70+k*10,x+110+(k*7+i)%19,y+70+k*10),fill='#807e72',width=3)
im.save(out/'Notice.png')
im=Image.new('RGB',(150,320),'#686864')
draw=ImageDraw.Draw(im)
draw.rectangle((12,12,138,88),fill='#202428')
for k in range(4):draw.line((28,30+12*k,122,30+12*k),fill='#777872',width=4)
for k in range(12):
    x,y=32+k%3*43,124+k//3*42
    draw.ellipse((x-14,y-14,x+14,y+14),fill='#c0beb6')
draw.rectangle((25,279,125,302),fill='#30322e')
im.save(out/'Panel.png')
