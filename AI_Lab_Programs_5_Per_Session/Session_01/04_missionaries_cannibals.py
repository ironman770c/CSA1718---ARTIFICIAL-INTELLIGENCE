from collections import deque

moves = [(2,0), (0,2), (1,0), (0,1), (1,1)]

def valid(m, c):
    mr, cr = 3 - m, 3 - c
    return 0 <= m <= 3 and 0 <= c <= 3 and (m == 0 or m >= c) and (mr == 0 or mr >= cr)

def solve():
    start, goal = (3, 3, 1), (0, 0, 0)
    queue = deque([(start, [start])])
    visited = {start}
    while queue:
        (m, c, boat), path = queue.popleft()
        if (m, c, boat) == goal:
            return path
        for dm, dc in moves:
            nm, nc = (m-dm, c-dc) if boat else (m+dm, c+dc)
            nxt = (nm, nc, 1-boat)
            if valid(nm, nc) and nxt not in visited:
                visited.add(nxt)
                queue.append((nxt, path + [nxt]))
    return None

path = solve()
print("Solution path:")
for state in path or []:
    print(state, "(boat left)" if state[2] else "(boat right)")
