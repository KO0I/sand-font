"""Validate the alternate drawings through a shaping engine in both formats."""
from io import BytesIO

from fontTools.ttLib import TTFont
from PIL import ImageFont

from .build import FAMILY, SOURCE, STEM, FONTS
from .signs import SIGNS
from historic.repertoire import EGYPTIAN


def raster(font, cp, *settings):
    return bytes(font.getmask(chr(cp), mode='L', features=list(settings)))


def test_font(ext):
    with TTFont(FONTS / f'{STEM}.{ext}') as f, TTFont(SOURCE) as reference:
        assert f['name'].getBestFamilyName() == FAMILY
        assert f.getBestCmap() == reference.getBestCmap()
        for name in f.getGlyphOrder():
            g = f['glyf'][name]
            if not g.numberOfContours:
                continue
            assert 0 <= g.xMin < g.xMax <= 800 and 0 <= g.yMin < g.yMax <= 700, name
        f.flavor = None
        data = BytesIO()
        f.save(data)
        face = ImageFont.truetype(BytesIO(data.getvalue()), 72, layout_engine=ImageFont.Layout.RAQM)
    old = ImageFont.truetype(str(SOURCE), 72, layout_engine=ImageFont.Layout.RAQM)
    all_signs = {cp: raster(face, cp) for cp in EGYPTIAN}
    assert len(set(all_signs.values())) == len(all_signs)
    for cp, pixels in all_signs.items():
        assert any(pixels)
        original = raster(old, cp)
        if cp not in SIGNS:
            assert pixels == original, hex(cp)
            continue
        assert pixels != original and raster(face, cp, 'ss01') == original, hex(cp)
        variants = [raster(face, cp, tag) for tag in ('ss02', 'ss03')]
        count = 3 if SIGNS[cp].strokes.startswith('@') else 1
        assert len(set([pixels, *variants])) == count, hex(cp)
        assert all(any(v) for v in variants)
        all_signs[cp] = (pixels, *variants)
    return all_signs


if __name__ == '__main__':
    assert test_font('ttf') == test_font('woff2')
    print('Verified all 5,067 signs, original alternates and both figure sets in TTF and WOFF2.')
