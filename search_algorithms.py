"""Hospital medicine-delivery robot: BFS, recursive DFS and Uniform-Cost Search.
Run: python search_algorithms.py
The graph is a deterministic binary-tree hospital map. Edge costs are 1..5 minutes.
Seed 17 is fixed. Five repetitions are used for each size.
"""
from collections import deque
import heapq, random, time, csv, statistics, sys

SEED = 17
SIZES = [1_000, 10_000, 100_000, 1_000_000]
REPEATS = 5

# Adjacency-list preprocessing: every node i>0 is connected to parent (i-1)//2.
def build_hospital_graph(n, seed=SEED):
    rng = random.Random(seed + n)
    graph = [[] for _ in range(n)]
    for node in range(1, n):
        parent = (node - 1) // 2
        cost = rng.randint(1, 5)  # positive travel time in minutes
        graph[parent].append((node, cost))
        graph[node].append((parent, cost))
    return graph

def breadth_first_search(graph, start, goal):
    q = deque([start]); parent = {start: None}; seen = {start}
    expanded = generated = 0; max_frontier = 1
    while q:
        u = q.popleft(); expanded += 1
        if u == goal: break
        for v, _ in graph[u]:
            generated += 1
            if v not in seen:
                seen.add(v); parent[v] = u; q.append(v)
        max_frontier = max(max_frontier, len(q))
    if goal not in parent: return None, expanded, generated, max_frontier, None
    path=[]; x=goal
    while x is not None: path.append(x); x=parent[x]
    path.reverse()
    # BFS minimizes number of edges, not weighted travel time.
    cost=sum(next(w for v,w in graph[a] if v==b) for a,b in zip(path,path[1:]))
    return path, expanded, generated, max_frontier, cost

def depth_first_recursive(graph, start, goal):
    sys.setrecursionlimit(max(2000, len(graph) + 100))
    seen=set(); parent={start:None}; expanded=generated=0; max_frontier=0
    def visit(u, depth):
        nonlocal expanded, generated, max_frontier
        seen.add(u); expanded += 1; max_frontier=max(max_frontier, depth+1)
        if u==goal: return True
        for v,_ in graph[u]:
            generated += 1
            if v not in seen:
                parent[v]=u
                if visit(v, depth+1): return True
        return False
    found=visit(start,0)
    if not found: return None, expanded, generated, max_frontier, None
    path=[]; x=goal
    while x is not None: path.append(x); x=parent[x]
    path.reverse()
    cost=sum(next(w for v,w in graph[a] if v==b) for a,b in zip(path,path[1:]))
    return path, expanded, generated, max_frontier, cost

def uniform_cost_search(graph, start, goal):
    pq=[(0,start)]; best={start:0}; parent={start:None}
    expanded=generated=0; max_frontier=1
    while pq:
        cost,u=heapq.heappop(pq)
        if cost != best.get(u): continue
        expanded += 1
        if u==goal: break
        for v,w in graph[u]:
            generated += 1; new_cost=cost+w
            if new_cost < best.get(v, float('inf')):
                best[v]=new_cost; parent[v]=u; heapq.heappush(pq,(new_cost,v))
        max_frontier=max(max_frontier,len(pq))
    if goal not in best: return None, expanded, generated, max_frontier, None
    path=[]; x=goal
    while x is not None: path.append(x); x=parent[x]
    path.reverse()
    return path, expanded, generated, max_frontier, best[goal]

def run_benchmarks():
    rows=[]
    algorithms=[('BFS',breadth_first_search),('Recursive DFS',depth_first_recursive),('UCS',uniform_cost_search)]
    for n in SIZES:
        graph=build_hospital_graph(n)
        start,goal=0,n-1
        for name,fn in algorithms:
            times=[]; last=None
            for _ in range(REPEATS):
                t0=time.perf_counter(); result=fn(graph,start,goal); times.append(time.perf_counter()-t0); last=result
            path,expanded,generated,frontier,cost=last
            rows.append({'states':n,'algorithm':name,'avg_seconds':statistics.mean(times),
                         'nodes_expanded':expanded,'nodes_generated':generated,
                         'max_frontier':frontier,'solution_depth':len(path)-1 if path else None,
                         'path_cost_minutes':cost,'runs':REPEATS})
            print(rows[-1])
    with open('benchmark_results.csv','w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys()); writer.writeheader(); writer.writerows(rows)
    return rows

if __name__=='__main__':
    # Correctness checks required by the assignment.
    g=build_hospital_graph(31)
    for fn in (breadth_first_search,depth_first_recursive,uniform_cost_search):
        assert fn(g,0,0)[0] == [0]
        assert fn(g,0,30)[0] is not None
        # Isolated goal is represented by a separate one-node component.
        disconnected=[[] for _ in range(3)]; disconnected[0]=[(1,2)]; disconnected[1]=[(0,2)]
        assert fn(disconnected,0,2)[0] is None
    print('Correctness tests passed: reachable, unreachable, start=goal.')
    run_benchmarks()
