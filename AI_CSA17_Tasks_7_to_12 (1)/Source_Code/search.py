"""Hospital medicine-delivery robot: graph generator and three uninformed searches."""
import heapq, random
from collections import deque

SEED, BRANCH, CROSS = 42, 4, 0.15
CLOSED_WING = 5            # nodes with no connection to the main building

def build_hospital(n, seed=SEED, cross=CROSS):
    """Pharmacy = node 0. Each junction feeds up to 4 child junctions; some extra
    corridors join neighbours on the same level. Cost = travel time in seconds."""
    rng = random.Random(seed)
    adj = [[] for _ in range(n + CLOSED_WING)]
    level = [0] * n
    def link(u, v):
        c = rng.randint(5, 20)
        adj[u].append((v, c)); adj[v].append((u, c))
    for v in range(1, n):
        u = (v - 1) // BRANCH
        level[v] = level[u] + 1
        link(u, v)
    for v in range(1, n - BRANCH):          # corridors to the neighbouring block
        if rng.random() < cross and level[v] == level[v + BRANCH]:
            link(v, v + BRANCH)
    for v in range(n, n + CLOSED_WING - 1):
        link(v, v + 1)
    return adj, level

def components(adj):
    """Preprocessing: label connected parts once, O(V + E)."""
    comp = [-1] * len(adj)
    for s in range(len(adj)):
        if comp[s] < 0:
            comp[s] = s; stack = [s]
            while stack:
                for v, _ in adj[stack.pop()]:
                    if comp[v] < 0:
                        comp[v] = s; stack.append(v)
    return comp

def path_from(parent, goal):
    path = [goal]
    while parent[path[-1]] is not None:
        path.append(parent[path[-1]])
    return path[::-1]

def bfs(adj, start, goal):
    """Iterative, FIFO queue. Goal test when a node is generated."""
    st = {"generated": 1, "expanded": 0, "frontier": 1}
    if start == goal:
        return [start], st
    parent = {start: None}; q = deque([start])
    while q:
        u = q.popleft(); st["expanded"] += 1
        for v, _ in adj[u]:
            if v not in parent:
                parent[v] = u; st["generated"] += 1
                if v == goal:
                    st["stored"] = len(parent)
                    return path_from(parent, v), st
                q.append(v)
        st["frontier"] = max(st["frontier"], len(q))
    st["stored"] = len(parent)
    return None, st

def ucs(adj, start, goal):
    """Iterative, priority queue ordered by travel time. Goal test on expansion."""
    st = {"generated": 1, "expanded": 0, "frontier": 1}
    best = {start: 0}; parent = {start: None}; heap = [(0, start)]
    while heap:
        g, u = heapq.heappop(heap)
        if g > best[u]:
            continue                       # out-of-date queue entry
        if u == goal:
            st["stored"] = len(best)
            return path_from(parent, u), st
        st["expanded"] += 1
        for v, c in adj[u]:
            if g + c < best.get(v, float("inf")):
                best[v] = g + c; parent[v] = u; st["generated"] += 1
                heapq.heappush(heap, (g + c, v))
        st["frontier"] = max(st["frontier"], len(heap))
    st["stored"] = len(best)
    return None, st

class Budget(Exception):
    pass

def iddfs(adj, start, goal, max_depth=30, budget=20_000_000):
    """Recursive depth-limited DFS repeated with limits 0, 1, 2, ...
    Only the current path is remembered (no explored set)."""
    st = {"generated": 0, "expanded": 0, "frontier": 1}
    path, on_path = [start], {start}

    def dls(u, limit):
        st["generated"] += 1                      # one recursive call = one node
        if st["generated"] > budget:
            raise Budget
        if u == goal:
            return True
        if limit == 0:
            return False
        st["expanded"] += 1
        for v, _ in adj[u]:
            if v not in on_path:
                path.append(v); on_path.add(v)
                st["frontier"] = max(st["frontier"], len(path))
                if dls(v, limit - 1):
                    return True
                path.pop(); on_path.remove(v)
        return False

    try:
        for limit in range(max_depth + 1):
            if dls(start, limit):
                st["stored"] = st["frontier"]
                return list(path), st
    except Budget:
        st["budget_hit"] = True
    st["stored"] = st["frontier"]
    return None, st

def cost(adj, path):
    return sum(dict(adj[u])[v] for u, v in zip(path, path[1:]))

ALGORITHMS = {"BFS": bfs, "IDDFS": iddfs, "UCS": ucs}
