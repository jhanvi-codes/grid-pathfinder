# Algorithms

The grid is treated as a graph: each open cell is a node, connected to its
up/down/left/right neighbours. Entering a cell costs 1, or 5 for mud.

| | BFS | Dijkstra | A\* |
|---|---|---|---|
| Data structure | Queue (`deque`) | Min-heap | Min-heap |
| Optimal for | Fewest **steps** | Lowest **cost** | Lowest **cost** |
| Uses terrain cost | No | Yes | Yes |
| Heuristic | — | none (h = 0) | Manhattan distance |
| Time | O(V + E) | O((V + E) log V) | O((V + E) log V), usually far less explored |

## Why A\* explores less
A\* orders the heap by `g + h`: cost so far plus an estimate of the cost
remaining. The Manhattan distance never overestimates (every move costs at
least 1 and only 4 directions are allowed), so it is **admissible**, and A\*
still returns an optimal path while skipping cells that point away from the goal.

Dijkstra is A\* with `h = 0`, which is why both share one function,
`_best_first`, in the code.

## Why BFS can be wrong here
BFS finds the path with the fewest moves. If that path goes through mud, it
can cost more than a longer path around. The `test_dijkstra_avoids_mud` test
shows this on a 2×3 map.

## Path reconstruction
Each algorithm stores `came_from[cell] = previous cell`. When the goal is
reached, we walk back from the goal to the start and reverse the list.
