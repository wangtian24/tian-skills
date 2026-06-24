#!/usr/bin/env python3
"""Horizontal bar chart (default) or a single --gauge / progress bar.

STDIN (bars): lines `LABEL  VALUE` where value is the last whitespace token.
STDIN (--gauge): a single line `VALUE [MAX]` (MAX default 100).
Deterministic value->char: a full bar is exactly `width` full blocks; a
fractional remainder picks one of the eighth-block chars U+258F..U+2589.
"""
import argparse
import sys


def bar_rich(value, vmax, width):
    """Fractional eighths ramp. Full value -> width full blocks."""
    if vmax <= 0:
        return ''
    eighths = round(value / vmax * width * 8)
    full, rem = divmod(eighths, 8)
    # 0x2590-rem for rem in 1..7 -> ▏▎▍▌▋▊▉ (1/8 .. 7/8)
    return '█' * full + (chr(0x2590 - rem) if rem else '')


def bar_portable(value, vmax, width):
    if vmax <= 0:
        return ''
    return '#' * round(value / vmax * width)


def render_bars(rows, width, profile):
    vmax = max((v for _, v in rows), default=0)
    lw = max((len(lbl) for lbl, _ in rows), default=0)
    out = []
    for lbl, v in rows:
        bar = bar_rich(v, vmax, width) if profile == 'rich' else bar_portable(v, vmax, width)
        out.append(f"{lbl:<{lw}} {bar} {v:g}")
    return '\n'.join(out)


def render_gauge(value, vmax, width, profile):
    pct = value / vmax * 100 if vmax else 0
    filled = round(pct / 100 * width)
    filled = max(0, min(width, filled))
    if profile == 'rich':
        body = '█' * filled + '░' * (width - filled)
        return f"[{body}] {pct:.0f}%"
    body = '#' * filled + '-' * (width - filled)
    return f"[{body}] {pct:.0f}%"


def parse_rows(text):
    rows = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        label, _, val = line.rpartition(' ')
        if not label:  # no space: try tab or treat whole token as value
            parts = line.split()
            label = ' '.join(parts[:-1])
            val = parts[-1]
        rows.append((label.strip(), float(val)))
    return rows


def selftest():
    assert bar_rich(10, 10, 8) == '████████', bar_rich(10, 10, 8)
    assert bar_rich(5, 10, 8) == '████', bar_rich(5, 10, 8)
    assert bar_rich(0, 10, 8) == '', repr(bar_rich(0, 10, 8))
    # fractional: value 1, vmax 8, width 4 -> eighths=round(1/8*4*8)=4
    # full=0, rem=4 -> chr(0x2590-4)=chr(0x258C)='▌'
    assert bar_rich(1, 8, 4) == '▌', repr(bar_rich(1, 8, 4))
    assert chr(0x2590 - 4) == '▌'
    # full-blocks-only fractional sanity: 3/8 width 8 -> eighths=24 -> '███'
    assert bar_rich(3, 8, 8) == '███', repr(bar_rich(3, 8, 8))
    assert bar_portable(10, 10, 8) == '########'
    assert bar_portable(5, 10, 8) == '####'
    # gauge: 50/100 width 12 -> 6 filled
    assert render_gauge(50, 100, 12, 'rich').startswith('[██████░░░░░░]')
    assert render_gauge(50, 100, 12, 'rich').endswith('50%')
    print('selftest OK')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--width', type=int, default=None)
    ap.add_argument('--gauge', action='store_true')
    ap.add_argument('--profile', choices=['rich', 'portable'], default='rich')
    ap.add_argument('--selftest', action='store_true')
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return
    text = sys.stdin.read()
    if args.gauge:
        parts = text.split()
        value = float(parts[0])
        vmax = float(parts[1]) if len(parts) > 1 else 100.0
        width = args.width if args.width is not None else 12
        print(render_gauge(value, vmax, width, args.profile))
    else:
        rows = parse_rows(text)
        width = args.width if args.width is not None else 24
        print(render_bars(rows, width, args.profile))


if __name__ == '__main__':
    main()
