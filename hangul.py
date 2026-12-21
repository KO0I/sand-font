"""Modern Hangul for Sand Regular, composed from rounded jamo strokes."""

from functools import lru_cache
from itertools import product

# Unicode modern syllable order. A block can have no final consonant.
INITIALS = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
VOWELS = 'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
FINALS = ('', *'ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ')
PAIRS = dict(zip('ㄲㄸㅃㅆㅉㄳㄵㄶㄺㄻㄼㄽㄾㄿㅀㅄ',
                 'ㄱㄱ ㄷㄷ ㅂㅂ ㅅㅅ ㅈㅈ ㄱㅅ ㄴㅈ ㄴㅎ ㄹㄱ ㄹㅁ ㄹㅂ ㄹㅅ ㄹㅌ ㄹㅍ ㄹㅎ ㅂㅅ'.split()))
MIXED = dict(zip('ㅘㅙㅚㅝㅞㅟㅢ', 'ㅗㅏ ㅗㅐ ㅗㅣ ㅜㅓ ㅜㅔ ㅜㅣ ㅡㅣ'.split()))

# Draw in a 100 x 100 square, with the origin at top left. Shapes stretch
# to fill their allotted space but the round pen keeps its size.
RING = ('M 50 0 C 19 0 0 20 0 50 C 0 80 19 100 50 100 '
        'C 81 100 100 80 100 50 C 100 20 81 0 50 0 Z')
GIYEOK = 'M 0 0 L 93 0 Q 100 0 100 8 C 98 53 76 82 19 100'
SHAPES = {
    'ㄱ': GIYEOK,
    'ㄴ': 'M 0 0 L 0 90 Q 0 100 10 100 L 100 100',
    'ㄷ': 'M 100 0 L 10 0 Q 0 0 0 10 L 0 90 Q 0 100 10 100 L 100 100',
    'ㄹ': ('M 0 0 L 94 0 Q 100 0 100 8 L 100 43 Q 100 50 94 50 '
          'L 6 50 Q 0 50 0 57 L 0 92 Q 0 100 6 100 L 100 100'),
    'ㅁ': ('M 10 0 L 90 0 Q 100 0 100 10 L 100 90 Q 100 100 90 100 '
          'L 10 100 Q 0 100 0 90 L 0 10 Q 0 0 10 0 Z'),
    'ㅂ': 'M 0 0 L 0 91 Q 0 100 9 100 L 91 100 Q 100 100 100 91 L 100 0 M 0 45 L 100 45',
    'ㅅ': 'M 54 0 C 54 39 37 78 0 100 M 49 37 Q 64 78 100 99',
    'ㅇ': RING,
    'ㅈ': 'M 0 0 L 100 0 M 54 0 C 53 44 33 81 0 100 M 49 35 Q 65 79 100 99',
    'ㅊ': 'M 29 0 L 71 0 M 2 26 L 98 26 M 54 26 Q 52 74 0 100 M 49 49 Q 62 80 100 99',
    'ㅋ': GIYEOK + ' M 0 44 L 92 44',
    'ㅌ': 'M 100 0 L 8 0 Q 0 0 0 9 L 0 91 Q 0 100 8 100 L 100 100 M 0 49 L 94 49',
    'ㅍ': 'M 0 0 L 100 0 M 21 0 L 21 100 M 79 0 L 79 100 M 0 100 L 100 100',
    'ㅎ': ('M 29 0 L 71 0 M 0 24 L 100 24 M 50 44 C 28 44 14 55 14 72 '
          'C 14 89 28 100 50 100 C 72 100 86 89 86 72 C 86 55 72 44 50 44 Z'),
    'ㅗ': 'M 0 100 L 100 100 M 50 0 L 50 100',
    'ㅛ': 'M 0 100 L 100 100 M 31 0 L 31 100 M 69 0 L 69 100',
    'ㅜ': 'M 0 0 L 100 0 M 50 0 L 50 100',
    'ㅠ': 'M 0 0 L 100 0 M 31 0 L 31 100 M 69 0 L 69 100',
    'ㅡ': 'M 0 100 L 100 100',
    'ㅣ': 'M 0 0 L 0 100',
}


@lru_cache(None)
def fit(path, left, top, right, bottom, weight):
    tokens = iter(path.split())
    result = []
    for token in tokens:
        if token in ('M', 'L', 'Q', 'C', 'Z'):
            result.append(token)
        else:
            x = left + round(int(token) * (right - left) / 100)
            y = top - round(int(next(tokens)) * (top - bottom) / 100)
            result.extend((str(x), str(y)))
    return (' '.join(result), 0, 0, 1, weight)


def consonant(c, left, top, right, bottom):
    if c in PAIRS:
        first, second = PAIRS[c]
        middle = (left + right) // 2
        gap = min(42, max(30, (right - left) // 9))
        weight = 30 if right - left < 265 else 34
        first_path = fit(SHAPES[first], left, top, middle - gap, bottom, weight)
        if second == 'ㅎ':
            return (first_path,) + consonant(second, middle + gap, top, right, bottom)
        return (first_path, fit(SHAPES[second], middle + gap, top, right, bottom, weight))
    # A short upright replaces the floating top stroke of a compressed
    # hieuh, leaving more room for the ring below it.
    if c == 'ㅎ' and top - bottom < 255:
        cap = 'M 50 0 L 50 19 M 0 19 L 100 19'
        y = top - round(.49 * (top - bottom))
        inset = (right - left) // 5
        return (fit(cap, left, top, right, bottom, 34),
                fit(RING, left + inset, y, right - inset, bottom, 33))
    weight = 33 if top - bottom <= 245 and c == 'ㅊ' else 38
    return (fit(SHAPES[c], left, top, right, bottom, weight),)


def vertical(v, top, bottom, standalone=False):
    # Return both the vowel and the right edge available to the initial.
    if v == 'ㅣ':
        x = 325 if standalone else 546
        return (fit(SHAPES[v], x, top, x, bottom, 38),), x - 150
    double = v in 'ㅐㅒㅔㅖ'
    left_arm = v in 'ㅓㅕㅔㅖ'
    reach = 102 if double else 126
    stem = (464 if double else 550) if left_arm else (402 if double else 458)
    if standalone:
        stem = (220 if double else 246) if not left_arm else (310 if double else 404)
        reach = 145
    tip = stem - reach if left_arm else stem + reach
    paths = [fit(SHAPES['ㅣ'], stem, top, stem, bottom, 38)]
    if double:
        x = 530 if standalone else 568
        if not left_arm:
            tip = x
        paths.append(fit(SHAPES['ㅣ'], x, top, x, bottom, 38))
    for height in ((32, 60) if v in 'ㅑㅒㅕㅖ' else (46,)):
        y = top - (top - bottom) * height // 100
        paths.append(fit(SHAPES['ㅡ'], min(stem, tip), y, max(stem, tip), y, 38))
    return tuple(paths), min(stem, tip) - (75 if left_arm else 100)


def syllable(initial, vowel, final):
    # The final sits below the entire initial-vowel group.
    base = 320 if final else 24
    if vowel in 'ㅗㅛㅜㅠㅡ':
        y = base + (35 if final else 70)
        height = 0 if vowel == 'ㅡ' else (92 if final else 171)
        mid = (fit(SHAPES[vowel], 58, y + height, 592, y, 38),)
        side = 166 if initial == 'ㅇ' else 133
        head = consonant(initial, side, 707, 650 - side, y + height + (74 if final else 113))
    elif vowel in MIXED:
        across, upright = MIXED[vowel]
        mid, edge = vertical(upright, 713, base)
        y = base + (18 if final else 58)
        height = 0 if across == 'ㅡ' else (82 if final else 156)
        mid += (fit(SHAPES[across], 48, y + height, edge + 24, y, 36),)
        head = consonant(initial, 74, 694, edge, y + height + (72 if final else 101))
    else:
        mid, edge = vertical(vowel, 713, base)
        head = consonant(initial, 78, 673 if final else 637, edge, base + (46 if final else 113))
    inset = 159 if final == 'ㅇ' else 126
    tail = consonant(final, inset, 219, 650 - inset, 15) if final else ()
    return head + mid + tail


def standalone(c):
    if c in MIXED:
        across, upright = MIXED[c]
        mid, edge = vertical(upright, 679, 42)
        return mid + (fit(SHAPES[across], 63, 479, edge + 27, 218, 38),)
    if c in 'ㅗㅛㅜㅠㅡ':
        return (fit(SHAPES[c], 76, 495, 574, 359 if c == 'ㅡ' else 225, 38),)
    if c in VOWELS:
        return vertical(c, 674, 48, standalone=True)[0]
    return consonant(c, 110, 571, 540, 143)


def glyphs():
    # Standalone compatibility jamo and their modern conjoining forms.
    for cp in range(0x3131, 0x3164):
        yield chr(cp), standalone(chr(cp))
    for start, chars in [(0x1100, INITIALS), (0x1161, VOWELS), (0x11A8, FINALS[1:])]:
        for cp, c in enumerate(chars, start):
            yield chr(cp), standalone(c)
    for cp, parts in enumerate(product(INITIALS, VOWELS, FINALS), 0xAC00):
        yield chr(cp), syllable(*parts)


def compile_blocks(blocks, advance):
    """Share the same placed jamo across syllables using CFF local subroutines."""
    from fontTools.cffLib import PrivateDict, SubrsIndex
    from fontTools.misc.psCharStrings import T2CharString, calcSubrBias
    from fontTools.pens.recordingPen import RecordingPen
    from strokes import char_string

    subrs = SubrsIndex()
    pieces = {}
    for piece in dict.fromkeys(p for block in blocks.values() for p in block):
        outline = char_string([piece], advance=None)
        outline.private = PrivateDict()
        pen = RecordingPen()
        outline.draw(pen)
        # Each call site supplies the first relative move. A CFF closepath
        # leaves the current point at the last line endpoint.
        start = pen.value[0][1][0]
        end = pen.value[-2][1][-1]
        program = outline.program
        move = next(i for i, token in enumerate(program) if isinstance(token, str))
        assert program[move] in ('rmoveto', 'hmoveto', 'vmoveto')
        pieces[piece] = (len(subrs), start, end)
        subrs.append(T2CharString(program=program[move+1:-1] + ['return']))

    bias = calcSubrBias(subrs)
    strings = {}
    for letter, block in blocks.items():
        program = [advance]
        x, y = 0, 0
        for piece in block:
            index, (left, top), end = pieces[piece]
            program.extend((left - x, top - y, 'rmoveto', index - bias, 'callsubr'))
            x, y = end
        strings[letter] = T2CharString(program=program + ['endchar'])
    return strings, subrs
