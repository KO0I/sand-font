"""Render the same Unicode signs with the available stylistic sets."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .build import FAMILY, FONTS, STEM
from .signs import SIGNS

CANVAS = '#191822'
CARD = '#242330'
RULE = '#393642'
INK = '#edf5f5'
LABEL = '#b5c5cb'
CYAN = '#00ffff'


def proof():
    image = Image.new('RGB', (1320, 1070), CANVAS)
    pen = ImageDraw.Draw(image)
    regular = FONTS / 'Sand-Regular.otf'
    installed = Path.home() / '.local/share/fonts/Sand30ppm-Regular.otf'
    if installed.is_file():
        assert installed.read_bytes() == regular.read_bytes()
        regular = installed

    def label(x, y, text, size=28, color=LABEL, anchor='mm'):
        face = ImageFont.truetype(str(regular), size)
        assert face.getname() == ('Sand', 'Regular')
        pen.text((x, y), text, font=face, fill=color, anchor=anchor)

    def sign(x, y, code, size, feature=None):
        face = ImageFont.truetype(str(FONTS / (STEM + '.ttf')), size)
        assert face.getname() == (FAMILY, 'Regular')
        pen.text((x, y + round(.44*size)), chr(code), font=face, anchor='ms',
                 features=[feature] if feature else [], fill=LABEL if feature == 'ss01' else INK)

    label(44, 59, FAMILY, 48, CYAN, 'lm')
    label(1276, 59, '114 new signs', 30, LABEL, 'rm')
    pen.line((44, 109, 1276, 109), RULE, 2)
    columns = [('Original', 'ss01'), ('Nonbinary', None), ('Masculine', 'ss02'), ('Feminine', 'ss03')]
    for j, (title, _) in enumerate(columns):
        label(440+237*j, 148, title)
    for i, cp in enumerate([0x13043, 0x13610, 0x1352E]):
        y = 272+i*189
        label(44, y-18, SIGNS[cp].future, 25, INK, 'lm')
        label(44, y+23, f'U+{cp:05X}', 24, LABEL, 'lm')
        for j, (_, feature) in enumerate(columns):
            x = 440+237*j
            pen.rounded_rectangle((x-114, y-90, x+114, y+90), 10, CARD)
            sign(x, y, cp, 169, feature)
    pen.line((44, 775, 1276, 775), RULE, 2)
    for i, cp in enumerate([0x1333E,0x131E3,0x142A2,0x13338,0x1329A]):
        x = 164+i*248
        pen.rounded_rectangle((x-120, 806, x+120, 1032), 10, CARD)
        sign(x, 895, cp, 158)
        label(x, 995, SIGNS[cp].future, 24)
    image.save(Path(__file__).with_name('specimen.png'))


if __name__ == '__main__':
    proof()
