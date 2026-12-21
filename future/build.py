"""Build Sand Egyptian Future from the finished Sand Egyptian TTF."""
from pathlib import Path
from tempfile import TemporaryDirectory

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont

from historic.repertoire import FONTS, stem
from marain.build import expand_stroke
from .signs import FORMS, SIGNS, draw

FAMILY = 'Sand Egyptian Future'
STEM = stem('Egyptian Future')
SOURCE = FONTS / 'SandEgyptian-Regular.ttf'
FEATURES = {'ss01': 'Original signs', 'ss02': 'Masculine figures', 'ss03': 'Feminine figures'}


def build():
    font = TTFont(SOURCE)
    names = font['name']
    for key, value in {1: FAMILY, 3: STEM + '-0.100', 4: FAMILY + ' Regular',
                       5: 'Version 0.100', 6: STEM}.items():
        for record in names.names:
            if record.nameID == key:
                record.string = value
    font['head'].fontRevision = 0.1
    cmap = font.getBestCmap()
    outlines, widths = font['glyf'], font['hmtx']
    rules = {tag: [] for tag in FEATURES}
    with TemporaryDirectory(prefix='sand-future-') as tmp:
        for code, sign in SIGNS.items():
            base = cmap[code]
            original = base + '.original'
            outlines[original] = outlines[base]
            widths[original] = widths[base]
            rules['ss01'].append(f'sub {base} by {original};')
            forms = FORMS if sign.strokes.startswith('@') else FORMS[:1]
            for i, form in enumerate(forms):
                name = base if not i else base + '.' + form
                glyph = expand_stroke(draw(sign, form), Path(tmp), width=sign.weight, grid=(50, 50, 88))
                glyph.recalcBounds(outlines)
                outlines[name] = glyph
                widths[name] = (800, glyph.xMin)
                if i:
                    rules[f'ss0{i+1}'].append(f'sub {base} by {name};')
    features = ['languagesystem DFLT dflt;', 'languagesystem egyp dflt;']
    for tag, title in FEATURES.items():
        features.append(f'feature {tag} {{ featureNames {{ name "{title}"; }};')
        features.extend(rules[tag])
        features.append(f'}} {tag};')
    addOpenTypeFeaturesFromString(font, '\n'.join(features))
    for flavor, ext in [(None, 'ttf'), ('woff2', 'woff2')]:
        font.flavor = flavor
        font.save(FONTS / f'{STEM}.{ext}')
        print(STEM, ext, {tag: len(values) for tag, values in rules.items()}, flush=True)


if __name__ == '__main__':
    build()
