# Sand Egyptian, Linear A and Linear B

These three standalone display fonts use standard Unicode positions. Install the TTFs for desktop use or load the WOFF2 files using the supplied CSS. Open Sand-Sign-Catalogue.html locally to browse, search and copy signs. The viewer loads no external resources. A receiving application needs a suitable font to show the copied characters.

| Family | Coverage |
| --- | --- |
| Sand Egyptian | 1,072 basic hieroglyphs and all 3,995 Extended-A signs |
| Sand Linear A | 341 signs and 57 shared Aegean characters |
| Sand Linear B | 88 syllabary entries, 123 ideograms and the same 57 Aegean characters |

The counts follow [Unicode 18.0 Scripts.txt](https://www.unicode.org/Public/18.0.0/ucd/Scripts.txt). The Aegean group includes punctuation, numbers, weights and measures. Egyptian also includes two blank spaces and four loss blocks at U+13441–U+13446. The gallery lists the signs separately from those six formatting characters. Each sign fits in one em. Egyptian quadrat composition, contextual mirroring, damage controls and variation-selector rotation are outside the scope of these display fonts.

## Drawings and sources

The original 36 Egyptian drawings use the centerlines in egyptian/signs.py. For the expanded set, the builder extracts open-font centerlines and redraws them on a 384-unit square. It adjusts weight for crowded details, preserves filled areas and rounds the joints. Linear signs use aligned horizontal and vertical strokes with heavier round terminals. Potrace fits curves to the result. FontTools converts those curves into scalable TrueType outlines. This is an automated stylization with selected manual drawings. Review fine details at display size for specialist use.

The three finished display font families use the SIL Open Font License 1.1. Sand contributors, 2026. The original 36 drawings are included under the OFL for these fonts. Keep the corresponding license files with any copies. The original Sand Regular used for labels retains its own license and embedding permission.

* Sand Egyptian derives from [UniHieroglyphica v19](https://github.com/thesaurus-linguae-aegyptiae/unihieroglyphica), designed by Michel Suignard. Copyright 2011–2025, Regents of the University of California. See Uni-OFL.txt.
* Sand Linear A uses [Noto Sans Linear A 2.002](https://github.com/notofonts/linear-a). Both Linear families use the Aegean characters from [Noto Sans Linear B 2.002](https://github.com/notofonts/linear-b). Copyright 2022 The Noto Project Authors. See LinearA-OFL.txt and LinearB-OFL.txt.
* Sand Linear B uses Noto Sans Linear B 2.002. See LinearB-OFL.txt.

## Rebuild from the source archive

Use Python 3.14, Inkscape and Potrace. The source inputs are UniHieroglyphica.ttf, NotoSansLinearA-Regular.ttf and NotoSansLinearB-Regular.ttf in inputs/. Run from the source root.

```sh
python3 -m pip install -r historic/requirements.txt
python3 -m historic.build inputs
python3 -m historic.check
python3 -m historic.specimen
python3 -m historic.gallery Sand-Sign-Catalogue.html
```

To verify the ranges independently, download the linked Unicode data and run `python3 -m historic.check /path/to/Scripts.txt`. The test also checks that every sign is present, within its cell and visually distinct at 64 px in each family. It compares desktop and web renderings and the shared Aegean signs.
