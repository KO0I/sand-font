#!/usr/bin/env python3
"""Build Sand and Sand-Serif entirely from original centerline source."""

from pathlib import Path
import argparse
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.boundsPen import BoundsPen
from letters import BLACK, BLACK_DIGITS, BLACK_I_BAR, UPPER, LOWER, DIGITS, SERIF
from symbols import SYMBOLS
from georgian import MKHEDRULI, MTAVRULI
import hangul
from repertoire import MARKS, repertoire
from strokes import char_string

ROOT = Path(__file__).resolve().parent
ADVANCE = 650
LICENSE_URL = 'https://github.com/KO0I/sand-font/blob/main/LICENSE'
LICENSE = 'GPL-3.0-only with Sand font embedding permission; see project LICENSE and FONT-EXCEPTION.md.'

def black_paths(char, paths):
    # Inset the skeleton around the cell centre to keep the original cap
    # height and side bearings. Leave more space inside crowded forms.
    width = 194 if char.isupper() else 158
    if char in 'ÆŒmæœ@%&#ЖШЩЫЮжшщыю':
        width = 110
    elif char in 'AÀÁÂÃÄÅĀĂĄΑА':
        width = 164
    elif char in 'MW':
        width = 149
    result = []
    has_i_bar = any(path == BLACK["I"] for path, *_ in paths)
    for path,x,y,scale,weight in paths:
        if path == BLACK['I']:
            result.append((BLACK_I_BAR, 39 + .88*x, 43 + .88*y, .88*scale, 0))
        thickness = min(width, weight*3) if weight < 38 else width
        if path in BLACK_DIGITS.values():
            thickness = 0
        elif path in MARKS.values():
            # Leave air above the heavier capitals and between paired dots.
            thickness = 88
            if y > 0:
                y += 64
                if has_i_bar:
                    y = max(y, 930)
        result.append((path, 39 + .88*x, 43 + .88*y, .88*scale, thickness))
    return result

def generate(serif, target, black=False):
    family = 'Sand-Serif' if serif else 'Sand'
    style = 'Black' if black else 'Regular'
    full = family+' '+style
    ps_name = family+'-'+style
    version = '1.6'
    drawings = {**UPPER, **LOWER, **DIGITS, **SYMBOLS}
    if serif:
        version = '1.9'
        drawings.update(SERIF)
    elif black:
        version = '1.4'
        drawings.update(BLACK)
    else:
        drawings.update(MKHEDRULI)
        drawings.update(MTAVRULI)
    glyphs = repertoire(drawings)
    glyphs['\u0000'] = [('M 115 22 L 535 22 L 535 698 L 115 698 Z M 151 78 L 499 642',0,0,1,38)]
    if black:
        glyphs = {c:black_paths(c, paths) for c,paths in glyphs.items()}
    mapping = {ord(c): f'uni{ord(c):04X}' for c in glyphs if c != '\u0000'}
    strings = {'.notdef':char_string(glyphs['\u0000'],square=black)}
    strings.update({mapping[ord(c)]:char_string(paths,square=black) for c,paths in glyphs.items() if c != '\u0000'})
    private = {}
    if not serif and not black:
        blocks, private['Subrs'] = hangul.compile_blocks(dict(hangul.glyphs()), ADVANCE)
        for c, block in blocks.items():
            mapping[ord(c)] = name = f'uni{ord(c):04X}'
            strings[name] = block
    order = ['.notdef'] + [mapping[k] for k in sorted(mapping)]
    fb = FontBuilder(1000,isTTF=False)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(mapping)
    fb.setupCFF(ps_name, {
        'FullName':full, 'FamilyName':family, 'Weight':style,
        'version':version, 'Notice':LICENSE, 'isFixedPitch':True,
    },strings,private)
    metrics = {}
    for name, string in strings.items():
        pen = BoundsPen(None)
        string.draw(pen)
        metrics[name] = (ADVANCE, round(pen.bounds[0]) if pen.bounds else 0)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=1060,descent=-260,lineGap=30)
    fb.setupNameTable({
        'familyName':full if black else family,'styleName':'Regular',
        **({'typographicFamily':family, 'typographicSubfamily':style} if black else {}),
        'uniqueFontIdentifier':'KO0I '+(full if black else family)+' '+version,
        'fullName':full,'psName':ps_name,'version':f'Version {float(version):.3f}',
        'copyright':'Sand contributors, 2026',
        'designer':'Sand contributors',
        'licenseDescription':LICENSE,'licenseInfoURL':LICENSE_URL,
    })
    fb.setupOS2(sTypoAscender=1060,sTypoDescender=-260,sTypoLineGap=30,
                usWinAscent=1080,usWinDescent=270,sxHeight=535,sCapHeight=720,
                usWeightClass=900 if black else 400,fsType=0,fsSelection=0x40)
    fb.setupPost(isFixedPitch=1,underlinePosition=-120,underlineThickness=38)
    fb.font['head'].fontRevision=float(version)
    fb.font['head'].created=3849033600
    fb.font['head'].modified=3849033600
    fb.font.recalcTimestamp=False
    target.mkdir(parents=True,exist_ok=True)
    for flavor, extension in [(None,'.otf'),('woff2','.woff2')]:
        fb.font.flavor=flavor
        fb.font.save(target/(ps_name+extension))
    print(f'{full}: {len(mapping)} mapped characters')

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=ROOT/'fonts')
    args=parser.parse_args()
    for serif in (False,True):
        generate(serif,args.out)
    generate(False,args.out,black=True)
