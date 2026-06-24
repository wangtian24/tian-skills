---
name: ascii-charts
description: Use when the user wants to visualize numeric/quantitative data as monospace text — a bar chart, horizontal bars, vertical bar histogram or distribution, gauge or progress bar, sparkline, density/heatmap row, 2D matrix heatmap, gantt or timeline, XY line or scatter plot, or an ASCII/Unicode table — or asks for "a chart in Slack/markdown", "an ASCII bar chart", "show these numbers as text", or any time you have a series, table, matrix, or set of values to render inside a code fence. For structural box-and-arrow diagrams (flowcharts, sequence, trees, ER) the sibling skill is ascii-diagrams.
---

# ascii-charts

Quantitative charts rendered as monospace text by CODE. The value→character
mapping is a deterministic transform — counting blocks, normalizing to a ramp,
packing braille dots. **Always run the script; never hand-draw a chart.** The
model miscounts blocks and misaligns columns; the scripts do not.

## Workflow

1. **SELECT** the component from the table below for the shape of the data.
2. **RUN** its script, piping the data in on STDIN.
3. **PASTE** the stdout inside a ``` code fence. (Slack/markdown only render
   monospace inside a fence — outside one the alignment collapses.)

The skill's base directory is shown when the skill loads. Invoke as:

```
python3 <skill_base_dir>/scripts/bars.py
```

## Quick reference

| Chart | Script | Use when | Example |
|---|---|---|---|
| Horizontal bars | `bars.py` | compare a handful of labeled magnitudes | `printf "West 142\nEast 89\n" \| python3 …/bars.py` |
| Gauge / progress | `bars.py --gauge` | one value vs a max (%, capacity, KPI) | `echo "73 100" \| python3 …/bars.py --gauge` |
| Vertical histogram | `hist.py` | distribution / time-series columns | `printf "Jan 12\nFeb 19\n" \| python3 …/hist.py` |
| Auto-binned dist. | `hist.py --bins N` | raw samples → frequency bins | `echo "1 2 2 3 …" \| python3 …/hist.py --bins 6` |
| Sparkline | `spark.py` | inline trend, one line | `echo "3 5 8 6 9" \| python3 …/spark.py` |
| Density row | `spark.py --heatmap` | intensity strip, one line | `echo "1 4 9 2" \| python3 …/spark.py --heatmap` |
| XY plot | `plot.py` | line/scatter of points (hi-res braille) | `printf "0 0\n1 5\n" \| python3 …/plot.py` |
| Matrix heatmap | `heatmap.py` | 2D grid of values | `printf "1,4,9\n3,7,1\n" \| python3 …/heatmap.py` |
| Gantt / timeline | `timeline.py` | tasks with start/end | `printf "Build 2 7\n" \| python3 …/timeline.py` |
| Table | `table.py` | rows × columns, aligned | `printf "A,B\n1,2\n" \| python3 …/table.py` |

See `REFERENCE.md` for a worked example and rendered output of each.

## Profiles

`--profile rich` (default) uses Unicode block/box characters — the sharp look.
`--profile portable` uses pure ASCII (`# = - + |`) for plaintext destinations,
old renderers, or fonts without box-drawing glyphs.

## Conventions (all scripts)

- Python 3, stdlib only. Data on STDIN. Output is plain text for a code fence.
- `--selftest` runs assert-based tests of the value→char math (prints
  `selftest OK`); run it if you change a script.
- Input formats per script are in their docstring (`python3 …/<script>.py -h`).
