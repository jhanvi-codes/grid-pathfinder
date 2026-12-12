# Algorithms reference

New to this? Start with [WALKTHROUGH.md](WALKTHROUGH.md). This page is the
summary to revise from.

## The map is a graph
- Each open cell is a **node** (also called a vertex).
- Two cells next to each other (up, down, left or right) are joined by an **edge**.
- Stepping onto a cell has a **weight** (cost): 1 for ground, 5 for mud.

So "shortest path on a grid" is the same problem as "shortest path in a
weighted graph", which is what road maps, networks and games all solve.

## Comparison

| | BFS | Dijkstra | A\* |
|---|---|---|---|
| Waiting list | Queue (`deque`), first in first out | Priority queue (`heapq`), smallest cost first | Priority queue, smallest cost + guess first |
| Shortest in terms of | Steps | Cost | Cost |
| Uses mud cost? | No | Yes | Yes |
| Uses a guess? | No | No | Yes (Manhattan distance) |
| Time | O(V + E) | O((V + E) log V) | O((V + E) log V) worst case, usually much less in practice |
| Cells looked at on `campus.txt` | 156 | 152 | 90 |

V = number of cells, E = number of connections between them.

## Key terms
| Term | Meaning |
|------|---------|
| **Queue** | A line: add at the back, take from the front (FIFO). |
| **Priority queue / heap** | Always gives back the smallest item first. `heapq.heappush` adds, `heapq.heappop` takes the smallest. |
| **Visited / explored** | Cells the algorithm has taken out of its waiting list and looked at. |
| **`came_from`** | Dictionary that remembers, for each cell, the cell we stepped from. Used to rebuild the route. |
| **g (cost so far)** | Real cost from S to the current cell. |
| **h (heuristic)** | A guess of the cost left from the current cell to G. |
| **Manhattan distance** | \|row difference\| + \|column difference\|: grid distance ignoring walls. |
| **Admissible heuristic** | A guess that never says the goal is closer than it really is. Guarantees A\* finds the cheapest route. |

## When to use which
- **Every step costs the same?** Use BFS: it's the simplest and fastest.
- **Steps have different costs, and you have no idea where the goal is?** Use Dijkstra.
- **Steps have different costs, and you can estimate the distance to the goal?** Use A\*.

## How the three functions differ in the code
`dijkstra()` and `astar()` in `pathfinder.py` are almost line-for-line the
same. The only differences are the two lines marked `# A*`, which add
`manhattan(cell, goal)` to the priority. In fact, Dijkstra is just A\* with a
guess of 0 everywhere.

## Common exam / viva questions
1. *Why does BFS give the shortest path on an unweighted graph?* It visits
   cells in order of distance, so the first time it reaches G is via a route
   with the fewest steps.
2. *Why doesn't Dijkstra work with negative costs?* It assumes that once a
   cell is taken out of the heap, nothing can make it cheaper. A negative
   edge could break that.
3. *What happens if the A\* guess overestimates?* A\* may return a route that
   is not the cheapest (it can still be faster to find).
4. *What is the space complexity of BFS?* O(V): in the worst case the queue
   and `came_from` hold every cell.
