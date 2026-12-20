"""
ANALISIS INFERENSIAL - ANGGOTA 3
Topik 08: Dijkstra vs A* pada Grid Map

H0: mu_A* >= mu_Dijkstra  (A* tidak lebih cepat)
H1: mu_A* <  mu_Dijkstra  (A* lebih cepat, uji satu arah kiri)

Masukan : hasil_benchmark.csv (satu folder dengan script ini)
Keluaran: hasil_uji_hipotesis.csv dan grafik_selisih.png
Library : python -m pip install scipy matplotlib
"""
import csv
import math
import statistics
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # grafik langsung disimpan ke file
import matplotlib.pyplot as plt
from scipy import stats

ALPHA = 0.05
FOLDER = Path(__file__).resolve().parent
FILE_DATA = FOLDER / "hasil_benchmark.csv"
FILE_HASIL = FOLDER / "hasil_uji_hipotesis.csv"
FILE_GRAFIK = FOLDER / "grafik_selisih.png"


def baca_data():
    with open(FILE_DATA, encoding="utf-8-sig", newline="") as f:
        baris = list(csv.DictReader(f))
    if len(baris) < 30:
        raise ValueError(f"Data hanya {len(baris)} pasang, minimal 30.")
    if len({b["seed"] for b in baris}) != len(baris):
        raise ValueError("Ada seed/peta yang muncul lebih dari sekali.")
    return baris


def buat_grafik(selisih, rata):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))

    ax1.hist(selisih, bins=8, color="#4C78A8", edgecolor="white")
    ax1.axvline(rata, color="#D1495B", label=f"Rata-rata = {rata:.2f} ms")
    ax1.axvline(0, color="black", linestyle="--", label="Tidak ada selisih (0)")
    ax1.set_title("Histogram selisih waktu")
    ax1.set_xlabel("Selisih A* - Dijkstra (ms)")
    ax1.set_ylabel("Banyak peta")
    ax1.legend()

    stats.probplot(selisih, dist="norm", plot=ax2)
    ax2.set_title("Q-Q plot selisih waktu")
    ax2.set_xlabel("Kuantil teoretis normal")
    ax2.set_ylabel("Selisih terurut (ms)")

    fig.tight_layout()
    fig.savefig(FILE_GRAFIK, dpi=200)
    plt.close(fig)


def main():
    # 1. Baca data dan hitung selisih tiap peta
    baris = baca_data()
    dijkstra = [float(b["waktu_dijkstra_ms"]) for b in baris]
    astar = [float(b["waktu_astar_ms"]) for b in baris]
    selisih = [a - d for a, d in zip(astar, dijkstra)]

    n = len(selisih)
    df = n - 1
    rata = statistics.mean(selisih)
    sd = statistics.stdev(selisih)  # SD sampel (pembagi n - 1)
    se = sd / math.sqrt(n)

    # 2. Uji asumsi
    # Yang harus normal pada paired t-test adalah SELISIH-nya.
    sw_w, sw_p = stats.shapiro(selisih)
    # Levene bukan syarat paired t-test; dilaporkan karena diminta template.
    lev_f, lev_p = stats.levene(dijkstra, astar, center="median")
    normal = sw_p > ALPHA

    # 3. Uji hipotesis satu arah
    t_hitung, p_t = stats.ttest_rel(astar, dijkstra, alternative="less")
    t_kritis = stats.t.ppf(ALPHA, df)
    w_hitung, p_w = stats.wilcoxon(astar, dijkstra, alternative="less")

    # Uji utama ditentukan oleh hasil uji normalitas
    uji_utama = "Paired t-test" if normal else "Wilcoxon Signed-Rank"
    p_utama = p_t if normal else p_w
    keputusan = "Tolak H0" if p_utama < ALPHA else "Gagal Tolak H0"

    # 4. Confidence interval 95% (dua sisi) dan effect size
    margin = stats.t.ppf(0.975, df) * se
    ci_bawah, ci_atas = rata - margin, rata + margin
    cohen_d = rata / sd  # Cohen's d untuk data berpasangan (dz)
    lebih_cepat = -rata / statistics.mean(dijkstra) * 100

    # 5. Tampilkan dan simpan
    hasil = [
        ("Jumlah pasangan (n)", n),
        ("Mean Dijkstra (ms)", f"{statistics.mean(dijkstra):.4f}"),
        ("Mean A* (ms)", f"{statistics.mean(astar):.4f}"),
        ("Mean selisih A* - Dijkstra (ms)", f"{rata:.4f}"),
        ("SD selisih (ms)", f"{sd:.4f}"),
        ("Shapiro-Wilk selisih: W", f"{sw_w:.4f}"),
        ("Shapiro-Wilk selisih: p-value", f"{sw_p:.4f}"),
        ("Levene: F", f"{lev_f:.4f}"),
        ("Levene: p-value", f"{lev_p:.4g}"),
        ("Paired t-test: t-hitung", f"{t_hitung:.4f}"),
        ("Paired t-test: df", df),
        ("Paired t-test: t-kritis (satu arah)", f"{t_kritis:.4f}"),
        ("Paired t-test: p-value (satu arah)", f"{p_t:.4g}"),
        ("Wilcoxon: W", f"{w_hitung:.4f}"),
        ("Wilcoxon: p-value (satu arah)", f"{p_w:.4g}"),
        ("95% CI selisih: batas bawah (ms)", f"{ci_bawah:.4f}"),
        ("95% CI selisih: batas atas (ms)", f"{ci_atas:.4f}"),
        ("Cohen's d (berpasangan)", f"{cohen_d:.4f}"),
        ("Waktu A* lebih rendah (%)", f"{lebih_cepat:.2f}"),
        ("Alpha", ALPHA),
        ("Uji utama", uji_utama),
        ("Keputusan", keputusan),
    ]

    print("HASIL UJI HIPOTESIS: DIJKSTRA VS A*")
    print("-" * 60)
    for nama, nilai in hasil:
        print(f"{nama:<40}{nilai}")
    print("-" * 60)
    if keputusan == "Tolak H0":
        print("Kesimpulan: A* signifikan lebih cepat daripada Dijkstra.")
    else:
        print("Kesimpulan: belum cukup bukti bahwa A* lebih cepat.")

    with open(FILE_HASIL, "w", newline="", encoding="utf-8-sig") as f:
        penulis = csv.writer(f)
        penulis.writerow(["ukuran", "nilai"])
        penulis.writerows(hasil)

    buat_grafik(selisih, rata)
    print(f"\nTersimpan: {FILE_HASIL.name} dan {FILE_GRAFIK.name}")


if __name__ == "__main__":
    main()
