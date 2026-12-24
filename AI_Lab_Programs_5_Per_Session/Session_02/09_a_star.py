import heapq

graph = {
    "A": [("B", 1), ("C", 4)],
    "B": [("A", 1), ("C", 2), ("D", 5)],
    "C": [("A", 4), ("B", 2), ("D", 1)],
    "D": [("B", 5), ("C", 1)]
}
heuristic = {"A": 4, "B": 2, "C": 1, "D": 0}

def a_star(start, goal):
    heap = [(heuristic[start], 0, start, [start])]
    best_cost = {start: 0}
    while heap:
        _, cost, node, path = heapq.heappop(heap)
        if node == goal:
            return path, cost
        if cost != best_cost[node]:
            continue
        for nxt, weight in graph[node]:
            new_cost = cost + weight
            if new_cost < best_cost.get(nxt, float("inf")):
                best_cost[nxt] = new_cost
                heapq.heappush(heap, (new_cost + heuristic[nxt], new_cost, nxt, path + [nxt]))
    return None, float("inf")

path, cost = a_star("A", "D")
print("Shortest path:", " -> ".join(path) if path else "Not found")
print("Total cost:", cost)
