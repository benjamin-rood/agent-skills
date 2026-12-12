"""python3 -m unittest, run from this folder."""
import ast
import pathlib
import tempfile
import unittest

import diagram

EXAMPLES = pathlib.Path(__file__).parent / "examples"


def spec(name):
    return ast.literal_eval((EXAMPLES / f"{name}.diagram").read_text(encoding="utf-8"))


class Draw(unittest.TestCase):
    def test_examples_draw_as_recorded_with_no_loose_end(self):
        for source in sorted(EXAMPLES.glob("*.diagram")):
            with self.subTest(source.stem):
                text = diagram.draw(spec(source.stem))
                self.assertEqual(text + "\n", source.with_suffix(".txt").read_text(encoding="utf-8"))
                self.assertEqual(diagram.problems(text), [])

    def test_all_four_corners_are_rounded(self):
        self.assertEqual(diagram.draw([["box", 0, 0, 2, 2]]), "╭╮\n╰╯")

    def test_heavy_and_double(self):
        self.assertEqual(diagram.draw([["box", 0, 0, 2, 3, [], {"look": "heavy"}]]), "┏━┓\n┗━┛")
        self.assertEqual(diagram.draw([["box", 0, 0, 2, 3, [], {"look": "double"}]]), "╔═╗\n╚═╝")

    def test_a_light_line_leaving_a_heavy_or_double_border_stays_light(self):
        for look, junction in (("heavy", "┠"), ("double", "╟")):
            with self.subTest(look):
                text = diagram.draw([["box", 0, 0, 3, 3, [], {"look": look}], ["path", [(1, 2), (1, 4)]], ["mark", 1, 4, "▶"]])
                self.assertIn(junction, text)

    def test_portable_uses_no_private_character_or_fails(self):
        text = diagram.draw([["box", 0, 0, 3, 5, ["a"]], ["path", [(1, 4), (1, 8)]], ["mark", 1, 8, "►"]],
                            portable=True)
        self.assertTrue(all(ord(ch) < diagram.PRIVATE for ch in text))
        with self.assertRaisesRegex(ValueError, "row 0 column 3: .* not a portable character"):
            diagram.draw([["path", [(0, 0), (0, 3), (3, 6)]], ["mark", 0, 0, "◄"], ["mark", 3, 6, "▼"]],
                         portable=True)

    def test_a_path_must_not_end_in_the_open(self):
        short = [["box", 0, 0, 3, 7], ["path", [(1, 6), (1, 9)]], ["box", 0, 11, 3, 7]]
        with self.assertRaisesRegex(ValueError, "ends in the open at row 1 column 9"):
            diagram.draw(short)
        diagram.draw([["box", 0, 0, 3, 7], ["path", [(1, 6), (1, 9)]], ["text", 1, 11, "label"]])

    def test_portable_has_square_corners_and_whole_lines(self):
        text = diagram.draw([["box", 0, 0, 2, 2], ["path", [(3, 0), (3, 3)]], ["mark", 3, 0, "◄"],
                             ["text", 3, 5, "x"]], portable=True)
        self.assertEqual(text, "┌┐\n└┘\n\n◄─── x")

    def test_malformed_specs_are_refused_with_a_message(self):
        for spec_ in (5, [], ["box", 0, 0, 3, 3], [["path", [(0, 0), (0, 3.5)]]], [["path", [(0, 0), (0, "3")]]],
                      [["path", [(0, 0), (0, 2)], "dashed"]], [["path", [(0, 0), (2, 2)], "heavy"]],
                      [["box", 0, 0, 3, -4]], [["box", 0, 0, 1, 4]], [["box", 0, 0, 3, 9, [], "heavy"]],
                      [["box", 0, 0, 3, 9, [], {"look": "bold"}]], [["box", 0, 0, 3, 9, [], {"corners": "square"}]],
                      [["box", 0, 0, 3, 5, ["too long"]]], [["box", 0, 0, 2, 9, ["x"]]], [["text", 0, 0]],
                      [["text", 0, 0, 5]], [["text", 0, 0, "a\tb"]], [["text", 0, 0, "中"]],
                      [["text", 0, 0, "ab"], ["text", 0, 1, "c"]], [["mark", 0, 0, 9654]], [["dot", 1, 2]],
                      [["text", 0, 0, "a"], ["dot", (5, 5)]],
                      [["box", 0, 0, 3, 9, [], {"look": "heavy"}], ["path", [(2, 4), (4, 6)]], ["dot", (4, 6)]]):
            with self.subTest(spec_), self.assertRaises(ValueError):
                diagram.draw(spec_)

    def test_bad_specs_say_why(self):
        with self.assertRaisesRegex(ValueError, "neither straight nor exactly diagonal"):
            diagram.draw([["path", [(0, 0), (1, 3)]]])
        with self.assertRaisesRegex(ValueError, "unknown operation"):
            diagram.draw([["circle", 1, 1]])


class Check(unittest.TestCase):
    def test_loose_ends_are_found(self):
        for drawing in ("──label", "│\nx\n│", "╲\n  ─", "──┐\n  x", "╶──◀", "──  │", "│\n▶"):
            with self.subTest(drawing):
                self.assertTrue(diagram.problems(drawing))

    def test_a_line_cannot_end_on_the_lone_dot(self):
        # U+1004EF reaches no edge of its cell, so a line under or beside it stops short
        self.assertEqual(len(diagram.problems("\U001004EF\n\u2502\n\U001004EE")), 1)
        self.assertEqual(len(diagram.problems("\u2500\u2500\U001004EF")), 2)
        self.assertEqual(diagram.problems("x \U001004EF y"), [])

    def test_ends_junctions_labels_and_apexes_are_accepted(self):
        for drawing in ("╶──▶", "◀──◇", "╶─╴", "◆\n ╲\n  ◆", "╶─ label", ".\n├── a.py\n└── .env", "╱╲\n╲╱",
                        "╶─▶─╴", "│\n▼"[:0] + "╷\n▼"):
            with self.subTest(drawing):
                self.assertEqual(diagram.problems(drawing), [])

    def test_wide_characters_take_two_columns(self):
        self.assertEqual(diagram.problems("┌────┐\n│中文│\n└────┘"), [])

    def test_a_label_on_a_line_is_refused_except_a_padded_title(self):
        box = ["box", 0, 0, 3, 12]
        for bad in ([box, ["text", 0, 0, "aaaaaaaaaaaa"]], [box, ["text", 0, 0, "Title "]], [box, ["text", 0, 3, "hi"]],
                    [["box", 0, 0, 6, 9], ["text", 2, 0, "a"], ["text", 3, 0, "b"]]):
            with self.subTest(bad), self.assertRaisesRegex(ValueError, "sits on a line"):
                diagram.draw(bad)
        text = diagram.draw([box, ["text", 0, 2, " Title "]])
        self.assertEqual(text.split("\n")[0], "╭─ Title ──╮")
        self.assertEqual(diagram.problems(text), [])

    def test_a_label_sideways_of_a_path_end_needs_a_space_in_both_modes(self):
        for portable in (False, True):
            start = [["box", 0, 0, 3, 7], ["path", [(1, 6), (1, 9)]]]
            diagram.draw(start + [["text", 1, 11, "out"]], portable)
            with self.subTest(portable), self.assertRaisesRegex(ValueError, "ends in the open"):
                diagram.draw(start + [["text", 1, 10, "out"]], portable)

    def test_a_double_path_may_end_at_a_label(self):
        text = diagram.draw([["box", 0, 0, 3, 7], ["path", [(1, 6), (1, 9)], "double"], ["text", 1, 11, "out"]])
        self.assertIn("═══ out", text)
        self.assertEqual(diagram.problems(text), [])

    def test_a_head_is_not_entered_from_the_side(self):
        self.assertTrue(diagram.problems("  ╷\n╶─▶"))
        self.assertEqual(diagram.problems("╶─▶─╴"), [])

    def test_a_spec_that_draws_nothing_says_so(self):
        for empty in ([["dot"]], [["text", 0, 0, ""]]):
            with self.assertRaisesRegex(ValueError, "draws nothing"):
                diagram.draw(empty)

    LANE = ["path", [(0, 0), (6, 0)]]

    def test_a_bend_leaves_a_line_that_runs_on_and_joins_a_line_below(self):
        for upper, lower, mid, ch in ((0, 2, 1, "\U00100291"), (4, 2, 3, "\U001001D1")):
            spec = [["path", [(0, upper), (6, upper)]], ["bend", 2, upper, lower], ["path", [(3, lower), (5, lower)]],
                    ["dot", (0, upper), (6, upper), (5, lower)]]
            text = diagram.draw(spec)
            with self.subTest(upper=upper):
                self.assertEqual(text.split("\n")[2][mid], ch)
                self.assertEqual(text.split("\n")[3][lower], "│")
                self.assertEqual(diagram.problems(text), [])

    def test_a_bend_that_would_show_a_break_is_refused(self):
        ends = ["dot", (0, 0), (6, 0)]
        for spec, message in (
                ([["path", [(0, 0), (2, 0)]], ["bend", 2, 0, 2], ["path", [(3, 2), (4, 2)]]], "run on through"),
                ([self.LANE, ["bend", 2, 0, 2], ends], "leads nowhere"),
                ([self.LANE, ["bend", 2, 0, 3], ends], "exactly two columns"),
                ([self.LANE, ["bend", 2, 0, 2], ["path", [(2, 2), (4, 2)]], ends], "must be empty"),
                ([self.LANE, ["bend", 2, 0, 2], ["text", 2, 1, "x"], ["dot", (3, 2)]], "to itself")):
            with self.subTest(message), self.assertRaisesRegex(ValueError, message):
                diagram.draw(spec)
        with self.assertRaisesRegex(ValueError, "not a portable character"):
            diagram.draw([["path", [(0, 0), (4, 0)]], ["bend", 2, 0, 2], ["mark", 0, 0, "▲"], ["mark", 4, 0, "▼"],
                          ["mark", 3, 2, "▼"]], True)

    def test_a_hand_drawn_bend_is_checked_at_both_ends(self):
        self.assertEqual(diagram.problems("╷\n│\U00100291\n╵ ╵"), [])
        self.assertIn("run on through", diagram.problems("╷\n╵\U00100291\n  ╵")[0])
        self.assertIn("nothing meets it", diagram.problems("╷\n│\U00100291\n╵")[0])

    C, D = "\U00100291", "\U001001D1"  # the two curves: top left to bottom right, and its mirror

    def test_a_bend_never_joins_a_double_line(self):
        ends = ["dot", (0, 0), (4, 0), (4, 2)]
        down = ["path", [(3, 2), (4, 2)]]
        for spec in ([["path", [(0, 0), (4, 0)], "double"], ["bend", 2, 0, 2], down, ends],
                     [["path", [(0, 0), (4, 0)]], ["bend", 2, 0, 2], ["path", [(3, 2), (4, 2)], "double"], ends]):
            with self.subTest(spec), self.assertRaisesRegex(ValueError, "cannot join a double line"):
                diagram.draw(spec)
        self.assertTrue(diagram.problems(f"╷\n║{self.C}\n╵ ╵"))
        self.assertTrue(diagram.problems(f"╷\n│{self.C}\n╵ ║"))

    def test_a_hand_drawn_bend_must_lead_on_and_cover_nothing(self):
        for text in (f"╷   ╷\n│{self.C} {self.D}│\n╵   ╵", f"╷\n│{self.C}│\n╵ ╵", f"╷\n│{self.C}abc\n╵ ╵",
                     f"╷\n│{self.C}●\n╵ ╵"):
            with self.subTest(text):
                self.assertTrue(diagram.problems(text))

    def test_turns_are_rounded_unless_the_box_is_square_or_the_drawing_portable(self):
        turn = [["path", [(0, 0), (0, 3), (2, 3)]], ["dot", (0, 0), (2, 3)]]
        self.assertIn("╮", diagram.draw(turn))
        self.assertIn("┌", diagram.draw([["box", 0, 0, 3, 5, [], {"corner": "square"}]]))
        self.assertIn("╭", diagram.draw([["box", 0, 0, 3, 5]]))
        box = diagram.draw([["box", 0, 0, 3, 5]], True)
        self.assertIn("┌", box)

    def test_a_curve_hides_no_break_above_or_below_it(self):
        self.assertTrue(diagram.problems(f"│{self.C}\n╵ ╵"))  # the line above the curve is missing
        self.assertTrue(diagram.problems(f"╷\n│{self.C}\n╵ x\n  ╵"))  # a label sits on the lane below

    def test_the_order_of_bends_does_not_matter(self):
        spec = [["path", [(0, 0), (5, 0)]], ["path", [(2, 2), (5, 2)]], ["path", [(3, 4), (5, 4)]],
                ["dot", (0, 0), (5, 0), (5, 2), (5, 4)]]
        first, second = ["bend", 1, 0, 2], ["bend", 2, 2, 4]
        for order in ([first, second], [second, first]):
            with self.subTest(order):
                self.assertEqual(diagram.problems(diagram.draw(spec + order)), [])
        self.assertEqual(diagram.draw(spec + [first, second]), diagram.draw(spec + [second, first]))

    def test_a_line_may_join_from_the_far_side_of_the_curve(self):
        spec = [["path", [(0, 2), (4, 2)]], ["path", [(0, 0), (2, 0), (2, 2)]], ["bend", 2, 2, 4],
                ["path", [(3, 4), (4, 4)]], ["dot", (0, 0), (0, 2), (4, 2), (4, 4)]]
        self.assertEqual(diagram.problems(diagram.draw(spec)), [])

    def test_a_padded_label_below_a_bend_is_not_something_it_leads_to(self):
        with self.assertRaisesRegex(ValueError, "leads nowhere"):
            diagram.draw([self.LANE, ["dot", (0, 0), (6, 0)], ["bend", 2, 0, 2], ["text", 3, 2, " x"]])

    def test_inline_backticks_do_not_open_a_fence(self):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "x.md"
            path.write_text("```a``` b\n\na ──> b\n\n```text\nok\n```\n", encoding="utf-8")
            self.assertEqual(diagram.drawing_in(str(path))[1], "ok\n")


if __name__ == "__main__":
    unittest.main()
