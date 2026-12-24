from itertools import permutations

distance = [
    [0, 10, 15, 20],
    [10, 0, 35, 25],
    [15, 35, 0, 30],
    [20, 25, 30, 0]
]
cities = range(len(distance))
best_route, best_cost = None, float("inf")

for order in permutations(list(cities)[1:]):
    route = (0,) + order + (0,)
    cost = sum(distance[route[i]][route[i+1]] for i in range(len(route)-1))
    if cost < best_cost:
        best_route, best_cost = route, cost

print("Best route:", " -> ".join(map(str, best_route)))
print("Minimum distance:", best_cost)
