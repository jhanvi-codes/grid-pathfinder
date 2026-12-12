# Step-by-step walkthrough

This page follows each algorithm on a tiny 3×3 map, one step at a time.
To see the same output yourself, run:

```bash
python pathfinder.py maps/tiny.txt --trace
```

## The map

```
        col 0  col 1  col 2
row 0     S      .      .
row 1     .      #      .
row 2     ~      .      G
```

- Positions are written **(row, column)**, counting from 0. S is at (0, 0) and G is at (2, 2).
- Stepping onto `.` or `G` costs **1**. Stepping onto mud `~` costs **5**. `#` is a wall.
- There are two ways round the wall, and both take **4 steps**:
  - **Top route:** right, right, down, down. Cost 1 + 1 + 1 + 1 = **4**
  - **Bottom route:** down, down (into mud), right, right. Cost 1 + 5 + 1 + 1 = **8**

The cheapest route is the top one. Let's see which algorithms find it.

---

## 1. BFS (Breadth-First Search)

BFS keeps a **queue**, a line of cells waiting their turn. It always takes the
cell at the **front** of the line and adds new cells to the **back**. Its
neighbour order is up, down, left, right.

```
look at (0, 0)   queue: []
look at (1, 0)   queue: [(0, 1)]
look at (0, 1)   queue: [(2, 0)]
look at (2, 0)   queue: [(0, 2)]
look at (0, 2)   queue: [(2, 1)]
look at (2, 1)   queue: [(1, 2)]
look at (1, 2)   queue: [(2, 2)]
look at (2, 2)   queue: []
```

What happens, line by line:

1. **(0, 0)**: start at S. Its neighbours are (1, 0) below and (0, 1) to the
   right. Both go into the queue in that order (down comes before right).
   We note that both were reached from (0, 0).
2. **(1, 0)**: first in line. Its only new neighbour is the mud at (2, 0),
   which joins the back of the queue.
3. **(0, 1)**: adds (0, 2).
4. **(2, 0)**: the mud cell. **BFS doesn't care about cost**, so mud is just
   another cell. It adds (2, 1).
5. **(0, 2)**: adds (1, 2).
6. **(2, 1)**: its neighbour (2, 2) is G. G is reached for the first time
   here, so BFS writes down "G was reached from (2, 1)". It never changes this
   later.
7. **(1, 2)**: also touches G, but G was already seen, so nothing changes.
8. **(2, 2)**: this is G, so the search is over.

Result: **4 steps, cost 8**. BFS took the route through the mud. It promises
the fewest *steps*, and both routes have 4 steps. The mud route just came
first in its queue.

```
S o o        * = route    o = looked at, not on the route
* # o
* * G
```

---

## 2. Dijkstra

Dijkstra keeps a **priority queue** (Python's `heapq`). Instead of "first in
line goes next", the **cell that has been cheapest to reach so far** goes next.

```
look at (0, 0)   cost so far: 0
look at (0, 1)   cost so far: 1
look at (1, 0)   cost so far: 1
look at (0, 2)   cost so far: 2
look at (1, 2)   cost so far: 3
look at (2, 2)   cost so far: 4
```

1. **(0, 0)**, cost 0. Neighbours: (1, 0) costs 0 + 1 = 1, and (0, 1) costs 0 + 1 = 1.
2. **(0, 1)**, cost 1. (On a tie, `heapq` picks the smaller position, and (0, 1) < (1, 0).)
   Adds (0, 2) at cost 2.
3. **(1, 0)**, cost 1. Its neighbour is the mud (2, 0): 1 + **5** = **6**.
   It goes into the heap, but with a big number, so it has to wait.
4. **(0, 2)**, cost 2. Adds (1, 2) at cost 3.
5. **(1, 2)**, cost 3. Adds G at cost 4.
6. **(2, 2)**, cost 4. This is G. The mud cell (cost 6) never got its turn
   because something cheaper was always waiting.

Result: **4 steps, cost 4**. This is the cheapest route.

```
S * *
o # *
~ . G
```

> **Key idea:** when Dijkstra takes a cell out of the heap, no cheaper way to
> reach it exists, because every other waiting cell already costs at least as
> much. That's why the first time it takes out G, the route is the cheapest.

---

## 3. A\* (A-star)

A\* works exactly like Dijkstra, but sorts the heap by

```
priority = cost so far (g)  +  guess of cost left (h)
```

The guess `h` is the **Manhattan distance**: how many up/down/left/right moves
to G if there were no walls. For (0, 0) it's |0 − 2| + |0 − 2| = 4.

```
look at (0, 0)   cost so far: 0   guess left: 4
look at (0, 1)   cost so far: 1   guess left: 3
look at (1, 0)   cost so far: 1   guess left: 3
look at (0, 2)   cost so far: 2   guess left: 2
look at (1, 2)   cost so far: 3   guess left: 1
look at (2, 2)   cost so far: 4   guess left: 0
```

On this tiny map A\* visits the same cells as Dijkstra, because every cell is
roughly "towards" G. On the bigger campus map the difference shows:

| | Cells looked at on `campus.txt` |
|---|---|
| BFS | 156 |
| Dijkstra | 152 |
| A\* | **90** |

Run `python pathfinder.py maps/campus.txt --show-explored` to see why. A\*
mostly skips the top-right and bottom-left corners, because the guess tells
it those areas lead away from G.

> **Why A\* still finds the cheapest route:** the guess never says G is
> *closer* than it really is (walls and mud only make the real distance
> longer). A guess with this property is called **admissible**, and it
> guarantees A\* returns the cheapest route.

---

## Rebuilding the route

While searching, every algorithm fills a dictionary called `came_from`:

```python
came_from = {(0, 0): None, (0, 1): (0, 0), (0, 2): (0, 1), (1, 2): (0, 2), (2, 2): (1, 2), ...}
```

To get the route, start at G and keep asking "where did I come from?":

```
(2, 2) -> (1, 2) -> (0, 2) -> (0, 1) -> (0, 0) -> None (stop)
```

Then reverse the list so it runs from S to G. That's the `build_path` function.

## Check yourself
1. Change the mud `~` in `tiny.txt` to `.`. What cost does BFS give now?
2. Put mud on the *top* route instead. Which route does BFS pick?
3. Why can't BFS handle mud properly, even in theory?
   *(Hint: BFS assumes every step costs the same.)*
