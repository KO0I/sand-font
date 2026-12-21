"""Package a self-contained comparison sheet with browser-selectable forms."""
import json
from html import escape
from pathlib import Path
import sys

from historic.gallery import embed
from .build import FAMILY, STEM, FONTS
from .signs import SIGNS

HERE = Path(__file__).parent


def export(target):
    labels = FONTS / 'Sand-Regular.otf'
    installed = Path.home() / '.local/share/fonts/Sand30ppm-Regular.otf'
    if installed.is_file():
        assert installed.read_bytes() == labels.read_bytes()
        labels = installed
    css = embed('Sand', labels) + embed(FAMILY, FONTS / (STEM + '.woff2'))
    items = [[chr(cp), f'U+{cp:05X}', item.original, item.future, item.strokes.startswith('@')]
             for cp, item in SIGNS.items()]
    terms = ('Sand Egyptian Future uses UniHieroglyphica. Sand contributors, 2026. '
             'Sand Regular labels use the Sand embedding exception.\n\n'
             + (HERE.parent / 'historic/Uni-OFL.txt').read_text())
    target.write_text((HERE / 'preview.html').read_text().replace('/* FONTS */', css)
                      .replace('/* DATA */', json.dumps(items, ensure_ascii=False))
                      .replace('LICENSES', escape(terms)))


if __name__ == '__main__':
    export(Path(sys.argv[1]))
