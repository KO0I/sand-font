# Sand

Sand is a monospaced typeface with rounded strokes and handwritten letterforms. In Sand Regular and Sand-Serif, the top arm of `E` follows the same wave as the top of `I`. The numeral `1` curves up into a rounded peak. The lowercase `l` turns to the right at the baseline.

![Sand Regular, Sand-Serif and Sand Black set at the same size, with I, 1, l, CHIPCHIRP and Illinois](styles.png)

## Choose a face

| Face | Where to use it | Desktop | Web |
| --- | --- | --- | --- |
| Sand Regular | Terminals, code, body text and figure labels | [OTF](fonts/Sand-Regular.otf) | [WOFF2](fonts/Sand-Regular.woff2) |
| Sand-Serif Regular | Headings and short passages where the loops have room to show | [OTF](fonts/Sand-Serif-Regular.otf) | [WOFF2](fonts/Sand-Serif-Regular.woff2) |
| Sand Black | Wordmarks and large titles | [OTF](fonts/Sand-Black.otf) | [WOFF2](fonts/Sand-Black.woff2) |

ChipChirp uses Sand Regular for its text and Sand Black for the CHIPCHIRP wordmark. The [Marain families](#marain) have their own character mappings and downloads.

## Letterforms

### Sand Regular

In `time`, the feet of the `i` and `t` curve to the right. The same turn finishes the taller `l` in `little`. The capital `I` has a straight base.

The dots on `i` and `j` are heavier than the stems. A gap separates the dots and upper accents from the letters below them. Try `naïve`, `Grüße` and `Ångström` at your usual reading size.

![Uppercase and lowercase alphabets, digits, symbols and text in Sand Regular and Sand-Serif](alphabet.png)

### Sand-Serif

The bottom bar of the capital `I` repeats the wave at the top. The lowercase `b`, `h`, `k` and `l` loop above the shorter letters. Each stroke continues a little past the crossing.

![The looped stems in black and hill, with the same words in Sand Regular](loops.png)

Below the baseline, `g`, `j` and `y` loop to the left. The `q` loops to the right. Its return stroke meets the stem and turns right again. The tips of `q` and `g` point the same way.

![The descenders of g, j, y and q beside the straight stem of p](descenders.png)

The Sand-Serif `2` follows a handwritten example. Its diagonal curls into a round loop at the lower left, crosses itself and sweeps right along the baseline. Sand Regular and Sand Black use a straight foot.

![The two forms of 2 in isolation, in 2026 and in a date](numerals.png)

### Sand Black

Sand Black has thick strokes and square ends. The capital `I` keeps the wavy top and straight base of Sand Regular, but its bars are shorter. In `CHIPCHIRP`, that leaves space on either side of each `I`. The spaces inside `P` and `R` stay open at the 28 px size ChipChirp uses.

## Spacing and character coverage

All three faces use a 650-unit advance on a 1,000-unit em. Each character takes up 0.65 em, regardless of its neighbors. You can switch faces at the same size and keep columns aligned.

Each face maps 505 characters. These include printable ASCII, Latin-1, Latin Extended-A, the Greek alphabet, basic Cyrillic and selected mathematical symbols. The zero has a diagonal slash. Both `7` and capital `Z` have a horizontal crossbar.

Copy these lines into a terminal or editor to check the distinctions in your own setup.

```text
0O  O0    1Il|  lI1    7Z  2z
time      little       Illinois
minimum   quick        glyph
naïve     café         Ångström
Δx ≤ 10   λ → ∞        12.5 µm
```

## Use Sand

### Desktop and Kitty

Install the OTF files for the faces you want. On Linux, you can install Sand Regular for your account by running these commands in the repository root.

```sh
mkdir -p ~/.local/share/fonts
cp fonts/Sand-Regular.otf ~/.local/share/fonts/
fc-cache -f ~/.local/share/fonts
fc-match Sand
```

Check that `fc-match` reports Sand Regular. To try it in a new Kitty window without editing your configuration, run `kitty -o font_family=Sand`. To keep it, add this line to `~/.config/kitty/kitty.conf`.

```conf
font_family Sand
```

### Web

Copy [sand.css](sand.css) and the [fonts directory](fonts/) together. The stylesheet resolves the WOFF2 paths relative to its own location. Link it before your site's styles.

```html
<link rel="stylesheet" href="sand.css">
```

```css
body {
  font-family: Sand, monospace;
}

.heading {
  font-family: "Sand-Serif", monospace;
  font-weight: 400;
}

.logo__link {
  font-family: "Sand Black", monospace;
  font-weight: 900;
}
```

The stylesheet registers Sand Black under its own family name. Select `"Sand Black"` at weight `900` to use its square stroke ends and narrow serifs. Setting the weight alone on `Sand` can produce synthetic bold.

### Egyptian hieroglyphs, Linear A and Linear B

![A selection of Sand Egyptian, Linear A and Linear B signs with Unicode values](historic/specimen.png)

| Face | Signs | Desktop | Web |
| --- | --- | --- | --- |
| Sand Egyptian | 5,067, including Extended-A | [TTF](fonts/SandEgyptian-Regular.ttf) | [WOFF2](fonts/SandEgyptian-Regular.woff2) |
| Sand Linear A | 341 plus 57 shared Aegean characters | [TTF](fonts/SandLinearA-Regular.ttf) | [WOFF2](fonts/SandLinearA-Regular.woff2) |
| Sand Linear B | 211 plus 57 shared Aegean characters | [TTF](fonts/SandLinearB-Regular.ttf) | [WOFF2](fonts/SandLinearB-Regular.woff2) |

These standalone display fonts use the SIL Open Font License 1.1. See the [sign catalogue guide](historic/README.md) for sources, coverage, limitations and build instructions. The [original 36 Egyptian signs](egyptian/preview.html) retain their hand-drawn forms.

### Sand Egyptian Future

[Sand Egyptian Future](future/README.md) reimagines 114 signs, including 21 human figures with three selectable forms. It is a separate OFL display font. Download the [TTF](fonts/SandEgyptianFuture-Regular.ttf) or [WOFF2](fonts/SandEgyptianFuture-Regular.woff2).

![Floating terminals and drone pilots in Sand Egyptian Future](future/specimen.png)

### Marain

[Sand-Marain](marain/Sand-Marain-Regular.woff2) uses open curves. [Sand-Serif-Marain](marain/Sand-Serif-Marain-Regular.woff2) adds handwritten loops. Both use Latin letters as glyph keys. Uppercase keys draw the same shapes with heavier strokes.

[Count in base nine](marain/README.md#counting-in-base-nine) with small rings for units and horizontal ellipses for groups of three. After eight, the units digit returns to the large zero ring.

Apply these fonts only to Marain text. On a US keyboard, Shift plus the number keys 1 through 9 produces tallies. For example, `!` draws the first tally. The separate RFL Marain game face keeps the punctuation.

![Sand-Marain webfont with open lowercase forms, a capital A and base-nine numerals](marain/sand-marain-preview.png)

![Sand-Serif-Marain webfont with looped stems, both lowercase z forms and base-nine numerals](marain/lowercase-specimen.png)

[RFL Marain](marain/RFL-Marain-Regular.woff) uses heavier strokes for cockpit displays and one ellipse for each group of three.

![RFL Marain webfont with the gameplay alphabet and elliptical numerals](marain/rfl-marain-preview.png)

See the [Marain guide](marain/README.md) for the alphabet, numeral systems, OpenType alternates, desktop files and build instructions.

## Build and check the three Sand faces

Run these commands in the repository root with Python 3.

```sh
python3 -m pip install -r requirements.txt
python3 build.py
python3 check.py
python3 alphabet.py
```

[letters.py](letters.py) contains the Latin letters, digits and style variants. [symbols.py](symbols.py) and [cyrillic.py](cyrillic.py) contain additional drawings. [repertoire.py](repertoire.py) composes accented letters and maps related characters.

[strokes.py](strokes.py) turns the centerlines into filled outlines. [build.py](build.py) writes the OTF and WOFF2 files. [check.py](check.py) compares the two formats and checks spacing, distinct letterforms, loop openings and accent clearance. [alphabet.py](alphabet.py) renders the specimens in this README.

## Design origins and license

Terminus inspired the slashed zero and the distinction between `1`, `I` and `l`. Hand inspired the rounded strokes. The three Latin faces build entirely from original drawings in this repository.

Except for the OFL display fonts and their inputs described above, Sand’s source and font files use [GPL-3.0-only](LICENSE) with [additional permission for font embedding](FONT-EXCEPTION.md). The permission lets documents, websites, games, images and videos retain their own licenses. If you distribute a font file, including a self-hosted webfont, provide the license, the embedding permission and access to the corresponding source.
