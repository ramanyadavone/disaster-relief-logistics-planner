"""Generate figures and a text summary of results for the report."""
import csv, json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from algorithms import *
import data

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
BLUE, ORANGE, GREY, RED, GREEN = "#2a78d6", "#eb6834", "#9a9a95", "#c23b22", "#1b8a5a"
N = len(data.NODES)
POS = {0: (-2.4, 4.0), 1: (-0.1, -0.2), 2: (-5.0, 0.3), 3: (-3.2, 2.2), 4: (3.3, -2.3), 5: (5.0, -2.8),
       6: (1.6, -4.0), 7: (-3.2, -3.4), 8: (0.9, 2.2), 9: (3.7, 1.0), 10: (-1.5, -0.4), 11: (1.3, -1.0)}
COL = {"hub": "#1f3a93", "medical": GREEN, "supply": "#7a5cc7", "affected": ORANGE,
       "shelter": "#0e8c9c", "utility": "#8a7a1a", "junction": GREY}
SHORT = ["HQ", "Hospital", "Helipad", "Rail Depot", "Village A", "Village B", "Shelter",
         "Water Plant", "Bridge Jn", "Village C", "Substation", "Field Hosp."]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})


def draw(ax, edges, highlight=(), hl_color=BLUE, blocked=(), title="", labels=True, dim_others=True, source=None, cut=()):
    hl = {tuple(sorted(e[:2])) for e in highlight}
    bl = {tuple(sorted(b)) for b in blocked}
    for u, v, w in data.EDGES:
        key = (min(u, v), max(u, v))
        (x1, y1), (x2, y2) = POS[u], POS[v]
        if key in bl:
            ax.plot([x1, x2], [y1, y2], color=RED, lw=1.6, ls=(0, (4, 3)), zorder=1)
            ax.text((x1 + x2) / 2, (y1 + y2) / 2, "✕", color=RED, ha="center", va="center", fontsize=11, fontweight="bold",
                    bbox=dict(fc="white", ec="none", pad=0.5), zorder=3)
            continue
        on = key in hl
        ax.plot([x1, x2], [y1, y2], color=hl_color if on else "#c9c9c4", lw=3.0 if on else 1.0, zorder=2 if on else 1,
                alpha=1 if (on or dim_others) else 0.5)
        if labels:
            ax.text((x1 + x2) / 2, (y1 + y2) / 2, str(w), fontsize=7, color="#444", ha="center", va="center",
                    bbox=dict(fc="white", ec="none", pad=0.6, alpha=0.9), zorder=3)
    for i in range(N):
        x, y = POS[i]
        edge = RED if i in cut else "white"
        ax.scatter([x], [y], s=520 if i == source else 360, c=COL[data.TYPES[i]], edgecolors=edge,
                   linewidths=2.5 if i in cut else 1.5, zorder=4)
        ax.text(x, y, str(i), color="white", ha="center", va="center", fontsize=8, fontweight="bold", zorder=5)
        ax.text(x, y - 0.42, SHORT[i], ha="center", va="top", fontsize=7.5, color="#222", zorder=7, bbox=dict(fc="white", ec="none", pad=0.4, alpha=0.85))
    ax.set_title(title, fontsize=10, fontweight="bold", loc="left", pad=10)
    ax.set_aspect("equal"); ax.axis("off"); ax.margins(0.08)


def legend_types(fig):
    from matplotlib.lines import Line2D
    items = [Line2D([0], [0], marker="o", color="w", markerfacecolor=c, markersize=8, label=t.capitalize())
             for t, c in COL.items()]
    fig.legend(handles=items, loc="lower center", ncol=7, frameon=False, fontsize=7.5)


def main():
    global out
    out = []
    def P(*a):
        s = " ".join(str(x) for x in a); print(s); out.append(s)

    g = build_graph(N, data.EDGES)

    # Fig 1: network map
    fig, ax = plt.subplots(figsize=(7.2, 6))
    draw(ax, data.EDGES, title="Road network of the study region (edge labels = km)")
    legend_types(fig); fig.tight_layout(rect=(0, 0.04, 1, 0.97)); fig.savefig(f"{R}/fig1_network.png", dpi=200); plt.close(fig)

    # Fig 2: Dijkstra shortest-path tree from HQ
    dist, par = dijkstra(g, 0)
    tree = [(par[v], v, 0) for v in range(N) if par[v] != -1]
    fig, ax = plt.subplots(figsize=(7.2, 6))
    draw(ax, tree, highlight=tree, title="Dijkstra: shortest-path tree from Relief Camp (HQ)", source=0)
    for v in range(1, N):
        x, y = POS[v]; ax.text(x, y - 0.8, f"{dist[v]} km", fontsize=8, color=BLUE, fontweight="bold", ha="center", va="top", zorder=6)
    legend_types(fig); fig.tight_layout(rect=(0, 0.04, 1, 0.97)); fig.savefig(f"{R}/fig2_dijkstra_tree.png", dpi=200); plt.close(fig)
    P("== Dijkstra from HQ ==")
    for v in range(1, N):
        P(f"{data.NODES[v]:<22} {dist[v]:>3} km   path: " + " -> ".join(SHORT[x] for x in path_to(par, 0, v)))

    # Fig 3: MST
    kmst, ktot = kruskal(g); pmst, ptot = prim(g)
    fig, axs = plt.subplots(1, 2, figsize=(11, 5.2))
    draw(axs[0], kmst, highlight=kmst, hl_color=GREEN, title=f"Kruskal MST (total {ktot} km)", labels=True)
    draw(axs[1], pmst, highlight=pmst, hl_color=GREEN, title=f"Prim MST from HQ (total {ptot} km)", labels=True)
    legend_types(fig); fig.tight_layout(rect=(0, 0.05, 1, 0.96)); fig.savefig(f"{R}/fig3_mst.png", dpi=200); plt.close(fig)
    total_all = sum(w for *_, w in data.EDGES)
    P("\n== MST ==")
    P("Kruskal edges:", [(SHORT[u], SHORT[v], w) for u, v, w in sorted(kmst, key=lambda e: e[2])], "total", ktot)
    P("Prim edges:   ", [(SHORT[u], SHORT[v], w) for u, v, w in sorted(pmst, key=lambda e: e[2])], "total", ptot)
    P(f"All roads total {total_all} km ({len(data.EDGES)} roads); MST keeps {len(kmst)} roads = {ktot} km, saving {total_all-ktot} km ({100*(total_all-ktot)/total_all:.1f}%)")
    P("Same edge set:", sorted((u, v) for u, v, _ in kmst) == sorted((u, v) for u, v, _ in pmst))

    # Fig 4: blocked road scenario -> re-route HQ to Village C (9)
    target = 9
    base = path_to(par, 0, target)
    blocked = [tuple(sorted((base[1], base[2])))] if len(base) > 2 else [tuple(sorted(base[:2]))]
    g2 = build_graph(N, data.EDGES, blocked)
    d2, p2 = dijkstra(g2, 0)
    new = path_to(p2, 0, target)
    fig, axs = plt.subplots(1, 2, figsize=(11, 5.2))
    draw(axs[0], list(zip(base, base[1:])), highlight=list(zip(base, base[1:])), title=f"Before: HQ → Village C = {dist[target]} km")
    draw(axs[1], list(zip(new, new[1:])), highlight=list(zip(new, new[1:])), hl_color=ORANGE, blocked=blocked,
         title=f"After blocking road {SHORT[blocked[0][0]]}–{SHORT[blocked[0][1]]}: {d2[target]} km")
    legend_types(fig); fig.tight_layout(rect=(0, 0.05, 1, 0.96)); fig.savefig(f"{R}/fig4_reroute.png", dpi=200); plt.close(fig)
    P("\n== Re-route ==")
    P("Before:", " -> ".join(SHORT[x] for x in base), dist[target], "km")
    P("Blocked road:", SHORT[blocked[0][0]], "-", SHORT[blocked[0][1]])
    P("After: ", " -> ".join(SHORT[x] for x in new), d2[target], "km  (+%d km)" % (d2[target] - dist[target]))

    # Fig 5: cut-off area after multiple blocks (isolate Village A=4 ? use Field Hospital 11)
    blk = [(1, 11), (6, 11), (9, 11), (10, 11)]  # all roads to the field hospital
    g3 = build_graph(N, data.EDGES, blk)
    comps = dfs_components(g3); reach = bfs_reachable(g3, 0)
    cut = sorted(set(range(N)) - set(reach))
    fig, ax = plt.subplots(figsize=(7.2, 6))
    draw(ax, [], blocked=blk, cut=cut, title="Connectivity check (DFS/BFS): Field Hospital cut off", source=0)
    legend_types(fig); fig.tight_layout(rect=(0, 0.04, 1, 0.97)); fig.savefig(f"{R}/fig5_cutoff.png", dpi=200); plt.close(fig)
    P("\n== Connectivity after blocking all roads to Field Hospital ==")
    P("Blocked:", [(SHORT[a], SHORT[b]) for a, b in blk])
    P("Components (DFS):", [[SHORT[x] for x in c] for c in comps])
    P("Reachable from HQ (BFS order):", [SHORT[x] for x in reach])
    P("Cut off:", [SHORT[x] for x in cut], "| network connected:", is_connected(g3), "| original connected:", is_connected(g))

    # Floyd table (selected) + Warshall
    fd, nxt = floyd(g)
    P("\n== Floyd all-pairs distance matrix (km) ==")
    P("     " + " ".join(f"{i:>3}" for i in range(N)))
    for i in range(N):
        P(f"{i:>3}: " + " ".join(f"{fd[i][j]:>3}" for j in range(N)))
    far = max(((fd[i][j], i, j) for i in range(N) for j in range(i + 1, N)))
    P("Longest shortest-path (network diameter):", far[0], "km between", SHORT[far[1]], "and", SHORT[far[2]],
      "via", " -> ".join(SHORT[x] for x in floyd_path(nxt, far[1], far[2])))
    ecc = sorted((max(fd[i]), i) for i in range(N))
    P("Most central location (min eccentricity):", SHORT[ecc[0][1]], ecc[0][0], "km")
    assert all(fd[0][v] == dist[v] for v in range(N))
    reachm = warshall(g3)
    P("Warshall closure on blocked network: pairs unreachable =", sum(not reachm[i][j] for i in range(N) for j in range(N)))
    json.dump(fd, open(f"{R}/floyd_matrix.json", "w"))

    # Topological sort
    order = topological_sort(len(data.TASKS), data.TASK_DEPS)
    P("\n== Rescue task order (Kahn topological sort) ==")
    for i, t in enumerate(order, 1): P(f"{i}. {data.TASKS[t]}")
    P("Cycle detection on A->B->C->A:", topological_sort(3, [(0, 1), (1, 2), (2, 0)]))

    # Knapsack vs greedy
    names = [s[0] for s in data.SUPPLIES]; wts = [s[1] for s in data.SUPPLIES]; vals = [s[2] for s in data.SUPPLIES]
    best, chosen = knapsack_01(wts, vals, data.VEHICLE_CAPACITY_KG)
    gr, cap, gv = [], data.VEHICLE_CAPACITY_KG, 0
    for i in sorted(range(len(wts)), key=lambda i: -vals[i] / wts[i]):
        if wts[i] <= cap: gr.append(i); cap -= wts[i]; gv += vals[i]
    P("\n== Supplies (capacity %d kg) ==" % data.VEHICLE_CAPACITY_KG)
    P("DP optimum:", best, "items:", [names[i] for i in chosen], "weight", sum(wts[i] for i in chosen))
    P("Greedy by value/weight:", gv, "items:", [names[i] for i in gr], "weight", sum(wts[i] for i in gr))

    # Benchmark plots
    def rd(name):
        with open(f"{R}/{name}.csv") as f: r = list(csv.DictReader(f))
        return {k: [float(x[k]) for x in r] for k in r[0]}
    sp = rd("shortest_paths")
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    ax.plot(sp["V"], sp["floyd_ms"], "-s", color=ORANGE, lw=2, ms=6, label="Floyd (all pairs)  O(V³)")
    ax.plot(sp["V"], sp["dijkstra_allsrc_ms"], "-o", color=BLUE, lw=2, ms=6, label="Dijkstra from every source  O(V(V+E)logV)")
    ax.plot(sp["V"], sp["dijkstra_1src_ms"], "-^", color=GREEN, lw=2, ms=6, label="Dijkstra, one source  O((V+E)logV)")
    ax.set_yscale("log"); ax.set_xlabel("Number of locations V  (edges E = 3V)"); ax.set_ylabel("Runtime (ms, log scale)")
    ax.set_title("Shortest-path runtime vs graph size", loc="left", fontweight="bold"); ax.grid(alpha=0.25); ax.legend(frameon=False, fontsize=8)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    fig.tight_layout(); fig.savefig(f"{R}/fig6_shortest_path_runtime.png", dpi=200); plt.close(fig)

    fig, axs = plt.subplots(1, 2, figsize=(10.5, 4.2))
    for ax, nm, ttl in ((axs[0], "mst_sparse", "Sparse graphs (E = 3V)"), (axs[1], "mst_dense", "Dense graphs (E ≈ V²/4)")):
        m = rd(nm)
        ax.plot(m["V"], m["kruskal_ms"], "-o", color=BLUE, lw=2, ms=6, label="Kruskal (own quicksort)")
        ax.plot(m["V"], m["prim_ms"], "-s", color=ORANGE, lw=2, ms=6, label="Prim (binary heap)")
        ax.plot(m["V"], m["kruskal_builtin_sort_ms"], "--^", color=GREEN, lw=1.6, ms=5, label="Kruskal (built-in sort)")
        ax.set_xlabel("Number of locations V"); ax.set_ylabel("Runtime (ms)"); ax.set_title(ttl, loc="left", fontweight="bold")
        ax.grid(alpha=0.25); ax.legend(frameon=False, fontsize=8)
        for s in ("top", "right"): ax.spines[s].set_visible(False)
    fig.tight_layout(); fig.savefig(f"{R}/fig7_mst_runtime.png", dpi=200); plt.close(fig)

    open(f"{R}/summary.txt", "w").write("\n".join(out))

if __name__ == '__main__':
    main()
