#!/usr/bin/env python3
"""Auto-sized box-grid table.

STDIN: comma-separated rows; the FIRST row is the header. Cells are stripped.
Column width = widest cell in that column; 1 space of padding each side.
A column whose every DATA cell parses as a float is right-aligned (header too).
rich borders use box-drawing chars; portable uses + - |.
"""
import argparse
import sys


def is_float(s):
    try:
        float(s)
        return True
    except ValueError:
        return False


def render(rows, profile):
    header, data = rows[0], rows[1:]
    ncol = len(header)
    widths = [0] * ncol
    for row in rows:
        for i in range(ncol):
            cell = row[i] if i < len(row) else ''
            widths[i] = max(widths[i], len(cell))
    # right-align a column if every data cell is a float
    right = []
    for i in range(ncol):
        col = [row[i] for row in data if i < len(row) and row[i] != '']
        right.append(bool(col) and all(is_float(c) for c in col))

    if profile == 'rich':
        chars = dict(h='─', v='│', tl='┌', tm='┬', tr='┐',
                     ml='├', mm='┼', mr='┤', bl='└', bm='┴', br='┘')
    else:
        chars = dict(h='-', v='|', tl='+', tm='+', tr='+',
                     ml='+', mm='+', mr='+', bl='+', bm='+', br='+')

    def border(left, mid, rightc):
        segs = [chars['h'] * (w + 2) for w in widths]
        return left + mid.join(segs) + rightc

    def fmt_row(row):
        cells = []
        for i in range(ncol):
            c = row[i] if i < len(row) else ''
            c = c.rjust(widths[i]) if right[i] else c.ljust(widths[i])
            cells.append(f" {c} ")
        return chars['v'] + chars['v'].join(cells) + chars['v']

    lines = [border(chars['tl'], chars['tm'], chars['tr'])]
    lines.append(fmt_row(header))
    lines.append(border(chars['ml'], chars['mm'], chars['mr']))
    for row in data:
        lines.append(fmt_row(row))
    lines.append(border(chars['bl'], chars['bm'], chars['br']))
    return '\n'.join(lines)


def parse(text):
    rows = []
    for ln in text.splitlines():
        if ln.strip() == '':
            continue
        rows.append([c.strip() for c in ln.split(',')])
    return rows


def selftest():
    rows = [['Region', 'Count'], ['West', '142'], ['East', '89']]
    out = render(rows, 'rich')
    lines = out.splitlines()
    # Count column is right-aligned: '89' should be padded on the left to width 5
    # widths: Region=6, Count=5 (from 'Region'/'Count'/'142'/'89' -> Count col max=5)
    # data row 'East','89' -> ' East   ' '   89 '
    assert ' Region ' in lines[1]
    east_line = [l for l in lines if 'East' in l][0]
    assert '   89 ' in east_line, east_line  # right-aligned within width 5
    # top and bottom border equal length
    assert len(lines[0]) == len(lines[-1]), (len(lines[0]), len(lines[-1]))
    # column widths correct: Region width 6, Count width 5
    # left-aligned text column: West padded right
    west_line = [l for l in lines if 'West' in l][0]
    assert ' West   ' in west_line, west_line
    print('selftest OK')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--profile', choices=['rich', 'portable'], default='rich')
    ap.add_argument('--selftest', action='store_true')
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return
    rows = parse(sys.stdin.read())
    print(render(rows, args.profile))


if __name__ == '__main__':
    main()
