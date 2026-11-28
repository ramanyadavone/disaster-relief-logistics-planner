"""Graph algorithms for the Disaster Relief Logistics Planner.

Every algorithm is implemented by hand (no NetworkX calls).
Graphs are dicts: {node: [(neighbour, weight), ...]}; undirected graphs list
each edge in both directions. Nodes are integers 0..n-1.
"""
import heapq
from collections import deque

INF = float("inf")


# ---------- Exp 1: Quicksort (used to sort edges inside Kruskal) ----------
def quicksort(items, key=lambda x: x):
    """Quicksort with median-of-three pivot and 3-way partitioning.

    The 3-way (Dutch national flag) partition keeps it O(n log n) even when many
    keys are equal (common for edge weights). Recurses on the smaller side so the
    stack depth stays O(log n).
    """
    a = list(items)
    k = [key(x) for x in a]  # cache keys; sort a and k together

    def sort(lo, hi):
        while lo < hi:
            x, y, z = k[lo], k[(lo + hi) // 2], k[hi]
            pivot = max(min(x, y), min(max(x, y), z))  # median of three
            lt, i, gt = lo, lo, hi
            while i <= gt:
                if k[i] < pivot:
                    a[lt], a[i] = a[i], a[lt]; k[lt], k[i] = k[i], k[lt]
                    lt += 1; i += 1
                elif k[i] > pivot:
                    a[gt], a[i] = a[i], a[gt]; k[gt], k[i] = k[i], k[gt]
                    gt -= 1
                else:
                    i += 1
            # now a[lo:lt] < pivot, a[lt:gt+1] == pivot, a[gt+1:hi+1] > pivot
            if lt - lo < hi - gt:
                sort(lo, lt - 1)
                lo = gt + 1
            else:
                sort(gt + 1, hi)
                hi = lt - 1

    sort(0, len(a) - 1)
    return a


# ---------- Exp 5: Dijkstra ----------
def dijkstra(graph, source):
    """Return (dist, parent) from source. O((V+E) log V) with a binary heap."""
    n = len(graph)
    dist = [INF] * n
    parent = [-1] * n
    dist[source] = 0
    heap = [(0, source)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        for v, w in graph[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                parent[v] = u
                heapq.heappush(heap, (nd, v))
    return dist, parent


def path_to(parent, source, target):
    """Rebuild the path source -> target from a parent array ([] if unreachable)."""
    if target != source and parent[target] == -1:
        return []
    path = [target]
    while path[-1] != source:
        path.append(parent[path[-1]])
    return path[::-1]


# ---------- Exp 9: Floyd's all-pairs shortest paths ----------
def floyd(graph):
    """Return (dist matrix, next-hop matrix). O(V^3) time, O(V^2) space."""
    n = len(graph)
    d = [[INF] * n for _ in range(n)]
    nxt = [[-1] * n for _ in range(n)]
    for u in range(n):
        d[u][u] = 0
        nxt[u][u] = u
        for v, w in graph[u]:
            if w < d[u][v]:
                d[u][v] = w
                nxt[u][v] = v
    for k in range(n):
        dk = d[k]
        for i in range(n):
            dik = d[i][k]
            if dik == INF:
                continue
            di = d[i]
            for j in range(n):
                nd = dik + dk[j]
                if nd < di[j]:
                    di[j] = nd
                    nxt[i][j] = nxt[i][k]
    return d, nxt


def floyd_path(nxt, u, v):
    if nxt[u][v] == -1:
        return []
    path = [u]
    while u != v:
        u = nxt[u][v]
        path.append(u)
    return path


# ---------- Exp 3b: Warshall's transitive closure ----------
def warshall(graph):
    n = len(graph)
    reach = [[False] * n for _ in range(n)]
    for u in range(n):
        reach[u][u] = True
        for v, _ in graph[u]:
            reach[u][v] = True
    for k in range(n):
        for i in range(n):
            if reach[i][k]:
                for j in range(n):
                    if reach[k][j]:
                        reach[i][j] = True
    return reach


# ---------- Exp 6: Kruskal ----------
class DisjointSet:
    def __init__(self, n):
        self.p = list(range(n))
        self.r = [0] * n

    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]  # path halving
            x = self.p[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.r[ra] < self.r[rb]:
            ra, rb = rb, ra
        self.p[rb] = ra
        if self.r[ra] == self.r[rb]:
            self.r[ra] += 1
        return True


def edge_list(graph):
    """Unique undirected edges (u, v, w) with u < v."""
    return [(u, v, w) for u in range(len(graph)) for v, w in graph[u] if u < v]


def kruskal(graph):
    """Return (mst_edges, total_weight). Edges sorted by our own quicksort."""
    n = len(graph)
    ds = DisjointSet(n)
    mst, total = [], 0
    for u, v, w in quicksort(edge_list(graph), key=lambda e: e[2]):
        if ds.union(u, v):
            mst.append((u, v, w))
            total += w
            if len(mst) == n - 1:
                break
    return mst, total


# ---------- Exp 8: Prim ----------
def prim(graph, start=0):
    n = len(graph)
    seen = [False] * n
    mst, total = [], 0
    heap = [(0, start, -1)]
    while heap and len(mst) < n - 1 + 1:
        w, u, frm = heapq.heappop(heap)
        if seen[u]:
            continue
        seen[u] = True
        if frm != -1:
            mst.append((min(frm, u), max(frm, u), w))
            total += w
        for v, wt in graph[u]:
            if not seen[v]:
                heapq.heappush(heap, (wt, v, u))
    return mst, total


# ---------- Exp 7: BFS and DFS ----------
def bfs_reachable(graph, source):
    """Nodes reachable from source in BFS order."""
    seen = [False] * len(graph)
    seen[source] = True
    order, q = [], deque([source])
    while q:
        u = q.popleft()
        order.append(u)
        for v, _ in graph[u]:
            if not seen[v]:
                seen[v] = True
                q.append(v)
    return order


def dfs_components(graph):
    """Connected components of an undirected graph via iterative DFS."""
    n = len(graph)
    seen = [False] * n
    comps = []
    for s in range(n):
        if seen[s]:
            continue
        comp, stack = [], [s]
        seen[s] = True
        while stack:
            u = stack.pop()
            comp.append(u)
            for v, _ in graph[u]:
                if not seen[v]:
                    seen[v] = True
                    stack.append(v)
        comps.append(sorted(comp))
    return comps


def is_connected(graph):
    return len(dfs_components(graph)) == 1


# ---------- Exp 3a: Topological sort (Kahn's algorithm) ----------
def topological_sort(n, deps):
    """deps: list of (a, b) meaning a must finish before b. Returns order or None if cyclic."""
    adj = [[] for _ in range(n)]
    indeg = [0] * n
    for a, b in deps:
        adj[a].append(b)
        indeg[b] += 1
    q = deque(i for i in range(n) if indeg[i] == 0)
    order = []
    while q:
        u = q.popleft()
        order.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    return order if len(order) == n else None


# ---------- Exp 4: 0/1 Knapsack (dynamic programming) ----------
def knapsack_01(weights, values, capacity):
    """Return (best_value, chosen_indices). O(nW) time and space."""
    n = len(weights)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        wi, vi = weights[i - 1], values[i - 1]
        for c in range(capacity + 1):
            dp[i][c] = dp[i - 1][c]
            if wi <= c and dp[i - 1][c - wi] + vi > dp[i][c]:
                dp[i][c] = dp[i - 1][c - wi] + vi
    chosen, c = [], capacity
    for i in range(n, 0, -1):
        if dp[i][c] != dp[i - 1][c]:
            chosen.append(i - 1)
            c -= weights[i - 1]
    return dp[n][capacity], chosen[::-1]


# ---------- helpers for the planner ----------
def build_graph(n, edges, blocked=()):
    """Undirected graph from (u, v, w) edges, skipping blocked (u, v) roads."""
    blocked = {tuple(sorted(b)) for b in blocked}
    g = [[] for _ in range(n)]
    for u, v, w in edges:
        if tuple(sorted((u, v))) in blocked:
            continue
        g[u].append((v, w))
        g[v].append((u, w))
    return g
