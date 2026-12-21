"""Typeset a compact proof with the ChipChirp palette and Sand Regular captions."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from .repertoire import ROOT, FONTS, stem

GROUPS = [
    ('Egyptian', '1,072 basic  /  3,995 extended',
     [0x13000, 0x13080, 0x13143, 0x131a3, 0x131b8, 0x13274, 0x132f9, 0x1346e,
      0x13731, 0x138ae, 0x139b1, 0x13aa0, 0x13c53, 0x13dd6, 0x14001, 0x143fa]),
    ('Linear A', '341 signs', [0x10600, 0x10604, 0x1061f, 0x10623, 0x1063a, 0x1064f, 0x10676, 0x10767]),
    ('Linear B', '88 syllabary signs  /  123 ideograms',
     [0x10000, 0x10001, 0x10002, 0x10010, 0x10030, 0x10080, 0x100a4, 0x100f1]),
]


def specimen():
    palette = json.loads((ROOT / 'specimen-colors.json').read_text())
    canvas = Image.new('RGB', (1536, 1080), palette['background'])
    draw = ImageDraw.Draw(canvas)
    labels = FONTS / 'Sand-Regular.otf'
    installed = Path.home() / '.local/share/fonts/Sand30ppm-Regular.otf'
    if installed.exists():
        assert installed.read_bytes() == labels.read_bytes()
        labels = installed

    def caption(x, y, content, size, color, anchor):
        face = ImageFont.truetype(str(labels), size)
        assert face.getname() == ('Sand', 'Regular')
        draw.text((x, y), content, font=face, fill=palette[color], anchor=anchor)

    y = 32
    for name, coverage, sample in GROUPS:
        face = ImageFont.truetype(str(FONTS / (stem(name)+'.ttf')), 126,
                                  layout_engine=ImageFont.Layout.BASIC)
        assert face.getname() == ('Sand ' + name, 'Regular')
        caption(51, y+28, 'Sand '+name, 44, 'accent', 'lm')
        caption(1484, y+28, coverage, 28, 'label', 'rm')
        y += 74
        for i, code in enumerate(sample):
            x = 52 + (i % 8)*180
            top = y + (i//8)*193
            draw.rounded_rectangle((x, top, x+171, top+184), 9, fill=palette['card'])
            draw.text((x+86, top+125), chr(code), font=face, fill=palette['glyph'], anchor='ms')
            caption(x+86, top+157, f'U+{code:05X}', 23, 'label', 'mm')
        y += len(sample)//8 * 193 + 20
    canvas.save(Path(__file__).with_name('specimen.png'))


if __name__ == '__main__':
    specimen()
