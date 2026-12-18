import csv, platform, random, statistics, time
from pathlib import Path
from generator_peta import generate_grid, START, GOAL
from dijkstra import dijkstra
from astar import astar

JUMLAH_SKENARIO = 30
ULANGAN_PER_ALGORITMA = 5
UKURAN_GRID = 100
DENSITY = 0.20
BASE_SEED = 1000
FILE_RINGKASAN = "hasil_benchmark.csv"
FILE_DETAIL = "hasil_benchmark_detail.csv"

def validasi_path(grid, path, start, goal):
    if not path or path[0] != start or path[-1] != goal:
        return False
    rows, cols = len(grid), len(grid[0])
    for r,c in path:
        if not (0 <= r < rows and 0 <= c < cols) or grid[r][c] == 1:
            return False
    for i in range(1, len(path)):
        a,b = path[i-1],path[i]
        if abs(a[0]-b[0]) + abs(a[1]-b[1]) != 1:
            return False
    return True

def ukur(algorithm, grid):
    t0 = time.perf_counter_ns()
    path, nodes = algorithm(grid, START, GOAL)
    elapsed = (time.perf_counter_ns()-t0)/1_000_000
    if not validasi_path(grid, path, START, GOAL):
        raise RuntimeError("Jalur tidak valid.")
    return elapsed, nodes, len(path)-1

def main():
    rng = random.Random(20261213)
    print("BENCHMARKING DIJKSTRA VS A* - PROTOKOL FINAL")
    print("Python:", platform.python_version(), "| OS:", platform.platform())
    print(f"Grid: {UKURAN_GRID}x{UKURAN_GRID} | Density: {DENSITY}")
    print(f"Skenario: {JUMLAH_SKENARIO} | Ulangan/algoritma/skenario: {ULANGAN_PER_ALGORITMA}")

    warmup = generate_grid(UKURAN_GRID, DENSITY, BASE_SEED-1)
    dijkstra(warmup, START, GOAL)
    astar(warmup, START, GOAL)
    print("Warm-up selesai; tidak dimasukkan ke data.")

    summary, detail = [], []
    for scenario in range(1, JUMLAH_SKENARIO+1):
        seed = BASE_SEED + scenario
        grid = generate_grid(UKURAN_GRID, DENSITY, seed)
        times = {"Dijkstra": [], "A*": []}
        nodes = {"Dijkstra": [], "A*": []}
        lengths = {"Dijkstra": [], "A*": []}
        for repeat in range(1, ULANGAN_PER_ALGORITMA+1):
            order = ["Dijkstra", "A*"]
            rng.shuffle(order)
            for position, name in enumerate(order, start=1):
                fn = dijkstra if name == "Dijkstra" else astar
                elapsed, explored, path_len = ukur(fn, grid)
                times[name].append(elapsed)
                nodes[name].append(explored)
                lengths[name].append(path_len)
                detail.append({
                    "skenario": scenario, "seed": seed, "ulangan": repeat,
                    "urutan_dalam_ulangan": position, "algoritma": name,
                    "waktu_ms": elapsed, "nodes_explored": explored,
                    "panjang_jalur": path_len, "ukuran_grid": UKURAN_GRID,
                    "obstacle_density": DENSITY
                })
        path_d, path_a = lengths["Dijkstra"][0], lengths["A*"][0]
        if path_d != path_a:
            raise RuntimeError(f"Panjang jalur berbeda pada skenario {scenario}.")
        summary.append({
            "iterasi": scenario, "seed": seed, "ukuran_grid": UKURAN_GRID,
            "obstacle_density": DENSITY, "ulangan_per_algoritma": ULANGAN_PER_ALGORITMA,
            "waktu_dijkstra_ms": statistics.median(times["Dijkstra"]),
            "waktu_astar_ms": statistics.median(times["A*"]),
            "nodes_dijkstra": statistics.median(nodes["Dijkstra"]),
            "nodes_astar": statistics.median(nodes["A*"]),
            "panjang_jalur_dijkstra": path_d, "panjang_jalur_astar": path_a,
            "status_dijkstra": "Berhasil", "status_astar": "Berhasil"
        })
        print(f"Skenario {scenario:02d}/{JUMLAH_SKENARIO} selesai.")

    with open(FILE_RINGKASAN, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=summary[0].keys()); w.writeheader(); w.writerows(summary)
    with open(FILE_DETAIL, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=detail[0].keys()); w.writeheader(); w.writerows(detail)

    d = [r["waktu_dijkstra_ms"] for r in summary]
    a = [r["waktu_astar_ms"] for r in summary]
    print(f"Mean median-skenario Dijkstra: {statistics.mean(d):.4f} ms")
    print(f"Mean median-skenario A*: {statistics.mean(a):.4f} ms")
    print("Dibuat:", Path(FILE_RINGKASAN).resolve(), "dan", Path(FILE_DETAIL).resolve())

if __name__ == "__main__":
    main()
