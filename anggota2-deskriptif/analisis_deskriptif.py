"""Anggota 2 - statistik deskriptif Dijkstra vs A*.
Pakai: python analisis_deskriptif.py   (hasil_benchmark.csv di folder yang sama)
Butuh: pip install pandas numpy scipy matplotlib
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

W = ["#4C72B0", "#DD8452"]
ALGO = ["Dijkstra", "A*"]

df = pd.read_csv("hasil_benchmark.csv", encoding="utf-8-sig")
waktu = ["waktu_dijkstra_ms", "waktu_astar_ms"]
node = ["nodes_dijkstra", "nodes_astar"]

# 1. Pembersihan
cek = {
    "baris mentah": len(df),
    "baris duplikat": int(df.duplicated().sum()),
    "skenario duplikat": int(df["iterasi"].duplicated().sum()),
    "sel kosong": int(df.isna().sum().sum()),
    "waktu <= 0": int((df[waktu] <= 0).any(axis=1).sum()),
    "status gagal": int((df[["status_dijkstra", "status_astar"]] != "Berhasil").any(axis=1).sum()),
    "panjang jalur berbeda": int((df["panjang_jalur_dijkstra"] != df["panjang_jalur_astar"]).sum()),
}
bersih = df.drop_duplicates(subset="iterasi").dropna()
bersih = bersih[(bersih[waktu] > 0).all(axis=1)
                & (bersih["status_dijkstra"] == "Berhasil")
                & (bersih["status_astar"] == "Berhasil")].copy()
cek["baris dipakai"] = len(bersih)
bersih["selisih_waktu_ms"] = bersih["waktu_astar_ms"] - bersih["waktu_dijkstra_ms"]
bersih.to_csv("data_bersih.csv", index=False)
with open("log_pembersihan.txt", "w") as f:
    f.write("\n".join(f"{k}: {v}" for k, v in cek.items()))
    f.write("\n\nKeputusan: tidak ada baris yang dibuang. Outlier (aturan IQR 1,5x) dipertahankan; lihat daftar_outlier.csv.")

# 2. Statistik deskriptif dan outlier
def batas(x):
    q1, q3 = x.quantile([.25, .75])
    return q1, q3, q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)

baris, outlier = [], []
for nama, kol in [("Waktu Dijkstra (ms)", waktu[0]), ("Waktu A* (ms)", waktu[1]),
                  ("Selisih waktu A* - Dijkstra (ms)", "selisih_waktu_ms"),
                  ("Node Dijkstra", node[0]), ("Node A*", node[1])]:
    x = bersih[kol]
    q1, q3, lo, hi = batas(x)
    m = stats.t.ppf(.975, len(x) - 1) * x.std() / np.sqrt(len(x))
    out = bersih[(x < lo) | (x > hi)]
    baris.append({"variabel": nama, "n": len(x), "mean": x.mean(), "median": x.median(),
                  "SD": x.std(), "varians": x.var(), "min": x.min(), "Q1": q1, "Q3": q3, "max": x.max(),
                  "IQR": q3 - q1, "CI95_bawah": x.mean() - m, "CI95_atas": x.mean() + m,
                  "jumlah_outlier": len(out)})
    outlier += [{"variabel": nama, "skenario": r["iterasi"], "nilai": r[kol]}
                for _, r in out.iterrows()]
tabel = pd.DataFrame(baris).round(3)
tabel.to_csv("statistik_deskriptif.csv", index=False)
pd.DataFrame(outlier, columns=["variabel", "skenario", "nilai"]).to_csv("daftar_outlier.csv", index=False)

def simpan(fig, nama):
    fig.tight_layout()
    fig.savefig(nama, dpi=200)
    plt.close(fig)

# 3. Grafik
bins = np.histogram_bin_edges(bersih[waktu].values.ravel(), bins=14)
fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharex=True, sharey=True)
for ax, k, a, c in zip(axes, waktu, ALGO, W):
    ax.hist(bersih[k], bins=bins, color=c, edgecolor="white")
    ax.axvline(bersih[k].mean(), color="black", ls="--", label="Mean")
    ax.axvline(bersih[k].median(), color="red", ls=":", label="Median")
    ax.set(title=a, xlabel="Waktu pencarian (ms)")
    ax.legend()
axes[0].set_ylabel("Jumlah skenario")
simpan(fig, "histogram.png")

fig, ax = plt.subplots(figsize=(6, 4.5))
bp = ax.boxplot([bersih[k] for k in waktu], patch_artist=True,
                medianprops=dict(color="#B00020", linewidth=2.2))  # median merah tua, terlihat di kotak biru dan oranye
for kotak, c in zip(bp["boxes"], W):
    kotak.set_facecolor(c)
ax.set_xticks([1, 2], ALGO)
ax.set(title="Boxplot waktu pencarian (30 skenario)", ylabel="Waktu (ms)")
simpan(fig, "boxplot.png")

fig, ax = plt.subplots(figsize=(6, 4.5))
for i in range(2):
    r = tabel.iloc[i]
    err = (r.CI95_atas - r.CI95_bawah) / 2
    ax.errorbar(i, r["mean"], yerr=err, fmt="o", capsize=8, color=W[i])
    ax.annotate(f"{r['mean']:.2f} ± {err:.2f}", (i, r["mean"]), xytext=(12, 0),
                textcoords="offset points")
ax.set_xticks([0, 1], ALGO)
ax.set_xlim(-.5, 1.7)
ax.set(title="Mean waktu pencarian dengan 95% CI", ylabel="Waktu (ms)")
simpan(fig, "ci95.png")

print(cek)
print(tabel.to_string(index=False))
print(pd.DataFrame(outlier).to_string(index=False))
