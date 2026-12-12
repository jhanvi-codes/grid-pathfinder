import unittest
from pathlib import Path

from pathfinder import Grid, bfs, dijkstra, astar

OPEN = """
S...
....
...G
"""

MUD = """
S~G
...
"""

BLOCKED = """
S#G
.#.
"""


class TestPathfinder(unittest.TestCase):
    def test_open_grid_all_agree(self):
        g = Grid(OPEN)
        for fn in (bfs, dijkstra, astar):
            with self.subTest(fn=fn.__name__):
                r = fn(g)
                self.assertEqual(len(r.path) - 1, 5)
                self.assertEqual(r.cost, 5)

    def test_dijkstra_avoids_mud(self):
        g = Grid(MUD)
        self.assertEqual(bfs(g).cost, 6)      # straight through mud: 5 + 1
        self.assertEqual(dijkstra(g).cost, 4)  # around: down, right, right, up
        self.assertEqual(astar(g).cost, 4)

    def test_no_path(self):
        g = Grid(BLOCKED)
        for fn in (bfs, dijkstra, astar):
            self.assertIsNone(fn(g).path)

    def test_path_endpoints(self):
        g = Grid(OPEN)
        path = astar(g).path
        self.assertEqual(path[0], g.start)
        self.assertEqual(path[-1], g.goal)

    def test_astar_explores_no_more_than_dijkstra(self):
        g = Grid((Path(__file__).parent / "maps" / "campus.txt").read_text())
        d, a = dijkstra(g), astar(g)
        self.assertEqual(d.cost, a.cost)
        self.assertLessEqual(a.explored, d.explored)

    def test_missing_start(self):
        with self.assertRaises(ValueError):
            Grid("...G")

    def test_tiny_map_matches_walkthrough(self):
        # These numbers are the ones explained step by step in docs/WALKTHROUGH.md
        g = Grid((Path(__file__).parent / "maps" / "tiny.txt").read_text())
        b, d, a = bfs(g), dijkstra(g), astar(g)
        self.assertEqual((len(b.path) - 1, b.cost), (4, 8))   # BFS walks through the mud
        self.assertEqual((len(d.path) - 1, d.cost), (4, 4))   # Dijkstra goes around it
        self.assertEqual((len(a.path) - 1, a.cost), (4, 4))

    def test_visited_list_matches_count(self):
        g = Grid(OPEN)
        for fn in (bfs, dijkstra, astar):
            r = fn(g)
            self.assertEqual(len(r.visited), r.explored)
            self.assertEqual(r.visited[0], g.start)

    def test_draw_marks_path_and_explored(self):
        g = Grid("S.G\n...")
        r = bfs(g)
        self.assertEqual(g.draw(r.path), "S*G\n...")
        self.assertIn("o", g.draw(r.path, r.visited))


if __name__ == "__main__":
    unittest.main()
