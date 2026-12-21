"""Render the nine units positions and the first carry in Sand-Marain."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

here = Path(__file__).resolve().parent
palette = json.loads((here.parent / 'specimen-colors.json').read_text())
labels = here.parent / 'fonts/Sand-Regular.otf'
title = ImageFont.truetype(str(labels), 38)
label = ImageFont.truetype(str(labels), 30)
face = ImageFont.truetype(str(here / 'Sand-Marain-Regular.ttf'), 138)
assert title.getname() == label.getname() == ('Sand', 'Regular')
assert face.getname() == ('Sand-Marain', 'Regular')
image = Image.new('RGB', (840, 944), palette['background'])
draw = ImageDraw.Draw(image)
draw.text((36, 44), 'Sand-Marain', font=title, anchor='lm', fill=palette['accent'])
draw.text((804, 44), 'Base nine', font=label, anchor='rm', fill=palette['label'])
for index, key in enumerate('123456780'):
    row, col = divmod(index, 3)
    x, y = 36 + col * 260, 94 + row * 218
    draw.rounded_rectangle((x, y, x + 248, y + 206), radius=9, fill=palette['card'])
    draw.text((x + 124, y + 29), key, font=label, anchor='mm', fill=palette['label'])
    draw.text((x + 133, y + 187), key, font=face, anchor='ms', fill=palette['glyph'])
draw.line((36, 764, 804, 764), fill=palette['rule'], width=2)
draw.text((40, 850), '8 + 1 = 10', font=title, anchor='lm', fill=palette['accent'])
draw.text((625, 912), '10', font=face, anchor='ms', fill=palette['glyph'])
image.save(here / 'counting.png')
