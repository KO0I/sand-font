#!/usr/bin/env python3
"""Verify the plain Marain family and its loop-free glyphs."""
from pathlib import Path
from string import ascii_letters, ascii_lowercase, ascii_uppercase

from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib import TTFont
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

HERE = Path(__file__).resolve().parent
TTF = HERE / 'Sand-Marain-Regular.ttf'
WOFF2 = HERE / 'Sand-Marain-Regular.woff2'


def outline(glyphs, name):
    pen = RecordingPen()
    glyphs[name].draw(pen)
    return pen.value


def raster(face, letter, size):
    image = Image.new('L', (2 * size, 2 * size))
    ImageDraw.Draw(image).text((size // 10, size), letter, font=face, fill=255, anchor='ls')
    return np.asarray(image)


def enclosed_regions(bits):
    labels, _ = ndimage.label(~np.pad(bits, 1))
    areas = np.bincount(labels.ravel())
    areas[0] = areas[labels[0, 0]] = 0
    return int(np.count_nonzero(areas > 2))


def main():
    desktop, web = TTFont(TTF), TTFont(WOFF2)
    cmap = desktop.getBestCmap()
    assert set(cmap) == {ord(c) for c in ascii_letters + ' '}
    assert cmap == web.getBestCmap()
    assert desktop.getGlyphOrder() == web.getGlyphOrder()
    for font in (desktop, web):
        assert font['name'].getDebugName(1) == 'Sand-Marain'
        assert font['head'].unitsPerEm == 800
        assert 'GSUB' not in font
        assert all(advance == 900 for advance, _ in font['hmtx'].metrics.values())
    assert desktop['hmtx'].metrics == web['hmtx'].metrics

    original, compressed = desktop.getGlyphSet(), web.getGlyphSet()
    for name in desktop.getGlyphOrder():
        assert outline(original, name) == outline(compressed, name), name

    face = ImageFont.truetype(str(TTF), 1000)
    for letter in ascii_letters:
        glyph = desktop['glyf'][cmap[ord(letter)]]
        expected = 2 if letter.lower() == 'y' else 1
        assert glyph.numberOfContours == expected, (letter, glyph.numberOfContours)
        mask = raster(face, letter, 1000) > 127
        assert enclosed_regions(mask) == 0, letter
        assert ndimage.label(mask, structure=np.ones((3, 3)))[1] == expected, letter

    for size in (12, 16, 20, 32):
        face = ImageFont.truetype(str(TTF), size)
        for alphabet in (ascii_lowercase, ascii_uppercase):
            masks = {raster(face, letter, size).tobytes() for letter in alphabet}
            assert len(masks) == 26, (size, alphabet)
    print('All 52 glyphs are loop-free. TTF and WOFF2 match, with distinct masks at 12–32px.')


if __name__ == '__main__':
    main()
