#!/usr/bin/env python3
"""Verify the generated fonts without loading any external typeface."""

from pathlib import Path
from string import ascii_letters, digits, punctuation
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from PIL import Image, ImageDraw, ImageFont

root=Path(__file__).resolve().parent/'fonts'
required=set(ascii_letters+digits+punctuation+' ')
required.update(chr(n) for n in range(0xA0,0x180))
required.update(chr(n) for n in range(0x410,0x450))
required.update('ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩαβγδεζηθικλμνξοπρςστυφχψω')
required.update('→←↑↓↔↕∞±≈≠≤≥°µ€‘’“”—…')

def outlines(font):
    result={}
    gs=font.getGlyphSet()
    for cp,name in font.getBestCmap().items():
        recording=RecordingPen()
        gs[name].draw(recording)
        result[cp]=recording.value
        bounds=BoundsPen(gs)
        gs[name].draw(bounds)
        if bounds.bounds:
            left,bottom,right,top=bounds.bounds
            assert 0<=left<right<=650 and -260<=bottom<top<=1060,(chr(cp),bounds.bounds)
    return result

variants={}
for family in ('Sand','Sand-Serif'):
    otf=root/(family+'-Regular.otf')
    web=root/(family+'-Regular.woff2')
    a,b=TTFont(otf),TTFont(web)
    for f in (a,b):
        assert f['head'].unitsPerEm==1000
        assert f['OS/2'].fsType==0
        assert f['post'].isFixedPitch==1
        assert f['name'].getDebugName(1)==family
        assert required <= {chr(c) for c in f.getBestCmap()}
        assert set(n[0] for n in f['hmtx'].metrics.values())=={650}
        assert 'Hand' not in str([n.toUnicode() for n in f['name'].names])
    assert a.getBestCmap()==b.getBestCmap()
    assert a['hmtx'].metrics==b['hmtx'].metrics
    ap,bp=outlines(a),outlines(b)
    assert ap==bp
    assert all(ap[ord(c)] for c in ascii_letters+digits+punctuation)
    assert len({str(ap[ord(c)]) for c in '0O1Ilit|'})==8
    variants[family]=ap
    for size in (14,16,20,32,60):
        face=ImageFont.truetype(str(otf),size)
        assert len({bytes(face.getmask(c)) for c in '0O1Ilit|'})==8,(family,size)
        assert all(face.getlength(c)==face.getlength('A') for c in ascii_letters+digits)
    print(f'{family}: {len(ap)} mapped characters and equivalent OTF/WOFF2 outlines')
assert all(variants['Sand'][ord(c)]!=variants['Sand-Serif'][ord(c)] for c in 'ghjklqy')
assert all(variants['Sand'][ord(c)]==variants['Sand-Serif'][ord(c)] for c in ascii_letters+digits if c not in 'ghjklqy')
print('Both families passed coverage, metrics, legibility and variant checks.')


# Rasterize below the baseline to verify each intended loop encloses an
# interior hole, including at a moderately small display size.
def descender_holes(face, char, baseline, left):
    image = Image.new('L', (100, 100))
    ImageDraw.Draw(image).text((left, baseline), char, font=face, fill=255, anchor='ls')
    ink = image.crop((0, baseline + 1, 100, 100)).point(lambda p: 255 if p >= 128 else 0)
    ImageDraw.floodfill(ink, (0, 0), 128)
    holes = [(x, y) for y in range(ink.height) for x in range(ink.width) if ink.getpixel((x, y)) == 0]
    return holes

for size in (40, 60):
    face=ImageFont.truetype(str(root/'Sand-Serif-Regular.otf'),size)
    regular=ImageFont.truetype(str(root/'Sand-Regular.otf'),size)
    loops={char:descender_holes(face,char,60,10) for char in 'gjyq'}
    assert all(loops.values()), (size, [c for c in loops if not loops[c]])
    assert all(not descender_holes(regular,c,60,10) for c in 'gjyq')
    # g/j turn towards the left of their stem, and q towards the right.
    for char, stem, direction in [('g', 522, -1), ('j', 394, -1), ('q', 474, 1)]:
        center=sum(x for x,_ in loops[char])/len(loops[char])
        stem_x=10+stem*size/1000
        assert direction*(center-stem_x)>0,(size,char,center,stem_x)
print('Looped descenders enclose visible counters, with q reversed.')
