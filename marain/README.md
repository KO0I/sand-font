# Marain fonts

Sand-Marain and Sand-Serif-Marain use original handwritten Marain designs with rounded curves. Capitals use the same shapes as lowercase with a 60% heavier stroke weight. The fonts cover A–Z, a–z, 0–9, space and nine continuous tallies. Zero is a full-sized ring. Numerals 1–9 use that many smaller hollow circles, filled from the top left in a 3×3 grid, row by row. The OpenType `ss02` handwritten numeral set condenses each completed row of three circles into a horizontal ellipse.

## Continuous tallies

Hold Shift and press 1 through 9 on the US number row. Each key types a complete tally. The third stroke crosses the top wave, the sixth draws a full-height rising diagonal and the ninth crosses the bottom wave. The same keys work with `ss02` enabled.

The font maps the characters `!@#$%^&*(` to tallies 1–9 in order. On other keyboard layouts, type or paste those characters. Switching to a Latin font reveals the underlying punctuation.

## Sand-Marain v0.5

The plain family uses open letterforms with circular arcs, regular corner radii and tangent transitions. The broad sweeps in a and i use elliptical arcs. Capitals share the same centerline geometry as lowercase.

[Desktop font](Sand-Marain-Regular.ttf) · [Webfont](Sand-Marain-Regular.woff2)

![Sand-Marain alphabet and numerals](sand-marain-alphabet.png)

## Sand-Serif-Marain v0.8

The serif family retains the handwritten loops and offers a looped z alternate in both cases through OpenType ss01 and salt.

[Desktop font](Sand-Serif-Marain-Regular.ttf) · [Webfont](Sand-Serif-Marain-Regular.woff2)

![Sand-Serif-Marain alphabet and numerals](alphabet.png)

## RFL Marain v2.0

This separate game face adapts the open Sand-Marain curves to RFL’s letter widths, baseline and punctuation spacing. Stronger strokes keep the letters readable on instrument panels. Capitals use the same paths as lowercase at a heavier weight.

Zero is a large circular ring. Each group of three makes one horizontal ellipse, with remaining units drawn as small rings on the next row. RFL uses the ellipse forms by default. Shifted keys retain their punctuation for game messages and percentages.

[Desktop font](RFL-Marain-Regular.ttf) · [Game webfont](RFL-Marain-Regular.woff)

![RFL Marain game alphabet and numerals](rfl-marain.png)

## Build

Build the fonts from `strokes.json` and `plain-strokes.json` with Python, fontTools, Brotli and Inkscape. The checks and specimen also use Pillow, NumPy and SciPy. All charts use the bundled Sand Regular for labels and the [ChipChirp Game Tools](https://chipchirp.digital/tools/#sand-marain-heading) colors in [specimen-colors.json](../specimen-colors.json).

To reproduce the browser screenshots, serve the repository root over HTTP and open [preview.html](preview.html) in Chromium. Capture the `#plain`, `#serif` and `#game` elements at 2× pixel density as `sand-marain-preview.png`, `lowercase-specimen.png` and `rfl-marain-preview.png` respectively.

```sh
python3 marain/build.py
python3 marain/build.py --plain
python3 marain/game.py
python3 marain/check-plain.py
python3 marain/game-specimen.py
python3 marain/plain-specimen.py --numerals-output marain/numerals.png
python3 marain/plain-specimen.py --font marain/Sand-Serif-Marain-Regular.ttf --output marain/alphabet.png
```

Released under the repository license and font embedding permission.
