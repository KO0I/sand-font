"""Build the RFL Marain game face and its compact webfont."""
import json
from pathlib import Path
from string import ascii_lowercase, digits, punctuation
from tempfile import TemporaryDirectory

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

from build import HERE, expand_stroke, handwriting_numeral_stroke, numeral_stroke


# The HUD uses narrow punctuation and wider letters. Preserve those advances
# when switching scripts, including real punctuation on the number row.
MARKS = {
    '!': (300, 'M50 10 V63 M50 86 V88'),
    '"': (600, 'M36 10 V32 M64 10 V32'),
    '#': (700, 'M41 14 L32 86 M68 14 L59 86 M22 37 H78 M22 63 H78'),
    '$': (700, 'M72 26 C45 7 11 31 46 47 S60 94 26 74 M50 10 V90'),
    '%': (700, 'M23 87 L77 13 M45 26 A11 13 0 1 1 23 26 A11 13 0 1 1 45 26 Z '
               'M77 74 A11 13 0 1 1 55 74 A11 13 0 1 1 77 74 Z'),
    '&': (700, 'M77 87 L39 41 C11 11 70 0 63 30 C60 44 22 48 23 69 C24 95 65 93 75 55'),
    "'": (300, 'M53 10 L47 32'),
    '(': (600, 'M62 10 Q26 50 62 90'),
    ')': (600, 'M38 10 Q74 50 38 90'),
    '*': (700, 'M50 18 V72 M26 31 L74 59 M26 59 L74 31'),
    '+': (900, 'M50 10 V90 M10 50 H90'),
    ',': (600, 'M55 78 Q55 90 43 99'),
    '-': (900, 'M15 50 H85'),
    '.': (400, 'M50 86 V88'),
    '/': (700, 'M22 90 L78 10'),
    ':': (300, 'M50 29 V31 M50 69 V71'),
    ';': (400, 'M50 29 V31 M54 70 Q54 81 44 88'),
    '<': (700, 'M74 15 L24 50 L74 85'),
    '=': (700, 'M22 37 H78 M22 63 H78'),
    '>': (700, 'M26 15 L76 50 L26 85'),
    '?': (900, 'M22 29 C23 2 78 2 78 29 C78 51 50 46 50 65 M50 86 V88'),
    '@': (700, 'M62 37 V62 Q72 69 76 55 C86 3 23 -6 22 49 Q21 99 67 86 '
               'M62 49 A12 15 0 1 1 38 49 A12 15 0 1 1 62 49 Z'),
    '[': (600, 'M65 10 H36 V90 H65'),
    '\\': (700, 'M22 10 L78 90'),
    ']': (600, 'M35 10 H64 V90 H35'),
    '^': (700, 'M25 42 L50 10 L75 42'),
    '_': (900, 'M10 90 H90'),
    '`': (700, 'M37 10 L58 29'),
    '{': (700, 'M65 10 C36 10 62 50 29 50 C62 50 36 90 65 90'),
    '|': (700, 'M50 10 V90'),
    '}': (700, 'M35 10 C64 10 38 50 71 50 C38 50 64 90 35 90'),
    '~': (700, 'M22 53 C38 21 62 79 78 47'),
    '…': (900, 'M16 86 V88 M50 86 V88 M84 86 V88'),
    '°': (600, 'M65 25 A15 15 0 1 1 35 25 A15 15 0 1 1 65 25 Z'),
}


def build_game():
    """Give the curved forms extra stroke weight for small, moving readouts."""
    letters = json.loads((HERE / 'plain-strokes.json').read_text())
    assert set(letters) == set(ascii_lowercase) and set(punctuation) <= MARKS.keys()
    glyphs = {'.notdef': TTGlyphPen(None).glyph(), 'space': TTGlyphPen(None).glyph()}
    metrics = {'.notdef': (600, 0), 'space': (500, 0)}
    cmap = {32: 'space'}
    with TemporaryDirectory(prefix='rfl-outline-') as directory:
        def add(key, path, width, advance=900):
            name = f'uni{ord(key):04X}'
            # Center narrow marks on their own cell, keeping the same trailing gap.
            center = 50 + (900 - advance) / (2 * 7.75)
            glyph = expand_stroke(path, Path(directory), width, grid=(center, 50, 80))
            glyphs[name] = glyph
            glyph.recalcBounds(None)
            metrics[name] = (advance, glyph.xMin)
            cmap[ord(key)] = name

        for key, path in letters.items():
            add(key, path, 54)
            add(key.upper(), path, 72)
        add('0', numeral_stroke('0'), 54)
        for key in digits[1:]:
            add(key, handwriting_numeral_stroke(key), 48)
        for key, (advance, path) in MARKS.items():
            add(key, path, 54, advance)
        for alternate, key in [('’', "'"), ('‘', "'"), ('“', '"'), ('”', '"'), ('−', '-')]:
            cmap[ord(alternate)] = cmap[ord(key)]

    fb = FontBuilder(800, isTTF=True)
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=700, descent=-100)
    fb.setupNameTable({'familyName': 'RFL Marain', 'styleName': 'Regular',
                       'uniqueFontIdentifier': 'RFL-Marain-2.0', 'fullName': 'RFL Marain Regular',
                       'psName': 'RFL-Marain-Regular', 'version': 'Version 2.000',
                       'copyright': 'Sand contributors, 2026',
                       'licenseDescription': 'GPL-3.0-only with the Sand font embedding permission',
                       'licenseInfoURL': 'https://github.com/KO0I/sand-font/blob/main/FONT-EXCEPTION.md'})
    fb.setupOS2(sTypoAscender=700, sTypoDescender=-100, usWinAscent=700, usWinDescent=100)
    fb.setupPost()
    fb.font['head'].fontRevision = 2.0
    for flavor in (None, 'woff'):
        fb.font.flavor = flavor
        fb.font.save(HERE / ('RFL-Marain-Regular.' + (flavor or 'ttf')))


if __name__ == '__main__':
    build_game()
