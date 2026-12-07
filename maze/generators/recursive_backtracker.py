from __future__ import annotations

import random

from maze.ds.stack import Stack
from maze.model import DELTA, Maze


def generate(rows: int, cols: int, rng: random.Random | None = None) -> Maze:
    if rng is None:
        rng = random.Random()

    maze = Maze(rows, cols)
    visited: set[tuple[int, int]] = {(0, 0)}
    stack = Stack()
    stack.push((0, 0))

    while not stack.is_empty():
        r, c = stack.peek()
        candidates: list[tuple[int, int]] = []
        for dr, dc in DELTA.values():
            nr, nc = r + dr, c + dc
            if maze.in_bounds(nr, nc) and (nr, nc) not in visited:
                candidates.append((nr, nc))

        if candidates:
            nxt = rng.choice(candidates)
            maze.remove_wall_between((r, c), nxt)
            visited.add(nxt)
            stack.push(nxt)
        else:
            stack.pop()

    return maze
