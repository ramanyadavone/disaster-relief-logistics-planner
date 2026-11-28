# Disaster Relief Logistics Planner

Disaster relief route and network planning using graph algorithms from the Analysis of Algorithms Lab (245AD4-21).
Every algorithm is implemented by hand in `algorithms.py` (no NetworkX calls); NetworkX is used only inside the tests as an independent oracle.

| Algorithm | Lab experiment | Used for |
|---|---|---|
| Quicksort | Exp 1 | Sorting roads inside Kruskal |
| Topological sort (Kahn) | Exp 3a | Ordering dependent rescue tasks |
| Warshall closure | Exp 3b | Reachability between all pairs after blockages |
| 0/1 Knapsack (DP) | Exp 4 | Choosing supplies for a vehicle |
| Dijkstra | Exp 5 | Fastest routes from the relief camp |
| Kruskal | Exp 6 | Cheapest emergency road network |
| BFS / DFS | Exp 7 | Reachable and cut-off areas |
| Prim | Exp 8 | Second MST method, compared with Kruskal |
| Floyd | Exp 9 | All-pairs distances |

## Run
```bash
pip install -r requirements.txt
streamlit run app.py          # interactive demo
python -m pytest tests -v     # 9 correctness tests
python benchmark.py           # runtime experiments -> results/*.csv
python make_figures.py        # figures and results/summary.txt
```

## Data note
The sample dataset in `data.py` is illustrative; road lengths are not surveyed distances.

## Team
Raman Yadav (PCEA24AD047), Ayush Yadav (PCEA24AD009), Rahul Choudhary (PCEA24AD044) - Group 5ADMT11
