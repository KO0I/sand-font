#!/usr/bin/env python3
"""Render the complete basic Latin alphabet and numerals in both Sand drafts."""
from pathlib import Path
import argparse
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('source', type=Path, help='Path to your Hand 30ppm Regular OTF for specimen labels')
hand = parser.parse_args().source
upper = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
lower = 'abcdefghijklmnopqrstuvwxyz'
numerals = '0123456789'
image = Image.new('RGB',(1680,1220),'#0d1720')
draw = ImageDraw.Draw(image)

def text(xy, value, path, size, color):
    face = ImageFont.truetype(str(path),size)
    draw.text(xy,value,font=face,fill=color,anchor='lt')

text((55,35),'SAND  /  ALPHABET AND NUMERALS',hand,43,'#edf8fa')
text((55,103),'UPPERCASE  /  LOWERCASE  /  DIGITS',hand,25,'#a6c4cb')
for top, family, filename in [(160,'SAND','Sand-Regular.otf'),(680,'SAND-SERIF','Sand-Serif-Regular.otf')]:
    path = root/filename
    cmap = TTFont(path).getBestCmap()
    assert all(ord(ch) in cmap for ch in upper+lower+numerals)
    face = ImageFont.truetype(str(path),58)
    assert all(face.getmask(ch).getbbox() for ch in upper+lower+numerals)
    assert max(face.getlength(s) for s in (upper,lower,numerals)) <= 1280
    draw.rounded_rectangle((40,top,1640,top+480),radius=12,fill='#14232d')
    text((65,top+25),family,hand,31,'#82d9c8')
    for dy,label,value in [(105,'UPPERCASE',upper),(225,'LOWERCASE',lower),(345,'NUMBERS',numerals)]:
        text((65,top+dy+15),label,hand,23,'#9ebac3')
        text((330,top+dy),value,path,58,'#f2fafb')
text((55,1180),'MONOSPACED  /  REGULAR WEIGHT  /  LOCAL DRAFTS',hand,22,'#91b3bc')
image.save(root/'alphabet.png',optimize=True)
