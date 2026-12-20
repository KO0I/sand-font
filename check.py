#!/usr/bin/env python3
"""Verify the generated fonts without loading any external typeface."""

from pathlib import Path
from string import ascii_letters, digits, punctuation
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from PIL import ImageFont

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
assert all(variants['Sand'][ord(c)]!=variants['Sand-Serif'][ord(c)] for c in 'hkl')
assert all(variants['Sand'][ord(c)]==variants['Sand-Serif'][ord(c)] for c in ascii_letters+digits if c not in 'hkl')
print('Both families passed coverage, metrics, legibility and variant checks.')
