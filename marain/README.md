# Marain fonts

Sand-Marain and Sand-Serif-Marain use original handwritten Marain designs with rounded curves. Capitals use the same shapes as lowercase with a 60% heavier stroke weight. The fonts cover A–Z, a–z, 0–9, space and nine continuous tallies.

## Counting in base nine

The digits are 0 through 8. An ellipse counts three. Six has an ellipse above and below an empty middle row. Seven and eight add one or two small rings in that gap. Five has two small rings descending diagonally beneath one ellipse.

The units digit returns to the large zero ring after eight. Decimal nine is **10₉**. Type `10` for that value. The `9` key is a shortcut for the zero ring. The font draws the keys as entered and RFL converts gameplay values to base nine.

![Counting from one to eight, then carrying to the next place](counting.png)

The `ss02` alternate selects the circle grid in the two Sand faces. The ellipse system is now the default.

## Continuous tallies

Hold Shift and press 1 through 9 on the US number row. Each key types a complete tally. The third stroke crosses the top wave, the sixth draws a full-height rising diagonal and the ninth crosses the bottom wave. The same keys work with `ss02` enabled.

The font maps the characters `!@#$%^&*(` to tallies 1–9 in order. On other keyboard layouts, type or paste those characters. Switching to a Latin font reveals the underlying punctuation.

## Sand-Marain v0.6

The plain family uses open letterforms with circular arcs, regular corner radii and tangent transitions. The broad sweeps in a and i use elliptical arcs. Capitals share the same centerline geometry as lowercase.

[Desktop font](Sand-Marain-Regular.ttf) · [Webfont](Sand-Marain-Regular.woff2)

![Sand-Marain alphabet and numerals](sand-marain-alphabet.png)

## Sand-Serif-Marain v0.9

The serif family retains the handwritten loops and offers a looped z alternate in both cases through OpenType ss01 and salt.

[Desktop font](Sand-Serif-Marain-Regular.ttf) · [Webfont](Sand-Serif-Marain-Regular.woff2)

![Sand-Serif-Marain alphabet and numerals](alphabet.png)

## RFL Marain v2.1

This separate game face adapts the open Sand-Marain curves to RFL’s letter widths, baseline and punctuation spacing. Stronger strokes keep the letters readable on instrument panels. Capitals use the same paths as lowercase at a heavier weight.

Zero is a large circular ring. Six through eight put the unit rings between the two ellipses. RFL uses the ellipse forms by default. Shifted keys retain their punctuation for game messages and percentages.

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
python3 marain/counting.py
python3 marain/plain-specimen.py --numerals-output marain/numerals.png
python3 marain/plain-specimen.py --font marain/Sand-Serif-Marain-Regular.ttf --output marain/alphabet.png
```

Released under the repository license and font embedding permission.
