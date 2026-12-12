# Grid Pathfinder

Finds the shortest route across a text-based map using three graph search
algorithms — **BFS**, **Dijkstra** and **A\*** — and prints the route on the
map so you can compare them side by side.

## Map format
```
S  start        G  goal
#  wall         .  open ground (cost 1)
~  mud (cost 5)
```
An example campus map is in [maps/campus.txt](maps/campus.txt).

## Requirements
Python 3.9 or newer. No third-party packages.

## Usage
```bash
python pathfinder.py maps/campus.txt             # run all three
python pathfinder.py maps/campus.txt --algo astar
```
The route is drawn with `*`, followed by step count, total cost and how many
cells the algorithm had to explore.

## Running tests
```bash
python -m unittest -v
```

## Algorithms compared
See [docs/ALGORITHMS.md](docs/ALGORITHMS.md).

## Concepts practised
Graphs as grids, queues and priority queues (`heapq`), BFS, Dijkstra,
A\* with an admissible heuristic, path reconstruction.

## License
MIT
