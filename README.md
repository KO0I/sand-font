# Sand

Sand is a monospace font design for programming and technical text. It combines the thin, rounded look of Hand 30ppm with the clear character distinctions found in Terminus.

## Styles

- **Sand Regular** has a straight lowercase l with a turned foot, matching the feet of i and t.
- **Sand-Serif Regular** adds handwritten loops to the ascenders of h, k and l.

Both versions have a rounded, slashed zero and an I with horizontal bars. The numeral 1 retains its angled top and foot. The i stem reaches the height of e, and t rises slightly above e.

Try these strings when evaluating the designs.

```text
ABCDEFGHIJKLMNOPQRSTUVWXYZ
abcdefghijklmnopqrstuvwxyz
0123456789
O0  1Il|  time  title  little  hello  hike
Altitude 1001 km   Velocity 01.10 km/s
```

## Local builds

The prototype preserves the character coverage and advance widths of Hand 30ppm Regular. Accented and other precomposed variants retain their source outlines.

The scripts require a local copy of Hand 30ppm Regular in OTF format, as well as Python, fontTools and Pillow. For permitted local builds, supply the source file as an argument.

```sh
python3 -m pip install -r requirements.txt
python3 build.py /path/to/Hand30ppm-Regular.otf
python3 build.py /path/to/Hand30ppm-Regular.otf --serif
python3 check.py /path/to/Hand30ppm-Regular.otf
python3 alphabet.py /path/to/Hand30ppm-Regular.otf
```

This generates desktop OTF and web WOFF2 files for both variants and a locally rendered alphabet specimen. The checks compare metrics and glyphs against the input font, verify the distinguishing forms at five sizes, and confirm that the two families differ only in h, k and l.

## Source credit and licensing

Hand 30ppm Regular credits Cardboard Computer, LLC as designer. Terminus by Dimitar Toshkov Zhekov is a visual reference for character disambiguation. The scripts do not copy Terminus outlines.

The existing GPL-3.0 license covers the project source in this repository. The license of the input Hand font and permission to redistribute a font derived from it remain unverified. The source font and generated binaries are excluded from this repository. Obtain the necessary rights before distributing or embedding the generated font.
