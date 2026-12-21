#!/usr/bin/env python3
"""Verify Marain letterforms, numerals and shifted tally keys."""
from pathlib import Path
from string import ascii_letters, ascii_lowercase, ascii_uppercase, digits

from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib import TTFont
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

HERE = Path(__file__).resolve().parent
TTF = HERE / 'Sand-Marain-Regular.ttf'
WOFF2 = HERE / 'Sand-Marain-Regular.woff2'
SHIFT_KEYS = '!@#$%^&*('


def outline(glyphs, name):
    pen = RecordingPen()
    glyphs[name].draw(pen)
    return pen.value


def raster(face, letter, size, features=None):
    image = Image.new('L', (2 * size, 2 * size))
    ImageDraw.Draw(image).text((size // 10, size), letter, font=face, fill=255,
                              anchor='ls', features=features)
    return np.asarray(image)


def enclosed_regions(bits):
    labels, _ = ndimage.label(~np.pad(bits, 1))
    areas = np.bincount(labels.ravel())
    areas[0] = areas[labels[0, 0]] = 0
    return int(np.count_nonzero(areas > 2))


def check_grid_feature(font):
    cmap = font.getBestCmap()
    table = font['GSUB'].table
    record = next(record for record in table.FeatureList.FeatureRecord if record.FeatureTag == 'ss02')
    mapping = {}
    for index in record.Feature.LookupListIndex:
        for subtable in table.LookupList.Lookup[index].SubTable:
            mapping.update(subtable.mapping)
    expected = {cmap[ord(digit)]: cmap[ord(digit)] + '.grid' for digit in digits[3:9]}
    assert mapping == expected


def check_ring_positions(mask, locations):
    count = len(locations)
    labels, components = ndimage.label(mask, structure=np.ones((3, 3)))
    assert components == enclosed_regions(mask) == count, (components, count)
    centers = np.asarray(ndimage.center_of_mass(mask, labels, range(1, count + 1)))
    expected = np.asarray([(1000 - y * 1.25, 100 + x * 1.25) for x, y in locations])
    distances = np.linalg.norm(expected[:, None, :] - centers[None, :, :], axis=2)
    assert np.max(np.min(distances, axis=1)) <= 2, centers
    return labels


def check_tallies(path):
    # One point unique to each stroke of the 112 by 140 tally drawing.
    # The full-height slash passes (64, 58). The bottom bar ends at (11, 115).
    points = [(40, 7), (94, 7), (11, 25),
              (40, 52), (94, 52), (64, 58),
              (56, 115), (94, 97), (11, 115)]
    face = ImageFont.truetype(str(path), 800, layout_engine=ImageFont.Layout.RAQM)
    for count, key in enumerate(SHIFT_KEYS, 1):
        mask = raster(face, key, 800) > 127
        hits = [mask[round(450 + (y - 70) * 620 / 128), round(480 + (x - 56) * 620 / 128)]
                for x, y in points]
        assert hits == [index < count for index in range(9)], (path, key, hits)
    for size in (12, 16, 20, 32):
        face = ImageFont.truetype(str(path), size, layout_engine=ImageFont.Layout.RAQM)
        masks = [raster(face, key, size) for key in SHIFT_KEYS]
        assert all(mask.any() for mask in masks)
        assert len({mask.tobytes() for mask in masks}) == 9, (path, size)
        for key, mask in zip(SHIFT_KEYS, masks):
            assert np.array_equal(mask, raster(face, key, size, ['ss02'])), (path, size, key)


def check_shorthand(mask, digit):
    if digit in '09':
        check_ring_positions(mask, [(400, 350)])
        y, x = np.where(mask)
        assert np.ptp(x) > 800 and abs(int(np.ptp(y)) - int(np.ptp(x))) < 3
        return
    top, middle, bottom = 582.5, 350, 117.5
    left, center = 167.5, 400
    positions = {
        '1': [(left, top)],
        '2': [(left, top), (center, top)],
        '3': [(center, top)],
        '4': [(center, top), (left, middle)],
        '5': [(center, top), (center, middle), (left, bottom)],
        '6': [(center, top), (center, bottom)],
        '7': [(center, top), (left, middle), (center, bottom)],
        '8': [(center, top), (left, middle), (center, middle), (center, bottom)],
    }
    labels = check_ring_positions(mask, positions[digit])
    for y, x in ndimage.find_objects(labels):
        wide = (x.stop - x.start) > 2.5 * (y.stop - y.start)
        row = round((y.start + y.stop) / 2)
        assert wide == (int(digit) >= 3 and row < 400 or int(digit) >= 6 and row > 700), digit


def check_game():
    path = HERE / 'RFL-Marain-Regular.ttf'
    desktop, web = TTFont(path), TTFont(path.with_suffix('.woff'))
    cmap = desktop.getBestCmap()
    assert set(range(32, 127)) <= cmap.keys()
    assert cmap == web.getBestCmap()
    assert desktop['hmtx'].metrics == web['hmtx'].metrics
    for font in (desktop, web):
        assert font['name'].getDebugName(1) == 'RFL Marain'
        assert font['head'].unitsPerEm == 800
        assert (font['hhea'].ascent, font['hhea'].descent) == (700, -100)
    assert outline(desktop.getGlyphSet(), cmap[48]) == outline(desktop.getGlyphSet(), cmap[57])
    for name in desktop.getGlyphOrder():
        assert outline(desktop.getGlyphSet(), name) == outline(web.getGlyphSet(), name)
        glyph = desktop['glyf'][name]
        if glyph.numberOfContours:
            assert 0 <= glyph.xMin < glyph.xMax <= desktop['hmtx'][name][0], name
            assert -100 <= glyph.yMin < glyph.yMax <= 700, name
    face = ImageFont.truetype(str(path), 1000)
    for digit in digits:
        check_shorthand(raster(face, digit, 1000) > 127, digit)
    for size in (12, 16, 20, 32):
        face = ImageFont.truetype(str(path), size)
        for keys in (digits[:9], ascii_lowercase, ascii_uppercase, SHIFT_KEYS):
            assert len({raster(face, k, size).tobytes() for k in keys}) == len(keys)
    print('RFL Marain matches in TTF and WOFF with a full zero ring and one ellipse per triple.')


def check_numerals(desktop):
    cmap = desktop.getBestCmap()
    glyphs = desktop.getGlyphSet()
    serif_path = HERE / 'Sand-Serif-Marain-Regular.ttf'
    fonts = (TTFont(serif_path), TTFont(serif_path.with_suffix('.woff2')))
    for font in fonts:
        assert font.getBestCmap() == cmap
        check_grid_feature(font)
        for digit in digits + SHIFT_KEYS:
            name = cmap[ord(digit)]
            names = [name, name + '.grid'] if digit in digits[3:9] else [name]
            for name in names:
                assert outline(font.getGlyphSet(), name) == outline(glyphs, name), digit
                assert font['hmtx'][name] == desktop['hmtx'][name], digit

    for path in (TTF, serif_path):
        check_tallies(path)
        face = ImageFont.truetype(str(path), 1000, layout_engine=ImageFont.Layout.RAQM)
        for digit in digits:
            count = max(1, int(digit) % 9)
            mask = raster(face, digit, 1000) > 127
            locations = [(400, 350)] if digit in '09' else [
                (167.5 + 232.5 * (index % 3), 582.5 - 232.5 * (index // 3))
                for index in range(count)
            ]
            check_shorthand(mask, digit)
            alternate = raster(face, digit, 1000, ['ss02']) > 127
            if digit in '0129':
                assert np.array_equal(mask, alternate), digit
                continue
            check_ring_positions(alternate, locations)

        for size in (12, 16, 20, 32):
            face = ImageFont.truetype(str(path), size, layout_engine=ImageFont.Layout.RAQM)
            for feature in (None, ['ss02']):
                masks = {raster(face, digit, size, feature).tobytes() for digit in digits}
                assert len(masks) == 9, (path, size, feature)

    zero = desktop['glyf'][cmap[ord('0')]]
    one = desktop['glyf'][cmap[ord('1')]]
    assert zero.xMax - zero.xMin > 3 * (one.xMax - one.xMin)
    print('Both families match for circles, nonary ellipses and all nine shifted tallies.')


def main():
    desktop, web = TTFont(TTF), TTFont(WOFF2)
    cmap = desktop.getBestCmap()
    assert set(cmap) == {ord(c) for c in ascii_letters + digits + ' ' + SHIFT_KEYS}
    assert cmap == web.getBestCmap()
    assert desktop.getGlyphOrder() == web.getGlyphOrder()
    for font in (desktop, web):
        assert font['name'].getDebugName(1) == 'Sand-Marain'
        assert font['head'].unitsPerEm == 800
        assert {record.FeatureTag for record in font['GSUB'].table.FeatureList.FeatureRecord} == {'ss02'}
        check_grid_feature(font)
        assert all(advance == 900 for advance, _ in font['hmtx'].metrics.values())
    assert desktop['hmtx'].metrics == web['hmtx'].metrics

    original, compressed = desktop.getGlyphSet(), web.getGlyphSet()
    assert outline(desktop.getGlyphSet(), cmap[48]) == outline(desktop.getGlyphSet(), cmap[57])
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
    print('All 52 plain letter glyphs are loop-free. TTF and WOFF2 match, with distinct masks at 12–32px.')
    check_numerals(desktop)
    check_game()


if __name__ == '__main__':
    main()
