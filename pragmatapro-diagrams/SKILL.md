---
name: pragmatapro-diagrams
description: >
  Draw diagrams in plain text with the PragmataPro font's line characters:
  boxes, sequence, class, entity-relationship, tree, flow and metro-map
  diagrams, with diagonals, junctions in any of eight directions, dots, hops
  and crow's feet, and a check that finds every broken line. Use when asked to
  draw, redraw or repair a text or ASCII diagram, in Markdown, documentation or
  code comments. Triggers: diagram, ASCII art, box drawing, sequence diagram,
  ER diagram, class diagram, tree, flowchart, "draw this in text",
  PragmataPro.
---

# Plaintext diagrams in PragmataPro

PragmataPro draws a line in any of the eight directions out of one character
cell, for every combination of them, with or without a dot. `diagram.py` picks
the characters: you say where the lines run, never which character goes where.
Do not hand-type box characters for anything with more than two boxes, because
a single wrong cell breaks the picture and is easy to miss.

## First decide where it will be read

Characters from U+100000 up exist **only in PragmataPro**. A terminal set to
another font may borrow them from it when it is installed (foot does);
elsewhere, including GitHub and GitLab web pages, they are empty boxes.

- **Read in an editor or preview set to PragmataPro**: draw with everything.
- **Read anywhere else, or unsure**: add `--portable`. It draws only the line
  and head characters that common code fonts carry: square corners, solid and
  double lines, `► ◄ ▲ ▼ ○ ● ◊`. It names the first cell that needs anything
  else, which includes diagonals, dots, dashed and heavy lines, `▶ ◀` and the
  class-diagram heads `▷ ◁ △ ▽ ◆ ◇`: there, label the relation in words. On
  web pages such as GitHub the line height cannot be set, so vertical lines may
  show thin gaps.

## Workflow

1. Write the diagram as a list of operations in a `.diagram` file.
2. `python3 -I <skill folder>/diagram.py render NAME.diagram --png NAME.png`
3. Fix whatever it reports. A spec it cannot draw is refused with the
   operation and the reason. Otherwise it lists every stroke that nothing meets:
   the row, the column, the character and the direction.
4. **Look at the picture.** The check proves the lines connect; it cannot tell
   you that a label is in the wrong place or that the layout reads badly.
5. Put the printed text in a fenced block marked `text`. Keep the `.diagram`
   file if the drawing will be changed again.

To check a drawing that already exists: `diagram.py check FILE`. In Markdown it
reads the fenced blocks and reports the file's own line numbers. A stroke may
stop one space short of a label, or directly against it from above or below, so
`tree` output passes. A legend that shows a line on its own is reported, since
it has two open ends.

## Operations

Rows and columns count from 0. The file is a Python literal: comments are
allowed and nothing is executed.

| Operation | Draws |
|---|---|
| `["box", row, col, height, width, [lines], options]` | A box with text inside. Height and width **include the borders**: four lines of text need height 6. Options: `"corner": "square"`, `"look": "heavy"` or `"double"` or `"dash"`, `"pad": 2`. |
| `["path", [(row, col), ...], look]` | A line through those points. Each step is straight or exactly diagonal. `look` is optional. |
| `["text", row, col, "label"]` | A label. |
| `["mark", row, col, char]` | An arrow head, hop, crow's foot or other character on a cell. |
| `["dot", (row, col), ...]` | A dot on a line or on its end. |
| `["bend", row, upper_col, lower_col]` | An S-shaped curve that moves a line two columns sideways within one row (commit graphs, lane changes). See below. |

Every right-angle turn is drawn rounded (`╭ ╮ ╰ ╯`), on boxes and paths alike; only a box asked to be
square, a heavy or double line and `--portable` give square corners.

Where paths share a cell their directions are joined, so a junction needs
nothing special: run one path into another.

**Curves.** A line must run on through `upper_col` of the bend's row. The curve
ends in `lower_col` and needs something in the row below: the line that leaves,
a dot or a head, or a lane already running there that it merges into. It cannot
join a double line. The font's curve stops
a little short of the top of its row, so it looks whole only where a line
already runs there; anywhere else it is refused, and you use a right angle. In a
newest-first commit graph this means curves for merges and corners for the
start of a branch:

```python
["path", [(0, 0), (6, 0)]],            # main runs on
["bend", 1, 0, 2],                     # a branch leaves it, two columns right
["path", [(2, 2), (4, 2), (4, 0)]],    # the branch, back to main with a corner
["dot", (0, 0), (2, 2), (6, 0)],
```

**Attaching a line to a box** (here the boxes' borders are columns 6 and 14):

```python
["box", 0, 0, 3, 7], ["box", 0, 14, 3, 7],
["path", [(1, 6), (1, 14)]],                          # plain: end on both borders
# with a head: end on the cell before the border, and put the head there
["path", [(1, 6), (1, 13)]], ["mark", 1, 13, "▶"],
```

A path must not end in the open: end it on a border, a head or a dot, or next
to a label (one space short of it sideways, or against it from above or below).
One that stops a cell short of a box is refused.

A light line leaving a heavy or double border gets the mixed junction character.
Attach it with a straight step to a straight part of the border: there are no
characters joining a diagonal to a heavy or double line, and only some join
light to double.

`examples/sample.diagram` shows a sequence diagram, a tree, a metro map, stars,
polygons and hops. `examples/entities.diagram` shows crow's feet, heavy and
double borders and a struck-through line. Each has its drawing beside it.

## Layout

- A cell is about twice as tall as it is wide. A diagonal moves one row for
  each column, so it is steep: allow as many columns as rows.
- Draw the lines first, then put labels in the space beside them. A label on a
  line cell is refused. The one exception is a title with a space at each end
  inside a horizontal line: `["text", 0, 2, " Title "]` gives `╭─ Title ─╮`.
- Heavy, double and dashed lines run straight only.
- Put arrow heads on the last cell of a path, next to what it points at:
  `▶ ◀ ▲ ▼` association or flow, `▷ ◁` inheritance, `◆` composition,
  `◇` aggregation. These sit level with box lines.
- Do not use the font's `->` style ligature pieces as line ends. They are drawn
  a step lower than box lines and do not join.
- Every other special character, with what it draws, is in `glyphs.md`.

## Where it is shown

The lines join only when rows touch. Box characters are about 1.1 times the font
size tall, so a line height above that leaves gaps: set the code block's line
height to 1.1 or less. In VS Code that means the editor's line height for
plaintext, and for the Markdown preview a style that gives code blocks
PragmataPro and that line height.

In the foot terminal the two S-shaped curves that `bend` draws lose their left
half, so they look broken there, and ligatures are not joined. Read a graph with
curves in an editor or preview, or draw it with corners.

## Requirements

Python 3. Pictures need `hb-view` (HarfBuzz), `fc-match` and PragmataPro, a
commercial font that is not part of this skill. Tests:
`python3 -m unittest` in this folder.
