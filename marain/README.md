# Marain fonts

Both families use original handwritten Marain designs with rounded curves. Capitals use the same shapes as lowercase with a 60% heavier stroke weight. The fonts cover A–Z, a–z and space.

## Sand-Marain v0.1

The plain family opens all loops, including the closed triangle in c, and uses the simple z form.

[Desktop font](Sand-Marain-Regular.ttf) · [Webfont](Sand-Marain-Regular.woff2)

![Sand-Marain alphabet](sand-marain-alphabet.png)

## Sand-Serif-Marain v0.5

The serif family retains the handwritten loops and offers a looped z alternate in both cases through OpenType ss01 and salt.

[Desktop font](Sand-Serif-Marain-Regular.ttf) · [Webfont](Sand-Serif-Marain-Regular.woff2)

![Sand-Serif-Marain alphabet](alphabet.png)

## Build

Build the two families from `strokes.json` and `plain-strokes.json` with Python, fontTools, Brotli and Inkscape.

```sh
python3 marain/build.py
python3 marain/build.py --plain
python3 marain/plain-specimen.py
```

Released under the repository license and font embedding permission.
