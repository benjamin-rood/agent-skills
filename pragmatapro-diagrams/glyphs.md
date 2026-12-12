# Special characters

Use these with `mark` or `text`. In a `.diagram` file write the escape from the middle column inside a string,
for example `["mark", 6, 28, "\U00100348"]`. Rows marked PragmataPro only show in no other font.
Junctions and dots are not listed: `diagram.py` picks them from the paths.

## Crossings without joining (PragmataPro only)

Put one on the cell where two lines cross.

| Character | In a spec | Draws |
|---|---|---|
| `􀍄` | `\U00100344` | horizontal line stays whole, vertical line breaks around it |
| `􀍅` | `\U00100345` | vertical line stays whole, horizontal line breaks around it |
| `􀍆` | `\U00100346` | `╱` stays whole, `╲` breaks |
| `􀍇` | `\U00100347` | `╲` stays whole, `╱` breaks |

## Crow's feet (PragmataPro only)

The "many" end of an entity relationship: put it on the path's cell next to the box. Horizontal lines only.

| Character | In a spec | Draws |
|---|---|---|
| `􀏡` | `\U001003E1` | for a box on the right: the line arrives from the left and fans out |
| `􀏠` | `\U001003E0` | for a box on the left: the mirror of the above |

## Struck-through lines (PragmataPro only)

A removed, blocked or counted link.

| Character | In a spec | Draws |
|---|---|---|
| `􀍈` | `\U00100348` | vertical line with a slash |
| `􀍉` | `\U00100349` | horizontal line with a slash |
| `􀍊` | `\U0010034A` | vertical double line with a slash |
| `􀍋` | `\U0010034B` | horizontal double line with a slash |

## Braces (PragmataPro only)

Group a run of columns. Mark the pieces, then run one path from each piece to the next to fill between them.

| Character | In a spec | Draws |
|---|---|---|
| `􀇀` | `\U001001C0` | left end, tip pointing up |
| `􀇁` | `\U001001C1` | middle tip, pointing up |
| `􀇂` | `\U001001C2` | right end, tip pointing up |
| `􀇃` | `\U001001C3` | left end, tip pointing down |
| `􀇄` | `\U001001C4` | middle tip, pointing down |
| `􀇅` | `\U001001C5` | right end, tip pointing down |

## Bytes in one cell (PragmataPro only)

`U+100700` plus a byte value shows its two hexadecimal digits in a single cell, for memory and packet layouts:
`chr(0x100700 + 0x3F)` shows `3F`.

## A node with no lines

`􀓯` (`\U001004EF`, PragmataPro only) is a dot on its own, the size of a junction dot, for a node nothing connects to.
It reaches no edge of its cell, so no line can end on it: end a line with `["dot", ...]`, or with `●` below for a larger
one on a horizontal line.

## Heads and end shapes (standard Unicode)

Level with box lines, and accepted by the check as the end of a line. Common code fonts lack several of these: `--portable` draws only `► ◄ ▲ ▼ ○ ● ◊`.

| Character | In a spec | Draws |
|---|---|---|
| `▶` | `\u25B6` | flow or association, pointing right |
| `◀` | `\u25C0` | pointing left |
| `▲` | `\u25B2` | pointing up |
| `▼` | `\u25BC` | pointing down |
| `▷` | `\u25B7` | inheritance, pointing right |
| `◁` | `\u25C1` | inheritance, pointing left |
| `△` | `\u25B3` | inheritance, pointing up |
| `▽` | `\u25BD` | inheritance, pointing down |
| `◆` | `\u25C6` | composition |
| `◊` | `\u25CA` | aggregation, for drawings read outside PragmataPro |
| `◇` | `\u25C7` | aggregation |
| `●` | `\u25CF` | start state |
| `◉` | `\u25C9` | end state |
| `○` | `\u25CB` | optional end |
| `×` | `\u00D7` | destroyed or refused |

## For charts and shading (any font)

- Bars, by eighths: `▁▂▃▄▅▆▇█` upwards, `▏▎▍▌▋▊▉█` rightwards.
- Shade: `░▒▓`. Quadrants: `▖▗▘▝▞▚▙▟`.
- Braille, two dots by four in a cell, for fine plots: `⣀⣤⣶⣿`.

## Curves (PragmataPro only)

| Character | Escape | Use |
|---|---|---|
| `􀊑` | `\U00100291` | S-curve from the top of the cell to the left to the bottom of the cell to the right. |
| `􀇑` | `\U001001D1` | The same, from top right to bottom left. |

Each is one cell whose ink runs across both neighbouring cells, so each of those holds nothing, or a single line running through it
with any branch pointing away from the curve (the upper one must hold the line).
Use `bend` in a spec. Both stop short of the top of the row, so the upper end needs a
line running through that cell. The font's other curve pieces are not used: the single curves (`U+1001D0`,
`U+1001D3`, `U+100290`, `U+100293`) and the short straight pieces (`U+1001D2`, `U+100292`) have a different
slope from `╱` and `╲`, so they join them with a kink.
