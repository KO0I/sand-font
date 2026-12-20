#!/usr/bin/env python3
"""Build the Sand font prototypes from the installed Hand 30ppm font."""
from pathlib import Path
import argparse
from fontTools.ttLib import TTFont
from fontTools.pens.t2CharStringPen import T2CharStringPen

ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('source', type=Path, help='Path to your Hand 30ppm Regular OTF')
parser.add_argument('--serif', action='store_true', help='Build Sand-Serif')
args = parser.parse_args()
SOURCE = args.source
font = TTFont(SOURCE)
if (font['name'].getDebugName(1) != 'Hand 30ppm'
        or font['name'].getDebugName(2) != 'Regular'
        or font['head'].unitsPerEm != 1500
        or 'CFF ' not in font):
    parser.error('Expected the Hand 30ppm Regular OpenType source (1500 units per em).')
cff = font['CFF '].cff
top = cff.topDictIndex[0]
glyphs = font.getGlyphSet()
cmap = font.getBestCmap()

# Each contour follows Hand's 50-unit square grid and outline direction.
def rectangle(pen, x0, y0, x1, y1):
    pen.moveTo((x0, y1))
    pen.lineTo((x0, y0))
    pen.lineTo((x1, y0))
    pen.lineTo((x1, y1))
    pen.closePath()

def replace(char, draw):
    name = cmap[ord(char)]
    pen = T2CharStringPen(None, glyphs)
    draw(pen, glyphs[name])
    top.CharStrings[name] = pen.getCharString(private=top.Private, globalSubrs=cff.GlobalSubrs)

def draw_zero(pen, original):
    original.draw(pen)
    # Ascending diagonal like the Terminus zero, drawn on Hand's grid.
    for row in range(17):
        y = 300 + row * 50
        x = 300 + round(row * 0.75) * 50
        rectangle(pen, x, y, x + 100, y + 50)

def draw_capital_i(pen, original):
    original.draw(pen)
    rectangle(pen, 375, 1400, 875, 1450)
    rectangle(pen, 375, 0, 875, 50)

def draw_tail(pen, stem, width):
    rectangle(pen, stem+50, 100, stem+100, 150)
    rectangle(pen, stem+100, 50, stem+150, 100)
    rectangle(pen, stem+150, 0, stem+150+width, 50)

def draw_lowercase_l(pen, original):
    # Handwritten ascender loop, following the source's 50-unit pixel grid.
    for x0, y0, x1, y1 in [
        (500, 200, 550, 1200),
        (550, 1200, 600, 1350),
        (600, 1350, 650, 1450),
        (650, 1450, 750, 1500),
        (750, 1400, 800, 1450),
        (800, 1250, 850, 1400),
        (750, 1100, 800, 1250),
        (700, 1000, 750, 1100),
        (650, 900, 700, 1000),
        (600, 800, 650, 900),
        (550, 700, 600, 800),
        (500, 150, 550, 200),
    ]:
        rectangle(pen, x0, y0, x1, y1)
    draw_tail(pen, 500, 200)

def draw_plain_l(pen, original):
    rectangle(pen, 500, 150, 550, 1450)
    draw_tail(pen, 500, 200)

serif = args.serif

def draw_lowercase_i(pen, original):
    x = 500
    rectangle(pen, x, 150, x+50, 1100)
    rectangle(pen, x, 1250, x+50, 1400)
    draw_tail(pen, x, 200)

def draw_lowercase_t(pen, original):
    x = 500
    rectangle(pen, x, 150, x+50, 1300)
    rectangle(pen, x-250, 1050, x+300, 1100)
    draw_tail(pen, x, 200)

def draw_looped_ascender(pen, original):
    # Preserve the Hand h/k body and place a loop above its shoulder.
    original.draw(pen)
    for x0, y0, x1, y1 in [
        (300, 1450, 400, 1500),
        (400, 1400, 450, 1450),
        (450, 1250, 500, 1400),
        (400, 1150, 450, 1250),
        (350, 1100, 400, 1150),
        (300, 1050, 350, 1100),
    ]:
        rectangle(pen, x0, y0, x1, y1)

for character, draw in [('0', draw_zero), ('I', draw_capital_i), ('l', draw_lowercase_l if serif else draw_plain_l), ('i', draw_lowercase_i), ('t', draw_lowercase_t)]:
    replace(character, draw)
if serif:
    for character in 'hk':
        replace(character, draw_looped_ascender)

font['hmtx'][cmap[ord('I')]] = (1250, 375)
font['hmtx'][cmap[ord('l')]] = (1250, 500)
font['hmtx'][cmap[ord('i')]] = (1250, 500)
font['hmtx'][cmap[ord('t')]] = (1250, 250)
family = 'Sand-Serif' if serif else 'Sand'
postscript = 'Sand-Serif-Regular' if serif else 'Sand-Regular'
name_values = {1:family, 2:'Regular', 3:postscript + '-0.3',
               4:family + ' Regular', 5:'Version 0.3; local prototype',
               6:postscript, 16:family, 17:'Regular'}
for name_id, text in name_values.items():
    for platform, encoding, language in [(3, 1, 0x409), (1, 0, 0)]:
        font['name'].setName(text, name_id, platform, encoding, language)
font['head'].fontRevision = 0.3
cff.fontNames[0] = postscript
top.FullName = family + ' Regular'
top.FamilyName = family
if 'DSIG' in font:
    del font['DSIG']
font.save(ROOT / (postscript + '.otf'))
font.flavor = 'woff2'
font.save(ROOT / (postscript + '.woff2'))
