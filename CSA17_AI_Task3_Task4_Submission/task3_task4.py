"""CSA17 Artificial Intelligence - Assignment 1, Task 3 and Task 4.

Uninformed search for a hospital medicine-delivery robot: BFS (iterative,
queue), DFS (recursive) and UCS (iterative, priority queue).

Student : Hyderabad Mohammed Nawaz
Reg. No : 192325060

Needs Python 3.11 or newer. Standard library only.
Run     : python task3_task4.py
"""
import argparse
import csv
import gc
import heapq
import math
import platform
import random
import sys
import time
from collections import deque
from pathlib import Path

SEED = 192325060
SIZES = [1_000, 10_000, 100_000, 1_000_000]
RUNS = 5
RANDOM_GOALS = 20
HERE = Path(__file__).resolve().parent


# ---------------------------------------------------------------- graph
def build_graph(n, seed=SEED):
    """Hospital with n locations: n-1 junctions in a corridor grid and one
    closed ward (id n-1) with no corridor, used as the unreachable goal.
    Returns (adjacency list, grid width). Every corridor is two-way and has
    an integer travel time from 1 to 10."""
    rng = random.Random(seed + n)
    size = n - 1
    width = math.isqrt(size)
    adj = [[] for _ in range(n)]
    for u in range(size):
        right, down = u + 1, u + width
        for v in (right if right % width else None, down):
            if v is not None and v < size:
                cost = rng.randint(1, 10)
                adj[u].append((v, cost))
                adj[v].append((u, cost))
    for neighbours in adj:
        rng.shuffle(neighbours)          # unbiased successor order
    return adj, width


# ---------------------------------------------------------------- search
def make_result(parent, goal, found, generated, expanded, frontier):
    path = []
    if found:
        node = goal
        while node is not None:
            path.append(node)
            node = parent[node]
        path.reverse()
    return {"found": found, "path": path, "generated": generated,
            "expanded": expanded, "frontier": frontier}


def bfs(adj, start, goal):
    """Breadth-first graph search, goal test when a node is generated."""
    parent = {start: None}
    if start == goal:
        return make_result(parent, goal, True, 1, 0, 1)
    queue = deque([start])
    generated, expanded, frontier = 1, 0, 1
    while queue:
        u = queue.popleft()
        expanded += 1
        for v, _ in adj[u]:
            generated += 1
            if v not in parent:
                parent[v] = u
                if v == goal:
                    return make_result(parent, goal, True, generated,
                                       expanded, max(frontier, len(queue) + 1))
                queue.append(v)
        if len(queue) > frontier:
            frontier = len(queue)
    return make_result(parent, goal, False, generated, expanded, frontier)


def dfs(adj, start, goal):
    """Recursive depth-first graph search. 'frontier' is the deepest
    recursion stack reached, which is the memory proxy for DFS."""
    parent = {start: None}
    generated, expanded, deepest = 1, 0, 0

    def visit(u, depth):
        nonlocal generated, expanded, deepest
        if depth + 1 > deepest:
            deepest = depth + 1
        if u == goal:
            return True
        expanded += 1
        for v, _ in adj[u]:
            generated += 1
            if v not in parent:
                parent[v] = u
                if visit(v, depth + 1):
                    return True
        return False

    found = visit(start, 0)
    return make_result(parent, goal, found, generated, expanded, deepest)


def ucs(adj, start, goal):
    """Uniform-cost search with a binary heap, goal test on removal."""
    parent = {start: None}
    best = {start: 0}
    heap = [(0, start)]
    generated, expanded, frontier = 1, 0, 1
    while heap:
        g, u = heapq.heappop(heap)
        if g > best[u]:
            continue                      # stale (superseded) entry
        if u == goal:
            return make_result(parent, goal, True, generated, expanded, frontier)
        expanded += 1
        for v, cost in adj[u]:
            generated += 1
            new_g = g + cost
            if v not in best or new_g < best[v]:
                best[v] = new_g
                parent[v] = u
                heapq.heappush(heap, (new_g, v))
        if len(heap) > frontier:
            frontier = len(heap)
    return make_result(parent, goal, False, generated, expanded, frontier)


ALGORITHMS = [("BFS", bfs), ("DFS", dfs), ("UCS", ucs)]


# ---------------------------------------------------------------- testing
def path_cost(adj, path):
    """Recompute the cost of a route and fail if it uses a missing corridor."""
    total = 0
    for u, v in zip(path, path[1:]):
        costs = [c for w, c in adj[u] if w == v]
        if not costs:
            raise RuntimeError(f"invalid route: no corridor {u}-{v}")
        total += min(costs)
    return total


def timed(search, adj, start, goal, runs):
    times, result = [], None
    for _ in range(runs):
        gc.collect()
        gc.disable()
        t0 = time.perf_counter()
        result = search(adj, start, goal)
        times.append((time.perf_counter() - t0) * 1000)
        gc.enable()
    return result, sum(times) / len(times)


def check(adj, result, start, goal, reachable):
    if result["found"] != reachable:
        raise RuntimeError("wrong reachability answer")
    if reachable and (result["path"][0] != start or result["path"][-1] != goal):
        raise RuntimeError("route has wrong end points")


def test_cases(adj, width, n):
    """(name, start, goal, reachable). The pharmacy is at the grid centre."""
    size = n - 1
    start = (size // width // 2) * width + width // 2
    near = adj[start][0][0]               # first successor: best case
    return [
        ("start_equals_goal", start, start, True),
        ("reachable_adjacent", start, near, True),
        ("reachable_far_corner", start, size - 1, True),
        ("unreachable_closed_ward", start, n - 1, False),
    ]


def run_size(n, runs, goals, emit):
    t0 = time.perf_counter()
    adj, width = build_graph(n)
    build_ms = (time.perf_counter() - t0) * 1000
    edges = sum(map(len, adj)) // 2
    emit(f"\n=== {n:,} states | {edges:,} corridors | grid width {width} | "
         f"preprocessing {build_ms:.1f} ms ===")
    cases = test_cases(adj, width, n)
    start = cases[0][1]
    rows = []

    def row(case, name, values):
        rows.append({"states": n, "edges": edges, "case": case,
                     "algorithm": name, **values,
                     "preprocess_ms": round(build_ms, 1), "seed": SEED})

    for case, s, goal, reachable in cases:
        optimal = ucs(adj, s, goal)
        optimal_cost = path_cost(adj, optimal["path"]) if reachable else ""
        for name, search in ALGORITHMS:
            res, ms = timed(search, adj, s, goal, runs)
            check(adj, res, s, goal, reachable)
            cost = path_cost(adj, res["path"]) if res["found"] else ""
            row(case, name, {
                "found": res["found"],
                "nodes_generated": res["generated"],
                "nodes_expanded": res["expanded"],
                "max_frontier": res["frontier"],
                "solution_depth": len(res["path"]) - 1 if res["found"] else "",
                "path_cost": cost, "optimal_cost": optimal_cost,
                "cost_optimal": cost == optimal_cost if reachable else "",
                "avg_time_ms": round(ms, 4), "runs": runs})

    # Average case: the same random reachable wards for all three algorithms.
    rng = random.Random(SEED)
    wards = [rng.randrange(n - 1) for _ in range(goals)]
    optimal_costs = [path_cost(adj, ucs(adj, start, w)["path"]) for w in wards]
    for name, search in ALGORITHMS:
        totals = dict.fromkeys(["gen", "exp", "front", "depth", "cost", "ms"], 0)
        optimal_hits = 0
        for ward, best_cost in zip(wards, optimal_costs):
            res, ms = timed(search, adj, start, ward, 1)
            check(adj, res, start, ward, True)
            cost = path_cost(adj, res["path"])
            optimal_hits += cost == best_cost
            for key, value in zip(totals, (res["generated"], res["expanded"],
                                           res["frontier"], len(res["path"]) - 1,
                                           cost, ms)):
                totals[key] += value
        mean = {k: v / goals for k, v in totals.items()}
        row("average_random_goals", name, {
            "found": True,
            "nodes_generated": round(mean["gen"], 1),
            "nodes_expanded": round(mean["exp"], 1),
            "max_frontier": round(mean["front"], 1),
            "solution_depth": round(mean["depth"], 1),
            "path_cost": round(mean["cost"], 1),
            "optimal_cost": round(sum(optimal_costs) / goals, 1),
            "cost_optimal": f"{optimal_hits}/{goals}",
            "avg_time_ms": round(mean["ms"], 4), "runs": goals})

    emit(f"{'case':<24}{'alg':<4}{'found':<6}{'generated':>11}{'expanded':>11}"
         f"{'frontier':>10}{'depth':>9}{'cost':>10}{'optimal':>8}{'time ms':>11}")
    for r in rows:
        emit(f"{r['case']:<24}{r['algorithm']:<4}{str(r['found']):<6}"
             f"{r['nodes_generated']:>11}{r['nodes_expanded']:>11}"
             f"{r['max_frontier']:>10}{r['solution_depth']!s:>9}"
             f"{r['path_cost']!s:>10}{r['cost_optimal']!s:>8}"
             f"{r['avg_time_ms']:>11.3f}")
    return rows


def cheap_edge_demo(emit, length=1000):
    """UCS worst case: a direct corridor of cost = length competes with a
    chain of 'length' corridors of cost 1 that leads to a dead end."""
    n = length + 2
    goal = n - 1
    adj = [[] for _ in range(n)]
    edges = [(i, i + 1, 1) for i in range(length)] + [(0, goal, length)]
    for u, v, c in edges:
        adj[u].append((v, c))
        adj[v].append((u, c))
    emit(f"\n=== Cheap-edge detour: goal is 1 step away, cost {length} ===")
    for name, search in ALGORITHMS:
        r = search(adj, 0, goal)
        emit(f"{name}: expanded={r['expanded']}, generated={r['generated']}, "
             f"cost={path_cost(adj, r['path'])}")


def main():
    if sys.version_info < (3, 11):
        sys.exit("Please use Python 3.11 or newer (needed for deep recursion).")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sizes", type=int, nargs="+", default=SIZES)
    ap.add_argument("--runs", type=int, default=RUNS)
    ap.add_argument("--goals", type=int, default=RANDOM_GOALS)
    args = ap.parse_args()
    if args.runs < 5 or args.goals < 1 or min(args.sizes) < 10:
        ap.error("need --runs >= 5, --goals >= 1 and every size >= 10")
    sys.setrecursionlimit(max(args.sizes) + 1000)

    log = []

    def emit(line):
        print(line, flush=True)
        log.append(line)

    emit("CSA17 AI Assignment 1 - Task 3 and Task 4 experiments")
    emit("Hyderabad Mohammed Nawaz (192325060)")
    emit(f"Python {platform.python_version()} on {platform.system()} | "
         f"seed={SEED} | runs={args.runs} | random goals={args.goals}")
    rows = []
    for n in args.sizes:
        rows += run_size(n, args.runs, args.goals, emit)
    cheap_edge_demo(emit)
    emit("\nAll routes and reachability answers passed validation.")

    with open(HERE / "results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    emit("Saved results.csv and sample_output.txt")
    (HERE / "sample_output.txt").write_text("\n".join(log) + "\n",
                                            encoding="utf-8")


if __name__ == "__main__":
    main()
