#!/usr/bin/env python3
"""Vertical-bar histogram / distribution.

Two modes:
  default     STDIN lines `LABEL VALUE` -> one column per row (pre-binned).
  --bins N    STDIN raw numbers -> auto-bin into N equal-width bins; heights = counts.

Deterministic value->char: a column's height in eighths is round(v/vmax*H*8);
full eighths render as full blocks '█', the remainder picks a cap char from
CAPS = ▁▂▃▄▅▆▇█ (1/8 .. 8/8).
"""
import argparse
import sys

CAPS = '▁▂▃▄▅▆▇█'  # CAPS[i] = (i+1)/8 height


def column_cells(v, vmax, H, profile):
    """Return list of H chars, index 0 = bottom row, H-1 = top row."""
    if vmax <= 0:
        return [' '] * H
    if profile == 'portable':
        full = round(v / vmax * H)
        return ['#' if r < full else ' ' for r in range(H)]
    units = round(v / vmax * H * 8)
    full, rem = divmod(units, 8)
    cells = []
    for r in range(H):
        if r < full:
            cells.append('█')
        elif r == full and rem > 0:
            cells.append(CAPS[rem - 1])
        else:
            cells.append(' ')
    return cells


def render(cols, H, profile):
    # cols: list of (label, value)
    vmax = max((v for _, v in cols), default=0)
    widths = [max(len(lbl), 1) for lbl, _ in cols]
    grids = [column_cells(v, vmax, H, profile) for _, v in cols]
    lines = []
    # rows top -> bottom
    for r in range(H - 1, -1, -1):
        row = []
        for ci, g in enumerate(grids):
            row.append(g[r].center(widths[ci]))
        lines.append(' '.join(row))
    # x-axis
    axis = '+'.join('-' * w for w in widths)
    lines.append(axis)
    labels = ' '.join(lbl.center(widths[ci]) for ci, (lbl, _) in enumerate(cols))
    lines.append(labels)
    return '\n'.join(lines)


def parse_labeled(text):
    cols = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        label, _, val = line.rpartition(' ')
        if not label:
            parts = line.split()
            label, val = ' '.join(parts[:-1]), parts[-1]
        cols.append((label.strip(), float(val)))
    return cols


def auto_bin(text, nbins):
    nums = [float(t) for t in text.replace(',', ' ').split()]
    lo, hi = min(nums), max(nums)
    if hi == lo:
        hi = lo + 1
    width = (hi - lo) / nbins
    counts = [0] * nbins
    for x in nums:
        idx = int((x - lo) / width)
        if idx >= nbins:
            idx = nbins - 1
        counts[idx] += 1
    cols = []
    for i in range(nbins):
        edge = lo + i * width
        cols.append((f"{edge:g}", counts[i]))
    return cols


def selftest():
    # single full-height column: units span all H*8 -> full==H, rem==0
    cells = column_cells(10, 10, 8, 'rich')
    units = round(10 / 10 * 8 * 8)
    full, rem = divmod(units, 8)
    assert full == 8 and rem == 0, (full, rem)
    assert cells == ['█'] * 8, cells
    # half column: v=5 vmax=10 H=8 -> units=round(.5*64)=32 -> full=4 rem=0
    half = column_cells(5, 10, 8, 'rich')
    assert half[:4] == ['█'] * 4 and half[4:] == [' '] * 4, half
    # CAPS indexing: rem=3 should be CAPS[2]='▃'
    assert CAPS[2] == '▃'
    # a column whose top has a partial cap: v=3 vmax=8 H=8 -> units=round(3/8*64)=24
    # full=3 rem=0 (clean). pick v=1 vmax=8 H=2 -> units=round(1/8*16)=2 full=0 rem=2 -> CAPS[1]='▂'
    c = column_cells(1, 8, 2, 'rich')
    assert c[0] == CAPS[1] == '▂', c
    # portable: half col v=5 vmax=10 H=8 -> full=round(4.0)=4
    p = column_cells(5, 10, 8, 'portable')
    assert p[:4] == ['#'] * 4 and p[4:] == [' '] * 4, p
    print('selftest OK')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--bins', type=int, default=None)
    ap.add_argument('--height', type=int, default=8)
    ap.add_argument('--profile', choices=['rich', 'portable'], default='rich')
    ap.add_argument('--selftest', action='store_true')
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return
    text = sys.stdin.read()
    cols = auto_bin(text, args.bins) if args.bins else parse_labeled(text)
    print(render(cols, args.height, args.profile))


if __name__ == '__main__':
    main()
