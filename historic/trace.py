"""Draw new rounded outlines on a common grid, then fit quadratic curves."""
from functools import lru_cache
import subprocess
from xml.etree import ElementTree

import cv2
import numpy as np
from PIL import ImageFont
from skimage.morphology import skeletonize
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path

cv2.setNumThreads(1)
SIZE = 384


@lru_cache
def face(path):
    return ImageFont.truetype(str(path), 512, layout_engine=ImageFont.Layout.BASIC)


def ink(path, code):
    mask = face(path).getmask(chr(code), mode='L')
    box = mask.getbbox()
    if not box:
        raise ValueError(f'Empty source sign U+{code:05X}')
    x, y, right, bottom = box
    image = np.asarray(mask, np.uint8).reshape(mask.size[::-1])[y:bottom, x:right]
    scale = 312 / max(*image.shape, 330)
    # These three signs share an outline with Z1, Z2A and U+143DF
    # respectively. Retain their shapes with a slightly smaller body.
    if code in (0x133FA, 0x133FC, 0x143E0):
        scale *= 0.9
    image = cv2.resize(image, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    canvas = np.zeros((SIZE, SIZE), np.uint8)
    h, w = image.shape
    x, y = (SIZE - w) // 2, (SIZE - h) // 2
    canvas[y:y+h, x:x+w] = image
    return canvas


def redraw(path, code):
    source = ink(path, code)
    egyptian = code >= 0x13000
    # Reduce each line to its central route. The Lee method keeps the ends of
    # wide, square strokes from forking into little diagonal branches.
    spine = skeletonize(source > 112, method='zhang' if egyptian else 'lee').astype(np.uint8)
    length = spine.sum()
    if egyptian:
        weight = int(np.clip(15000 / max(length, 1), 7, 14))
    elif 0x10100 <= code < 0x10600:
        weight = 14 if length > 1000 else 19
    else:
        weight = 18
    tolerance = 2.2 if egyptian else 4.5
    result = np.zeros_like(source)
    contours, _ = cv2.findContours(spine, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    for contour in contours:
        path = cv2.approxPolyDP(contour, tolerance, True)
        # Square off nearly horizontal and vertical runs.
        if not egyptian:
            for i, point in enumerate(path):
                prev = path[i-1]
                delta = np.abs(point - prev)
                if delta.max() > 30 and delta.min() <= 4:
                    axis = delta.argmin()
                    prev[0, axis] = point[0, axis] = (point[0, axis] + prev[0, axis]) // 2
        if len(path) == 1:
            cv2.circle(result, tuple(path[0, 0]), weight*2//3, 255, -1)
        else:
            cv2.polylines(result, [path], True, 255, weight)
    if not egyptian:
        # Round contact pads at pen lifts, as on the original Sand i and j.
        neighbors = cv2.filter2D(spine, -1, np.ones((3, 3), np.uint8))
        for y, x in np.argwhere((spine == 1) & (neighbors == 2)):
            cv2.circle(result, (x, y), round(weight*.72), 255, -1)
    # Leave clearance inside tight counters and between parallel strokes.
    if egyptian:
        gaps = (source < 112).astype(np.uint8)
        clearance = cv2.distanceTransform(gaps, cv2.DIST_L2, 3)
        result[clearance > 2.5] = 0
        # Preserve filled dots and masses that have no meaningful centerline.
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))
        solid = cv2.morphologyEx(source, cv2.MORPH_OPEN, kernel)
        result = cv2.max(result, solid)
    sigma = 1.8 if egyptian else 3.7
    return cv2.threshold(cv2.GaussianBlur(result, (0, 0), sigma), 126, 255, cv2.THRESH_BINARY)[1]


def outline(image):
    # Potrace emits bottom-up path coordinates in tenths of a pixel.
    rows = np.packbits(image > 0, axis=1)
    data = f'P4\n{SIZE} {SIZE}\n'.encode() + rows.tobytes()
    svg = subprocess.run(['potrace', '-s', '-t', '0', '-a', '1.12', '-O', '0.5', '-o', '-'],
                         input=data, capture_output=True, check=True).stdout
    pen = TTGlyphPen(None)
    scale = 780 / (10 * SIZE)
    transform = TransformPen(Cu2QuPen(pen, max_err=0.55), (scale, 0, 0, scale, 10, -40))
    for path in ElementTree.fromstring(svg).iter('{http://www.w3.org/2000/svg}path'):
        parse_path(path.get('d'), transform)
    return pen.glyph()


def lost_sign(width, height):
    block = np.zeros((SIZE, SIZE), np.uint8)
    corner = (SIZE - width) // 2, (SIZE - height) // 2
    x, y = corner
    cv2.rectangle(block, corner, (x + width, y + height), 255, -1)
    return cv2.morphologyEx(block, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (27, 27)))
