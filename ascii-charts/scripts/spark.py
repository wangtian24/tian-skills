#!/usr/bin/env python3
"""Inline sparkline (default) or a --heatmap density row.

Input: numbers separated by whitespace, commas, or newlines (STDIN or args).
Deterministic value->char: each value maps to one ramp char by its normalized
position between min and max. Output is a single line, one char per value.
"""
import argparse
import sys

RAMP_RICH = '▁▂▃▄▅▆▇█'      # U+2581..2588, 8 levels
RAMP_PORT = '_.-=+*#'         # 7 levels
HEAT_RICH = ' ░▒▓█'           # 5 levels
HEAT_PORT = ' .:-=#'          # 6 levels


def line(values, ramp):
    lo, hi = min(values), max(values)
    n = len(ramp)
    out = []
    for v in values:
        if hi == lo:
            idx = n // 2
        else:
            idx = round((v - lo) / (hi - lo) * (n - 1))
        out.append(ramp[idx])
    return ''.join(out)


def parse(tokens):
    text = ' '.join(tokens) if tokens else sys.stdin.read()
    return [float(t) for t in text.replace(',', ' ').split()]


def selftest():
    assert line([1, 2, 3, 4, 5, 6, 7, 8], RAMP_RICH) == '▁▂▃▄▅▆▇█', line([1, 2, 3, 4, 5, 6, 7, 8], RAMP_RICH)
    flat = line([5, 5, 5], RAMP_RICH)
    assert flat == RAMP_RICH[len(RAMP_RICH) // 2] * 3, flat
    # heatmap ascending hits both ramp ends
    h = line([0, 1, 2, 3, 4, 5, 6, 7, 8], HEAT_RICH)
    assert h[0] == HEAT_RICH[0] and h[-1] == HEAT_RICH[-1], h
    # portable ramp lowest/highest
    p = line([1, 2, 3, 4, 5, 6, 7], RAMP_PORT)
    assert p[0] == RAMP_PORT[0] and p[-1] == RAMP_PORT[-1], p
    print('selftest OK')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('values', nargs='*')
    ap.add_argument('--heatmap', action='store_true')
    ap.add_argument('--profile', choices=['rich', 'portable'], default='rich')
    ap.add_argument('--selftest', action='store_true')
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return
    values = parse(args.values)
    if args.heatmap:
        ramp = HEAT_RICH if args.profile == 'rich' else HEAT_PORT
    else:
        ramp = RAMP_RICH if args.profile == 'rich' else RAMP_PORT
    print(line(values, ramp))


if __name__ == '__main__':
    main()
