#!/usr/bin/env python3
"""XY line / scatter plot via a braille dot-grid (high resolution).

STDIN: lines `X Y` (two floats each), OR a single line of Y values (X=index).
Each braille cell is a 2x4 dot block (U+2800 base); COLS x ROWS cells gives a
(2*COLS) x (4*ROWS) dot grid. Data maps onto dot coords; --line connects
consecutive points with integer Bresenham, --scatter plots points only.
"""
import argparse
import sys

# dot (cx in 0..1, cy in 0..3 top->bottom) -> bit in the braille cell mask
BRAILLE_BITS = {
    (0, 0): 0x01, (0, 1): 0x02, (0, 2): 0x04, (0, 3): 0x40,
    (1, 0): 0x08, (1, 1): 0x10, (1, 2): 0x20, (1, 3): 0x80,
}


class Grid:
    def __init__(self, cols, rows):
        self.cols, self.rows = cols, rows
        self.w, self.h = cols * 2, rows * 4
        self.cells = [[0] * cols for _ in range(rows)]

    def set_dot(self, px, py):
        if not (0 <= px < self.w and 0 <= py < self.h):
            return
        cell_x, cell_y = px // 2, py // 4
        within = (px % 2, py % 4)
        self.cells[cell_y][cell_x] |= BRAILLE_BITS[within]

    def render(self):
        lines = []
        for row in self.cells:
            lines.append(''.join(chr(0x2800 + m) for m in row))
        return '\n'.join(lines)


def bresenham(x0, y0, x1, y1):
    """Integer line between two dot coords."""
    pts = []
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy
    return pts


def to_dot(xs, ys, w, h):
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    xr = xmax - xmin or 1
    yr = ymax - ymin or 1
    dots = []
    for x, y in zip(xs, ys):
        px = round((x - xmin) / xr * (w - 1))
        # invert y so larger value is higher (smaller py = top)
        py = round((ymax - y) / yr * (h - 1))
        dots.append((px, py))
    return dots, (xmin, xmax, ymin, ymax)


def render_portable(xs, ys, cols, rows):
    """Coarse 1-dot-per-char grid: '*' set, '.' empty."""
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    xr = xmax - xmin or 1
    yr = ymax - ymin or 1
    grid = [['.'] * cols for _ in range(rows)]
    for x, y in zip(xs, ys):
        cx = round((x - xmin) / xr * (cols - 1))
        cy = round((ymax - y) / yr * (rows - 1))
        grid[cy][cx] = '*'
    return '\n'.join(''.join(r) for r in grid)


def parse(text):
    lines = [ln for ln in text.splitlines() if ln.strip()]
    xs, ys = [], []
    is_xy = all(len(ln.split()) >= 2 for ln in lines) and len(lines) > 1
    if is_xy:
        for ln in lines:
            a, b = ln.split()[:2]
            xs.append(float(a))
            ys.append(float(b))
    else:
        vals = [float(t) for t in text.replace(',', ' ').split()]
        xs = list(range(len(vals)))
        ys = vals
    return xs, ys


def selftest():
    assert chr(0x2800) == '⠀'  # blank braille cell
    g = Grid(2, 2)
    g.set_dot(0, 0)
    assert g.cells[0][0] == 0x01
    assert chr(0x2800 + g.cells[0][0]) == chr(0x2801)
    # flat horizontal line: constant y over a range of x -> all dots same dot-row
    xs = [0, 1, 2, 3]
    ys = [5, 5, 5, 5]
    dots, _ = to_dot(xs, ys, 8, 8)
    pys = {py for _, py in dots}
    assert len(pys) == 1, pys
    # bresenham endpoints
    pts = bresenham(0, 0, 3, 0)
    assert pts[0] == (0, 0) and pts[-1] == (3, 0)
    assert all(py == 0 for _, py in pts)
    print('selftest OK')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--width', type=int, default=30)
    ap.add_argument('--height', type=int, default=8)
    ap.add_argument('--scatter', action='store_true')
    ap.add_argument('--line', action='store_true')
    ap.add_argument('--profile', choices=['rich', 'portable'], default='rich')
    ap.add_argument('--selftest', action='store_true')
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return
    xs, ys = parse(sys.stdin.read())
    scatter = args.scatter and not args.line
    if args.profile == 'portable':
        print(render_portable(xs, ys, args.width, args.height))
        body = None
    else:
        g = Grid(args.width, args.height)
        dots, bounds = to_dot(xs, ys, g.w, g.h)
        if scatter:
            for px, py in dots:
                g.set_dot(px, py)
        else:
            for (x0, y0), (x1, y1) in zip(dots, dots[1:]):
                for px, py in bresenham(x0, y0, x1, y1):
                    g.set_dot(px, py)
            if len(dots) == 1:
                g.set_dot(*dots[0])
        print(g.render())
        body = bounds
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    print(f"x:[{xmin:g}, {xmax:g}]  y:[{ymin:g}, {ymax:g}]")


if __name__ == '__main__':
    main()
