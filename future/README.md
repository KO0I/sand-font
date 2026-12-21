# Sand Egyptian Future

Sand Egyptian Future is a standalone display font. Its 114 new drawings reinterpret agricultural work, food preparation and related tools. All 21 redesigned people have three forms. The other 4,953 signs retain the Sand Egyptian drawings.

Open Compare.html to see the original forms alongside the new ones. Choose **Figures only** to see the people. Search by label or Unicode value, then select a pair to add the character to the line. Copying preserves the text. The font and the chosen stylistic set determine its appearance in the receiving app.

| OpenType selection | Result |
| --- | --- |
| Default | Future signs with nonbinary figures |
| ss01 | Original Sand Egyptian shapes for all 114 signs |
| ss02 | Future signs with masculine figures |
| ss03 | Future signs with feminine figures |

Select one setting at a time. The profiles and contours are design choices for each variant. Equipment, occupation and gestures stay the same. Paired curved lines indicate an object held aloft by a field.

For desktop use, install SandEgyptianFuture-Regular.ttf. For the web, keep the WOFF2 beside the supplied stylesheet and apply the relevant class to the text.

```html
<link rel="stylesheet" href="future.css">
<span class="sand-future masculine">&#x13610;</span>
```

This is a creative reinterpretation. Use the original drawings when transcribing historical texts. The character assignments follow the [Unicode Egyptian sign data](https://www.unicode.org/Public/18.0.0/ucd/Unikemet.txt). Titles in the comparison sheet are short descriptive labels. The face supports individual signs and inherits the layout limitations of Sand Egyptian.

## Rebuild

From the source directory, install Inkscape and Python with FontTools, Brotli and Pillow with libraqm. Run these commands against the supplied Sand Egyptian font.

```sh
python3 -m future.build
python3 -m future.check
python3 -m future.preview Compare.html
python3 -m future.specimen
```

The vector centerlines are in future/signs.py. The build inherits the license and attribution of Sand Egyptian. Both Egyptian fonts use the SIL Open Font License 1.1, with artwork by Sand contributors, 2026, derived in part from [UniHieroglyphica](https://github.com/thesaurus-linguae-aegyptiae/unihieroglyphica). Copyright 2011–2025, Regents of the University of California. Keep Uni-OFL.txt with the font files. Sand Regular labels and the build utilities retain their Sand license and embedding permission.
