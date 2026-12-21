#!/usr/bin/env python3
"""Verify the generated fonts without loading any external typeface."""

from pathlib import Path
from string import ascii_letters, digits, punctuation
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from PIL import Image, ImageDraw, ImageFont

root=Path(__file__).resolve().parent/'fonts'
required=set(ascii_letters+digits+punctuation+' ')
required.update(chr(n) for n in range(0xA0,0x180))
cyrillic = 'АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯЀЃЄІЇЈЌЍЎҐ'
cyrillic += cyrillic.lower()
required.update(cyrillic)
greek = 'ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩαβγδεζηθικλμνξοπρςστυφχψωΆΈΉΊΌΎΏάέήίόύώΪΫϊϋΐΰ'
required.update(greek)
required.update('→←↑↓↔↕∞±≈≠≤≥°µ€‘’“”—…')

def outlines(desktop, web):
    # Compare one pair at a time so the 11,172 syllable outlines need
    # not stay in memory for the cross-family checks.
    result = {}
    a, b = desktop.getGlyphSet(), web.getGlyphSet()
    for cp, name in desktop.getBestCmap().items():
        left, right = RecordingPen(), RecordingPen()
        a[name].draw(left)
        b[name].draw(right)
        assert left.value == right.value, chr(cp)
        bounds = BoundsPen(a)
        left.replay(bounds)
        if bounds.bounds:
            x0, y0, x1, y1 = bounds.bounds
            assert 0 <= x0 < x1 <= 650 and -260 <= y0 < y1 <= 1060, (chr(cp), bounds.bounds)
        if 0xAC00 <= cp <= 0xD7A3:
            assert bounds.bounds, chr(cp)
        else:
            result[cp] = left.value
    return result


def check_hangul(font, face):
    cmap = font.getBestCmap()
    for start, stop in [(0x1100, 0x1113), (0x1161, 0x1176), (0x11A8, 0x11C3),
                        (0x3131, 0x3164), (0xAC00, 0xD7A4)]:
        assert all(cp in cmap for cp in range(start, stop))
    # Distinguish every block, including doubled initials and final clusters.
    samples = set()
    for cp in range(0xAC00, 0xD7A4):
        mask = face.getmask(chr(cp))
        samples.add((mask.size, bytes(mask)))
    assert len(samples) == 11172


variants={}
for family,filename,weight in [('Sand','Sand-Regular',400),
                               ('Sand-Serif','Sand-Serif-Regular',400),
                               ('Sand Black','Sand-Black',900)]:
    otf=root/(filename+'.otf')
    web=root/(filename+'.woff2')
    a,b=TTFont(otf),TTFont(web)
    for f in (a,b):
        assert f['head'].unitsPerEm==1000
        assert f['OS/2'].usWeightClass==weight
        assert f['OS/2'].fsType==0
        assert f['post'].isFixedPitch==1
        assert f['name'].getDebugName(1)==family
        assert required <= {chr(c) for c in f.getBestCmap()}
        assert set(n[0] for n in f['hmtx'].metrics.values())=={650}
        assert 'Hand' not in str([n.toUnicode() for n in f['name'].names])
    assert a.getBestCmap()==b.getBestCmap()
    assert a['hmtx'].metrics==b['hmtx'].metrics
    ap=outlines(a,b)
    assert all(ap[ord(c)] for c in ascii_letters+digits+punctuation)
    assert len({str(ap[ord(c)]) for c in '0O1Ilit|'})==8
    if family == 'Sand':
        check_hangul(a, ImageFont.truetype(str(otf), 48, layout_engine=ImageFont.Layout.BASIC))
        mkhedruli = 'აბგდევზთიკლმნოპჟრსტუფქღყშჩცძწჭხჯჰ'
        mtavruli = mkhedruli.upper()
        georgian = mkhedruli + mtavruli
        for alphabet in (greek, cyrillic, georgian):
            assert all(ap[ord(c)] for c in alphabet)
            assert len({str(ap[ord(c)]) for c in alphabet}) == len(alphabet)
    variants[family]=ap
    for size in (14,16,20,32,60):
        face=ImageFont.truetype(str(otf),size)
        assert len({bytes(face.getmask(c)) for c in '0O1Ilit|'})==8,(family,size)
        assert all(face.getlength(c)==face.getlength('A') for c in ascii_letters+digits)
    print(f'{family}: {len(a.getBestCmap())} mapped characters and equivalent OTF/WOFF2 outlines')
assert all(variants['Sand'][ord(c)]!=variants['Sand-Serif'][ord(c)] for c in 'Ibghjklqy2')
assert all(variants['Sand'][ord(c)]==variants['Sand-Serif'][ord(c)] for c in ascii_letters+digits if c not in 'Ibghjklqy2')
print('All faces passed coverage, metrics, legibility and variant checks.')


# Rasterize below the baseline to verify each intended loop encloses an
# interior hole, including at a moderately small display size.
def glyph_raster(face, char, baseline, left):
    image = Image.new('L', (100, 100))
    ImageDraw.Draw(image).text((left, baseline), char, font=face, fill=255, anchor='ls')
    return image.point(lambda p: 255 if p >= 128 else 0)

def enclosed_holes(ink):
    ink = ink.copy()
    border = [(x, y) for x in range(ink.width) for y in (0, ink.height-1)]
    border += [(x, y) for y in range(ink.height) for x in (0, ink.width-1)]
    for point in border:
        if ink.getpixel(point) == 0:
            ImageDraw.floodfill(ink, point, 128)
    holes = [(x, y) for y in range(ink.height) for x in range(ink.width) if ink.getpixel((x, y)) == 0]
    return holes

def descender_holes(face, char, baseline, left):
    return [(x,y) for x,y in enclosed_holes(glyph_raster(face,char,baseline,left)) if y > baseline]

for size in (40, 60):
    face=ImageFont.truetype(str(root/'Sand-Serif-Regular.otf'),size)
    regular=ImageFont.truetype(str(root/'Sand-Regular.otf'),size)
    loops={char:descender_holes(face,char,60,10) for char in 'gjyq'}
    assert all(loops.values()), (size, [c for c in loops if not loops[c]])
    assert all(not descender_holes(regular,c,60,10) for c in 'gjyq')
    # g/j turn towards the left of their stem, and q towards the right.
    for char, stem, direction in [('g', 522, -1), ('j', 394, -1), ('q', 474, 1)]:
        center=sum(x for x,_ in loops[char])/len(loops[char])
        stem_x=10+stem*size/1000
        assert direction*(center-stem_x)>0,(size,char,center,stem_x)
print('Looped descenders enclose visible counters, with q reversed.')


# Isolate the area above the x-height, including b's ascender but excluding
# its existing bowl counter. The loop also carries a stroke left of the stem.
for size in (40, 60):
    serif=ImageFont.truetype(str(root/'Sand-Serif-Regular.otf'),size)
    regular=ImageFont.truetype(str(root/'Sand-Regular.otf'),size)
    for char,stem in [('b',125),('h',125),('k',125),('l',303)]:
        serif_mask=glyph_raster(serif,char,60,10)
        regular_mask=glyph_raster(regular,char,60,10)
        upper=60-round(.55*size)
        assert any(y<upper for _,y in enclosed_holes(serif_mask)),(size,char,'missing ascender loop')
        assert not any(y<upper for _,y in enclosed_holes(regular_mask)),(size,char,'unexpected regular ascender hole')
        left=10+round((stem-35)*size/1000)
        tip=serif_mask.crop((0,60-round(.52*size),left,60-round(.39*size)))
        assert tip.getbbox(), (size,char,'missing entry stroke')
print('All four ascenders have enclosed loops and an entry sweep.')

# The return tips extend past the crossings, outside the corresponding stem.
for size in (40, 60):
    face=ImageFont.truetype(str(root/'Sand-Serif-Regular.otf'),size)
    for char,x,y in [('g',589,75),('j',461,75),('y',400,38),('q',541,3)]:
        mask=glyph_raster(face,char,60,10)
        px,py=10+round(x*size/1000),60-round(y*size/1000)
        assert mask.crop((px-1,py-1,px+2,py+2)).getbbox(),(size,char,'missing return tip')
print('All four descenders continue through their crossings.')


# The handwritten two has one enclosed lower loop and a rightward foot.
for size in (40, 60):
    face=ImageFont.truetype(str(root/'Sand-Serif-Regular.otf'),size)
    plain=ImageFont.truetype(str(root/'Sand-Regular.otf'),size)
    mask=glyph_raster(face,'2',60,10)
    holes=enclosed_holes(mask)
    assert holes and all(y>60-round(.27*size) for _,y in holes), (size,'missing lower loop')
    assert not enclosed_holes(glyph_raster(plain,'2',60,10))
    assert all(bytes(face.getmask('2'))!=bytes(face.getmask(c)) for c in '0123456789' if c!='2')
print('Sand-Serif two retains a readable lower counter.')

# The dot is optically heavier than the adjoining letter stroke.
for family in ('Sand','Sand-Serif'):
    face=ImageFont.truetype(str(root/(family+'-Regular.otf')),200)
    for char in 'ij':
        image=Image.new('L',(160,230))
        ImageDraw.Draw(image).text((10,160),char,font=face,fill=255,anchor='ls')
        ink=image.point(lambda p:255 if p>=128 else 0)
        dot=ink.crop((0,8,160,30)).getbbox()
        stem=ink.crop((0,80,160,100)).getbbox()
        assert dot and stem and dot[2]-dot[0]>stem[2]-stem[0],(family,char,dot,stem)
print('Both families use heavier dots on i and j.')


# At the header size the Black weight must still leave the bowls open.
for size in (24,28,32):
    black=ImageFont.truetype(str(root/'Sand-Black.otf'),size)
    regular=ImageFont.truetype(str(root/'Sand-Regular.otf'),size)
    for char in 'CHIPR':
        assert black.getlength(char)==regular.getlength(char)
        assert sum(black.getmask(char)) > 2*sum(regular.getmask(char))
        assert bool(enclosed_holes(glyph_raster(black,char,60,10))) == (char in 'PR')
print('Sand Black preserves the wordmark spacing and counters.')

# The Black I has short square serifs and a heavy stem.
face=ImageFont.truetype(str(root/'Sand-Black.otf'),1000)
mask=Image.new('L',(650,850))
ImageDraw.Draw(mask).text((0,800),'I',font=face,fill=255,anchor='ls')
ink=mask.point(lambda p:255 if p>=128 else 0)
left,top,right,bottom=ink.getbbox()
assert 280 <= right-left <= 310
assert 165 <= ink.crop((0,440,650,441)).histogram()[255] <= 175
assert ink.crop((left,bottom-1,right,bottom)).getextrema()==(255,255)

# The upper wave is shared. Only Sand-Serif repeats it at the baseline.
for filename in ('Sand-Regular','Sand-Serif-Regular','Sand-Black'):
    face=ImageFont.truetype(str(root/(filename+'.otf')),1000)
    mask=Image.new('L',(650,900))
    ImageDraw.Draw(mask).text((0,830),'I',font=face,fill=255,anchor='ls')
    a,b=[mask.crop((x,0,x+1,900)).getbbox() for x in (235,415)]
    assert b[1]-a[1] > 30, filename
    if filename=='Sand-Serif-Regular':
        assert b[3]-a[3] > 30
    else:
        assert a[3]==b[3]

# Upper accents must clear the base glyph, including at display weight.
for filename in ('Sand-Regular','Sand-Serif-Regular','Sand-Black'):
    face=ImageFont.truetype(str(root/(filename+'.otf')),80)
    for char in 'ijäëïöüÉÑčšÿёÍÌÏĨ':
        ink=glyph_raster(face,char,85,15)
        rows=[bool(ink.crop((0,y,100,y+1)).getbbox()) for y in range(100)]
        assert sum(on and not prev for prev,on in zip([False]+rows,rows))>=2,(filename,char)
print('Upper accents and dots clear their base letters.')
