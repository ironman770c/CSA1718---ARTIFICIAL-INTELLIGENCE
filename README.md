# CSA17 Artificial Intelligence – Assignment 1

Topic: Hospital Medicine-Delivery Robot Search Strategies.

## Files
- `search_algorithms.py`: BFS, recursive DFS, UCS, correctness tests and five-run benchmarks.
- `benchmark_results.csv`: measured results for 1,000, 10,000, 100,000 and 1,000,000 states.
- `AI_Assignment_1_Hospital_Robot.docx`: editable report.
- `AI_Assignment_1_Hospital_Robot.pdf`: submission-ready report.

## Run
```bash
python search_algorithms.py
```
The program uses deterministic seed 17 (with graph-size offset) and runs each algorithm five times per graph size. It writes `benchmark_results.csv` in the current directory.

## Model notes
The generated graph is an undirected binary tree with positive edge travel costs 1–5. BFS minimizes hops, not weighted travel time. UCS minimizes total travel-time cost. Recursive DFS is included for comparison and is not guaranteed to be optimal.
