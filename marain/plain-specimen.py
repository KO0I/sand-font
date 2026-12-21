#!/usr/bin/env python3
"""Render the Sand-Marain alphabet in both cases."""
import argparse
from pathlib import Path
from string import ascii_lowercase

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
LABEL_FONT = Path.home() / '.local/share/fonts/Sand30ppm-Regular.otf'


def render(font_path, output):
    label = ImageFont.truetype(str(LABEL_FONT), 30)
    title = ImageFont.truetype(str(LABEL_FONT), 52)
    assert label.getname()[0] == title.getname()[0] == 'Sand'
    face = ImageFont.truetype(str(font_path), 94)
    ink, muted = '#152529', '#50626a'
    image = Image.new('RGB', (1940, 1000), '#f4f1e9')
    draw = ImageDraw.Draw(image)
    draw.text((42, 28), 'SAND-MARAIN v0.1', font=title, fill=ink)
    draw.text((42, 92), 'Lowercase above / capitals below', font=label, fill=muted)
    for index, character in enumerate(ascii_lowercase):
        row, col = divmod(index, 13)
        x, y = 40 + col * 143, 150 + row * 405
        draw.rounded_rectangle((x, y, x + 135, y + 385), radius=7, fill='#fffefa')
        for letter, offset in ((character, 0), (character.upper(), 184)):
            draw.text((x + 67, y + offset + 12), letter,
                      font=label, anchor='mt', fill=muted)
            draw.text((x + 73, y + offset + 146), letter,
                      font=face, anchor='ms', fill=ink)
    image.save(output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--font', type=Path, default=HERE / 'Sand-Marain-Regular.ttf')
    parser.add_argument('--output', type=Path, default=HERE / 'sand-marain-alphabet.png')
    args = parser.parse_args()
    render(args.font, args.output)
