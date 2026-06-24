#!/usr/bin/env python3
"""Gantt / timeline bars.

STDIN: lines `LABEL START END` (START/END floats in the same unit, e.g. day idx).
Deterministic value->char: each task's start/end map onto a [0, width-1] axis;
the bar spans those positions (min length 1). rich bar='█', portable='#'.
"""
import argparse
import sys


def positions(start, end, t0, t1, width):
    span = (t1 - t0) or 1
    s = round((start - t0) / span * (width - 1))
    e = round((end - t0) / span * (width - 1))
    length = max(1, e - s)
    return s, length


def render(tasks, width, profile):
    starts = [s for _, s, _ in tasks]
    ends = [e for _, _, e in tasks]
    t0, t1 = min(starts), max(ends)
    lw = max((len(lbl) for lbl, _, _ in tasks), default=0)
    fill = '█' if profile == 'rich' else '#'
    lines = []
    # header ruler: numeric range left..right
    left = f"{t0:g}"
    right = f"{t1:g}"
    ruler = f"{'':<{lw}} |{left}{'.' * max(0, width - len(left) - len(right))}{right}"
    lines.append(ruler)
    for lbl, s, e in tasks:
        off, length = positions(s, e, t0, t1, width)
        bar = ' ' * off + fill * length
        lines.append(f"{lbl:<{lw}} |{bar}")
    return '\n'.join(lines)


def parse(text):
    tasks = []
    for ln in text.splitlines():
        ln = ln.strip()
        if not ln:
            continue
        parts = ln.split()
        end = float(parts[-1])
        start = float(parts[-2])
        label = ' '.join(parts[:-2])
        tasks.append((label, start, end))
    return tasks


def selftest():
    # full-range task fills ~ the whole width
    s, length = positions(0, 10, 0, 10, 40)
    assert s == 0, s
    assert length == 39, length  # round(10/10*39)=39
    # task at the start begins at offset 0
    s2, _ = positions(0, 2, 0, 10, 40)
    assert s2 == 0
    # a mid task starts after 0
    s3, _ = positions(5, 7, 0, 10, 40)
    assert s3 == round(5 / 10 * 39) == 20, s3
    # ordering preserved in render
    tasks = [('A', 0, 2), ('B', 3, 5), ('C', 6, 10)]
    out = render(tasks, 40, 'rich')
    body = [l for l in out.splitlines()[1:]]
    assert body[0].startswith('A') and body[1].startswith('B') and body[2].startswith('C')
    # min length 1 for a zero-width span
    _, l0 = positions(5, 5, 0, 10, 40)
    assert l0 == 1
    print('selftest OK')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--width', type=int, default=40)
    ap.add_argument('--profile', choices=['rich', 'portable'], default='rich')
    ap.add_argument('--selftest', action='store_true')
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return
    tasks = parse(sys.stdin.read())
    print(render(tasks, args.width, args.profile))


if __name__ == '__main__':
    main()
