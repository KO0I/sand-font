#!/usr/bin/env python3
"""Build Sand and Sand-Serif entirely from original centerline source."""

from pathlib import Path
import argparse
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.boundsPen import BoundsPen
from letters import UPPER, LOWER, DIGITS, SERIF
from symbols import SYMBOLS
from repertoire import repertoire
from strokes import char_string

ROOT = Path(__file__).resolve().parent
ADVANCE = 650
LICENSE_URL = 'https://github.com/KO0I/sand-font/blob/main/LICENSE'
LICENSE = 'GPL-3.0-only with Sand font embedding permission; see project LICENSE and FONT-EXCEPTION.md.'

def generate(serif, target):
    family = 'Sand-Serif' if serif else 'Sand'
    version = '1.8' if serif else '1.3'
    drawings = {**UPPER, **LOWER, **DIGITS, **SYMBOLS}
    if serif:
        drawings.update(SERIF)
    glyphs = repertoire(drawings)
    glyphs['\u0000'] = [('M 115 22 L 535 22 L 535 698 L 115 698 Z M 151 78 L 499 642',0,0,1,38)]
    mapping = {ord(c): f'uni{ord(c):04X}' for c in glyphs if c != '\u0000'}
    order = ['.notdef'] + [mapping[k] for k in sorted(mapping)]
    strings = {'.notdef':char_string(glyphs['\u0000'])}
    strings.update({mapping[ord(c)]:char_string(paths) for c,paths in glyphs.items() if c != '\u0000'})
    fb = FontBuilder(1000,isTTF=False)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(mapping)
    fb.setupCFF(family+'-Regular', {
        'FullName':family+' Regular', 'FamilyName':family, 'Weight':'Regular',
        'version':version, 'Notice':LICENSE, 'isFixedPitch':True,
    },strings,{})
    metrics = {}
    for name, string in strings.items():
        pen = BoundsPen(None)
        string.draw(pen)
        metrics[name] = (ADVANCE, round(pen.bounds[0]) if pen.bounds else 0)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=1060,descent=-260,lineGap=30)
    fb.setupNameTable({
        'familyName':family,'styleName':'Regular','uniqueFontIdentifier':'KO0I '+family+' '+version,
        'fullName':family+' Regular','psName':family+'-Regular','version':f'Version {float(version):.3f}',
        'copyright':'Sand contributors, 2026',
        'designer':'Sand contributors',
        'licenseDescription':LICENSE,'licenseInfoURL':LICENSE_URL,
    })
    fb.setupOS2(sTypoAscender=1060,sTypoDescender=-260,sTypoLineGap=30,
                usWinAscent=1080,usWinDescent=270,sxHeight=535,sCapHeight=720,
                usWeightClass=400,fsType=0,fsSelection=0x40)
    fb.setupPost(isFixedPitch=1,underlinePosition=-120,underlineThickness=38)
    fb.font['head'].fontRevision=float(version)
    fb.font['head'].created=3849033600
    fb.font['head'].modified=3849033600
    fb.font.recalcTimestamp=False
    target.mkdir(parents=True,exist_ok=True)
    for flavor, extension in [(None,'.otf'),('woff2','.woff2')]:
        fb.font.flavor=flavor
        fb.font.save(target/(family+'-Regular'+extension))
    print(f'{family}: {len(mapping)} mapped characters')

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=ROOT/'fonts')
    args=parser.parse_args()
    for serif in (False,True):
        generate(serif,args.out)
