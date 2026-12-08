"""Board data and cutting rules for Four Panel Paper Cuts."""

from __future__ import annotations

from dataclasses import dataclass


SIZE = 8
MAX_CUTS = 3
RED_MARKS = ((3, 2), (2, 6), (7, 2), (7, 5))
BLUE_MARKS = ((0, 1), (1, 3), (5, 4), (4, 7))


@dataclass(frozen=True)
class Rectangle:
    """Cell bounds with the right and bottom edges excluded."""

    left: int
    top: int
    right: int
    bottom: int

    def contains(self, column: float, row: float) -> bool:
        return self.left <= column < self.right and self.top <= row < self.bottom

    def split(self, axis: str, line: int) -> tuple[Rectangle, Rectangle] | None:
        if type(line) is not int:
            return None
        if axis == "vertical" and self.left < line < self.right:
            return (
                Rectangle(self.left, self.top, line, self.bottom),
                Rectangle(line, self.top, self.right, self.bottom),
            )
        if axis == "horizontal" and self.top < line < self.bottom:
            return (
                Rectangle(self.left, self.top, self.right, line),
                Rectangle(self.left, line, self.right, self.bottom),
            )
        return None


def count_marks(rectangle: Rectangle) -> tuple[int, int]:
    red = sum(rectangle.contains(column, row) for column, row in RED_MARKS)
    blue = sum(rectangle.contains(column, row) for column, row in BLUE_MARKS)
    return red, blue


class Puzzle:
    def __init__(self) -> None:
        self._pieces = (Rectangle(0, 0, SIZE, SIZE),)
        self._history: list[tuple[tuple[Rectangle, ...], Rectangle]] = []

    @property
    def pieces(self) -> tuple[Rectangle, ...]:
        return self._pieces

    @property
    def cuts_left(self) -> int:
        return MAX_CUTS - len(self._history)

    @property
    def paired_piece_count(self) -> int:
        return sum(count_marks(piece) == (1, 1) for piece in self._pieces)

    @property
    def is_won(self) -> bool:
        return self.cuts_left == 0 and self.paired_piece_count == len(self._pieces)

    def cut(self, piece: Rectangle, axis: str, line: int) -> bool:
        if self.cuts_left == 0 or piece not in self._pieces:
            return False
        children = piece.split(axis, line)
        if children is None:
            return False

        index = self._pieces.index(piece)
        self._history.append((self._pieces, piece))
        self._pieces = self._pieces[:index] + children + self._pieces[index + 1 :]
        return True

    def undo(self) -> Rectangle | None:
        if not self._history:
            return None
        self._pieces, restored_piece = self._history.pop()
        return restored_piece
