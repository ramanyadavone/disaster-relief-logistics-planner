"""Streamlit demo: Disaster Relief Logistics Planner.  Run:  streamlit run app.py"""
import streamlit as st
import matplotlib.pyplot as plt
import data
from algorithms import (build_graph, dijkstra, path_to, floyd, floyd_path, kruskal, prim,
                        bfs_reachable, dfs_components, topological_sort, knapsack_01)
import make_figures as mf  # reuses the drawing helpers (runs figure generation once on import)

N = len(data.NODES)
st.set_page_config(page_title="Disaster Relief Logistics Planner", layout="wide")
st.title("Disaster Relief Logistics Planner")
st.caption("Graph algorithms from the Analysis of Algorithms lab, applied to relief planning.")

road_labels = [f"{data.NODES[u]} – {data.NODES[v]} ({w} km)" for u, v, w in data.EDGES]
default_block = [int(x) for x in st.query_params.get_all("block") if x.isdigit() and int(x) < len(road_labels)]
blocked_idx = st.sidebar.multiselect("Block roads", range(len(road_labels)), default=default_block,
                                     format_func=lambda i: road_labels[i])
blocked = [data.EDGES[i][:2] for i in blocked_idx]
g = build_graph(N, data.EDGES, blocked)
src = st.sidebar.selectbox("Relief source", range(N), format_func=lambda i: data.NODES[i])
tab = st.tabs(["Routes (Dijkstra)", "All pairs (Floyd)", "Network layout (Kruskal/Prim)", "Connectivity (BFS/DFS)", "Tasks and supplies"])

with tab[0]:
    dist, par = dijkstra(g, src)
    tree = [(par[v], v, 0) for v in range(N) if par[v] != -1]
    fig, ax = plt.subplots(figsize=(7, 5.5)); mf.draw(ax, tree, highlight=tree, blocked=blocked, source=src,
                                                      title="Shortest-path tree"); st.pyplot(fig)
    st.table({"Location": data.NODES, "Distance (km)": [("unreachable" if d == float("inf") else d) for d in dist],
              "Route": [" → ".join(mf.SHORT[x] for x in path_to(par, src, v)) for v in range(N)]})
with tab[1]:
    fd, nxt = floyd(g)
    a = st.selectbox("From", range(N), format_func=lambda i: data.NODES[i], key="a")
    b = st.selectbox("To", range(N), format_func=lambda i: data.NODES[i], key="b")
    p = floyd_path(nxt, a, b)
    st.write("Route:", " → ".join(mf.SHORT[x] for x in p) if p else "unreachable", "| distance:", fd[a][b])
    st.dataframe(fd)
with tab[2]:
    algo = st.radio("Algorithm", ["Kruskal", "Prim"], horizontal=True)
    if len(dfs_components(g)) > 1:
        st.warning("Network is disconnected - a spanning tree does not exist. Unblock a road.")
    else:
        mst, tot = (kruskal(g) if algo == "Kruskal" else prim(g, src))
        fig, ax = plt.subplots(figsize=(7, 5.5)); mf.draw(ax, mst, highlight=mst, hl_color=mf.GREEN,
                                                          title=f"{algo} MST - {tot} km"); st.pyplot(fig)
with tab[3]:
    st.markdown("**Reachable from source (BFS order):** " + ", ".join(mf.SHORT[x] for x in bfs_reachable(g, src)))
    comps = dfs_components(g)
    for k, c in enumerate(comps, 1):
        st.markdown(f"**Component {k} (DFS):** " + ", ".join(mf.SHORT[x] for x in c))
    if len(comps) == 1:
        st.success("Network is connected")
    else:
        st.error("Network is split - some areas are cut off")
with tab[4]:
    order = topological_sort(len(data.TASKS), data.TASK_DEPS)
    st.subheader("Rescue task order (topological sort)")
    for i, t in enumerate(order, 1):
        st.markdown(f"{i}. {data.TASKS[t]}")
    cap = st.slider("Vehicle capacity (kg)", 20, 250, data.VEHICLE_CAPACITY_KG)
    best, ch = knapsack_01([s[1] for s in data.SUPPLIES], [s[2] for s in data.SUPPLIES], cap)
    st.subheader("Best load (0/1 knapsack, DP)")
    st.markdown(f"**Total priority value {best}** - " + ", ".join(data.SUPPLIES[i][0] for i in ch))
