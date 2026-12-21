#!/usr/bin/env python3
"""Build Sand-Marain and Sand-Serif-Marain from geometric centerlines."""
from pathlib import Path
from string import ascii_lowercase, digits
from tempfile import TemporaryDirectory
import argparse
import json
import subprocess
import xml.etree.ElementTree as ET

from fontTools.pens.areaPen import AreaPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from fontTools.fontBuilder import FontBuilder
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString

HERE = Path(__file__).resolve().parent
STROKES = json.loads((HERE / 'strokes.json').read_text())
SVG = 'http://www.w3.org/2000/svg'
STROKE_WIDTH = 30  # Sand-Serif uses 38 units on a 1000-unit em.
GRID_DIGITS = digits[3:9]
TALLY_KEYS = '!@#$%^&*('  # US Shift+1 through Shift+9


def expand_stroke(centerline, temporary, width=STROKE_WIDTH, *, grid=(50, 50, 80)):
    # Center each design grid on the same 40–660 centerline range.
    cx, cy, height = grid
    scale = 620 / height
    svg_pen = SVGPathPen(None)
    parse_path(centerline, TransformPen(svg_pen, (scale, 0, 0, scale,
                                                400 - cx * scale, 350 - cy * scale)))
    svg = ET.Element('svg', xmlns=SVG, width='900', height='700', viewBox='0 0 900 700')
    ET.SubElement(svg, 'path', d=svg_pen.getCommands(), fill='none', stroke='#000000', **{
        'stroke-width': str(width), 'stroke-linecap': 'round', 'stroke-linejoin': 'round',
    })
    source, target = temporary / 'stroke.svg', temporary / 'outline.svg'
    ET.ElementTree(svg).write(source, encoding='utf-8', xml_declaration=True)
    target.unlink(missing_ok=True)
    actions = ('select-all;object-stroke-to-path;path-union;export-type:svg;'
               f'export-filename:{target};export-do')
    result = subprocess.run(['inkscape', str(source), '--batch-process', '--actions=' + actions],
                            capture_output=True, text=True, check=True)
    if not target.is_file():
        raise RuntimeError(result.stderr)
    paths = ET.parse(target).findall(f'.//{{{SVG}}}path')
    if len(paths) != 1 or 'transform' in paths[0].attrib:
        raise ValueError('Unexpected structure in expanded stroke')

    # Keep the vector curves and remove overlapping contours at crossings.
    # Convert SVG's downward y-axis and set TrueType contour winding.
    recording = RecordingPen()
    parse_path(paths[0].attrib['d'], TransformPen(recording, (1, 0, 0, -1, 0, 700)))
    area = AreaPen(None)
    recording.replay(area)
    pen = TTGlyphPen(None)
    recording.replay(Cu2QuPen(pen, max_err=.3, reverse_direction=area.value > 0))
    return pen.glyph()


def ellipse(cx, cy, rx, ry):
    return (f'M {cx + rx} {cy} A {rx} {ry} 0 0 1 {cx - rx} {cy} '
            f'A {rx} {ry} 0 0 1 {cx + rx} {cy} Z')


def circle(cx, cy, radius):
    return ellipse(cx, cy, radius, radius)


def grid_stroke(digit):
    if digit == '0':
        return circle(50, 50, 40)
    return ' '.join(circle(20 + 30 * (index % 3), 20 + 30 * (index // 3), 10)
                    for index in range(int(digit)))


def numeral_stroke(digit):
    """Build a nonary units cell. The 9 key repeats zero at the carry."""
    if digit in '09':
        return circle(50, 50, 40)
    if digit in '12':
        return grid_stroke(digit)
    strokes = [ellipse(50, 20, 40, 10)]
    if digit in '678':
        strokes.append(ellipse(50, 80, 40, 10))
    units = {'4': [(20, 50)], '5': [(50, 50), (20, 80)],
             '7': [(20, 50)], '8': [(20, 50), (50, 50)]}
    strokes.extend(circle(x, y, 10) for x, y in units.get(digit, []))
    return ' '.join(strokes)


def continuous_tallies():
    # Keep the pen on the same curve from the crest into the trough.
    # The slash at six already spans the space for the third wave.
    path = ''
    for offset, closing_mark in [(0, 'M101 25 H11'), (45, 'M15 134 L97 6'), (90, 'M101 115 H11')]:
        path += (f' M18 {43 + offset} c2 -18 12 -36 22 -36 '
                 'c10 0 12 8 16 18 c1.6 4 2.88 7.68 4.928 10.64')
        yield path
        path += ' c3.072 4.44 7.872 7.36 14.072 7.36 c14 0 19 -16 19 -36'
        yield path
        path += ' ' + closing_mark
        yield path


def build(plain):
    family = 'Sand-Marain' if plain else 'Sand-Serif-Marain'
    version = 0.6 if plain else 0.9
    stem = family + '-Regular'
    strokes = json.loads((HERE / 'plain-strokes.json').read_text()) if plain else STROKES
    expected = set(ascii_lowercase) if plain else set(ascii_lowercase) | {'z.loop'}
    assert set(strokes) == expected
    characters = ascii_lowercase + ascii_lowercase.upper() + digits + TALLY_KEYS
    cmap = {ord(c): f'uni{ord(c):04X}' for c in characters}
    alternate = cmap[ord('z')] + '.loop'
    glyphs = {'.notdef': TTGlyphPen(None).glyph(), 'space': TTGlyphPen(None).glyph()}
    cmap[32] = 'space'
    with TemporaryDirectory(prefix='marain-outlines-') as directory:
        for character, path in strokes.items():
            name = alternate if character == 'z.loop' else cmap[ord(character)]
            glyphs[name] = expand_stroke(path, Path(directory))
            capital = 'uni005A.loop' if character == 'z.loop' else cmap[ord(character.upper())]
            glyphs[capital] = expand_stroke(path, Path(directory), width=48)
        for digit in digits:
            name = cmap[ord(digit)]
            glyphs[name] = expand_stroke(numeral_stroke(digit), Path(directory))
            if digit in GRID_DIGITS:
                glyphs[name + '.grid'] = expand_stroke(grid_stroke(digit), Path(directory))
        for key, path in zip(TALLY_KEYS, continuous_tallies(), strict=True):
            glyphs[cmap[ord(key)]] = expand_stroke(path, Path(directory), grid=(56, 70, 128))
    fb = FontBuilder(800, isTTF=True)
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics({name: (900, getattr(glyph, 'xMin', 0)) for name, glyph in glyphs.items()})
    fb.setupHorizontalHeader(ascent=700, descent=-100)
    fb.setupNameTable({'familyName': family, 'styleName': 'Regular',
                       'uniqueFontIdentifier': f'{family}-{version}', 'fullName': family + ' Regular',
                       'psName': stem, 'version': f'Version {version:.3f}', 'copyright': 'Sand contributors, 2026'})
    fb.setupOS2(sTypoAscender=700, sTypoDescender=-100, usWinAscent=700, usWinDescent=100)
    fb.setupPost(isFixedPitch=1)
    features = []
    if not plain:
        features.append(f'feature salt {{ sub uni007A from [{alternate}]; sub uni005A from [uni005A.loop]; }} salt;')
        features.append(f'feature ss01 {{ sub uni007A by {alternate}; sub uni005A by uni005A.loop; }} ss01;')
    substitutions = '\n'.join(f'sub {cmap[ord(digit)]} by {cmap[ord(digit)]}.grid;'
                              for digit in GRID_DIGITS)
    features.append(f'feature ss02 {{ featureNames {{ name "Circle grid"; }};\n{substitutions}\n}} ss02;')
    addOpenTypeFeaturesFromString(fb.font, '\n'.join(features))
    fb.font['head'].fontRevision = version
    for flavor, extension in [(None, '.ttf'), ('woff2', '.woff2')]:
        fb.font.flavor = flavor
        fb.font.save(HERE / (stem + extension))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plain', action='store_true', help='Build Sand-Marain without loops')
    build(parser.parse_args().plain)
