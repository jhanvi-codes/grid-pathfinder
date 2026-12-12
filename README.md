# Grid Pathfinder

How does Google Maps find the quickest route? How does a game character walk
around walls to reach you? Both use **search algorithms** like the three in
this project.

This program reads a map made of text, finds the shortest way from **S** to
**G** using **BFS**, **Dijkstra** and **A\*** ("A-star"), and draws the route
so you can compare them. The code is heavily commented and written for
first-year students. You only need to know loops, lists and dictionaries.

```
S*********#.........
.######..*#..~~~~...      S = start     G = goal
......#..*#..~~~~...      # = wall      . = ground (cost 1)
......#..****~~~~...      ~ = mud (cost 5)
..#####...#.*~~~~...      * = the route that was found
..........#.********
#######.###.#######*
..........#........*
.~~~~~~~~.#..######*
..........#........G
```

## The three algorithms in one line each
| Algorithm | How it explores | Finds |
|-----------|-----------------|-------|
| **BFS** | In rings: everything 1 step away, then 2 steps, then 3… | The route with the **fewest steps** (ignores mud) |
| **Dijkstra** | Always carries on from the **cheapest** place reached so far | The **cheapest** route |
| **A\*** | Like Dijkstra, but also **guesses** how far the goal is and heads that way first | The **cheapest** route, while checking fewer cells |

## Quick start
You need Python 3.9 or newer. Nothing to install.

```bash
# Run all three algorithms on the campus map
python pathfinder.py maps/campus.txt

# Also show every cell each algorithm looked at (marked 'o')
python pathfinder.py maps/campus.txt --show-explored

# Watch every single step on a tiny 3x3 map
python pathfinder.py maps/tiny.txt --trace

# Run just one algorithm
python pathfinder.py maps/campus.txt --algo astar
```

## Try this
1. Run `python pathfinder.py maps/campus.txt --show-explored`. Count the `o`
   marks: BFS looks at 156 cells, Dijkstra 152, A\* only 90. All three find a
   route of the same cost.
2. Run `python pathfinder.py maps/tiny.txt --trace`. BFS walks straight
   through the mud (cost 8). Dijkstra and A\* go around it (cost 4).
   [docs/WALKTHROUGH.md](docs/WALKTHROUGH.md) explains every line of that output.
3. Make your own map: copy `maps/campus.txt`, move the walls, add mud, and run it.
   Can you build a map where BFS and Dijkstra take completely different routes?

## Reading the code
Open [pathfinder.py](pathfinder.py) and read it from top to bottom:

1. **`Grid`**: loads the map and answers "can I walk here?", "how much does
   this cell cost?" and "who are my neighbours?"
2. **`build_path`**: rebuilds the route at the end by following "where did I
   come from?" links backwards from G to S.
3. **`bfs`**: uses a **queue** (first in, first out).
4. **`dijkstra`**: uses a **priority queue** (always takes the cheapest).
5. **`astar`**: the same code as `dijkstra`, plus two lines that add a guess.
   They are marked `# A*`.

## Documentation
- [docs/WALKTHROUGH.md](docs/WALKTHROUGH.md): step-by-step run on the tiny map, explained line by line
- [docs/ALGORITHMS.md](docs/ALGORITHMS.md): how the algorithms compare, with complexity and key terms

## Running the tests
```bash
python -m unittest -v
```

## Project structure
```
grid-pathfinder/
├── pathfinder.py        the program (Grid + 3 algorithms + command line)
├── test_pathfinder.py   unit tests
├── maps/
│   ├── campus.txt       20x10 example map
│   └── tiny.txt         3x3 map used in the walkthrough
└── docs/
    ├── WALKTHROUGH.md
    └── ALGORITHMS.md
```

## Ideas to extend it
- Allow diagonal moves (add 4 more entries to `DIRECTIONS`)
- Add a new terrain type, such as water costing 10
- Animate the search by printing the map after every step
- Add a GUI with `tkinter` or `pygame`

## Concepts practised
Graphs, queues, priority queues (`heapq`), dictionaries, BFS, Dijkstra, A\*,
heuristics, path reconstruction.

## License
MIT
