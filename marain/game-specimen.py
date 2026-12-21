"""Typeset the game face with Sand 30ppm labels for the key chart."""
import json
from pathlib import Path
from string import ascii_lowercase, digits

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
colors = json.loads((HERE.parent / 'specimen-colors.json').read_text())
LABELS = HERE.parent / 'fonts/Sand-Regular.otf'
GAME = HERE / 'RFL-Marain-Regular.ttf'


def main():
    title = ImageFont.truetype(str(LABELS), 46)
    label = ImageFont.truetype(str(LABELS), 27)
    letters = ImageFont.truetype(str(GAME), 80)
    numbers = ImageFont.truetype(str(GAME), 123)
    assert title.getname() == label.getname() == ('Sand', 'Regular')
    assert letters.getname() == numbers.getname() == ('RFL Marain', 'Regular')
    page = Image.new('RGB', (1664, 984), colors['background'])
    draw = ImageDraw.Draw(page)
    draw.text((50, 30), 'RFL Marain', font=title, fill=colors['accent'])
    draw.text((1614, 57), 'Game face   /   2.1', font=label, anchor='rm', fill=colors['label'])
    for row, symbols in enumerate((digits[1:9] + '0', ascii_lowercase[:13], ascii_lowercase[13:])):
        top = (120, 372, 676)[row]
        step = 1560 / len(symbols)
        for i, key in enumerate(symbols):
            x = 52 + (i + .5) * step
            draw.rounded_rectangle((x - step/2 + 3, top, x + step/2 - 3, top + (208 if not row else 266)),
                                   radius=7, fill=colors['card'])
            draw.text((x, top + 16), key, font=label, anchor='mt', fill=colors['label'])
            if row:
                draw.text((x + 5, top + 126), key, font=letters, anchor='ms', fill=colors['glyph'])
                draw.text((x + 5, top + 238), key.upper(), font=letters, anchor='ms', fill=colors['glyph'])
            else:
                draw.text((x + 8, top + 171), key, font=numbers, anchor='ms', fill=colors['glyph'])
    page.save(HERE / 'rfl-marain.png')


if __name__ == '__main__':
    main()
