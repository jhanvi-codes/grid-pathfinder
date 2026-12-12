"""
Grid Pathfinder
===============

Find the shortest way from S (start) to G (goal) on a map made of text,
using three famous search algorithms:

    1. BFS       (Breadth-First Search)  -> fewest steps
    2. Dijkstra                          -> cheapest route
    3. A*        ("A-star")              -> cheapest route, but checks fewer cells

Map symbols
-----------
    S   start
    G   goal
    #   wall (you cannot walk through it)
    .   open ground  (costs 1 to step on)
    ~   mud          (costs 5 to step on)

How positions work
------------------
Every cell is written as (row, column), counting from 0.
The top-left cell is (0, 0). Moving down adds 1 to row, moving right adds 1
to column. We can only move up, down, left or right (no diagonals).

Read the functions in this order: Grid -> bfs -> dijkstra -> astar.
"""

import argparse
import heapq                    # a "priority queue": always gives back the smallest item
from collections import deque   # a fast queue: add at the back, take from the front
from dataclasses import dataclass, field
from pathlib import Path

# How much it costs to step ONTO each kind of cell.
STEP_COST = {".": 1, "S": 1, "G": 1, "~": 5}

# The four directions we can move in, as (change in row, change in column).
DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]   # up, down, left, right


@dataclass
class Result:
    """What a search algorithm gives back."""
    path: list        # list of (row, col) from S to G, or None if there is no route
    cost: int         # total cost of that path, or None
    explored: int     # how many cells the algorithm had to look at
    visited: list = field(default_factory=list)  # those cells, in the order they were looked at


# ---------------------------------------------------------------------------
# The map
# ---------------------------------------------------------------------------

class Grid:
    """Holds the map and answers simple questions about it."""

    def __init__(self, text):
        # Split the text into a list of rows, e.g. ["S..", ".#.", "..G"]
        self.rows = text.strip().splitlines()
        self.start = None
        self.goal = None

        # Look at every character to find S and G.
        for r in range(len(self.rows)):
            for c in range(len(self.rows[r])):
                if self.rows[r][c] == "S":
                    self.start = (r, c)
                elif self.rows[r][c] == "G":
                    self.goal = (r, c)

        if self.start is None or self.goal is None:
            raise ValueError("The map needs exactly one S and one G")

    def can_walk_on(self, pos):
        """True if pos is inside the map and is not a wall."""
        r, c = pos
        inside = 0 <= r < len(self.rows) and 0 <= c < len(self.rows[r])
        return inside and self.rows[r][c] != "#"

    def cost(self, pos):
        """Cost of stepping onto pos (1 for ground, 5 for mud)."""
        r, c = pos
        return STEP_COST.get(self.rows[r][c], 1)

    def neighbours(self, pos):
        """All cells we can step to from pos."""
        r, c = pos
        result = []
        for dr, dc in DIRECTIONS:
            nxt = (r + dr, c + dc)
            if self.can_walk_on(nxt):
                result.append(nxt)
        return result

    def draw(self, path, visited=None):
        """Return the map as text with the path drawn as '*'.

        If visited is given, open ground that was looked at but is not on the
        final path is drawn as 'o' (mud stays '~' so you can still see it).
        """
        cells = [list(row) for row in self.rows]   # make rows editable
        for r, c in visited or []:
            if cells[r][c] == ".":
                cells[r][c] = "o"
        for r, c in path or []:
            if cells[r][c] not in "SG":
                cells[r][c] = "*"
        return "\n".join("".join(row) for row in cells)


# ---------------------------------------------------------------------------
# Helpers shared by all three algorithms
# ---------------------------------------------------------------------------

def build_path(came_from, end):
    """Walk backwards from the goal to the start using came_from.

    came_from[cell] is the cell we were standing on just before reaching it.
    The start has came_from[start] = None, which tells us to stop.
    """
    path = []
    cell = end
    while cell is not None:
        path.append(cell)
        cell = came_from[cell]
    path.reverse()          # we built it goal -> start, so flip it
    return path


def path_cost(grid, path):
    """Add up the cost of every step (the start cell itself is free)."""
    return sum(grid.cost(cell) for cell in path[1:])


def manhattan(a, b):
    """'City block' distance: how many up/down/left/right moves from a to b
    if there were no walls. Used by A* as its guess."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


# ---------------------------------------------------------------------------
# 1. BFS: explore in rings, nearest cells first
# ---------------------------------------------------------------------------

def bfs(grid, trace=False):
    """Breadth-First Search.

    Idea: look at all cells 1 step away, then all cells 2 steps away, and so
    on, like ripples in water. The first time we reach G, we got there in the
    fewest steps. BFS ignores mud: a step is a step.
    """
    queue = deque([grid.start])          # cells waiting to be looked at
    came_from = {grid.start: None}       # also works as our "already seen" list
    visited = []

    while queue:                         # keep going while there is work to do
        current = queue.popleft()        # take the OLDEST cell (first in, first out)
        visited.append(current)
        if trace:
            print(f"  look at {current}   queue: {list(queue)}")

        if current == grid.goal:
            path = build_path(came_from, current)
            return Result(path, path_cost(grid, path), len(visited), visited)

        for nxt in grid.neighbours(current):
            if nxt not in came_from:     # never seen before?
                came_from[nxt] = current # remember how we got here
                queue.append(nxt)        # look at it later

    return Result(None, None, len(visited), visited)   # queue empty: no route


# ---------------------------------------------------------------------------
# 2. Dijkstra: always continue from the cheapest place so far
# ---------------------------------------------------------------------------

def dijkstra(grid, trace=False):
    """Dijkstra's algorithm.

    Idea: like BFS, but instead of "oldest cell first" we always pick the
    cell that has been cheapest to reach so far. That way mud is avoided
    whenever going around is cheaper.

    The heap holds (cost so far, cell). heapq.heappop always returns the
    item with the SMALLEST cost.
    """
    best_cost = {grid.start: 0}          # cheapest known cost to reach each cell
    came_from = {grid.start: None}
    heap = [(0, grid.start)]
    done = set()                         # cells whose cheapest cost is final
    visited = []

    while heap:
        cost_so_far, current = heapq.heappop(heap)

        if current in done:              # an older, more expensive copy: skip it
            continue
        done.add(current)
        visited.append(current)
        if trace:
            print(f"  look at {current}   cost so far: {cost_so_far}")

        if current == grid.goal:
            return Result(build_path(came_from, current), cost_so_far, len(visited), visited)

        for nxt in grid.neighbours(current):
            new_cost = cost_so_far + grid.cost(nxt)
            # Found a cheaper way to nxt than any we knew? Record it.
            if nxt not in best_cost or new_cost < best_cost[nxt]:
                best_cost[nxt] = new_cost
                came_from[nxt] = current
                heapq.heappush(heap, (new_cost, nxt))

    return Result(None, None, len(visited), visited)


# ---------------------------------------------------------------------------
# 3. A*: Dijkstra plus a sensible guess about the distance left
# ---------------------------------------------------------------------------

def astar(grid, trace=False):
    """A* search.

    Idea: Dijkstra looks in every direction equally. A* also adds a GUESS of
    how far the goal still is (the Manhattan distance), so cells that are
    heading towards G get picked first.

        priority = cost so far (g) + guess of cost left (h)

    Because the guess never says the goal is closer than it really is, A*
    still finds the cheapest route, but usually looks at far fewer cells.
    The code is the same as dijkstra() except for the lines marked  # A*.
    """
    best_cost = {grid.start: 0}
    came_from = {grid.start: None}
    heap = [(manhattan(grid.start, grid.goal), 0, grid.start)]   # A*: (g + h, g, cell)
    done = set()
    visited = []

    while heap:
        _priority, cost_so_far, current = heapq.heappop(heap)

        if current in done:
            continue
        done.add(current)
        visited.append(current)
        if trace:
            guess = manhattan(current, grid.goal)
            print(f"  look at {current}   cost so far: {cost_so_far}   guess left: {guess}")

        if current == grid.goal:
            return Result(build_path(came_from, current), cost_so_far, len(visited), visited)

        for nxt in grid.neighbours(current):
            new_cost = cost_so_far + grid.cost(nxt)
            if nxt not in best_cost or new_cost < best_cost[nxt]:
                best_cost[nxt] = new_cost
                came_from[nxt] = current
                priority = new_cost + manhattan(nxt, grid.goal)        # A*: add the guess
                heapq.heappush(heap, (priority, new_cost, nxt))

    return Result(None, None, len(visited), visited)


ALGORITHMS = {"bfs": bfs, "dijkstra": dijkstra, "astar": astar}


# ---------------------------------------------------------------------------
# Command line
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Find the shortest path on a text map")
    parser.add_argument("map", type=Path, help="map file, e.g. maps/campus.txt")
    parser.add_argument("--algo", choices=["bfs", "dijkstra", "astar", "all"], default="all")
    parser.add_argument("--show-explored", action="store_true",
                        help="mark every cell the algorithm looked at with 'o'")
    parser.add_argument("--trace", action="store_true",
                        help="print every step (best on small maps like maps/tiny.txt)")
    args = parser.parse_args()

    grid = Grid(args.map.read_text(encoding="utf-8"))
    names = ["bfs", "dijkstra", "astar"] if args.algo == "all" else [args.algo]

    for name in names:
        print(f"--- {name} ---")
        result = ALGORITHMS[name](grid, trace=args.trace)
        if result.path is None:
            print(f"No path. Looked at {result.explored} cells.\n")
            continue
        visited = result.visited if args.show_explored else None
        print(grid.draw(result.path, visited))
        print(f"steps={len(result.path) - 1}  cost={result.cost}  cells looked at={result.explored}\n")


if __name__ == "__main__":
    main()
