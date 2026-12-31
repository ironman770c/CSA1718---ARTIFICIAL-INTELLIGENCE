import csv, gc, json, random, sys, time, platform
from pathlib import Path
import networkx as nx
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from search import *

sys.setrecursionlimit(10000)
ROOT = Path(__file__).resolve().parent.parent
(ROOT / "res").mkdir(exist_ok=True); (ROOT / "fig").mkdir(exist_ok=True)
SIZES = [1_000, 10_000, 100_000, 1_000_000]
GOALS, REPEATS = 5, 5

def valid(adj, path, start, goal):
    return path[0] == start and path[-1] == goal and all(v in dict(adj[u]) for u, v in zip(path, path[1:]))

rows, tests, prep = [], [], []
for n in SIZES:
    adj_t = time.perf_counter(); adj, level = build_hospital(n); adj_t = time.perf_counter() - adj_t
    t = time.perf_counter(); comp = components(adj); comp_t = time.perf_counter() - t
    edges = sum(map(len, adj)) // 2
    prep.append({"n": n, "edges": edges, "degree": 2 * edges / len(adj), "depth": max(level), "build_s": adj_t, "comp_s": comp_t})
    gc.collect(); gc.freeze()
    top = max(level)
    deepest = [v for v in range(n) if level[v] >= top - 1]
    goals = random.Random(SEED + 1).sample(deepest, GOALS)
    G = None
    if n <= 100_000:                      # independent reference answers
        G = nx.Graph(); G.add_weighted_edges_from((u, v, c) for u in range(len(adj)) for v, c in adj[u])
    results = {}
    for name, fn in ALGORITHMS.items():
        acc = []
        for goal in goals:
            times = []
            for _ in range(REPEATS):
                t = time.perf_counter(); path, st = fn(adj, 0, goal); times.append(time.perf_counter() - t)
            assert valid(adj, path, 0, goal)
            results[name, goal] = (len(path) - 1, cost(adj, path))
            acc.append({**st, "depth": len(path) - 1, "cost": cost(adj, path), "time": sum(times) / REPEATS})
        mean = lambda k: sum(a[k] for a in acc) / len(acc)
        rows.append({"n": n, "alg": name, **{k: mean(k) for k in ("generated", "expanded", "frontier", "stored", "depth", "cost", "time")},
                     "optimal_cost": sum(results[name, g][1] == ucs_cost for g, ucs_cost in
                                         [(g, cost(adj, ucs(adj, 0, g)[0])) for g in goals])})
        print(rows[-1], flush=True)
    for g in goals:
        assert results["BFS", g][0] == results["IDDFS", g][0]           # same fewest-moves depth
        if G is not None:
            assert results["UCS", g][1] == nx.dijkstra_path_length(G, 0, g)
            assert results["BFS", g][0] == nx.shortest_path_length(G, 0, g)
    # the three required test cases
    closed = n + 2
    for name, fn in ALGORITHMS.items():
        p, st = fn(adj, 7, 7)
        tests.append({"n": n, "alg": name, "case": "start = goal", "expected": "route [7]", "actual": str(p), "ok": p == [7]})
        if name == "IDDFS":
            if n == 1_000:
                t = time.perf_counter(); p, st = iddfs(adj, 0, closed, budget=2_000_000); t = time.perf_counter() - t
                tests.append({"n": n, "alg": name, "case": "unreachable, no precheck", "expected": "no route",
                              "actual": f"stopped at {st['generated'] - 1:,} calls ({t:.1f} s)", "ok": p is None})
            p = None if comp[0] != comp[closed] else iddfs(adj, 0, closed)[0]
            actual = "no route (precheck)"
        else:
            t = time.perf_counter(); p, st = fn(adj, 0, closed); t = time.perf_counter() - t
            actual = f"no route after {st['expanded']:,} expansions"
        tests.append({"n": n, "alg": name, "case": "unreachable goal", "expected": "no route", "actual": actual, "ok": p is None})
    del adj, G; gc.collect()

# recurrence check on a perfect 4-ary tree, goal = last leaf (worst case)
check = []
for d in range(1, 9):
    n = (4 ** (d + 1) - 1) // 3
    adj, _ = build_hospital(n, cross=0)
    _, st = iddfs(adj, 0, n - 1)
    formula = sum((4 ** (l + 1) - 1) // 3 for l in range(d + 1))
    check.append({"d": d, "measured": st["generated"], "formula": formula, "last_iter": (4 ** (d + 1) - 1) // 3})

density = []                              # what happens when the graph has more loops
for p_cross in (0, 0.15, 0.5, 1.0):
    adj, level = build_hospital(10_000, cross=p_cross)
    top = max(level); goals = random.Random(SEED + 1).sample([v for v in range(10_000) if level[v] >= top - 1], GOALS)
    row = {"cross": p_cross, "degree": sum(map(len, adj)) / len(adj)}
    for name, fn in ALGORITHMS.items():
        row[name] = sum(fn(adj, 0, g)[1]["generated"] for g in goals) / GOALS
    density.append(row); print(row, flush=True)

for key, label, file in [("generated", "nodes generated", "gen"), ("frontier", "maximum frontier (entries)", "front"), ("time", "mean time (s)", "time")]:
    plt.figure(figsize=(8, 3.8))
    for name, mark in zip(ALGORITHMS, "osd"):
        plt.loglog(SIZES, [r[key] for r in rows if r["alg"] == name], marker=mark, label=name)
    plt.xlabel("states in the hospital graph"); plt.ylabel(label); plt.grid(alpha=.3); plt.legend(); plt.tight_layout()
    plt.savefig(ROOT / f"fig/{file}.png", dpi=170); plt.close()
plt.figure(figsize=(8, 3.4))
plt.semilogy([c["d"] for c in check], [c["formula"] for c in check], label="formula")
plt.semilogy([c["d"] for c in check], [c["measured"] for c in check], "o", label="measured calls")
plt.xlabel("goal depth d"); plt.ylabel("IDDFS recursive calls"); plt.grid(alpha=.3); plt.legend(); plt.tight_layout()
plt.savefig(ROOT / "fig/recur.png", dpi=170); plt.close()

with open(ROOT / "res/performance.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0]); w.writeheader(); w.writerows(rows)
(ROOT / "res/search.json").write_text(json.dumps({"rows": rows, "tests": tests, "prep": prep, "check": check, "density": density, "seed": SEED,
    "python": platform.python_version()}, indent=1))
print(check); print(tests[:8])
