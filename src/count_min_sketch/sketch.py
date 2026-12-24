"""A count-min sketch - a probabilistic structure for estimating
item frequencies in a stream using sublinear space - built from
scratch. A grid of `depth` rows by `width` columns of counters is
maintained; each item increments one counter per row (via a
different salted hash function per row), and its estimated count
is the *minimum* across those rows - taking the minimum is what
makes the structure only ever overestimate, never underestimate,
since any single row's counter can be inflated by unrelated items
colliding into the same column, but at least one row is likely to
avoid that collision."""

from __future__ import annotations

import hashlib
import math

__all__ = ["CountMinSketch"]


class CountMinSketch:
    """A count-min sketch over string items.

    `width` and `depth` can be chosen directly, or derived from a
    desired error bound via `for_accuracy`, using the standard
    formulas `width = ceil(e / epsilon)` and `depth = ceil(ln(1 /
    delta))` - with those choices, the estimate exceeds the true
    count by more than `epsilon * total_count` with probability at
    most `delta`.
    """

    def __init__(self, width: int = 2000, depth: int = 5) -> None:
        if width < 1 or depth < 1:
            raise ValueError("width and depth must each be at least 1")
        self._width = width
        self._depth = depth
        self._table = [[0] * width for _ in range(depth)]
        self._total_count = 0

    @classmethod
    def for_accuracy(cls, epsilon: float, delta: float) -> "CountMinSketch":
        """Builds a sketch sized so the estimate overshoots the
        true count by more than `epsilon * total_count` with
        probability at most `delta`."""
        width = math.ceil(math.e / epsilon)
        depth = math.ceil(math.log(1 / delta))
        return cls(width=width, depth=depth)

    def _column_index(self, item: str, row: int) -> int:
        salted = f"{row}:{item}".encode("utf-8")
        digest = hashlib.sha256(salted).digest()
        return int.from_bytes(digest[:8], "big") % self._width

    def add(self, item: str, count: int = 1) -> None:
        for row in range(self._depth):
            column = self._column_index(item, row)
            self._table[row][column] += count
        self._total_count += count

    def estimate_count(self, item: str) -> int:
        """Returns the estimated count for `item`: always `>=`
        the true count, and never `<` it."""
        return min(
            self._table[row][self._column_index(item, row)]
            for row in range(self._depth)
        )

    def total_count(self) -> int:
        return self._total_count
