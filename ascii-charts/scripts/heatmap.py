#!/usr/bin/env python3
"""2D matrix heatmap.

STDIN: rows of numbers separated by whitespace or commas; each line = one row.
  --row-labels   first token of each line is a row label.
  --col-labels   first line is column headers.
Deterministic value->char: every value is shaded by GLOBAL min/max onto a 4-level
ramp (rich '░▒▓█', portable '.:=#'); idx = round((v-lo)/(hi-lo)*(len-1)).
Each cell is the shade char repeated --cell-width times.
"""
import argparse
import sys

RAMP_RICH = '░▒▓█'
RAMP_PORT = '.:=#'


def shade(v, lo, hi, ramp):
    if hi == lo:
        return ramp[0]
    idx = round((v - lo) / (hi - lo) * (len(ramp) - 1))
    return ramp[idx]


def render(matrix, row_labels, col_labels, cell_width, ramp):
    flat = [v for row in matrix for v in row]
    lo, hi = min(flat), max(flat)
    lw = max((len(l) for l in row_labels), default=0) if row_labels else 0
    lines = []
    if col_labels:
        header = ' ' * (lw + (1 if lw else 0))
        header += ' '.join(c.center(cell_width) for c in col_labels)
        lines.append(header)
    for ri, row in enumerate(matrix):
        cells = ''.join(shade(v, lo, hi, ramp) * cell_width for v in row)
        if row_labels:
            lines.append(f"{row_labels[ri]:<{lw}} {cells}")
        else:
            lines.append(cells)
    return '\n'.join(lines)


def parse(text, use_row_labels, use_col_labels):
    lines = [ln for ln in text.splitlines() if ln.strip()]
    col_labels = None
    if use_col_labels:
        col_labels = lines[0].replace(',', ' ').split()
        lines = lines[1:]
    matrix, row_labels = [], []
    for ln in lines:
        toks = ln.replace(',', ' ').split()
        if use_row_labels:
            row_labels.append(toks[0])
            toks = toks[1:]
        matrix.append([float(t) for t in toks])
    return matrix, row_labels, col_labels


def selftest():
    assert shade(0, 0, 10, RAMP_RICH) == RAMP_RICH[0]
    assert shade(10, 0, 10, RAMP_RICH) == RAMP_RICH[-1]
    # mid: 5/10 over 4 levels -> round(0.5*3)=round(1.5)=2 -> RAMP[2]='▓'
    assert shade(5, 0, 10, RAMP_RICH) == RAMP_RICH[2], shade(5, 0, 10, RAMP_RICH)
    assert shade(0, 0, 10, RAMP_PORT) == '.'
    assert shade(10, 0, 10, RAMP_PORT) == '#'
    # constant matrix -> ramp[0]
    assert shade(3, 3, 3, RAMP_RICH) == RAMP_RICH[0]
    print('selftest OK')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--row-labels', action='store_true')
    ap.add_argument('--col-labels', action='store_true')
    ap.add_argument('--cell-width', type=int, default=2)
    ap.add_argument('--profile', choices=['rich', 'portable'], default='rich')
    ap.add_argument('--selftest', action='store_true')
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return
    matrix, row_labels, col_labels = parse(sys.stdin.read(), args.row_labels, args.col_labels)
    ramp = RAMP_RICH if args.profile == 'rich' else RAMP_PORT
    print(render(matrix, row_labels, col_labels, args.cell_width, ramp))


if __name__ == '__main__':
    main()
