from __future__ import annotations

import random

from maze.model import Maze


def generate(rows: int, cols: int, rng: random.Random | None = None) -> Maze:
    if rng is None:
        rng = random.Random()

    maze = Maze(rows, cols)
    maze.clear_internal_walls()

    def _divide(r0: int, c0: int, h: int, w: int) -> None:
        if h < 2 or w < 2:
            return

        if w > h:
            horizontal = False
        elif h > w:
            horizontal = True
        else:
            horizontal = rng.choice((True, False))

        if horizontal:
            split_r = rng.randint(r0, r0 + h - 2)
            hole_c = rng.randint(c0, c0 + w - 1)
            for c in range(c0, c0 + w):
                if c != hole_c:
                    maze.add_wall_between((split_r, c), (split_r + 1, c))
            _divide(r0, c0, split_r - r0 + 1, w)
            _divide(split_r + 1, c0, r0 + h - 1 - split_r, w)
        else:
            split_c = rng.randint(c0, c0 + w - 2)
            hole_r = rng.randint(r0, r0 + h - 1)
            for r in range(r0, r0 + h):
                if r != hole_r:
                    maze.add_wall_between((r, split_c), (r, split_c + 1))
            _divide(r0, c0, h, split_c - c0 + 1)
            _divide(r0, split_c + 1, h, c0 + w - 1 - split_c)

    _divide(0, 0, rows, cols)
    return maze
