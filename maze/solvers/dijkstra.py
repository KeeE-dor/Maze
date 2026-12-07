from __future__ import annotations

from maze.ds.min_heap import MinHeap
from maze.model import Maze, SolveResult


def _reconstruct_path(
    parent: dict[tuple[int, int], tuple[int, int] | None],
    end: tuple[int, int],
) -> list[tuple[int, int]]:
    path: list[tuple[int, int]] = []
    node: tuple[int, int] | None = end
    while node is not None:
        path.append(node)
        node = parent[node]
    path.reverse()
    return path


def solve(
    maze: Maze,
    start: tuple[int, int] | None = None,
    end: tuple[int, int] | None = None,
) -> SolveResult:
    start = maze.start if start is None else start
    end = maze.end if end is None else end

    dist: dict[tuple[int, int], int] = {start: 0}
    parent: dict[tuple[int, int], tuple[int, int] | None] = {start: None}
    settled: set[tuple[int, int]] = set()
    visited_order: list[tuple[int, int]] = []

    heap = MinHeap()
    heap.push((0, start[0], start[1]))
    expanded = 0
    found = False

    while not heap.is_empty():
        d, r, c = heap.pop()
        cur = (r, c)
        if cur in settled:
            continue
        settled.add(cur)
        visited_order.append(cur)
        expanded += 1

        if cur == end:
            found = True
            break

        for nb in maze.neighbors(r, c):
            if nb in settled:
                continue
            nd = d + maze.cell_cost(*nb)
            if nd < dist.get(nb, float("inf")):
                dist[nb] = nd
                parent[nb] = cur
                heap.push((nd, nb[0], nb[1]))

    path = _reconstruct_path(parent, end) if found else []
    return SolveResult(
        path=path,
        visited_order=visited_order,
        found=found,
        expanded=expanded,
        cost=dist[end] if found else 0,
    )
