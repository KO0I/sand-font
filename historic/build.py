"""Build the three Sand display fonts from the documented OFL inputs."""
import argparse
import multiprocessing
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

from egyptian.signs import signs
from egyptian.build import draw_originals
from .repertoire import FACES, AEGEAN, FONTS, SOURCES, stem
from .trace import redraw, outline, lost_sign


def trace(job):
    source, code = job
    try:
        return outline(redraw(source, code))
    except Exception as error:
        raise ValueError(f'Failed to draw U+{code:05X}') from error


def write(script, drawings, copyright):
    family = 'Sand ' + script
    name = stem(script)
    glyphs = {'.notdef': TTGlyphPen(None).glyph(), 'space': TTGlyphPen(None).glyph()}
    cmap = {32: 'space'}
    for code in FACES[script]:
        key = f'u{code:05X}'
        glyphs[key] = drawings[code]
        cmap[code] = key

    if script == 'Egyptian':
        cmap[0x13441] = 'space'
        cmap[0x13442] = 'halfspace'
        glyphs['halfspace'] = TTGlyphPen(None).glyph()
        # Full, half, tall and wide lost signs are filled blocks.
        for code, (width, height) in enumerate(((310, 310), (155, 155), (155, 310), (310, 155)), 0x13443):
            key = f'u{code:05X}'
            cmap[code] = key
            glyphs[key] = outline(lost_sign(width, height))

    builder = FontBuilder(800, isTTF=True)
    builder.setupGlyphOrder(list(glyphs))
    builder.setupCharacterMap(cmap)
    builder.setupGlyf(glyphs)
    builder.setupHorizontalMetrics({key: (400 if key == 'halfspace' else 800, getattr(g, 'xMin', 0)) for key, g in glyphs.items()})
    builder.setupHorizontalHeader(ascent=700, descent=-100)
    builder.setupNameTable({
        'familyName': family, 'styleName': 'Regular', 'fullName': family + ' Regular',
        'psName': name, 'uniqueFontIdentifier': name + '-0.200',
        'version': 'Version 0.200', 'copyright': copyright + '\nSand contributors, 2026',
        'licenseDescription': 'This Font Software is licensed under the SIL Open Font License, Version 1.1.',
        'licenseInfoURL': 'https://openfontlicense.org/',
    })
    builder.setupOS2(sTypoAscender=700, sTypoDescender=-100, usWinAscent=700,
                     usWinDescent=100, fsType=0)
    builder.setupPost(isFixedPitch=int(script != 'Egyptian'))
    font = builder.font
    font['head'].fontRevision = 0.2
    for flavor, extension in [(None, 'ttf'), ('woff2', 'woff2')]:
        font.flavor = flavor
        font.save(FONTS / f'{name}.{extension}')
        print(f'{name}.{extension}: {len(drawings)} signs', flush=True)


def build(sources, workers):
    with ProcessPoolExecutor(workers, mp_context=multiprocessing.get_context("spawn")) as pool:
        for script in ('Linear B', 'Linear A', 'Egyptian'):
            source = sources / SOURCES[script]
            with TTFont(source) as f:
                copyright = f['name'].getDebugName(0).split('\n')[0]
                if script == 'Linear A':
                    copyright += '\nCopyright 2022 The Noto Project Authors (https://github.com/notofonts/linear-b)'
            codes = [c for c in FACES[script] if chr(c) not in signs]
            jobs = [(sources / SOURCES['Linear B'] if c in AEGEAN else source, c) for c in codes]
            glyphs = dict(zip(codes, pool.map(trace, jobs, chunksize=16), strict=True))
            if script == 'Egyptian':
                glyphs.update(draw_originals())
            write(script, glyphs, copyright)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sources', type=Path)
    parser.add_argument('--workers', type=int, default=6)
    args = parser.parse_args()
    build(args.sources, args.workers)
