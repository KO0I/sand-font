"""Export a self-contained Unicode sign picker. Requires Python 3.14 or newer."""
from base64 import b64encode
from html import escape
import json
from pathlib import Path
import sys
import unicodedata

from .repertoire import EGYPTIAN, LINEAR_A, LINEAR_B, AEGEAN, FACES, FONTS, stem

HERE = Path(__file__).parent


def embed(name, path):
    data = b64encode(path.read_bytes()).decode('ascii')
    return f'@font-face{{font-family:"{name}";src:url(data:font/{path.suffix[1:]};base64,{data})}}'


def gallery(target):
    groups = {'Egyptian': EGYPTIAN, 'Linear A': LINEAR_A, 'Linear B': LINEAR_B, 'Aegean': AEGEAN}
    entries = {key: [(chr(c), unicodedata.name(chr(c)), f'U+{c:05X}') for c in codes]
               for key, codes in groups.items()}
    faces = [embed('Sand', FONTS / 'Sand-Regular.otf')]
    for name in FACES:
        faces.append(embed('Sand ' + name, FONTS / (stem(name) + '.woff2')))
    terms = ['Sand Egyptian uses UniHieroglyphica. Sand Linear A and B use Noto Sans Linear A and B. '
             'Display fonts © Sand contributors, 2026. Sand Regular labels use the Sand embedding exception.']
    for license_file in sorted(HERE.glob('*-OFL.txt')):
        terms.append(license_file.read_text())
    template = (HERE / 'gallery.html').read_text()
    target.write_text(template.replace('/* FONTS */', '\n'.join(faces))
                      .replace('/* DATA */', json.dumps(entries, ensure_ascii=False))
                      .replace('LICENSES', escape('\n\n'.join(terms))))


if __name__ == '__main__':
    gallery(Path(sys.argv[1]))
