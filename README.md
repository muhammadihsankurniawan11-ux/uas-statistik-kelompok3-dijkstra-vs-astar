# Dijkstra vs A* pada Grid Map

Proyek UAS Statistik, Kelompok 8, Topik 08. Teknik Informatika, UIN Sultan Syarif Kasim Riau.

Proyek ini menguji apakah rata-rata waktu pencarian rute A* lebih rendah daripada Dijkstra pada peta yang sama.

- H0: μ_A* ≥ μ_Dijkstra
- H1: μ_A* < μ_Dijkstra
- Uji: paired t-test satu arah, α = 0,05

## Isi repo

| Folder | Isi |
|---|---|
| `Amel-benchmark` | Anggota 1: Script benchmark, data mentah, dan prosedur eksperimen |
| `Mail-deskriptif` | Anggota 2: Pembersihan data, statistik deskriptif, dan grafik |
| `Ihsan-uji-hipotesis` | Anggota 3: Uji asumsi, uji hipotesis, confidence interval, dan effect size |

`hasil_benchmark.csv` berisi 30 pasang data (median lima ulangan). `hasil_benchmark_detail.csv` berisi 300 pengukuran individual.

## Kondisi pengujian

| Komponen | Nilai |
|---|---|
| Laptop | ASUS Vivobook Go 14 E1404FA |
| CPU | AMD Ryzen 3 7320U |
| RAM dan penyimpanan | 8 GB, SSD |
| Sistem operasi | Windows 11 Home Single Language 64-bit |
| Python | 3.13.7 |
| Grid | 100 × 100, rintangan 20%, 30 peta (seed 1001–1030) |

## Hasil

| Ukuran | Nilai |
|---|---|
| Rata-rata Dijkstra | 30,44 ms |
| Rata-rata A* | 21,25 ms |
| Rata-rata selisih (A* − Dijkstra) | −9,19 ms |
| 95% CI selisih | −10,29 sampai −8,10 ms |
| t (df = 29) | −17,13 |
| p-value satu arah | 5,21 × 10⁻¹⁷ |
| Cohen's d berpasangan | −3,13 |
| Keputusan | Tolak H0 |

Pada kondisi yang diuji, A* signifikan lebih cepat daripada Dijkstra.

## Cara menjalankan

```
python -m pip install -r requirements.txt

cd Mail-deskriptif
python analisis_deskriptif.py

cd ../Ihsan-uji-hipotesis
python analisis_hipotesis.py
```

Untuk mengulang benchmark, jalankan `python benchmark.py` di `Amel-benchmark`. Perintah ini menimpa data di folder tersebut, dan hasil waktunya dapat berbeda di setiap komputer.
