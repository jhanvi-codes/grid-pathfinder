"""Shortest paths on a text grid: BFS, Dijkstra and A*.

Grid legend:
  S start   G goal   # wall   . open (cost 1)   ~ mud (cost 5)
"""

from __future__ import annotations

import argparse
import heapq
from collections import deque
from dataclasses import dataclass
from pathlib import Path

Pos = tuple[int, int]
COST = {".": 1, "S": 1, "G": 1, "~": 5}


@dataclass
class Result:
    path: list[Pos] | None
    cost: int | None
    explored: int


class Grid:
    def __init__(self, text: str) -> None:
        self.rows = [line for line in text.strip().splitlines()]
        self.start = self.goal = None
        for r, line in enumerate(self.rows):
            for c, ch in enumerate(line):
                if ch == "S":
                    self.start = (r, c)
                elif ch == "G":
                    self.goal = (r, c)
        if self.start is None or self.goal is None:
            raise ValueError("Grid needs one S and one G")

    def passable(self, p: Pos) -> bool:
        r, c = p
        return 0 <= r < len(self.rows) and 0 <= c < len(self.rows[r]) and self.rows[r][c] != "#"

    def cost(self, p: Pos) -> int:
        return COST.get(self.rows[p[0]][p[1]], 1)

    def neighbours(self, p: Pos):
        r, c = p
        for q in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if self.passable(q):
                yield q

    def render(self, path: list[Pos] | None) -> str:
        cells = [list(row) for row in self.rows]
        for r, c in path or []:
            if cells[r][c] not in "SG":
                cells[r][c] = "*"
        return "\n".join("".join(row) for row in cells)


def _rebuild(came: dict[Pos, Pos | None], end: Pos) -> list[Pos]:
    path, node = [], end
    while node is not None:
        path.append(node)
        node = came[node]
    return path[::-1]


def _path_cost(grid: Grid, path: list[Pos]) -> int:
    return sum(grid.cost(p) for p in path[1:])


def bfs(grid: Grid) -> Result:
    """Fewest steps; ignores terrain cost."""
    came: dict[Pos, Pos | None] = {grid.start: None}
    q = deque([grid.start])
    while q:
        cur = q.popleft()
        if cur == grid.goal:
            path = _rebuild(came, cur)
            return Result(path, _path_cost(grid, path), len(came))
        for n in grid.neighbours(cur):
            if n not in came:
                came[n] = cur
                q.append(n)
    return Result(None, None, len(came))


def _best_first(grid: Grid, heuristic) -> Result:
    dist = {grid.start: 0}
    came: dict[Pos, Pos | None] = {grid.start: None}
    heap = [(heuristic(grid.start), 0, grid.start)]
    done: set[Pos] = set()
    while heap:
        _, d, cur = heapq.heappop(heap)
        if cur in done:
            continue
        done.add(cur)
        if cur == grid.goal:
            return Result(_rebuild(came, cur), d, len(done))
        for n in grid.neighbours(cur):
            nd = d + grid.cost(n)
            if nd < dist.get(n, float("inf")):
                dist[n] = nd
                came[n] = cur
                heapq.heappush(heap, (nd + heuristic(n), nd, n))
    return Result(None, None, len(done))


def dijkstra(grid: Grid) -> Result:
    return _best_first(grid, lambda p: 0)


def astar(grid: Grid) -> Result:
    gr, gc = grid.goal
    return _best_first(grid, lambda p: abs(p[0] - gr) + abs(p[1] - gc))


ALGORITHMS = {"bfs": bfs, "dijkstra": dijkstra, "astar": astar}


def main() -> None:
    p = argparse.ArgumentParser(description="Grid pathfinder")
    p.add_argument("map", type=Path, help="text map file")
    p.add_argument("--algo", choices=[*ALGORITHMS, "all"], default="all")
    a = p.parse_args()
    grid = Grid(a.map.read_text(encoding="utf-8"))
    names = list(ALGORITHMS) if a.algo == "all" else [a.algo]
    for name in names:
        res = ALGORITHMS[name](grid)
        print(f"--- {name} ---")
        if res.path is None:
            print(f"No path. Explored {res.explored} cells.\n")
            continue
        print(grid.render(res.path))
        print(f"steps={len(res.path) - 1}  cost={res.cost}  explored={res.explored}\n")


if __name__ == "__main__":
    main()
