#!/usr/bin/env python3
"""Show the original Sand alphabet, numbers, programming characters and text."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root=Path(__file__).resolve().parent
fonts=root/'fonts'
plain=fonts/'Sand-Regular.otf'
serif=fonts/'Sand-Serif-Regular.otf'
image=Image.new('RGB',(1600,1320),'#101b24')
d=ImageDraw.Draw(image)

def text(x,y,value,font,size,color='#edf5f6'):
    face=ImageFont.truetype(str(font),size)
    assert face.getlength(value) < 1520-x, (value,face.getlength(value))
    d.text((x,y),value,font=face,fill=color,anchor='lt')

text(48,35,'SAND',plain,65)
text(48,115,'Original monospaced typeface  /  Regular weight',plain,28,'#9ebdc3')
for y,name,path in [(178,'SAND',plain),(710,'SAND-SERIF',serif)]:
    d.rounded_rectangle((32,y,1568,y+498),radius=15,fill='#182932')
    text(62,y+23,name,plain,30,'#81d8c6')
    text(62,y+96,'ABCDEFGHIJKLMNOPQRSTUVWXYZ',path,60)
    text(62,y+185,'abcdefghijklmnopqrstuvwxyz',path,60)
    text(62,y+281,'0123456789  O0  1Il|  time',path,55)
    text(62,y+365,'hello hike  {}[]() <> != + - * /',path,35)
    text(62,y+426,'Grüße · café · Привет · Δx = 1.25 μm → ∞',path,31)
text(48,1250,'Independent glyph source  /  GPLv3',plain,25,'#9ebdc3')
image.save(root/'alphabet.png',optimize=True)
