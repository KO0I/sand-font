"""Compare Unicode inventories, outlines, and rasterized signs in both formats."""
import argparse
from io import BytesIO
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import ImageFont

from .repertoire import FACES, FONTS, AEGEAN, stem


def verify_unicode(path):
    scripts = {'Egyptian_Hieroglyphs': 'Egyptian', 'Linear_A': 'Linear A', 'Linear_B': 'Linear B'}
    expected = {name: set() for name in FACES}
    for row in path.read_text().splitlines():
        if ';' not in row.partition('#')[0]:
            continue
        entry, _, comment = row.partition('#')
        interval, script = map(str.strip, entry.split(';'))
        ends = interval.split('..')
        points = range(int(ends[0], 16), int(ends[-1], 16) + 1)
        if script in scripts and comment.strip().startswith('Lo'):
            expected[scripts[script]].update(points)
        if script == 'Common' and 'AEGEAN ' in comment:
            for name in ('Linear A', 'Linear B'):
                expected[name].update(points)
    for name, codes in FACES.items():
        inventory = set(codes)
        if name == 'Egyptian':
            inventory.update(range(0x13441, 0x13447))
        assert expected[name] == inventory, (name, expected[name] ^ inventory)


def render(name, ext):
    codes = FACES[name]
    with TTFont(FONTS / f'{stem(name)}.{ext}') as font:
        cmap = font.getBestCmap()
        assert font['name'].getBestFamilyName() == 'Sand ' + name
        assert font['cmap'].getcmap(3, 10).format == 12
        expected = set(codes) | {32}
        if name == 'Egyptian':
            expected.update(range(0x13441, 0x13447))
            for cp in (0x13441, 0x13442):
                assert not font['glyf'][cmap[cp]].numberOfContours
            codes += tuple(range(0x13443, 0x13447))
        assert set(cmap) == expected, expected ^ set(cmap)
        for cp in codes:
            glyph = font['glyf'][cmap[cp]]
            assert font['hmtx'][cmap[cp]] == (800, glyph.xMin)
            assert 0 <= glyph.xMin < glyph.xMax <= 800, hex(cp)
            assert 0 <= glyph.yMin < glyph.yMax <= 700, hex(cp)
        buffer = BytesIO()
        font.flavor = None
        font.save(buffer)
        face = ImageFont.truetype(BytesIO(buffer.getvalue()), 64, layout_engine=ImageFont.Layout.BASIC)
        masks = {cp: bytes(face.getmask(chr(cp), mode='L')) for cp in codes}
        assert all(any(mask) for mask in masks.values())
        assert len(set(masks.values())) == len(masks)
        return masks


def check():
    shared = []
    for name, codes in FACES.items():
        desktop = render(name, 'ttf')
        assert desktop == render(name, 'woff2')
        if name.startswith('Linear'):
            shared.append([desktop[cp] for cp in AEGEAN])
        print(f'Sand {name} passed for {len(codes)} signs', flush=True)
    assert shared[0] == shared[1]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scripts', type=Path, nargs='?', help='Unicode Scripts.txt')
    args = parser.parse_args()
    if args.scripts:
        verify_unicode(args.scripts)
    check()
