"""Correctness tests. NetworkX is used here ONLY as an independent oracle."""
import itertools, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import networkx as nx
from algorithms import *
import data


def rand_graph(n, p, seed):
    rnd = random.Random(seed)
    edges = [(i, i + 1, rnd.randint(1, 20)) for i in range(n - 1)]  # spine => connected
    for u, v in itertools.combinations(range(n), 2):
        if v != u + 1 and rnd.random() < p:
            edges.append((u, v, rnd.randint(1, 20)))
    return edges


def to_nx(n, edges):
    G = nx.Graph(); G.add_nodes_from(range(n))
    for u, v, w in edges: G.add_edge(u, v, weight=w)
    return G


def test_dijkstra_floyd_match_oracle():
    for seed in range(20):
        n = 15
        edges = rand_graph(n, 0.2, seed)
        g, G = build_graph(n, edges), to_nx(n, edges)
        fd, _ = floyd(g)
        for s in range(n):
            d, par = dijkstra(g, s)
            ref = nx.single_source_dijkstra_path_length(G, s)
            for t in range(n):
                assert d[t] == ref[t] == fd[s][t]
                p = path_to(par, s, t)
                assert sum(G[a][b]["weight"] for a, b in zip(p, p[1:])) == d[t]


def test_floyd_path_reconstruction():
    n = 12; edges = rand_graph(n, 0.25, 5); g = build_graph(n, edges)
    d, nxt = floyd(g)
    for u in range(n):
        for v in range(n):
            p = floyd_path(nxt, u, v)
            w = {tuple(sorted((a, b))): c for a, b, c in edges}
            assert sum(w[tuple(sorted(e))] for e in zip(p, p[1:])) == d[u][v]


def test_mst_match_oracle():
    for seed in range(30):
        n = 20; edges = rand_graph(n, 0.3, seed)
        g, G = build_graph(n, edges), to_nx(n, edges)
        ref = sum(d["weight"] for *_, d in nx.minimum_spanning_edges(G, data=True))
        kt, pt = kruskal(g)[1], prim(g)[1]
        assert kt == pt == ref
        assert len(kruskal(g)[0]) == len(prim(g)[0]) == n - 1


def test_quicksort():
    rnd = random.Random(1)
    for n in (0, 1, 2, 10, 500):
        a = [rnd.randint(-50, 50) for _ in range(n)]
        assert quicksort(a) == sorted(a)
    assert quicksort(list(range(2000))) == list(range(2000))      # already sorted
    assert quicksort([5] * 1000) == [5] * 1000                    # all equal


def test_bfs_dfs_connectivity():
    g = build_graph(6, [(0, 1, 1), (1, 2, 1), (3, 4, 1)])
    assert sorted(bfs_reachable(g, 0)) == [0, 1, 2]
    assert dfs_components(g) == [[0, 1, 2], [3, 4], [5]]
    assert not is_connected(g)
    assert is_connected(build_graph(*(len(data.NODES), data.EDGES)))


def test_warshall_matches_bfs():
    g = build_graph(6, [(0, 1, 1), (1, 2, 1), (3, 4, 1)])
    r = warshall(g)
    for s in range(6):
        assert {t for t in range(6) if r[s][t]} == set(bfs_reachable(g, s))


def test_topological_sort():
    order = topological_sort(len(data.TASKS), data.TASK_DEPS)
    pos = {t: i for i, t in enumerate(order)}
    assert all(pos[a] < pos[b] for a, b in data.TASK_DEPS)
    assert topological_sort(3, [(0, 1), (1, 2), (2, 0)]) is None


def test_knapsack_bruteforce():
    rnd = random.Random(3)
    for _ in range(30):
        n = 8
        w = [rnd.randint(1, 15) for _ in range(n)]; v = [rnd.randint(1, 30) for _ in range(n)]
        cap = rnd.randint(5, 40)
        best = max(sum(v[i] for i in range(n) if m >> i & 1)
                   for m in range(1 << n) if sum(w[i] for i in range(n) if m >> i & 1) <= cap)
        got, chosen = knapsack_01(w, v, cap)
        assert got == best and sum(w[i] for i in chosen) <= cap and sum(v[i] for i in chosen) == got


def test_blocked_road_disconnects():
    n = len(data.NODES)
    g = build_graph(n, data.EDGES, blocked=[(0, 1), (1, 6), (1, 11)])  # isolate the hospital
    assert not is_connected(g)
    assert [1] in dfs_components(g)
