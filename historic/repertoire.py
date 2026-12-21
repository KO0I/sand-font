"""Assigned sign ranges from Unicode 18.0 Scripts.txt, excluding layout commands."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / 'fonts'
EGYPTIAN = (*range(0x13000, 0x13430), *range(0x13460, 0x143FB))
LINEAR_A = (*range(0x10600, 0x10737), *range(0x10740, 0x10756), *range(0x10760, 0x10768))
LINEAR_B = (*range(0x10000, 0x1000C), *range(0x1000D, 0x10027),
            *range(0x10028, 0x1003B), 0x1003C, 0x1003D, *range(0x1003F, 0x1004E),
            *range(0x10050, 0x1005E), *range(0x10080, 0x100FB))
AEGEAN = (*range(0x10100, 0x10103), *range(0x10107, 0x10134), *range(0x10137, 0x10140))
FACES = {'Egyptian': EGYPTIAN, 'Linear A': LINEAR_A + AEGEAN, 'Linear B': LINEAR_B + AEGEAN}
SOURCES = {'Egyptian': 'UniHieroglyphica.ttf', 'Linear A': 'NotoSansLinearA-Regular.ttf',
           'Linear B': 'NotoSansLinearB-Regular.ttf'}


def stem(script):
    return 'Sand' + script.replace(' ', '') + '-Regular'
