import unittest

from puzzle import SIZE, Puzzle, Rectangle, count_marks


BOARD = Rectangle(0, 0, SIZE, SIZE)
LEFT = Rectangle(0, 0, 4, SIZE)
RIGHT = Rectangle(4, 0, SIZE, SIZE)
FIRST_CUT = (BOARD, "vertical", 4)
LEFT_CUT = (LEFT, "horizontal", 3)
RIGHT_CUT = (RIGHT, "horizontal", 5)
SOLUTION = (
    Rectangle(0, 0, 4, 3),
    Rectangle(0, 3, 4, SIZE),
    Rectangle(4, 0, SIZE, 5),
    Rectangle(4, 5, SIZE, SIZE),
)


class PuzzleTests(unittest.TestCase):
    def test_reference_solution_and_cut_budget(self):
        puzzle = Puzzle()
        self.assertEqual(count_marks(BOARD), (4, 4))
        self.assertEqual(puzzle.cuts_left, 3)

        for move in (FIRST_CUT, LEFT_CUT, RIGHT_CUT):
            self.assertTrue(puzzle.cut(*move))

        self.assertEqual(puzzle.pieces, SOLUTION)
        self.assertEqual(puzzle.cuts_left, 0)
        self.assertEqual(puzzle.paired_piece_count, 4)
        self.assertTrue(puzzle.is_won)
        self.assertFalse(puzzle.cut(SOLUTION[0], "vertical", 1))
        self.assertEqual(puzzle.pieces, SOLUTION)

    def test_undo_restores_the_parent_and_refunds_the_cut(self):
        puzzle = Puzzle()
        for move in (FIRST_CUT, LEFT_CUT, RIGHT_CUT):
            self.assertTrue(puzzle.cut(*move))

        self.assertEqual(puzzle.undo(), RIGHT)
        self.assertEqual(puzzle.pieces, (*SOLUTION[:2], RIGHT))
        self.assertEqual(puzzle.cuts_left, 1)
        self.assertFalse(puzzle.is_won)
        self.assertTrue(puzzle.cut(*RIGHT_CUT))
        self.assertTrue(puzzle.is_won)

        self.assertEqual(puzzle.undo(), RIGHT)
        self.assertEqual(puzzle.undo(), LEFT)
        self.assertEqual(puzzle.undo(), BOARD)
        self.assertIsNone(puzzle.undo())
        self.assertEqual(puzzle.pieces, (BOARD,))
        self.assertEqual(puzzle.cuts_left, 3)

    def test_illegal_cuts_leave_the_partition_and_budget_intact(self):
        puzzle = Puzzle()
        self.assertTrue(puzzle.cut(*FIRST_CUT))

        for move in (
            (BOARD, "horizontal", 4),  # The original rectangle is gone.
            (LEFT, "vertical", 4),     # The edge is already a boundary.
            (LEFT, "vertical", 5),     # The line is outside this piece.
            (LEFT, "horizontal", 0),
            (LEFT, "horizontal", SIZE),
            (LEFT, "horizontal", 2.5),
            (LEFT, "diagonal", 3),
        ):
            with self.subTest(move=move):
                self.assertFalse(puzzle.cut(*move))
                self.assertEqual(puzzle.pieces, (LEFT, RIGHT))
                self.assertEqual(puzzle.cuts_left, 2)

    def test_only_two_complete_cut_histories_succeed(self):
        puzzle = Puzzle()
        winners = []

        def visit(history):
            if puzzle.cuts_left == 0:
                if puzzle.is_won:
                    winners.append((history, puzzle.pieces))
                return 1

            complete_histories = 0
            for piece in puzzle.pieces:
                for axis, lower, upper in (
                    ("vertical", piece.left, piece.right),
                    ("horizontal", piece.top, piece.bottom),
                ):
                    for line in range(lower + 1, upper):
                        move = (piece, axis, line)
                        self.assertTrue(puzzle.cut(*move))
                        complete_histories += visit((*history, move))
                        self.assertEqual(puzzle.undo(), piece)
            return complete_histories

        self.assertEqual(visit(()), 6_496)
        self.assertCountEqual(winners, [
            ((FIRST_CUT, LEFT_CUT, RIGHT_CUT), SOLUTION),
            ((FIRST_CUT, RIGHT_CUT, LEFT_CUT), SOLUTION),
        ])

    def test_cut_after_row_four_balances_both_sides_but_cannot_win(self):
        puzzle = Puzzle()
        self.assertTrue(puzzle.cut(BOARD, "horizontal", 4))
        top, bottom = puzzle.pieces
        self.assertEqual(count_marks(top), (2, 2))
        self.assertEqual(count_marks(bottom), (2, 2))

        # Both halves need a cut. No line in the top half separates two pairs.
        for axis, upper in (("vertical", top.right), ("horizontal", top.bottom)):
            for line in range(1, upper):
                with self.subTest(axis=axis, line=line):
                    first, second = top.split(axis, line)
                    self.assertNotEqual(
                        (count_marks(first), count_marks(second)), ((1, 1), (1, 1))
                    )
