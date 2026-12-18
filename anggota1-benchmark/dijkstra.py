import heapq

def dijkstra(grid, start, goal):
    rows, cols = len(grid), len(grid[0])
    queue = [(0, start)]
    distances = {start: 0}
    parents = {}
    visited = set()
    explored = 0
    directions = [(-1,0),(1,0),(0,-1),(0,1)]
    while queue:
        distance, current = heapq.heappop(queue)
        if current in visited or distance != distances.get(current):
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
            new_distance = distance + 1
            if new_distance < distances.get(nxt, float("inf")):
                distances[nxt] = new_distance
                parents[nxt] = current
                heapq.heappush(queue, (new_distance, nxt))
    if goal not in distances:
        return None, explored
    path, current = [], goal
    while current != start:
        path.append(current)
        current = parents[current]
    path.append(start)
    path.reverse()
    return path, explored
