#!/usr/bin/env python3
"""Show the original Sand alphabet, numbers, programming characters and text."""

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root=Path(__file__).resolve().parent
colors=json.loads((root/'specimen-colors.json').read_text())
fonts=root/'fonts'
plain=fonts/'Sand-Regular.otf'
serif=fonts/'Sand-Serif-Regular.otf'
assert ImageFont.truetype(str(plain),30).getname() == ('Sand','Regular')
image=Image.new('RGB',(1600,1320),colors['background'])
d=ImageDraw.Draw(image)

def text(x,y,value,font,size,color=colors['glyph']):
    face=ImageFont.truetype(str(font),size)
    assert face.getlength(value) < 1520-x, (value,face.getlength(value))
    d.text((x,y),value,font=face,fill=color,anchor='lt')

text(48,35,'SAND',plain,65)
text(48,115,'Original monospaced typeface  /  Regular weight',plain,28,colors['label'])
for y,name,path in [(178,'SAND',plain),(710,'SAND-SERIF',serif)]:
    d.rounded_rectangle((32,y,1568,y+498),radius=15,fill=colors['card'])
    text(62,y+23,name,plain,30,colors['accent'])
    text(62,y+96,'ABCDEFGHIJKLMNOPQRSTUVWXYZ',path,60)
    text(62,y+185,'abcdefghijklmnopqrstuvwxyz',path,60)
    text(62,y+281,'0123456789  O0  1Il|  time',path,55)
    text(62,y+365,'hello hike  {}[]() <> != + - * /',path,35)
    text(62,y+426,'Grüße · café · Привет · Δx = 1.25 μm → ∞',path,31)
text(48,1250,'Independent glyph source  /  GPLv3',plain,25,colors['label'])
image.save(root/'alphabet.png',optimize=True)

# Compare the descenders at headline and reading sizes on common baselines.
image=Image.new('RGB',(1460,860),colors['background'])
d=ImageDraw.Draw(image)
text(55,37,'SAND  /  DESCENDERS',plain,43)
text(55,96,'Looped g j y and reversed q in Sand-Serif',plain,26,colors['label'])
for top,name,path in [(151,'SAND',plain),(505,'SAND-SERIF',serif)]:
    d.rounded_rectangle((32,top,1428,top+320),radius=15,fill=colors['card'])
    text(55,top+22,name,plain,30,colors['accent'])
    baseline=top+170
    d.line((55,baseline,1395,baseline),fill=colors['rule'],width=1)
    face=ImageFont.truetype(str(path),110)
    for index,char in enumerate('gjyqp'):
        d.text((210+index*242,baseline),char,font=face,fill=colors['glyph'],anchor='ms')
    text(55,top+222,'joy  gray  quick  zigzag',path,47)
    text(55,top+282,'joy  gray  quick  zigzag',path,26,colors['label'])
image.save(root/'descenders.png',optimize=True)


# Compare all four ascenders and four descenders in the same cell spacing.
image=Image.new('RGB',(1620,940),colors['background'])
d=ImageDraw.Draw(image)
text(55,37,'SAND  /  LOOPED LETTERS',plain,43)
text(55,99,'Entry and return strokes through each loop',plain,26,colors['label'])
for top,name,path in [(150,'SAND',plain),(553,'SAND-SERIF',serif)]:
    d.rounded_rectangle((32,top,1588,top+365),radius=15,fill=colors['card'])
    text(55,top+22,name,plain,30,colors['accent'])
    baseline=top+191
    d.line((55,baseline,1560,baseline),fill=colors['rule'],width=1)
    face=ImageFont.truetype(str(path),140)
    for x,char in zip((145,335,525,715,905,1095,1285,1475),'bhklgjyq'):
        d.text((x,baseline),char,font=face,fill=colors['glyph'],anchor='ms')
    text(55,top+245,'black  hill  joy  gray  quick',path,49)
    text(55,top+322,'black  hill  joy  gray  quick',path,25,colors['label'])
image.save(root/'loops.png',optimize=True)

# Compare the handwritten numeral with its regular companion.
image=Image.new('RGB',(1460,900),colors['background'])
d=ImageDraw.Draw(image)
text(55,37,'SAND  /  NUMERALS',plain,43)
text(55,99,'Looped two in Sand-Serif',plain,26,colors['label'])
for top,name,path in [(150,'SAND',plain),(530,'SAND-SERIF',serif)]:
    d.rounded_rectangle((32,top,1428,top+338),radius=15,fill=colors['card'])
    text(55,top+22,name,plain,30,colors['accent'])
    text(70,top+75,'2   2026',path,136)
    text(55,top+237,'0123456789   12/20/2026',path,48)
    text(55,top+295,'2.02   12.2   ²  ½',path,26,colors['label'])
image.save(root/'numerals.png',optimize=True)

# Compare the capital I, numeral 1 and lowercase l at the same size.
image=Image.new('RGB',(1170,378),colors['background'])
d=ImageDraw.Draw(image)
for x,label,path in [(24,'Sand Regular',plain),(414,'Sand-Serif',serif),(804,'Sand Black',fonts/'Sand-Black.otf')]:
    text(x,20,label,plain,26,colors['accent'])
    for baseline,size,sample in [(202,157,'I1l'),(286,57,'CHIPCHIRP'),(350,35,'Illinois  I/O')]:
        face=ImageFont.truetype(str(path),size)
        d.text((x,baseline),sample,font=face,fill=colors['glyph'],anchor='ls')
image.save(root/'styles.png',optimize=True)

# Pair Greek cases, keeping both lowercase sigmas in the same cell.
greek = [
    ('Αα', 'Alpha'), ('Ββ', 'Beta'), ('Γγ', 'Gamma'), ('Δδ', 'Delta'), ('Εε', 'Epsilon'), ('Ζζ', 'Zeta'),
    ('Ηη', 'Eta'), ('Θθ', 'Theta'), ('Ιι', 'Iota'), ('Κκ', 'Kappa'), ('Λλ', 'Lambda'), ('Μμ', 'Mu'),
    ('Νν', 'Nu'), ('Ξξ', 'Xi'), ('Οο', 'Omicron'), ('Ππ', 'Pi'), ('Ρρ', 'Rho'), ('Σσς', 'Sigma'),
    ('Ττ', 'Tau'), ('Υυ', 'Upsilon'), ('Φφ', 'Phi'), ('Χχ', 'Chi'), ('Ψψ', 'Psi'), ('Ωω', 'Omega'),
]
image = Image.new('RGB', (1560, 1184), colors['background'])
d = ImageDraw.Draw(image)
text(52, 38, 'Ελληνικά', plain, 68, colors['heading'])
text(1050, 65, 'SAND REGULAR  /  GREEK', plain, 31, colors['accent'])
pairs = ImageFont.truetype(str(plain), 104)
names = ImageFont.truetype(str(plain), 28)
d.rounded_rectangle((36, 150, 1524, 878), radius=15, fill=colors['card'])
for i, (letters, name) in enumerate(greek):
    row, col = divmod(i, 6)
    x, y = 36 + col * 248, 150 + row * 182
    if col:
        d.line((x, y + 22, x, y + 160), fill=colors['rule'])
    if row and not col:
        d.line((58, y, 1502, y), fill=colors['rule'])
    d.text((x + 124, y + 100), letters, font=pairs, anchor='ms', fill=colors['glyph'])
    d.text((x + 124, y + 158), name, font=names, anchor='ms', fill=colors['label'])
text(52, 926, 'ΆΈΉΊΌΎΏ   άέήίόύώ   ΪΫ   ϊϋ   ΐΰ', plain, 60, colors['accent'])
text(52, 1050, 'Στις αρχές Μαΐου ο ήλιος δύει αργά.', plain, 56)
image.save(root/'greek.png', optimize=True)

def regular_text(x, y, value, size, color, anchor='ls'):
    face = ImageFont.truetype(str(plain), size)
    d.text((x, y), value, font=face, fill=colors[color], anchor=anchor)

# Show the Russian alphabet first, followed by the other Cyrillic pairs.
russian = 'АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ'
image = Image.new('RGB', (1920, 1060), colors['background'])
d = ImageDraw.Draw(image)
regular_text(56, 105, 'Кириллица', 84, 'heading')
regular_text(1864, 102, 'SAND REGULAR  /  CYRILLIC', 37, 'accent', 'rs')
d.rounded_rectangle((36, 160, 1884, 670), radius=18, fill=colors['card'])
for i, ch in enumerate(russian):
    row, col = divmod(i, 11)
    x, y = 36 + 168 * col, 160 + 170 * row
    if col:
        d.line((x, y + 24, x, y + 146), fill=colors['rule'], width=2)
    elif row:
        d.line((60, y, 1860, y), fill=colors['rule'], width=2)
    regular_text(x + 84, y + 119, ch + ch.lower(), 102, 'glyph', 'ms')
regular_text(56, 746, 'ADDITIONAL CYRILLIC LETTERS', 29, 'label')
for i, ch in enumerate('ЀЃЄІЇЈЌЍЎҐ'):
    regular_text(128 + i * 185, 849, ch + ch.lower(), 78, 'accent', 'ms')
d.line((56, 905, 1864, 905), fill=colors['rule'], width=2)
regular_text(56, 997, 'Ёжик нашёл под ёлкой жёлтый лист.', 72, 'glyph')
image.save(root/'cyrillic.png', optimize=True)

# Georgian sits in two tiers so the capitals and their corresponding
# Mkhedruli letters can be compared even when only the height changes.
mkhedruli = 'აბგდევზთიკლმნოპჟრსტუფქღყშჩცძწჭხჯჰ'
image = Image.new('RGB', (1920, 1320), colors['background'])
d = ImageDraw.Draw(image)
regular_text(56, 110, 'ქართული ანბანი', 86, 'heading')
regular_text(1864, 72, 'SAND REGULAR  /  GEORGIAN', 39, 'heading', 'rs')
regular_text(1545, 127, 'Mtavruli', 32, 'accent', 'rs')
regular_text(1864, 127, 'Mkhedruli', 32, 'glyph', 'rs')
d.rounded_rectangle((36, 180, 1884, 1140), radius=18, fill=colors['card'])
for i, letter in enumerate(mkhedruli):
    row, col = divmod(i, 11)
    x, y = 36 + 168 * col, 180 + 320 * row
    if col:
        d.line((x, y + 25, x, y + 295), fill=colors['rule'], width=2)
    elif row:
        d.line((60, y, 1860, y), fill=colors['rule'], width=2)
    regular_text(x + 84, y + 126, letter.upper(), 125, 'accent', 'ms')
    regular_text(x + 84, y + 254, letter, 125, 'glyph', 'ms')
regular_text(56, 1257, 'გამარჯობა, საქართველო!', 75, 'glyph')
regular_text(1864, 1257, 'Hello, Georgia!', 41, 'label', 'rs')
image.save(root/'georgian.png', optimize=True)

# Compatibility jamo show the individual letters without composing them.
image = Image.new('RGB', (1920, 1340), colors['background'])
d = ImageDraw.Draw(image)
regular_text(56, 126, '한글', 128, 'heading')
regular_text(1864, 100, 'SAND REGULAR  /  HANGUL', 40, 'heading', 'rs')
d.rounded_rectangle((36, 184, 1884, 844), radius=18, fill=colors['card'])

def hangul_row(y, title, letters, left, right):
    regular_text(left, y + 54, title, 29, 'accent')
    step = (right - left) / len(letters)
    for i, letter in enumerate(letters):
        regular_text(round(left + (i + .5) * step), y + 161, letter, 94, 'glyph', 'ms')

hangul_row(184, 'Consonants', 'ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ', 72, 1324)
hangul_row(184, 'Double consonants', 'ㄲㄸㅃㅆㅉ', 1396, 1848)
hangul_row(404, 'Vowels', 'ㅏㅑㅓㅕㅗㅛㅜㅠㅡㅣ', 72, 882)
hangul_row(404, 'Combined vowels', 'ㅐㅒㅔㅖㅘㅙㅚㅝㅞㅟㅢ', 954, 1848)
hangul_row(624, 'Final consonant clusters', 'ㄳㄵㄶㄺㄻㄼㄽㄾㄿㅀㅄ', 72, 1848)
for y in (404, 624):
    d.line((72, y, 1848, y), fill=colors['rule'], width=2)
for x, y in ((1360, 184), (918, 404)):
    d.line((x, y + 25, x, y + 195), fill=colors['rule'], width=2)

for x, parts, block in [(109, 'ㅎ + ㅏ + ㄴ', '한'), (1069, 'ㄱ + ㅡ + ㄹ', '글')]:
    regular_text(x, 1020, parts, 87, 'glyph')
    regular_text(x + 594, 1016, '→', 90, 'label')
    regular_text(x + 720, 1031, block, 130, 'accent')
d.line((56, 1100, 1864, 1100), fill=colors['rule'], width=2)
regular_text(56, 1212, '산들바람이 부는 고요한 아침.', 84, 'glyph')
regular_text(56, 1287, 'A quiet morning with a gentle breeze.', 40, 'label')
image.save(root/'hangul.png', optimize=True)
