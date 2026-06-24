# ascii-charts — chart storybook

One section per chart type: when to reach for it, the command, and the real
rendered output. `…` below stands for the skill base dir (`scripts/` lives there).
All examples use the default `--profile rich` unless noted.

---

## bars.py — horizontal bars

Use when comparing a handful of labeled magnitudes. STDIN: `LABEL  VALUE` per
line (value = last token). vmax is the largest value; bars use fractional
eighth-blocks.

```
printf "West 142\nEast 89\nNorth 211\nSouth 47\n" | python3 …/bars.py
```

```
West  ████████████████▏ 142
East  ██████████▏ 89
North ████████████████████████ 211
South █████▍ 47
```

Portable (`--profile portable`):

```
West  ################ 142
East  ########## 89
North ######################## 211
```

---

## bars.py --gauge — gauge / progress bar

Use for one value against a max (percent complete, capacity, a KPI vs target).
STDIN: `VALUE [MAX]` (MAX default 100).

```
echo "73 100" | python3 …/bars.py --gauge
```

```
[█████████░░░] 73%
```

---

## hist.py — vertical histogram / distribution

Use for a distribution or a small time series shown as columns. Default mode:
`LABEL VALUE` per line (pre-binned).

```
printf "Jan 12\nFeb 19\nMar 8\nApr 23\nMay 17\n" | python3 …/hist.py
```

```
             █     
     ▅       █     
     █       █   ▇ 
 ▁   █       █   █ 
 █   █       █   █ 
 █   █   ▆   █   █ 
 █   █   █   █   █ 
 █   █   █   █   █ 
---+---+---+---+---
Jan Feb Mar Apr May
```

`--bins N`: feed raw numbers and let it bin into N equal-width bins (heights =
counts).

```
echo "1 2 2 3 3 3 4 4 4 4 5 5 5 6 6 7" | python3 …/hist.py --bins 6
```

```
      █    
      █    
    █ █ █ █
    █ █ █ █
  █ █ █ █ █
  █ █ █ █ █
█ █ █ █ █ █
█ █ █ █ █ █
-+-+-+-+-+-
1 2 3 4 5 6
```

---

## spark.py — inline sparkline

Use for a compact trend on one line (great inside prose or a table cell).
STDIN/args: numbers split on whitespace, commas, or newlines.

```
echo "3 5 8 6 9 12 7 4 2 11 15 10" | python3 …/spark.py
```

```
▂▃▄▃▅▆▄▂▁▆█▅
```

`--heatmap`: a density strip instead of a height ramp.

```
echo "1 4 9 2 7 12 3" | python3 …/spark.py --heatmap
```

```
 ░▓ ▒█░
```

Portable sparkline (`'_.-=+*#'`):

```
echo "3 5 8 6 9 12 7 4 2 11" | python3 …/spark.py --profile portable
```

```
.-+-+#=._*
```

---

## plot.py — XY line / scatter (braille dot-grid)

Use for a line or scatter of points at high resolution — each character cell
packs 2×4 braille dots. STDIN: `X Y` per line, or a single line of Y values
(X = index). Default connects points (`--line`); `--scatter` plots points only.

```
python3 -c "import math;[print(i,round(math.sin(i/6)*10,2)) for i in range(40)]" | python3 …/plot.py
```

```
⠀⠀⠀⠀⡠⠔⠉⠉⠉⠢⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⢀⠔⠁⠀⠀⠀⠀⠀⠈⢢⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⢠⠊⠀⠀⠀⠀⠀⠀⠀⠀⠀⠱⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⡠⠃⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠑⡄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⠎
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠘⢄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢠⠃⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⢆⠀⠀⠀⠀⠀⠀⠀⠀⠀⡰⠁⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠱⡀⠀⠀⠀⠀⠀⢀⠎⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠢⢄⣀⡠⠔⠁⠀⠀⠀⠀⠀
x:[0, 39]  y:[-9.99, 9.97]
```

Portable (coarse `*`/`.` grid):

```
printf "0 0\n1 5\n2 3\n3 8\n4 6\n" | python3 …/plot.py --scatter --profile portable
```

```
......................*.......
..............................
.............................*
.......*......................
..............*...............
..............................
..............................
*.............................
x:[0, 4]  y:[0, 8]
```

---

## heatmap.py — 2D matrix heatmap

Use for a grid of values shaded by a single global scale. STDIN: rows of
numbers (whitespace or comma separated). `--row-labels` takes the first token
of each line as a label; `--col-labels` takes the first line as headers.

```
printf "Mon,1,4,9,2\nTue,3,7,1,5\nWed,8,2,6,4\n" | python3 …/heatmap.py --row-labels
```

```
Mon ░░▒▒██░░
Tue ▒▒▓▓░░▓▓
Wed ██░░▓▓▒▒
```

Each cell is the shade char repeated `--cell-width` (default 2) so it reads as
a block.

---

## timeline.py — gantt / timeline

Use for tasks spanning a numeric axis (day indices, weeks). STDIN:
`LABEL START END`.

```
printf "Design 0 3\nBuild 2 7\nTest 6 9\nShip 9 10\n" | python3 …/timeline.py
```

```
       |0.....................................10
Design |████████████
Build  |        ███████████████████
Test   |                       ████████████
Ship   |                                   ████
```

---

## table.py — auto-sized box-grid table

Use for rows × columns with aligned cells. STDIN: comma-separated rows, first
row = header. Columns whose data is all-numeric are right-aligned.

```
printf "Region,Count,Pct\nWest,142,38.1\nEast,89,23.9\nNorth,211,56.6\n" | python3 …/table.py
```

```
┌────────┬───────┬──────┐
│ Region │ Count │  Pct │
├────────┼───────┼──────┤
│ West   │   142 │ 38.1 │
│ East   │    89 │ 23.9 │
│ North  │   211 │ 56.6 │
└────────┴───────┴──────┘
```

Portable (`--profile portable`):

```
+-------+-------+
| Stage | Count |
+-------+-------+
| Lead  |   210 |
| Won   |    34 |
+-------+-------+
```
