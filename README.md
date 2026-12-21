# Sand

Sand is an original, rounded monospace font for programming, technical figures and websites. Each glyph is constructed from editable line and curve drawings in this repository. The fonts build without reading, embedding or modifying any other font.

![Alphabet and numerals](alphabet.png)

![Loop comparison](loops.png)

![Numeral comparison](numerals.png)

![Descender comparison](descenders.png)

## Styles

- **Sand Regular** has a wavy top and straight base on capital I. It has a straight lowercase l with a turned foot, matching i and t.
- **Sand Black** is a display weight (900) with square stroke ends, a narrow capital I with a wavy top and straight base and extra space inside dense letters.
- **Sand-Serif Regular** has gently waved top and bottom serifs on capital I. It adds handwritten loops to the ascenders of b, h, k and l and the descenders of g, j, y and q. The loops have a short stroke that follows through. The q loop turns right and its return rebounds off the stem towards the right, matching the other descenders. The numeral 2 follows a handwritten form with a small lower-left loop and a sweeping rightward foot.

All three have a slashed zero, crossbars on 7 and capital Z, a capital I with distinct top and bottom bars, and a numeral 1 with an angled top and foot. They use 650-unit monospaced advances on a 1000-unit em. The repertoire covers printable ASCII, Latin-1 and Latin Extended-A, Greek, basic Cyrillic, and a selection of programming and scientific symbols.

## Files

| Family | Desktop | Web |
| --- | --- | --- |
| Sand | [OTF](fonts/Sand-Regular.otf) | [WOFF2](fonts/Sand-Regular.woff2) |
| Sand Black | [OTF](fonts/Sand-Black.otf) | [WOFF2](fonts/Sand-Black.woff2) |
| Sand-Serif | [OTF](fonts/Sand-Serif-Regular.otf) | [WOFF2](fonts/Sand-Serif-Regular.woff2) |

Copy the webfont files, [sand.css](sand.css), and the license files to your site together with a link to the corresponding source. Add the stylesheet and select a family in CSS.

```html
<link rel="stylesheet" href="sand.css">
```

```css
body {
  font-family: Sand, monospace;
}

.logo__link {
  font-family: "Sand Black", Inter, sans-serif;
  font-weight: 900;
  letter-spacing: -0.5px;
}

.heading {
  font-family: "Sand-Serif", monospace;
}
```

The stylesheet expects the WOFF2 files in the adjacent `fonts/` directory.

## Build

```sh
python3 -m pip install -r requirements.txt
python3 build.py
python3 check.py
python3 alphabet.py
```

The glyph sources are `letters.py`, `symbols.py`, `cyrillic.py`, and `repertoire.py`. The stroke builder turns curve drawings into OpenType contours and generates both desktop and webfont formats.

## License

The original Sand font source and the generated fonts are available under [GPL-3.0-only](LICENSE) with the [additional font embedding permission](FONT-EXCEPTION.md). If you distribute a built font, including as a webfont, make its corresponding source and license available. The embedding permission allows websites, figures and games to retain their own licenses.

The previous experimental Hand-based drafts were kept local. Version 1.0 uses original glyph drawings, different metrics, and its own font tables. Hand and Terminus informed the original design goals.
