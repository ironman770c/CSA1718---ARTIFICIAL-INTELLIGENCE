"""Day-4 challenge: the robot knows only that it is at one of k junctions."""
import json, random, time
from collections import deque
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
(ROOT / "res").mkdir(exist_ok=True); (ROOT / "fig").mkdir(exist_ok=True)
SIZE, WALLS = 6, 0.18
MOVES = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}

def make_floor(seed):
    """Grid floor with blocked cells; keep the largest connected area."""
    rng = random.Random(seed)
    free = {(x, y) for x in range(SIZE) for y in range(SIZE) if rng.random() > WALLS}
    best, left = set(), set(free)
    while left:
        stack = [min(left)]; part = {stack[0]}
        while stack:
            x, y = stack.pop()
            for dx, dy in MOVES.values():
                q = (x + dx, y + dy)
                if q in free and q not in part:
                    part.add(q); stack.append(q)
        left -= part
        best = max(best, part, key=len)
    return best, rng

def step(floor, p, a):
    q = (p[0] + MOVES[a][0], p[1] + MOVES[a][1])
    return q if q in floor else p                 # bumping into a wall: stay

def percept(floor, p):
    return tuple(step(floor, p, a) == p for a in MOVES)    # which sides are blocked

def conformant(floor, start, dock, limit=3_000_000):
    """No sensor: breadth-first search over belief states."""
    target = frozenset([dock]); start = frozenset(start)
    queue = deque([(start, "")]); seen = {start}
    while queue:
        b, plan = queue.popleft()
        if b == target:
            return len(plan), len(seen), plan
        for a in MOVES:
            nb = frozenset(step(floor, p, a) for p in b)
            if nb not in seen:
                seen.add(nb); queue.append((nb, plan + a))
                if len(seen) > limit:
                    return None, len(seen), None
    return None, len(seen), None

def split(floor, b):
    groups = {}
    for p in b:
        groups.setdefault(percept(floor, p), []).append(p)
    return [frozenset(g) for g in groups.values()]

def with_sensor(floor, start, dock):
    """AND-OR search: choose an action (OR); handle every possible percept (AND).
    Values are the worst-case number of moves, computed until nothing changes."""
    roots = split(floor, start)
    table, todo = {}, list(roots)
    while todo:
        b = todo.pop()
        if b in table:
            continue
        table[b] = {a: split(floor, {step(floor, p, a) for p in b}) for a in MOVES}
        todo.extend(c for kids in table[b].values() for c in kids if c not in table)
    value = {frozenset([dock]): 0}; policy = {}
    depth = 0
    while any(r not in value for r in roots):
        depth += 1
        new = {}
        for b, acts in table.items():
            if b not in value:
                for a, kids in acts.items():
                    if all(c in value for c in kids):
                        new[b] = depth; policy[b] = a; break
        if not new:
            return None, len(table), policy
        value.update(new)
    return max(value[r] for r in roots), len(table), policy

def verify(floor, start, dock, policy):
    """Run the conditional plan from every possible true position."""
    for true in start:
        belief = next(g for g in split(floor, start) if true in g)
        for _ in range(500):
            if belief == {dock}:
                break
            a = policy[belief]; true = step(floor, true, a)
            belief = next(g for g in split(floor, {step(floor, p, a) for p in belief}) if true in g)
        if true != dock:
            return False
    return True

if __name__ == "__main__":
    rows = []
    for k in (2, 4, 8):
        got = []
        seed = 0
        while len(got) < 10:
            floor, rng = make_floor(seed); seed += 1
            cells = sorted(floor); dock = cells[0]
            start = rng.sample(cells[1:], k)
            t = time.perf_counter(); l1, n1, plan = conformant(floor, start, dock); t1 = time.perf_counter() - t
            t = time.perf_counter(); l2, n2, pol = with_sensor(floor, start, dock); t2 = time.perf_counter() - t
            if l1 is None or l2 is None:
                continue
            true_end = set(start)
            for a in plan:
                true_end = {step(floor, p, a) for p in true_end}
            assert true_end == {dock} and verify(floor, start, dock, pol)
            got.append((l1, n1, t1, l2, n2, t2, len(cells), seed - 1, plan))
        mean = lambda i: sum(g[i] for g in got) / len(got)
        rows.append({"k": k, "plan_no": mean(0), "states_no": mean(1), "time_no": mean(2), "plan_s": mean(3),
                     "states_s": mean(4), "time_s": mean(5), "cells": mean(6), "seeds": [g[7] for g in got],
                     "example": got[0][8], "tried": seed})
        print(rows[-1])
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
    ks = [r["k"] for r in rows]
    for a, key, title in [(ax[0], "plan", "worst-case plan length (moves)"), (ax[1], "states", "belief states generated")]:
        a.plot(ks, [r[key + "_no"] for r in rows], "o-", label="no sensor"); a.plot(ks, [r[key + "_s"] for r in rows], "s-", label="wall sensor")
        a.set_xlabel("k"); a.set_title(title); a.set_xticks(ks); a.grid(alpha=.3); a.legend()
    ax[1].set_yscale("log"); plt.tight_layout(); plt.savefig(ROOT / "fig/belief.png", dpi=170); plt.close()
    floor, rng = make_floor(rows[1]["seeds"][0]); cells = sorted(floor); start = rng.sample(cells[1:], 4)
    plt.figure(figsize=(4.2, 4.2)); ax = plt.gca()
    for x in range(SIZE):
        for y in range(SIZE):
            ax.add_patch(plt.Rectangle((x, y), 1, 1, fc="white" if (x, y) in floor else "#475569", ec="#cbd5e1"))
    ax.text(cells[0][0] + .5, cells[0][1] + .5, "D", ha="center", va="center", fontsize=15, color="#b91c1c", weight="bold")
    for p in start:
        ax.text(p[0] + .5, p[1] + .5, "?", ha="center", va="center", fontsize=15, color="#1d4ed8", weight="bold")
    ax.set_xlim(0, SIZE); ax.set_ylim(SIZE, 0); ax.set_aspect("equal"); ax.axis("off"); plt.tight_layout()
    plt.savefig(ROOT / "fig/floor.png", dpi=170); plt.close()
    (ROOT / "res/belief.json").write_text(json.dumps({"rows": rows, "size": SIZE}, indent=1))
