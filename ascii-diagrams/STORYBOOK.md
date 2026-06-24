# STORYBOOK — composable building blocks (rich / Unicode profile)

These are **verified parts**, not a closed catalog. Reuse a primitive's exact glyphs and a layout's
exact skeleton, relabel with the user's text, then **compose freely** into whatever the diagram
needs — including structures not shown here. Every block below passes `verify.py --profile rich`.
For pure-ASCII (`portable`) whole-diagram templates, see `REFERENCE.md`.

Rules that keep these aligned when you relabel: keep related boxes the same width, ≥1 space padding
inside, ≥2 spaces between side-by-side boxes, and every `│` entering a horizontal line meets a
junction glyph (`┬ ┴ ├ ┤ ┼`) at that exact column.

---

## Primitives

### Box — anything with a name

```
┌───────┐
│ Label │
└───────┘
```

### Rounded box — softer node, often a start/end

```
╭───────╮
│ Label │
╰───────╯
```

### Card — titled box with a body section

```
┌─────────────┐
│ Title       │
├─────────────┤
│ body line 1 │
│ body line 2 │
└─────────────┘
```

### Database — sectioned store

```
╭──────────╮
│ Database │
├──────────┤
│ users    │
│ orders   │
╰──────────╯
```

### Queue — segmented FIFO

```
┌───┬───┬───┬───┐
│   │ 3 │ 2 │ 1 │
└───┴───┴───┴───┘
```

### Document — folded corner

```
┌────────╮
│ Doc    │
│        │
└────────┘
```

### Window — app / browser pane

```
┌─────────────┐
│ o o o       │
├─────────────┤
│   content   │
└─────────────┘
```

### Actor — person (decorative; `/ \` read as limbs)

```
 O
/│\
/ \
```

---

## Layout patterns

### Horizontal flow — left-to-right sequence

```
┌───┐    ┌───┐    ┌───┐
│ A │───►│ B │───►│ C │
└───┘    └───┘    └───┘
```

### Vertical pipeline — top-to-bottom stages

```
┌───────┐
│ Input │
└───┬───┘
    │
    ▼
┌───────┐
│ Parse │
└───┬───┘
    │
    ▼
┌───────┐
│ Embed │
└───────┘
```

### Fan-out — one source to many

```
        ┌─────┐
        │ Src │
        └──┬──┘
     ┌─────┼─────┐
     ▼     ▼     ▼
   ┌───┐ ┌───┐ ┌───┐
   │ A │ │ B │ │ C │
   └───┘ └───┘ └───┘
```

### Fan-in — many to one

```
   ┌───┐ ┌───┐ ┌───┐
   │ A │ │ B │ │ C │
   └─┬─┘ └─┬─┘ └─┬─┘
     └─────┼─────┘
           │
           ▼
        ┌─────┐
        │ End │
        └─────┘
```

### Tree — hierarchy (file-tree style)

```
root
├── child-a
│   ├── leaf-1
│   └── leaf-2
├── child-b
└── child-c
    └── leaf-3
```

### Sequence — lifelines exchanging messages

```
Client          Server
   │               │
   │  request      │
   ├──────────────►│
   │               │
   │  response     │
   │◄──────────────┤
   ▼               ▼
```

---

## Composing

These parts combine. A three-tier web architecture is a **vertical pipeline** of **cards**; a RAG
pipeline is a **horizontal flow** where one node is a **database**; an agent loop is a **fan-out**
to tools that **fan-in** to a reducer. When nothing fits, invent the structure — keep the layout
rules, draw with the rich character set, and run `verify.py` before presenting.
