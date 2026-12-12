#!/usr/bin/env python3
"""Draw and check plaintext diagrams in PragmataPro.

    diagram.py render SPEC [--portable] [--png OUT.png]   draw a spec, check the result, print it
    diagram.py check FILE                                 check an existing drawing
    diagram.py png FILE OUT.png                           picture of a drawing, in PragmataPro

FILE is a text or Markdown file; in Markdown the fenced code blocks are read. SPEC is a list of operations
written as a Python literal (comments allowed, nothing is executed); rows and columns count from 0:

    ["box", row, col, height, width, ["line", "line"], {"corner": "square", "look": "heavy", "pad": 2}]
    ["path", [(row, col), (row, col), ...]]        runs through cells: straight or exactly diagonal
    ["path", [...], "dash"]                        or "heavy", "double" (straight runs only)
    ["text", row, col, "label"]
    ["mark", row, col, "▶"]                        an arrow head, hop or other character on a cell
    ["dot", (row, col), ...]                       put a dot on a line or line end
    ["bend", row, upper_col, lower_col]            an S-shaped curve, two columns sideways in one row

The list of lines, the lines of a box and the options are optional. --portable draws only with the line and
head characters of IBM code page 437, which common code fonts carry, and names the first cell that needs more.

The property checked on the finished text: every stroke ends where another stroke ends, or at an arrow head or
other end shape on the side it points from, or at a label (one space short of it sideways, against it vertically). A spec must also not leave a path
end open by accident: end it on a border, a head, a dot or a label.
"""
import argparse
import ast
import inspect
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata

HERE = pathlib.Path(__file__).resolve().parent
ORDER = "n ne e se s sw w nw".split()
STEP = {"n": (-1, 0), "ne": (-1, 1), "e": (0, 1), "se": (1, 1),
        "s": (1, 0), "sw": (1, -1), "w": (0, -1), "nw": (-1, -1)}
NAME = {v: k for k, v in STEP.items()}
OPPOSITE = {d: NAME[(-r, -c)] for d, (r, c) in STEP.items()}
PRIVATE = 0x100000  # from here up the characters are PragmataPro's own


def key(directions):
    return " ".join(d for d in ORDER if d in directions)


def load_junctions():
    """{"n e": [characters]} and {"dot n e": [characters]}; the first character is the usual one."""
    table = {}
    for line in (HERE / "junctions.tsv").read_text(encoding="utf-8").splitlines():
        directions, codes = line.split("\t")
        table[directions] = [chr(int(c, 16)) for c in codes.split()]
    return table


def box_drawing():
    """Every Unicode box drawing character, read from its name: its directions, and the weight of each stroke,
    so that a heavy border met by a light line has a character of its own."""
    ports, weighted = {}, {}
    words_to_directions = {"UP": "n", "DOWN": "s", "LEFT": "w", "RIGHT": "e",
                           "VERTICAL": "n s", "HORIZONTAL": "e w"}
    weights = {"LIGHT": "light", "SINGLE": "light", "HEAVY": "heavy", "DOUBLE": "double"}
    for code in range(0x2500, 0x2580):
        name = unicodedata.name(chr(code))[len("BOX DRAWINGS "):]
        strokes, weight = {}, None
        for part in name.split(" AND "):  # "HEAVY DOWN AND RIGHT" or "DOWN HEAVY AND LEFT LIGHT"
            words = part.split()
            weight = next((weights[w] for w in words if w in weights), weight)
            strokes.update({d: weight for w in words for d in words_to_directions.get(w, "").split()})
        if strokes:
            ports[chr(code)] = set(strokes)
            if not {"DASH", "ARC"} & set(name.split()):
                weighted.setdefault(frozenset(strokes.items()), chr(code))
    return ports, weighted


JUNCTIONS = load_junctions()
PORTS, WEIGHTED = box_drawing()
for _directions, _chars in JUNCTIONS.items():
    for _ch in _chars:
        PORTS[_ch] = set(_directions.split()) - {"dot"}
# vertical and horizontal brace pieces, and struck-through double lines
for _code, _directions in {0x1001C0: "e", 0x1001C1: "e w", 0x1001C2: "w", 0x1001C3: "e", 0x1001C4: "e w",
                           0x1001C5: "w", 0x10034A: "n s", 0x10034B: "e w"}.items():
    PORTS[chr(_code)] = set(_directions.split())
# A head accepts a line from the side it points away from; an end shape accepts one from any side.
HEADS = {ch: tail for tail, chars in {"w": "▶▷▸►→⇒", "e": "◀◁◂◄←⇐", "s": "▲△▴↑⇑", "n": "▼▽▾↓⇓"}.items()
         for ch in chars}
SHAPES = set("◆◇◊◈●○◉◎■□▪▫×✗")
# a dot that reaches no edge of its cell: unlike a label, it shows a gap wherever a line stops against it
LONE_DOT = chr(0x1004EF)
PORTABLE = set(bytes(range(0xB0, 0xE0)).decode("cp437")) | set("►◄▲▼○●◊←↑→↓↔↕■▀▄█")
# S-shaped curves: a one-cell character whose ink runs from the top of one neighbour to the bottom of the other.
# Each maps to (column offset of its upper end, of its lower end). The ink stops short of the row's top, so the
# upper end joins only where a line runs on through that neighbour in the same row.
BENDS = {chr(0x100291): (-1, 1), chr(0x1001D1): (1, -1)}
# a curve ends between the two rails of a double line, so it joins none
DOUBLE_VERTICAL = {ch for strokes, ch in WEIGHTED.items() if {("n", "double"), ("s", "double")} & strokes}
DOUBLE_VERTICAL |= {chr(0x10034A)}


def carries(strokes, offset):
    """Can a curve join a cell with these strokes, `offset` columns from its own: a line runs through it, and
    nothing in the cell points at the curve."""
    toward = "e" if offset < 0 else "w"
    return {"n", "s"} <= set(strokes) and not any(toward in d for d in strokes)
LIMIT = 1000  # rows and columns: far past any real diagram, well short of exhausting memory
# crow's feet (entity-relationship "many"): the two diagonal prongs may stop against the box
OPEN_PRONGS = {chr(0x1003E0): {"sw", "nw"}, chr(0x1003E1): {"ne", "se"}}


def cells_of(line):
    """A line of text as one entry per display column: wide characters take two, combining marks none."""
    out = []
    for ch in line.expandtabs():
        if not unicodedata.combining(ch):
            out.extend(ch * (2 if unicodedata.east_asian_width(ch) in "WF" else 1))
    return out


def problems(text, unit="row", first=0):
    """Every stroke in the drawing that nothing meets, as readable sentences."""
    grid = [cells_of(line) for line in text.split("\n")]

    def at(r, c):
        return grid[r][c] if 0 <= r < len(grid) and 0 <= c < len(grid[r]) else " "

    def point(r, c, d):  # where the stroke ends, in half cells: edge midpoints and corners are shared
        return 2 * r + 1 + STEP[d][0], 2 * c + 1 + STEP[d][1]

    drawn = {}  # point -> the cells that draw into it
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            for d in PORTS.get(ch, ()):
                drawn.setdefault(point(r, c, d), set()).add((r, c))
            if ch in BENDS:
                # only the lower end: the upper one stops short of the row's top, so it meets nothing from above
                drawn.setdefault(point(r, c + BENDS[ch][1], "s"), set()).add((r, c))

    def is_label(ch):
        return ch not in (" ", LONE_DOT) and ch not in PORTS and ch not in HEADS and ch not in BENDS

    def arrives_from(r, c, side):  # does a stroke reach the cell at (r, c) from that side?
        half = [d for d in ORDER if side in d]
        return any(drawn.get(point(r, c, d), set()) - {(r, c)} for d in half)

    found = []
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch in BENDS:
                up, down = BENDS[ch]

                def joins(cell, offset):
                    return cell not in DOUBLE_VERTICAL and carries(PORTS.get(cell, ()), offset)

                here = f"{unit} {r + first} column {c}: the curve {ch!r}"
                if not joins(at(r, c + up), up):
                    found.append(f"{here} stops short of the top of its row, so a single line must run on through "
                                 f"column {c + up} of the same row")
                if at(r, c + down) != " " and not joins(at(r, c + down), down):
                    found.append(f"{here} runs over column {c + down}, which holds {at(r, c + down)!r}; leave it "
                                 f"empty or run a single line through it")
                below = at(r + 1, c + down)
                if not ("n" in PORTS.get(below, ()) and below not in DOUBLE_VERTICAL or below in SHAPES
                        or HEADS.get(below) == "n"
                        or is_label(below) and "n" not in PORTS.get(at(r + 2, c + down), ())):
                    found.append(f"{here} ends at the bottom of column {c + down}, but nothing meets it; "
                                 f"{unit} {r + 1 + first} holds {below!r} there")
            for d in sorted(PORTS.get(ch, set()) - OPEN_PRONGS.get(ch, set()), key=ORDER.index):
                if drawn[point(r, c, d)] - {(r, c)}:
                    continue
                dr, dc = STEP[d]
                r2, c2 = r + dr, c + dc
                other = at(r2, c2)
                if other in SHAPES:
                    continue
                if other in HEADS:
                    tail, side = HEADS[other], OPPOSITE[d]  # side of the head's cell this stroke arrives from
                    if tail in side or (side == OPPOSITE[tail] and arrives_from(r2, c2, tail)):
                        continue
                if other == " " and is_label(at(r + 2 * dr, c + 2 * dc)):
                    continue
                # a vertical stroke may stop against a label, unless the line carries on past it
                if dc == 0 and is_label(other) and OPPOSITE[d] not in PORTS.get(at(r + 2 * dr, c), ()):
                    continue
                found.append(f"{unit} {r + first} column {c}: {ch!r} draws {d}, but nothing meets it; "
                             f"{unit} {r2 + first} column {c2} holds {other!r}")
    return found


def run_between(a, b):
    (r, c), (r2, c2) = a, b
    dr, dc = (r2 > r) - (r2 < r), (c2 > c) - (c2 < c)
    if dr and dc and abs(r2 - r) != abs(c2 - c):
        raise ValueError(f"path {a} to {b} is neither straight nor exactly diagonal")
    cells = [(r, c)]
    while cells[-1] != (r2, c2):
        cells.append((cells[-1][0] + dr, cells[-1][1] + dc))
    return cells


def plain(value):
    """A label as it will sit in the grid: one character per cell, or an error."""
    if not isinstance(value, str):
        raise ValueError(f"{value!r} is not text")
    value = unicodedata.normalize("NFC", value)
    for ch in value:
        if unicodedata.category(ch) in ("Cc", "Cf", "Cs", "Zl", "Zp"):
            raise ValueError(f"{value!r} holds a tab, newline or other control character")
        if unicodedata.combining(ch) or unicodedata.east_asian_width(ch) in "WF":
            raise ValueError(f"{value!r} holds {ch!r}, which is not exactly one cell wide")
    return value


def number(value, least=0):
    if type(value) is not int or not least <= value <= LIMIT:
        raise ValueError(f"{value!r} is not a whole number from {least} to {LIMIT}")
    return value


def point_of(value):
    if not isinstance(value, (tuple, list)) or len(value) != 2:
        raise ValueError(f"{value!r} is not a (row, column) pair")
    return number(value[0]), number(value[1])


def path_look(look, cells=()):
    if look not in (None, "dash", "heavy", "double"):
        raise ValueError(f"unknown look {look!r}: use dash, heavy or double")
    if look and any(a[0] != b[0] and a[1] != b[1] for a, b in zip(cells, cells[1:])):
        raise ValueError(f"there are no {look} diagonal characters")
    return look


def draw(spec, portable=False):
    if not isinstance(spec, (list, tuple)) or not spec:
        raise ValueError("a spec is a list of operations, and this is not one or is empty")
    ports, dots, written = {}, set(), {}  # ports: cell -> {direction: look of that stroke}
    labels = []  # (row, column, text), checked against the lines once every line is drawn
    bends = []  # (row, upper column, lower column), placed once every line is drawn

    def path(points, look=None):
        for a, b in zip(points, points[1:]):
            cells = run_between(a, b)
            path_look(look, cells)
            for p, q in zip(cells, cells[1:]):
                d = NAME[(q[0] - p[0], q[1] - p[1])]
                for cell, direction in ((p, d), (q, OPPOSITE[d])):
                    strokes = ports.setdefault(cell, {})
                    strokes[direction] = strokes.get(direction) or look

    def write(r, c, s):
        for i, ch in enumerate(plain(s)):
            old = written.get((r, c + i), " ")
            if ch != " " and old not in (" ", ch):
                raise ValueError(f"two labels overlap at row {r} column {c + i}: {old!r} and {ch!r}")
            if ch != " " or old == " ":
                written[r, c + i] = ch

    def box(r, c, height, width, lines=(), opts=None):
        r, c, height, width = number(r), number(c), number(height, 2), number(width, 2)
        opts = {} if opts is None else opts
        if not isinstance(lines, (list, tuple)) or not isinstance(opts, dict):
            raise ValueError("after the size come a list of text lines and then a dictionary of options")
        unknown = set(opts) - {"corner", "look", "pad"}
        if unknown or opts.get("corner", "round") not in ("round", "square"):
            raise ValueError(f"unknown box option in {opts!r}")
        look, pad = path_look(opts.get("look")), number(opts.get("pad", 2), 1)
        bottom, right = r + height - 1, c + width - 1
        if len(lines) > height - 2:
            raise ValueError(f"box at row {r} column {c}: {len(lines)} lines of text need a height of "
                             f"{len(lines) + 2}, borders included, not {height}")
        for i, s in enumerate(lines):
            if pad + len(plain(s)) > width - 1:
                raise ValueError(f"box at row {r} column {c}: {s!r} needs a width of "
                                 f"{pad + len(plain(s)) + 1}, borders included, not {width}")
        if not look and opts.get("corner") == "square":
            look = "square"
        for a, b in (((r, c), (r, right)), ((r, right), (bottom, right)),
                     ((bottom, right), (bottom, c)), ((bottom, c), (r, c))):
            cells = run_between(a, b)
            for p, q in zip(cells, cells[1:]):
                d = NAME[(q[0] - p[0], q[1] - p[1])]
                for cell, direction in ((p, d), (q, OPPOSITE[d])):
                    strokes = ports.setdefault(cell, {})
                    strokes[direction] = strokes.get(direction) or look
        for i, s in enumerate(lines):
            write(r + 1 + i, c + pad, s)
            labels.append((r + 1 + i, c + pad, plain(s)))

    def path_op(points, look=None):
        if not isinstance(points, (list, tuple)) or len(points) < 2:
            raise ValueError("a path needs a list of at least two points")
        path([point_of(p) for p in points], path_look(look))

    def text(r, c, s):
        write(number(r), number(c), s)
        labels.append((r, c, plain(s)))

    def mark(r, c, ch):
        if len(plain(ch)) != 1:
            raise ValueError(f"a mark is one character, not {ch!r}")
        write(number(r), number(c), ch)

    def dot(*at):
        dots.update(point_of(p) for p in at)

    def bend(r, upper, lower):
        r, upper, lower = number(r), number(upper), number(lower)
        if abs(lower - upper) != 2:
            raise ValueError(f"a bend moves a line exactly two columns, not from {upper} to {lower}; for a wider "
                             f"move use a path with corners")
        bends.append((r, upper, lower))

    operations = {"box": box, "path": path_op, "text": text, "mark": mark, "dot": dot, "bend": bend}
    for n, operation in enumerate(spec, 1):
        try:
            if not isinstance(operation, (list, tuple)) or not operation or operation[0] not in operations:
                raise ValueError("unknown operation: use box, path, text, mark, dot or bend")
            function = operations[operation[0]]
            try:
                inspect.signature(function).bind(*operation[1:])
            except TypeError:
                raise ValueError(f"wrong number of arguments for {operation[0]}") from None
            function(*operation[1:])
        except (TypeError, ValueError) as e:
            raise ValueError(f"operation {n}, {operation!r}: {e}") from None

    def blank(cell):
        return written.get(cell, " ") == " "

    # every line a curve feeds is added before any curve is judged, so the order of the operations cannot matter
    for r, upper, lower in bends:
        below = (r + 1, lower)
        if below not in ports and blank(below) and below not in dots:
            raise ValueError(f"the bend at row {r} from column {upper} to {lower} leads nowhere: start a line, "
                             f"a dot or a head at row {r + 1} column {lower}")
    for r, upper, lower in bends:
        if blank((r + 1, lower)):
            strokes = ports.setdefault((r + 1, lower), {})
            strokes.setdefault("n", strokes.get("s"))
    for r, upper, lower in bends:
        mid, where = (upper + lower) // 2, f"the bend at row {r} from column {upper} to {lower}"
        if (r, mid) in ports or not blank((r, mid)):
            raise ValueError(f"{where} needs column {mid} of that row to itself")
        for cell in ((r, upper), (r, lower), (r + 1, lower)):
            if "double" in (ports.get(cell, {}).get("n"), ports.get(cell, {}).get("s")):
                raise ValueError(f"{where}: a bend cannot join a double line (row {cell[0]} column {cell[1]})")
        if not carries(ports.get((r, upper), ()), upper - mid):
            raise ValueError(f"{where}: a line must run on through row {r} column {upper}, with nothing there "
                             f"pointing at the curve, because the curve stops short of the top of its row; use "
                             f"right angles where a line ends there")
        if not blank((r, lower)) or ((r, lower) in ports and not carries(ports[r, lower], lower - mid)):
            raise ValueError(f"{where}: row {r} column {lower} must be empty or a line running straight through; "
                             f"start the line below at row {r + 1}")
        written[r, mid] = next(ch for ch, ends in BENDS.items() if mid + ends[0] == upper)

    for r, c, s in labels:
        padded = s.startswith(" ") and s.endswith(" ")
        for i, ch in enumerate(s):
            strokes = ports.get((r, c + i))
            if strokes and not (padded and set(strokes) == {"e", "w"}):
                raise ValueError(f"the label {s!r} sits on a line at row {r} column {c + i}; only a label with "
                                 f"a space at each end may interrupt a horizontal line")

    if dots - set(ports):
        raise ValueError(f"a dot is on no line, at {sorted(dots - set(ports))}")

    def labelled(cell, direction):  # is there a label just past this end of a path?
        dr, dc = STEP[direction]
        next_cell = (cell[0] + dr, cell[1] + dc)
        if next_cell in ports:
            return False
        if written.get(next_cell, " ") != " ":
            return dc == 0  # sideways a label needs a space before it, in every mode
        return written.get((cell[0] + 2 * dr, cell[1] + 2 * dc), " ") != " "

    for cell, strokes in sorted(ports.items()):
        if len(strokes) == 1 and cell not in dots and cell not in written:
            (direction,) = strokes
            if not labelled(cell, OPPOSITE[direction]):
                raise ValueError(f"a path ends in the open at row {cell[0]} column {cell[1]}: end it on a "
                                 f"border, an arrow head or a dot, or next to a label (one space short of it "
                                 f"sideways)")

    def glyph(cell):
        if cell in written:
            return written[cell]
        if cell not in ports:
            return " "
        strokes, directions = ports[cell], key(ports[cell])
        looks = set(strokes.values())
        dotted = cell in dots
        where = f"row {cell[0]} column {cell[1]}"
        if looks & {"heavy", "double"}:
            weights = {d: v if v in ("heavy", "double") else "light" for d, v in strokes.items()}
            exact = WEIGHTED.get(frozenset(weights.items()))
            if dotted:
                raise ValueError(f"{where}: there are no dotted heavy or double characters")
            if not exact and len(strokes) == 1 and directions in ("n", "e", "s", "w"):
                exact = WEIGHTED[frozenset((d, "double") for d in ("ns" if directions in "ns" else "ew"))]
            if not exact:
                raise ValueError(f"{where}: no character joins these heavy, double or light strokes "
                                 f"({directions}); attach the line to a "
                                 f"straight part of the border with a straight step")
            return exact
        if not dotted and "dash" in looks and directions in ("n s", "e w"):
            return "╎" if directions == "n s" else "╌"
        if portable and not dotted and len(strokes) == 1 and directions in ("n", "e", "s", "w"):
            return "│" if directions in ("n", "s") else "─"
        options = JUNCTIONS[("dot " if dotted else "") + directions]
        if not dotted and "square" not in looks and not portable:
            return next((ch for ch in options if "ARC" in unicodedata.name(ch, "")), options[0])
        return options[0]

    cells = list(ports) + list(written)
    if not cells:
        raise ValueError("the spec draws nothing")
    rows, cols = max(r for r, _ in cells) + 1, max(c for _, c in cells) + 1
    grid = [[glyph((r, c)) for c in range(cols)] for r in range(rows)]
    if portable:
        for r, row in enumerate(grid):
            for c, ch in enumerate(row):
                if (0x2190 <= ord(ch) <= 0x25FF or ord(ch) >= PRIVATE) and ch not in PORTABLE:
                    raise ValueError(f"row {r} column {c}: {ch!r} is not a portable character (no diagonals, "
                                     f"curves, dots, dashes, heavy lines or ▶◀; use ► ◄ ▲ ▼ and solid or double lines)")
    return "\n".join("".join(row).rstrip() for row in grid)


def drawing_in(path):
    """(the file with everything but drawings blanked, so line numbers hold; the drawings alone)"""
    source = pathlib.Path(path).read_text(encoding="utf-8")
    if not path.lower().endswith((".md", ".markdown")):
        return source, source
    kept, blocks, fence = [], [], None
    for line in source.split("\n"):
        mark = re.match(r"\s*(`{3,}(?=[^`]*$)|~{3,})", line)
        inside = False
        if fence is None and mark:
            fence = mark.group(1)
        elif fence and mark and mark.group(1).startswith(fence) and not line.strip()[len(mark.group(1)):]:
            fence = None
            blocks.append("")
        elif fence:
            inside = True
        kept.append(line if inside else "")
        if inside:
            blocks.append(line)
    if not blocks:
        raise ValueError(f"{path} has no fenced code block, so there is nothing to check")
    return "\n".join(kept), "\n".join(blocks)


def png(text, out):
    if not shutil.which("hb-view"):
        raise ValueError("hb-view (from HarfBuzz) is not installed")
    family, _, font = subprocess.run(
        ["fc-match", "-f", "%{family}|%{file}", "PragmataPro Mono Liga:style=Regular"],
        capture_output=True, text=True, check=True).stdout.partition("|")
    if "PragmataPro" not in family:
        raise ValueError("PragmataPro is not installed")
    with tempfile.NamedTemporaryFile("w", suffix=".txt", encoding="utf-8") as f:
        f.write(text)
        f.flush()
        subprocess.run(["hb-view", "--font-size=28", f"--output-file={out}", font, f"--text-file={f.name}"],
                       check=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["render", "check", "png"])
    ap.add_argument("source")
    ap.add_argument("out", nargs="?", help="png: the picture to write")
    ap.add_argument("--portable", action="store_true")
    ap.add_argument("--png", dest="picture", help="render: also write a picture")
    a = ap.parse_args(argv)
    try:
        if a.command == "render":
            text = draw(ast.literal_eval(pathlib.Path(a.source).read_text(encoding="utf-8")), a.portable)
            print(text)
            found, picture, shown = problems(text), a.picture, text
        else:
            checked, shown = drawing_in(a.source)
            if a.command == "png" and not a.out:
                ap.error("png needs the name of the picture to write")
            found = [] if a.command == "png" else problems(checked, "line", 1)
            picture = a.out if a.command == "png" else None
        for line in found:
            print(line, file=sys.stderr)
        if picture:
            png(shown, picture)
        return 1 if found else 0
    except (ValueError, TypeError, SyntaxError, RecursionError, OSError, subprocess.CalledProcessError) as e:
        print(f"diagram.py: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
