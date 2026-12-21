"""The original 36 hand-drawn Sand Egyptian signs, used by historic.build."""
from pathlib import Path
from tempfile import TemporaryDirectory

from marain.build import expand_stroke
from .signs import signs


def draw_originals():
    with TemporaryDirectory(prefix='sand-signs-') as tmp:
        return {ord(sign): expand_stroke(path, Path(tmp), width=36, grid=(50, 50, 88))
                for sign, path in signs.items()}
