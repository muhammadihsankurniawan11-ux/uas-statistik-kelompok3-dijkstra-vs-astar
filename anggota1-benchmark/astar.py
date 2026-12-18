import heapq

def heuristic(a, b):
    return abs(a[0]-b[0]) + abs(a[1]-b[1])

def astar(grid, start, goal):
    rows, cols = len(grid), len(grid[0])
    queue = [(heuristic(start, goal), 0, start)]
    g_score = {start: 0}
    parents = {}
    visited = set()
    explored = 0
    directions = [(-1,0),(1,0),(0,-1),(0,1)]
    while queue:
        _, current_g, current = heapq.heappop(queue)
        if current in visited or current_g != g_score.get(current):
            continue
        visited.add(current)
        explored += 1
        if current == goal:
            break
        r, c = current
        for dr, dc in directions:
            nr, nc = r+dr, c+dc
            nxt = (nr,nc)
            if not (0 <= nr < rows and 0 <= nc < cols):
                continue
            if grid[nr][nc] == 1 or nxt in visited:
                continue
            tentative = current_g + 1
            if tentative < g_score.get(nxt, float("inf")):
                g_score[nxt] = tentative
                parents[nxt] = current
                heapq.heappush(queue, (tentative + heuristic(nxt, goal), tentative, nxt))
    if goal not in g_score:
        return None, explored
    path, current = [], goal
    while current != start:
        path.append(current)
        current = parents[current]
    path.append(start)
    path.reverse()
    return path, explored
