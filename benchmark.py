"""Runtime experiments: Dijkstra vs Floyd, Kruskal vs Prim. Writes CSVs to results/."""
import csv, random, statistics, time, itertools, os
from algorithms import build_graph, dijkstra, floyd, kruskal, prim, edge_list, DisjointSet


def kruskal_builtin_sort(graph):
    """Kruskal using Python's built-in sort: isolates the effect of the sorting step."""
    ds, total, cnt = DisjointSet(len(graph)), 0, 0
    for u, v, w in sorted(edge_list(graph), key=lambda e: e[2]):
        if ds.union(u, v):
            total += w; cnt += 1
            if cnt == len(graph) - 1:
                break
    return total

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")


def random_connected(n, m, seed):
    """Connected random graph: random spanning tree + extra edges up to m edges."""
    rnd = random.Random(seed)
    perm = list(range(n)); rnd.shuffle(perm)
    es = {}
    for i in range(1, n):
        u, v = perm[i], perm[rnd.randrange(i)]
        es[(min(u, v), max(u, v))] = rnd.randint(1, 100)
    maxm = n * (n - 1) // 2
    m = min(m, maxm)
    while len(es) < m:
        u, v = rnd.randrange(n), rnd.randrange(n)
        if u != v:
            es.setdefault((min(u, v), max(u, v)), rnd.randint(1, 100))
    return [(u, v, w) for (u, v), w in es.items()]


def timeit(fn, reps):
    ts = []
    for _ in range(reps):
        t = time.perf_counter(); fn(); ts.append(time.perf_counter() - t)
    return statistics.median(ts) * 1000  # ms


def run():
    os.makedirs(OUT, exist_ok=True)
    # --- A: shortest paths (sparse graph, E = 3V)
    rows = []
    for n in (20, 40, 60, 80, 100, 120, 160):
        g = build_graph(n, random_connected(n, 3 * n, seed=n))
        d1 = timeit(lambda: dijkstra(g, 0), 7)
        dn = timeit(lambda: [dijkstra(g, s) for s in range(n)], 3)
        fl = timeit(lambda: floyd(g), 3)
        rows.append((n, 3 * n, round(d1, 4), round(dn, 3), round(fl, 3)))
        print("SP", rows[-1], flush=True)
    with open(f"{OUT}/shortest_paths.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["V", "E", "dijkstra_1src_ms", "dijkstra_allsrc_ms", "floyd_ms"]); w.writerows(rows)

    # --- B: MST sparse (E=3V) and dense (E ~ V^2/4)
    for name, mfun, ns in (("sparse", lambda n: 3 * n, (200, 400, 800, 1600, 3200)),
                           ("dense", lambda n: n * n // 4, (100, 200, 300, 400, 600))):
        rows = []
        for n in ns:
            m = mfun(n)
            g = build_graph(n, random_connected(n, m, seed=n + 1))
            k = timeit(lambda: kruskal(g), 3)
            p = timeit(lambda: prim(g), 3)
            kb = timeit(lambda: kruskal_builtin_sort(g), 3)
            assert kruskal(g)[1] == prim(g)[1] == kruskal_builtin_sort(g)
            rows.append((n, m, round(k, 3), round(p, 3), round(kb, 3)))
            print("MST", name, rows[-1], flush=True)
        with open(f"{OUT}/mst_{name}.csv", "w", newline="") as f:
            w = csv.writer(f); w.writerow(["V", "E", "kruskal_ms", "prim_ms", "kruskal_builtin_sort_ms"]); w.writerows(rows)


if __name__ == "__main__":
    run()
