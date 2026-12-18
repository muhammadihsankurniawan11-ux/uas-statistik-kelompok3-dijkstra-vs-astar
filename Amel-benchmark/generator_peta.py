import random
from collections import deque

GRID_SIZE = 100
OBSTACLE_DENSITY = 0.20
START = (0, 0)
GOAL = (GRID_SIZE - 1, GRID_SIZE - 1)

def cek_ketersediaan_jalur(grid, start, goal):
    rows, cols = len(grid), len(grid[0])
    queue = deque([start])
    visited = {start}
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    while queue:
        r, c = queue.popleft()
        if (r, c) == goal:
            return True
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 0 and (nr, nc) not in visited:
                visited.add((nr, nc))
                queue.append((nr, nc))
    return False

def generate_grid(size=GRID_SIZE, density=OBSTACLE_DENSITY, seed=None):
    if size < 2:
        raise ValueError("Ukuran grid minimal 2.")
    if not 0 <= density < 1:
        raise ValueError("Density harus >= 0 dan < 1.")
    rng = random.Random(seed)
    start, goal = (0, 0), (size - 1, size - 1)
    while True:
        grid = [[1 if rng.random() < density else 0 for _ in range(size)] for _ in range(size)]
        grid[0][0] = 0
        grid[-1][-1] = 0
        if cek_ketersediaan_jalur(grid, start, goal):
            return grid

def tampilkan_grid(grid, start=START, goal=GOAL):
    for r, row in enumerate(grid):
        print(" ".join("S" if (r,c)==start else "G" if (r,c)==goal else "#" if v==1 else "." for c,v in enumerate(row)))

if __name__ == "__main__":
    peta = generate_grid(seed=42)
    print(f"Contoh peta: {len(peta)} x {len(peta[0])}")
    print("Jalur tersedia:", cek_ketersediaan_jalur(peta, START, GOAL))
