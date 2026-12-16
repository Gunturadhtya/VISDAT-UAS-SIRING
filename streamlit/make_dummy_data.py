"""
Membuat data DUMMY dengan bentuk yang sama persis seperti dataset bersih
(Tabel 3.1 di bab3_dataset.md). Dipakai hanya untuk mencoba dashboard dan deploy
sebelum data asli selesai dibersihkan.

Jalankan:  python make_dummy_data.py
Hasil:     data/dummy_clean.csv
"""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)  # seed tetap -> hasil selalu sama
N = 700

# Titik tengah tiap fasilitas (rata-rata GPS dari ekspor Field Logger 16 Des 2026)
FASILITAS = {
    # nama: (lat, lon, bobot)
    "Jalur pedestrian Siring": (-3.317440, 114.593261, 311),
    "Tepi sungai": (-3.318832, 114.593434, 91),
    "Bangku": (-3.315083, 114.592476, 85),
    "Klotok": (-3.317284, 114.593063, 51),
    "Tepi jalan raya": (-3.315387, 114.592753, 47),
    "Menara Pandang": (-3.317054, 114.592996, 42),
    "Gazebo": (-3.314698, 114.592712, 34),
    "Food court": (-3.316532, 114.593038, 26),
    "Terminal bus": (-3.315751, 114.592501, 14),
    "Dermaga klotok": (-3.312862, 114.593662, 8),
    "Parkiran": (-3.317903, 114.593227, 7),
    "Taman bermain": (-3.315070, 114.592611, 4),
    "Mushola": (-3.315468, 114.592554, 2),
}

# aktivitas: (kategori, bobot) -- dari label_mapping.csv
AKTIVITAS = {
    "Duduk": ("Bersantai", 259), "Berdiri": ("Bersantai", 92),
    "Mengobrol": ("Bersantai", 17), "Berbaring": ("Bersantai", 11),
    "Menggendong": ("Bersantai", 3), "Bermain HP": ("Bersantai", 2),
    "Berjalan": ("Bergerak dan olahraga", 161), "Menari": ("Bergerak dan olahraga", 26),
    "Bermain": ("Bergerak dan olahraga", 12), "Jogging": ("Bergerak dan olahraga", 7),
    "Bermain sepatu roda": ("Bergerak dan olahraga", 4), "Bersepeda": ("Bergerak dan olahraga", 3),
    "Membeli": ("Ekonomi dan kuliner", 28), "Makan": ("Ekonomi dan kuliner", 22),
    "Berjualan": ("Ekonomi dan kuliner", 56),
    "Memancing": ("Rekreasi air", 8),
    "Beribadah": ("Ibadah", 1),
}

# beberapa aktivitas lebih masuk akal di fasilitas tertentu
FASILITAS_KHUSUS = {
    "Memancing": ["Tepi sungai", "Dermaga klotok"],
    "Beribadah": ["Mushola"],
    "Makan": ["Food court", "Klotok", "Tepi jalan raya"],
    "Membeli": ["Food court", "Klotok", "Tepi jalan raya"],
    "Berjualan": ["Food court", "Tepi jalan raya", "Jalur pedestrian Siring"],
    "Duduk": ["Bangku", "Gazebo", "Tepi sungai", "Jalur pedestrian Siring"],
}

UMUR = ["Anak", "Remaja", "Dewasa", "Lansia"]
UMUR_P = [0.10, 0.26, 0.57, 0.07]

TANGGAL = ["2026-12-08", "2026-12-10", "2026-12-14", "2026-12-17", "2026-12-20"]

# jam 6-22, ramai di sore-malam
JAM = np.arange(6, 23)
jam_w = np.array([2, 3, 3, 2, 1, 1, 1, 1, 2, 3, 5, 7, 8, 8, 6, 4, 2], dtype=float)
jam_w /= jam_w.sum()


def pilih(d):
    keys = list(d)
    w = np.array([d[k][-1] for k in keys], dtype=float)
    return rng.choice(keys, p=w / w.sum())


# cuaca per (tanggal, jam) supaya pengunjung pada jam yang sama mendapat cuaca yang sama
cuaca_slot = {}
for t in TANGGAL:
    for j in JAM:
        cuaca = rng.choice(["Cerah", "Berawan", "Gerimis", "Hujan"], p=[0.15, 0.55, 0.22, 0.08])
        suhu = 27 + 5 * np.exp(-((j - 14) ** 2) / 18) + rng.normal(0, 0.6) - (1.5 if cuaca in ("Gerimis", "Hujan") else 0)
        lembap = 95 - (suhu - 25) * 4 + rng.normal(0, 3)
        cuaca_slot[(t, j)] = (cuaca, round(suhu, 1), int(np.clip(lembap, 55, 99)))

rows = []
group_id = 0
while len(rows) < N:
    t = rng.choice(TANGGAL)
    j = int(rng.choice(JAM, p=jam_w))
    cuaca, suhu, lembap = cuaca_slot[(t, j)]
    if cuaca == "Hujan" and rng.random() < 0.6:  # saat hujan lebih sedikit orang
        continue
    akt = pilih(AKTIVITAS)
    if akt in FASILITAS_KHUSUS and rng.random() < 0.8:
        fas = rng.choice(FASILITAS_KHUSUS[akt])
    else:
        fas = pilih(FASILITAS)
    lat0, lon0, _ = FASILITAS[fas]
    kerumunan = int(np.clip(round(1.5 + 2.5 * jam_w[j - 6] / jam_w.max()
                                  - (0.8 if cuaca in ("Gerimis", "Hujan") else 0)
                                  + rng.normal(0, 0.7)), 1, 5))
    ukuran = int(rng.choice([1, 2, 3, 4, 5], p=[0.45, 0.30, 0.13, 0.08, 0.04]))
    group_id += 1
    for _ in range(ukuran):  # satu baris per orang, anggota kelompok berdekatan
        rows.append({
            "tanggal": t,
            "jam": j,
            "latitude": round(lat0 + rng.normal(0, 0.00025), 6),
            "longitude": round(lon0 + rng.normal(0, 0.00012), 6),
            "kategori_aktivitas": AKTIVITAS[akt][0],
            "aktivitas": akt,
            "kategori_umur": rng.choice(UMUR, p=UMUR_P),
            "tingkat_kerumunan": kerumunan,
            "fasilitas": fas,
            "cuaca": cuaca,
            "suhu_c": suhu,
            "kelembapan_pct": lembap,
            "ukuran_kelompok": ukuran,
        })

df = pd.DataFrame(rows[:N])
df.insert(0, "id", range(1, len(df) + 1))

out = Path(__file__).parent / "data" / "dummy_clean.csv"
out.parent.mkdir(exist_ok=True)
df.to_csv(out, index=False)
print(f"{len(df)} baris ditulis ke {out}")
