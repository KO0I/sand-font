"""Convert Sand's original centerline paths into filled OpenType contours."""

from math import atan2, ceil, cos, hypot, pi, sin
from fontTools.pens.t2CharStringPen import T2CharStringPen

def distance(a, b):
    return hypot(b[0] - a[0], b[1] - a[1])

def unit(x, y):
    length = hypot(x, y)
    return x / length, y / length

def read_paths(data):
    """Sample quadratic and cubic curves closely enough for a 1000-unit em."""
    tokens = iter(data.split())
    points = []
    for command in tokens:
        if command == 'M':
            if points:
                yield points, False
            points = [(float(next(tokens)), float(next(tokens)))]
        elif command == 'L':
            points.append((float(next(tokens)), float(next(tokens))))
        elif command in ('Q', 'C'):
            controls = [points[-1]] + [
                (float(next(tokens)), float(next(tokens)))
                for _ in range(2 if command == 'Q' else 3)
            ]
            n = max(5, ceil(sum(distance(a, b) for a, b in zip(controls, controls[1:])) / 12))
            for i in range(1, n + 1):
                t = i / n
                u = 1 - t
                if command == 'Q':
                    weights = (u*u, 2*u*t, t*t)
                else:
                    weights = (u*u*u, 3*u*u*t, 3*u*t*t, t*t*t)
                points.append(tuple(sum(w * p[j] for w, p in zip(weights, controls)) for j in (0, 1)))
        elif command == 'Z':
            yield points, True
            points = []
        else:
            raise ValueError(f'Unknown stroke command {command}')
    if points:
        yield points, False

def signed_area(points):
    return sum(a[0]*b[1] - b[0]*a[1] for a,b in zip(points,points[1:]+points[:1])) / 2

def contour(pen, points, outer=True):
    rounded = []
    for point in points:
        p = (round(point[0]), round(point[1]))
        if not rounded or p != rounded[-1]:
            rounded.append(p)
    if len(rounded) < 3:
        return
    if (signed_area(rounded) > 0) != outer:
        rounded.reverse()
    pen.moveTo(rounded[0])
    for p in rounded[1:]:
        pen.lineTo(p)
    pen.closePath()

def outline_side(points, normals, offset, closed):
    result = []
    for i, point in enumerate(points):
        if not closed and i in (0, len(points)-1):
            nx, ny = normals[0 if i == 0 else -1]
        else:
            a, b = normals[(i-1) % len(normals)], normals[i % len(normals)]
            denom = 1 + a[0]*b[0] + a[1]*b[1]
            if denom < .2:
                nx, ny = b
            else:
                nx, ny = (a[0]+b[0])/denom, (a[1]+b[1])/denom
                length = hypot(nx, ny)
                if length > 2:
                    nx, ny = nx*2/length, ny*2/length
        result.append((point[0]+offset*nx,point[1]+offset*ny))
    return result

def semicircle(point, normal, radius):
    angle = atan2(normal[1], normal[0])
    return [(point[0]+radius*cos(angle-pi*i/10),point[1]+radius*sin(angle-pi*i/10)) for i in range(1,10)]

def square_cap(point, normal, radius):
    # Project the sides onto a level baseline (or a vertical end for
    # shallow strokes). Clip the outer corner at the side bearing.
    x, y = point
    nx, ny = normal
    if abs(ny) > abs(nx):
        return [(x + dy, y - dx)
                for dx, dy in square_cap((0, 0), (-ny, nx), radius)]
    edge = radius if nx > 0 else -radius
    result = []
    for side in (1, -1):
        dx = (radius*side + edge*ny) / nx
        if abs(dx) > radius:
            limit = edge*side
            dy = (radius*side - limit*nx) / ny
            corner = [(x + limit, y + dy), (x + limit, y - edge)]
            result.extend(corner[::side])
        else:
            result.append((x + dx, y - edge))
    return result

def stroke(pen, points, closed, width, cap=semicircle):
    vertices = []
    for p in points:
        if not vertices or distance(vertices[-1], p) > .01:
            vertices.append(p)
    if closed and distance(vertices[0], vertices[-1]) < .01:
        vertices.pop()
    if len(vertices) < 2:
        return
    # Split acute corners into joined rounded strokes. This keeps a narrow
    # diagonal from crossing over itself where it reverses along a stem.
    corners = []
    for i in range(0 if closed else 1, len(vertices) if closed else len(vertices)-1):
        prev, p, after = vertices[i-1],vertices[i],vertices[(i+1)%len(vertices)]
        a = unit(p[0]-prev[0],p[1]-prev[1])
        b = unit(after[0]-p[0],after[1]-p[1])
        if a[0]*b[0]+a[1]*b[1] < .15:
            corners.append(i)
    if corners:
        if closed:
            pivot = corners[0]
            vertices = vertices[pivot:]+vertices[:pivot+1]
            corners = [i-pivot for i in corners[1:]]
        for start,end in zip([0]+corners,corners+[len(vertices)-1]):
            stroke(pen,vertices[start:end+1],False,width,cap)
        return
    following = vertices[1:] + ([vertices[0]] if closed else [])
    normals = [unit(a[1]-b[1],b[0]-a[0]) for a,b in zip(vertices,following)]
    radius = width / 2
    left = outline_side(vertices,normals,radius,closed)
    right = outline_side(vertices,normals,-radius,closed)
    if closed:
        outer, inner = (right,left) if signed_area(vertices)>0 else (left,right)
        contour(pen,outer,True)
        contour(pen,inner,False)
    else:
        end = cap(vertices[-1],normals[-1],radius)
        start = cap(vertices[0],(-normals[0][0],-normals[0][1]),radius)
        contour(pen,left+end+list(reversed(right))+start)

def char_string(paths, advance=650, *, square=False):
    pen = T2CharStringPen(advance, None)
    for data, dx, dy, scale, width in paths:
        for points, closed in read_paths(data):
            transformed = [(x*scale+dx,y*scale+dy) for x,y in points]
            if closed and width == 0:
                contour(pen, transformed)
                continue
            # Short, detached vertical strokes are the dots in the glyph
            # drawings (including umlauts and punctuation).
            dot = (not closed and len(points) == 2
                   and points[0][0] == points[1][0]
                   and distance(*points) <= 20)
            if dot and points[0][1] == 721:
                dot_width = 195 if square else 65
            else:
                dot_width = width * (1.3 if dot else 1)
            stroke(pen,transformed,closed,scale*dot_width,
                   square_cap if square and not dot else semicircle)
    return pen.getCharString()
