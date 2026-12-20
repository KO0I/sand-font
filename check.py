#!/usr/bin/env python3
from pathlib import Path
import argparse
from PIL import ImageFont
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description='Check the locally generated Sand fonts.')
parser.add_argument('source', type=Path, help='Path to the original Hand 30ppm Regular OTF')
args = parser.parse_args()
source = TTFont(args.source)
cmap = source.getBestCmap()

def outline(glyphs, name):
    pen = RecordingPen()
    glyphs[name].draw(pen)
    return pen.value

def bounds(glyphs, name):
    pen = BoundsPen(glyphs)
    glyphs[name].draw(pen)
    return pen.bounds

def foot(glyphs, name):
    paths, current = [], []
    for command, points in outline(glyphs, name):
        current.append((command, points))
        if command == 'closePath':
            ys = [p[1] for _, coordinates in current for p in coordinates]
            if ys and max(ys) <= 150:
                paths.append(tuple(current))
            current = []
    return paths

source_glyphs = source.getGlyphSet()
output = {}
for stem, family in [('Sand-Regular','Sand'),('Sand-Serif-Regular','Sand-Serif')]:
    for extension in ('.otf','.woff2'):
        font = TTFont(root/(stem+extension))
        assert font['name'].getDebugName(1) == family
        assert font['name'].getDebugName(6) == stem
        assert font.getBestCmap() == cmap
        assert font.getGlyphOrder() == source.getGlyphOrder()
        assert font['OS/2'].fsType == source['OS/2'].fsType
        assert all(font['hmtx'][name][0] == source['hmtx'][name][0] for name in font.getGlyphOrder())
        glyphs = font.getGlyphSet()
        changed = {cmap[ord(c)] for c in ('0Ilithk' if family == 'Sand-Serif' else '0Ilit')}
        assert all(outline(glyphs,name) == outline(source_glyphs,name) for name in font.getGlyphOrder() if name not in changed)
        assert [bounds(glyphs,cmap[ord(c)])[3] for c in 'eit'] == [1100,1400,1300]
        expected_l_height = 1500 if family == 'Sand-Serif' else 1450
        assert bounds(glyphs,cmap[ord('l')])[3] == expected_l_height
        feet = [foot(glyphs,cmap[ord(c)]) for c in 'lit']
        assert len(feet[0]) == 3 and feet[0] == feet[1] == feet[2]
        assert outline(glyphs,cmap[ord('0')]) != outline(glyphs,cmap[ord('O')])
        assert len({str(outline(glyphs,cmap[ord(c)])) for c in '1Ilit|'}) == 6
        if family == 'Sand-Serif':
            for c in 'hk':
                original = outline(source_glyphs,cmap[ord(c)])
                looped = outline(glyphs,cmap[ord(c)])
                assert looped[:len(original)] == original and len(looped) > len(original)
                x0,y0,x1,y1 = bounds(glyphs,cmap[ord(c)])
                assert 0 <= x0 < x1 < 1250 and y0 == 0 and y1 == 1500
        if extension == '.otf':
            output[family] = font
    for size in (14,16,20,32,60):
        face = ImageFont.truetype(str(root/(stem+'.otf')),size)
        assert len({bytes(face.getmask(c)) for c in '0O1Ilit|'}) == 8, (stem,size)
    print(family,'coverage, advances, heights, feet and distinct characters verified')
plain, serif = output['Sand'].getGlyphSet(), output['Sand-Serif'].getGlyphSet()
assert {name for name in source.getGlyphOrder() if outline(plain,name) != outline(serif,name)} == {cmap[ord(c)] for c in 'hkl'}
for size in (14,16,20,32,60):
    a=ImageFont.truetype(str(root/'Sand-Regular.otf'),size)
    b=ImageFont.truetype(str(root/'Sand-Serif-Regular.otf'),size)
    assert all(bytes(a.getmask(c)) != bytes(b.getmask(c)) for c in 'hkl'),size
print('Sand-Serif differs from Sand only in h, k and l, including at small sizes')
