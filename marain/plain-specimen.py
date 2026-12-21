#!/usr/bin/env python3
"""Render a Marain font's alphabet and numerals."""
import argparse
import json
from pathlib import Path
from string import ascii_lowercase, digits

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

from build import TALLY_KEYS

HERE = Path(__file__).resolve().parent
colors = json.loads((HERE.parent / 'specimen-colors.json').read_text())
LABEL_FONT = HERE.parent / 'fonts/Sand-Regular.otf'


def render(font_path, output, numerals_output=None):
    label = ImageFont.truetype(str(LABEL_FONT), 30)
    title = ImageFont.truetype(str(LABEL_FONT), 52)
    assert label.getname() == title.getname() == ('Sand', 'Regular')
    face = ImageFont.truetype(str(font_path), 94)
    numeral_face = ImageFont.truetype(str(font_path), 144, layout_engine=ImageFont.Layout.RAQM)
    with TTFont(font_path) as font:
        version = font['head'].fontRevision
    ink, muted = colors['glyph'], colors['label']
    image = Image.new('RGB', (1940, 1820), colors['background'])
    draw = ImageDraw.Draw(image)
    draw.text((42, 28), f'{face.getname()[0].upper()} v{version:.1f}', font=title, fill=colors['accent'])
    draw.text((42, 92), 'Lowercase above / capitals below', font=label, fill=muted)
    for index, character in enumerate(ascii_lowercase):
        row, col = divmod(index, 13)
        x, y = 40 + col * 143, 150 + row * 405
        draw.rounded_rectangle((x, y, x + 135, y + 385), radius=7, fill=colors['card'])
        for letter, offset in ((character, 0), (character.upper(), 184)):
            draw.text((x + 67, y + offset + 12), letter,
                      font=label, anchor='mt', fill=muted)
            draw.text((x + 73, y + offset + 146), letter,
                      font=face, anchor='ms', fill=ink)
    for y, heading, keys, features in ((1016, 'Base nine', digits[1:9] + '0', None),
                                        (1296, 'Circle grid', digits[1:9] + '0', ['ss02']),
                                        (1576, 'Continuous tallies', TALLY_KEYS, None)):
        draw.text((42, y - 46), heading, font=label, fill=colors['heading'])
        step = 1870 // len(keys)
        for index, key in enumerate(keys):
            x = 40 + index * step
            center = x + (step - 10) // 2
            caption = key if key.isdigit() else f'Shift+{index + 1}'
            draw.rounded_rectangle((x, y, x + step - 10, y + 204), radius=7, fill=colors['card'])
            draw.text((center, y + 12), caption, font=label, anchor='mt', fill=muted)
            draw.text((center + 10, y + 179), key, font=numeral_face, anchor='ms',
                      fill=ink, features=features)
    image.save(output)
    if numerals_output is not None:
        image.crop((0, 960, image.width, image.height)).save(numerals_output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--font', type=Path, default=HERE / 'Sand-Marain-Regular.ttf')
    parser.add_argument('--output', type=Path, default=HERE / 'sand-marain-alphabet.png')
    parser.add_argument('--numerals-output', type=Path)
    args = parser.parse_args()
    render(args.font, args.output, args.numerals_output)
