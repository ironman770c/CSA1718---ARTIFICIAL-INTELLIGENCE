"""
CSA17 – Artificial Intelligence | Assignment 1
Hospital Medicine-Delivery Robot: BFS, Uniform-Cost Search, Recursive DLS

Run:
    python hospital_robot_search.py

The sample hospital is a weighted graph:
- BFS finds a route with the fewest number of edges (moves).
- UCS finds a route with the lowest total travel-time cost.
- Recursive DLS searches depth-first up to a specified depth limit.

This is a small demonstration graph. For the assignment experiment, generate
larger graphs and record nodes generated, nodes expanded, frontier size,
execution time, path depth and path cost.
"""

from collections import deque
import heapq
from math import inf


# Each key is a hospital location. Each value contains (neighbour, travel cost).
HOSPITAL = {
    "Pharmacy": [("J1", 2), ("J2", 5)],
    "J1": [("Pharmacy", 2), ("J3", 2), ("J4", 6)],
    "J2": [("Pharmacy", 5), ("J4", 1)],
    "J3": [("J1", 2), ("Ward_A", 4)],
    "J4": [("J1", 6), ("J2", 1), ("Ward_A", 2), ("Ward_B", 5)],
    "Ward_A": [("J3", 4), ("J4", 2)],
    "Ward_B": [("J4", 5)],
}


def path_cost(graph, path):
    """Return the sum of edge costs along a path."""
    total = 0
    for current, following in zip(path, path[1:]):
        for neighbour, cost in graph[current]:
            if neighbour == following:
                total += cost
                break
        else:
            raise ValueError(f"No edge from {current} to {following}")
    return total


def breadth_first_search(graph, start, goal):
    """Return the fewest-edge path using a FIFO queue."""
    queue = deque([(start, [start])])
    visited = {start}
    generated = 1
    expanded = 0
    max_frontier = 1

    while queue:
        node, path = queue.popleft()
        expanded += 1

        if node == goal:
            return {
                "path": path,
                "depth": len(path) - 1,
                "cost": path_cost(graph, path),
                "generated": generated,
                "expanded": expanded,
                "max_frontier": max_frontier,
            }

        for neighbour, _ in graph.get(node, []):
            if neighbour not in visited:
                visited.add(neighbour)
                queue.append((neighbour, path + [neighbour]))
                generated += 1

        max_frontier = max(max_frontier, len(queue))

    return {
        "path": None, "depth": None, "cost": inf,
        "generated": generated, "expanded": expanded,
        "max_frontier": max_frontier,
    }


def uniform_cost_search(graph, start, goal):
    """Return the minimum-travel-cost path using a priority queue."""
    frontier = [(0, start, [start])]
    best_cost = {start: 0}
    generated = 1
    expanded = 0
    max_frontier = 1

    while frontier:
        cost_so_far, node, path = heapq.heappop(frontier)

        # Ignore an outdated queue entry.
        if cost_so_far != best_cost.get(node):
            continue

        expanded += 1
        if node == goal:
            return {
                "path": path,
                "depth": len(path) - 1,
                "cost": cost_so_far,
                "generated": generated,
                "expanded": expanded,
                "max_frontier": max_frontier,
            }

        for neighbour, edge_cost in graph.get(node, []):
            new_cost = cost_so_far + edge_cost
            if new_cost < best_cost.get(neighbour, inf):
                best_cost[neighbour] = new_cost
                heapq.heappush(frontier, (new_cost, neighbour, path + [neighbour]))
                generated += 1

        max_frontier = max(max_frontier, len(frontier))

    return {
        "path": None, "depth": None, "cost": inf,
        "generated": generated, "expanded": expanded,
        "max_frontier": max_frontier,
    }


def recursive_depth_limited_search(graph, current, goal, limit,
                                    path=None, counters=None):
    """
    Recursive DLS. Returns a path if found within 'limit', otherwise None.
    'path' prevents cycles on the current route. Counters collect basic metrics.
    """
    if path is None:
        path = [current]
    if counters is None:
        counters = {"generated": 1, "expanded": 0, "max_frontier": 1}

    counters["expanded"] += 1
    counters["max_frontier"] = max(counters["max_frontier"], len(path))

    if current == goal:
        return path, counters

    if limit == 0:
        return None, counters

    for neighbour, _ in graph.get(current, []):
        if neighbour not in path:
            counters["generated"] += 1
            result, counters = recursive_depth_limited_search(
                graph, neighbour, goal, limit - 1,
                path + [neighbour], counters
            )
            if result is not None:
                return result, counters

    return None, counters


def run_dls(graph, start, goal, limit):
    path, counters = recursive_depth_limited_search(
        graph, start, goal, limit
    )
    if path is None:
        return {
            "path": None, "depth": None, "cost": inf,
            **counters,
        }
    return {
        "path": path,
        "depth": len(path) - 1,
        "cost": path_cost(graph, path),
        **counters,
    }


def display_result(name, result):
    print(f"\n{name}")
    print("-" * len(name))
    if result["path"] is None:
        print("Route: Not found")
    else:
        print("Route:", " -> ".join(result["path"]))
        print("Number of moves:", result["depth"])
        print("Total travel cost:", result["cost"])
    print("Nodes generated:", result["generated"])
    print("Nodes expanded:", result["expanded"])
    metric_label = "Maximum recursion path length" if "DLS" in name else "Maximum frontier size"
    print(f"{metric_label}:", result["max_frontier"])


def main():
    start = "Pharmacy"
    goal = "Ward_A"
    depth_limit = 3

    print("HOSPITAL MEDICINE-DELIVERY ROBOT")
    print("Start:", start, "| Goal:", goal)

    display_result(
        "Breadth-First Search (BFS)",
        breadth_first_search(HOSPITAL, start, goal)
    )
    display_result(
        "Uniform-Cost Search (UCS)",
        uniform_cost_search(HOSPITAL, start, goal)
    )
    display_result(
        f"Recursive Depth-Limited Search (DLS), limit={depth_limit}",
        run_dls(HOSPITAL, start, goal, depth_limit)
    )


if __name__ == "__main__":
    main()
