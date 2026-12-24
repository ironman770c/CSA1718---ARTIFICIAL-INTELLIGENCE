# CSA17 AI Assignment 1: Task 3 and Task 4

Hospital medicine-delivery robot: uninformed search with BFS, DFS and UCS.

**Student:** Hyderabad Mohammed Nawaz  
**Register number:** 192325060

## Files
| File | Contents |
|---|---|
| `Task3.pdf` | Time and space complexity derivations |
| `Task4.pdf` | Best, average and worst-case analysis |
| `task3_task4.py` | BFS, DFS, UCS and the experiments |
| `results.csv` | Measured results |
| `sample_output.txt` | Console output of the run that produced `results.csv` |

## Requirements
Python 3.11 or newer. No extra packages. About 2 GB of free RAM is advised for the 1,000,000-state test.

## Run
    python task3_task4.py

Quick check (small graphs only):

    python task3_task4.py --sizes 1000 10000

A run **overwrites** `results.csv` and `sample_output.txt` in the script's folder.
Run it from a normal terminal, not the debugger, which is much slower.

## Method
- Graph: corridor grid with travel times 1 to 10, plus one closed (unreachable) ward.
- Fixed seed: 192325060.
- Fixed test cases are averaged over 5 runs; the average case uses 20 random wards.
- `nodes_generated` = start node + successors examined.
- `max_frontier` = queue length (BFS), recursion depth (DFS), heap entries (UCS).
- Every returned route is checked against the graph.

The PDFs report the timings in the supplied `results.csv`. Node counts, frontier sizes and costs should repeat on a re-run; times depend on the computer.
