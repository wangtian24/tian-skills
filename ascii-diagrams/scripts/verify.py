#!/usr/bin/env python3
"""
ASCII / Unicode Diagram Verifier

Automates Phase 3 (VERIFY) of the ascii-diagrams workflow. Reads a diagram
from stdin (or extracts from a markdown fenced code block) and runs all
mechanical verification checks:

  1. Unicode scan       - detects banned characters (profile-aware)
  2. Junction audit     - every vertical connector adjacent to a bare
                          horizontal line meets a junction/corner glyph
  3. Box consistency    - detects boxes and checks width/padding consistency
  4. Arrow connectivity - checks that arrows touch lines or box edges

Profiles (default: rich):
  rich     - Unicode box-drawing is the default look. Verticals │┃║, horizontals
             ─━═, and junctions ┌┐└┘├┤┬┴┼╭╮╰╯ (plus their ASCII equivalents) are
             all understood structurally. Only filled bullets ●○◆◇ are banned.
  portable - Pure ASCII (+ - | > < ^ v). Bans all Unicode box-drawing & fancy
             arrows. Use for code comments, plaintext, GitHub, old renderers.

Usage:
    python3 verify.py < diagram.txt                  # rich (default)
    python3 verify.py --profile portable < diagram.txt
    python3 verify.py --extract "State Machine" < file.md
    python3 verify.py --block 9 < file.md
    python3 verify.py --columns 5 < diagram.txt
    python3 verify.py --selftest

Exit codes:
    0 = all checks passed
    1 = one or more checks failed
"""

import sys
import re
import argparse
from collections import Counter


# ---------------------------------------------------------------------------
# Character sets per profile
# ---------------------------------------------------------------------------

# PORTABLE profile's banned set — maximally portable ASCII only.
PORTABLE_BANNED = set(
    '┌┐└┘─│├┤┬┴┼╔╗╚╝═║╭╮╰╯'
    '▶▼◀▲●○◆◇'
    '→←↑↓↔↕'
    '━┃┏┓┗┛┣┫┳┻╋'
)

# RICH profile bans only filled bullets/blobs (never structural).
RICH_BANNED = set('●○◆◇')


def charsets(profile):
    """Return the structural character sets for the given profile.

    vlines     - vertical connectors (a '|' entering/leaving a horizontal line)
    hbars      - BARE horizontals: a vline meeting one of these needs a junction
    junctions  - valid glyphs where a vline may meet a horizontal (corners/tees/cross)
    arrows     - arrowhead glyphs checked for connectivity
    connectors - everything an arrow may legally touch
    banned     - characters that fail the Unicode scan
    """
    if profile == 'portable':
        vlines = set('|^v')
        hbars = set('-')
        junctions = set('+')
        arrows = set('<>^v')
        connectors = set('+-|^v<>')
        banned = PORTABLE_BANNED
    else:  # rich (default)
        vlines = set('|^v│┃║')
        hbars = set('-─━═')
        junctions = set('+┌┐└┘├┤┬┴┼╭╮╰╯╔╗╚╝╠╣╦╩╬┏┓┗┛┣┫┳┻╋')
        arrows = set('<>^v►◄▲▼▶◀→←↑↓↔↕')
        connectors = (set('+-|^v<>')
                      | vlines | hbars | junctions | arrows)
        banned = RICH_BANNED
    return {
        'vlines': vlines, 'hbars': hbars, 'junctions': junctions,
        'arrows': arrows, 'connectors': connectors, 'banned': banned,
    }


def _class(chars):
    """Build a regex character class from an iterable of chars (safely escaped)."""
    return '[' + re.escape(''.join(sorted(chars))) + ']'


# ---------------------------------------------------------------------------
# Markdown extraction
# ---------------------------------------------------------------------------

def extract_from_markdown(text, heading=None, block_num=None):
    """Extract a fenced code block from markdown."""
    lines = text.split('\n')
    blocks = []
    in_block = False
    current_block = []
    heading_found = heading is None

    for line in lines:
        if heading and not heading_found:
            if line.startswith('#') and heading.lower() in line.lower():
                heading_found = True
            continue

        if line.strip().startswith('```') and not in_block:
            in_block = True
            current_block = []
            continue
        elif line.strip().startswith('```') and in_block:
            in_block = False
            blocks.append('\n'.join(current_block))
            if heading:
                break
            continue

        if in_block:
            current_block.append(line)

    if block_num is not None:
        if 1 <= block_num <= len(blocks):
            return blocks[block_num - 1]
        else:
            print(f"Error: block {block_num} not found (have {len(blocks)} blocks)",
                  file=sys.stderr)
            return ''

    if heading and blocks:
        return blocks[0]

    return '\n'.join(blocks) if blocks else text


# ---------------------------------------------------------------------------
# Step 1: Unicode scan
# ---------------------------------------------------------------------------

def check_unicode(lines, banned):
    issues = []
    for i, line in enumerate(lines):
        for j, ch in enumerate(line):
            if ch in banned:
                issues.append(f"  Ln {i+1} col {j+1}: banned char U+{ord(ch):04X} '{ch}'")
    return issues


# ---------------------------------------------------------------------------
# Shared: is a ^/v actually structural, or part of a word like "Server"?
# ---------------------------------------------------------------------------

def _is_structural(ch, row, col, padded, width):
    """ASCII ^/v disambiguation. | and Unicode glyphs are always structural."""
    if ch not in '^v':
        return True

    left_char = padded[row][col - 1] if col > 0 else ' '
    right_char = padded[row][col + 1] if col + 1 < width else ' '

    if left_char.isalpha() and right_char.isalpha():
        return False

    if left_char.isalpha() or right_char.isalpha():
        has_alpha_left = left_char.isalpha()
        has_alpha_right = right_char.isalpha()
        if has_alpha_left and has_alpha_right:
            return False
        if has_alpha_left:
            scan = col - 2
            while scan >= 0 and padded[row][scan].isalpha():
                scan -= 1
            if col - 1 - scan >= 2:
                return False
        if has_alpha_right:
            scan = col + 2
            while scan < width and padded[row][scan].isalpha():
                scan += 1
            if scan - col - 1 >= 2:
                return False

    return True


# ---------------------------------------------------------------------------
# Step 2: Junction audit
# ---------------------------------------------------------------------------

def check_junctions(lines, cs):
    """Every vertical connector adjacent (above/below) to a BARE horizontal
    must instead meet a junction/corner glyph at that exact column."""
    issues = []
    ok_count = 0
    width = max((len(l) for l in lines), default=0)
    padded = [l.ljust(width) for l in lines]
    vlines, hbars, junctions = cs['vlines'], cs['hbars'], cs['junctions']

    for row in range(len(padded)):
        for col in range(width):
            ch = padded[row][col]
            if ch not in vlines:
                continue
            if not _is_structural(ch, row, col, padded, width):
                continue

            for dr, direction in [(-1, 'above'), (1, 'below')]:
                nr = row + dr
                if 0 <= nr < len(padded):
                    adj = padded[nr][col]
                    if adj in junctions:
                        ok_count += 1
                    elif adj in hbars:
                        issues.append(
                            f"  Ln {row+1} col {col+1}: '{ch}' meets bare "
                            f"'{adj}' {direction} (Ln {nr+1}) -- needs a junction "
                            f"(+ or ┬┴├┤┼ / corner)"
                        )
    return issues, ok_count


# ---------------------------------------------------------------------------
# Step 3: Box consistency
# ---------------------------------------------------------------------------

def find_boxes(lines, cs):
    """Find horizontal borders and check width/padding consistency."""
    issues = []
    boxes = []

    # A border = left-corner, run of horizontals/tees, right-corner.
    left = cs['junctions']
    right = cs['junctions']
    mids = cs['hbars'] | cs['junctions']
    border_re = re.compile(_class(left) + _class(mids) + '+' + _class(right))

    for i, line in enumerate(lines):
        for m in border_re.finditer(line):
            start_col = m.start() + 1
            end_col = m.end()
            boxes.append({
                'line': i + 1, 'col': start_col,
                'width': end_col - start_col + 1, 'text': m.group(),
            })

    by_col = {}
    for b in boxes:
        by_col.setdefault(b['col'], []).append(b)

    for col, group in sorted(by_col.items()):
        if len(group) < 2:
            continue
        width_counts = Counter(b['width'] for b in group)
        if len(width_counts) <= 1:
            continue
        multi_widths = [w for w, c in width_counts.items() if c >= 2]
        if len(multi_widths) >= 2:
            lines_str = ', '.join(f"Ln {b['line']}({b['width']})" for b in group)
            issues.append(f"  Col {col}: inconsistent box widths: {lines_str}")

    # Padding check: label rows ( vbar ... vbar ) must have >=1 leading space.
    vbars = (cs['vlines'] - set('^v'))  # only true vertical bars, not arrows
    vbar_cls = _class(vbars)
    label_re = re.compile(vbar_cls + r'([^' + re.escape(''.join(sorted(vbars))) + r']*)' + vbar_cls)
    for i, line in enumerate(lines):
        for m in label_re.finditer(line):
            content = m.group(1)
            if content and len(content) >= 2:
                stripped = content.lstrip()
                # Arrow/connector notation (e.g. a sequence-diagram message
                # line │◄────────┤), not a box label. Includes Unicode arrowheads.
                if stripped and stripped[0] in '-<>─━◄►▲▼◀▶←→↑↓':
                    continue
                if content[0] != ' ':
                    issues.append(
                        f"  Ln {i+1} col {m.start()+1}: missing left padding in box label"
                    )
    return issues, boxes


# ---------------------------------------------------------------------------
# Step 4: Arrow connectivity
# ---------------------------------------------------------------------------

def check_arrows(lines, cs):
    issues = []
    width = max((len(l) for l in lines), default=0)
    padded = [l.ljust(width) for l in lines]
    arrows, connectors = cs['arrows'], cs['connectors']

    for row in range(len(padded)):
        for col in range(width):
            ch = padded[row][col]
            if ch not in arrows:
                continue
            if not _is_structural(ch, row, col, padded, width):
                continue

            connected = False
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nr, nc = row + dr, col + dc
                if 0 <= nr < len(padded) and 0 <= nc < width:
                    if padded[nr][nc] in connectors:
                        connected = True
                        break
            if not connected:
                issues.append(
                    f"  Ln {row+1} col {col+1}: floating arrow '{ch}' "
                    f"(not connected to any line)"
                )
    return issues


def show_columns(lines, line_num, cs):
    if line_num < 1 or line_num > len(lines):
        print(f"Line {line_num} out of range (have {len(lines)} lines)")
        return
    line = lines[line_num - 1]
    structural = cs['vlines'] | cs['hbars'] | cs['junctions'] | cs['arrows']
    print(f"Line {line_num}: {line}")
    print("Columns:")
    for i, ch in enumerate(line):
        if ch in structural:
            print(f"  col {i+1}: '{ch}'")


# ---------------------------------------------------------------------------
# Self-test
# ---------------------------------------------------------------------------

def _selftest():
    rich = charsets('rich')
    portable = charsets('portable')

    # A clean Unicode box passes all checks in rich.
    good_box = [
        "┌──────┐",
        "│ Box  │",
        "└──┬───┘",
        "   │",
        "   v",
        "┌──┴───┐",
        "│ Next │",
        "└──────┘",
    ]
    ji, _ = check_junctions(good_box, rich)
    assert ji == [], f"clean unicode box should pass junctions, got {ji}"
    assert check_arrows(good_box, rich) == [], "arrow into box should be connected"
    assert check_unicode(good_box, rich['banned']) == [], "no banned chars in rich"

    # The SAME unicode box FAILS the portable Unicode scan (box-drawing banned).
    assert check_unicode(good_box, portable['banned']), "portable must ban unicode box-drawing"

    # A broken junction: vertical meets a bare horizontal (no junction glyph).
    bad = ["  │", "──────", "  │"]
    ji2, _ = check_junctions(bad, rich)
    assert ji2, "vertical meeting bare ─ must be flagged"

    # ASCII still works in portable.
    ascii_box = ["+----+", "| Hi |", "+----+"]
    ji3, _ = check_junctions(ascii_box, portable)
    assert ji3 == [], f"ascii box should pass in portable, got {ji3}"
    _, boxes = find_boxes(ascii_box, portable)
    assert len(boxes) == 2, f"expected 2 ascii borders, got {len(boxes)}"

    # 'v' inside a word is not treated as a structural arrow.
    word = ["Server", "------"]
    af = check_arrows(word, rich)
    assert af == [], f"'v' in 'Server' must not be a floating arrow, got {af}"

    # A sequence-diagram message line (Unicode arrowhead reply) must NOT be
    # misread as a box label with missing padding.
    seq = [
        "   │                │",
        "   │◄───────────────┤",
        "   ▼                ▼",
    ]
    bi, _ = find_boxes(seq, rich)
    assert bi == [], f"unicode message line should not flag padding, got {bi}"

    print("selftest OK")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description='ASCII / Unicode Diagram Verifier')
    parser.add_argument('--extract', '-e', metavar='HEADING',
                        help='Extract diagram under this markdown heading')
    parser.add_argument('--block', '-b', type=int, metavar='N',
                        help='Extract the Nth fenced code block (1-based)')
    parser.add_argument('--columns', '-c', type=int, metavar='LINE',
                        help='Show column positions for a specific line number')
    parser.add_argument('--profile', '-p', choices=['rich', 'portable'],
                        default='rich',
                        help='Char profile: rich (default, Unicode box-drawing) '
                             'or portable (ASCII only)')
    parser.add_argument('--quiet', '-q', action='store_true',
                        help='Only print issues, not OK summaries')
    parser.add_argument('--selftest', action='store_true',
                        help='Run internal assertions and exit')
    args = parser.parse_args()

    if args.selftest:
        _selftest()
        sys.exit(0)

    cs = charsets(args.profile)
    text = sys.stdin.read()

    if args.extract or args.block:
        text = extract_from_markdown(text, heading=args.extract, block_num=args.block)

    if not text.strip():
        print("Error: no diagram content found", file=sys.stderr)
        sys.exit(1)

    lines = text.split('\n')
    while lines and not lines[-1].strip():
        lines.pop()

    if args.columns:
        show_columns(lines, args.columns, cs)
        sys.exit(0)

    all_ok = True

    print(f"=== Step 1: Unicode Scan (profile: {args.profile}) ===")
    unicode_issues = check_unicode(lines, cs['banned'])
    if unicode_issues:
        all_ok = False
        print("FAIL: banned characters found:")
        for issue in unicode_issues:
            print(issue)
    elif not args.quiet:
        print("OK: no banned characters")

    print("\n=== Step 2: Junction Audit ===")
    junction_issues, junction_ok = check_junctions(lines, cs)
    if junction_issues:
        all_ok = False
        print(f"FAIL: {len(junction_issues)} junction mismatches ({junction_ok} OK):")
        for issue in junction_issues:
            print(issue)
    elif not args.quiet:
        print(f"OK: {junction_ok} junctions verified")

    print("\n=== Step 3: Box Consistency ===")
    box_issues, boxes = find_boxes(lines, cs)
    if box_issues:
        all_ok = False
        print(f"FAIL: {len(box_issues)} consistency issues:")
        for issue in box_issues:
            print(issue)
    elif not args.quiet:
        print(f"OK: {len(boxes)} borders found, all consistent")

    print("\n=== Step 4: Arrow Connectivity ===")
    arrow_issues = check_arrows(lines, cs)
    if arrow_issues:
        all_ok = False
        print(f"FAIL: {len(arrow_issues)} floating arrows:")
        for issue in arrow_issues:
            print(issue)
    elif not args.quiet:
        arrow_count = sum(1 for line in lines for ch in line if ch in cs['arrows'])
        print(f"OK: {arrow_count} arrows, all connected")

    print("\n=== Step 5: Final Read-Through ===")
    print("(Manual step -- read the diagram and check for visual/semantic issues)")

    print()
    if all_ok:
        print("RESULT: All automated checks PASSED")
        sys.exit(0)
    else:
        print("RESULT: Some checks FAILED -- fix issues before presenting")
        sys.exit(1)


if __name__ == '__main__':
    main()
