"""
Modul bersama: data, warna, dan semua fungsi grafik.

Setiap fungsi fig_...() menerima data yang sudah difilter dan tinggi grafik (px),
lalu mengembalikan satu grafik Plotly. Halaman (app_pages/*.py) hanya mengatur
tata letak dan memanggil fungsi-fungsi ini, jadi grafik di halaman "Satu layar"
dan "Eksplorasi" selalu sama persis.
"""
import math
from pathlib import Path

import pandas as pd
import plotly.express as px

# ---------------------------------------------------------------- DATA
# Ganti baris ini ke file CSV bersih yang asli saat sudah siap,
# misalnya Path(__file__).parent / "data" / "siring_clean.csv"
DATA_FILE = Path(__file__).parent / "data" / "siring_clean.csv"
IS_DUMMY = "dummy" in DATA_FILE.name

REQUIRED_COLUMNS = [
    "id", "tanggal", "jam", "latitude", "longitude", "kategori_aktivitas",
    "aktivitas", "kategori_umur", "tingkat_kerumunan", "fasilitas", "cuaca",
    "suhu_c", "kelembapan_pct", "ukuran_kelompok",
]

UMUR_ORDER = ["Anak", "Remaja", "Dewasa", "Lansia"]
CUACA_ORDER = ["Cerah", "Berawan", "Gerimis", "Hujan"]
KATEGORI_ORDER = ["Bersantai", "Bergerak dan olahraga", "Ekonomi dan kuliner", "Rekreasi air", "Ibadah"]
KERUMUNAN_LABEL = {1: "1 Kosong", 2: "2 Sepi", 3: "3 Sedang", 4: "4 Ramai", 5: "5 Sangat ramai"}


def load_data(path: Path = DATA_FILE) -> pd.DataFrame:
    df = pd.read_csv(path)
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Kolom berikut tidak ada di {path.name}: {', '.join(missing)}")
    df["tanggal"] = pd.to_datetime(df["tanggal"]).dt.date
    df["kerumunan_label"] = df["tingkat_kerumunan"].map(KERUMUNAN_LABEL)
    return df


def urut(nilai, urutan):
    """Kategori yang dikenal mengikuti urutan baku, sisanya di belakang."""
    nilai = list(pd.unique(nilai))
    return [u for u in urutan if u in nilai] + sorted(v for v in nilai if v not in urutan)


# ---------------------------------------------------------------- WARNA & GAYA
# Gaya desain: putih, hitam, dan satu aksen oranye-merah.
AKSEN = "#eb4a1e"
TINTA = "#111111"
ABU = "#9c9c9c"   # hanya untuk "Lainnya"
# Warna kategori: aksen di posisi pertama, sisanya hue berbeda agar kategori tetap
# mudah dibedakan (sudah dicek aman untuk buta warna). Urutan tetap, tidak diacak.
PALET = [AKSEN, "#257de0", "#00b894", "#f2a600", "#6a4ce2", "#ee7fac", "#008a17"]
WARNA_KATEGORI = dict(zip(KATEGORI_ORDER, PALET))
WARNA_CUACA = dict(zip(CUACA_ORDER, PALET))
# Data berurutan (kerumunan, jumlah di heatmap) memakai satu hue: terang -> oranye -> gelap
WARNA_KERUMUNAN = dict(zip(KERUMUNAN_LABEL.values(), ["#fcd9cc", "#f6a184", "#eb4a1e", "#b0320f", "#5c1a08"]))
SKALA_AKSEN = ["#fff4ef", "#f6a184", AKSEN, "#8a2a0c", "#3d1205"]
FONT = "Inter, sans-serif"


def _baris_legend(labels, lebar):
    """Perkiraan jumlah baris legenda mendatar. Plotly menyusun item legenda dalam kolom
    selebar item terpanjang, jadi jumlah item per baris = lebar grafik / item terpanjang."""
    if not labels:
        return 0
    w = max(6 * len(str(t)) + 46 for t in labels)  # simbol + teks (font 10 px) + jarak
    per_baris = max(1, int(lebar // w))
    return math.ceil(len(labels) / per_baris)


def gaya(fig, tinggi, judul, nomor=None, legend="tidak", labels=(), lebar=600):
    """Gaya yang sama untuk semua grafik: judul kecil rata kiri dengan nomor oranye.
    legend="atas": legenda mendatar di bawah judul; ruang atas dihitung dari jumlah baris
    legenda (perkiraan dari `lebar` grafik dalam px) supaya tidak menabrak judul."""
    teks = f"<span style='color:{AKSEN}'>{nomor}</span>  {judul}" if nomor else judul
    baris_legend = _baris_legend(labels, lebar) if legend == "atas" else 0
    fig.update_layout(
        height=tinggi,
        title=dict(text=teks, x=0, xanchor="left", y=1, yref="container", yanchor="top", pad=dict(t=6),
                   font=dict(size=14, family=FONT, color=TINTA, weight=700)),
        font=dict(family=FONT, size=11, color=TINTA),
        margin=dict(l=4, r=4, t=34 + 17 * baris_legend, b=4),
        paper_bgcolor="white", plot_bgcolor="white",
        legend_title_text="",
        hoverlabel=dict(font_family=FONT),
    )
    if legend == "atas":
        fig.update_layout(legend=dict(orientation="h", y=1.0, yanchor="bottom", x=0, xanchor="left",
                                      font_size=10, traceorder="normal", itemsizing="constant"))
    elif legend == "dalam_kanan_bawah":  # di dalam area grafik, pojok yang kosong
        fig.update_layout(legend=dict(x=0.99, y=0.02, xanchor="right", yanchor="bottom", font_size=10,
                                      bgcolor="rgba(255,255,255,0.9)", traceorder="normal"))
    elif legend == "dalam_kanan_atas":  # di dalam area grafik, pojok kanan atas yang kosong
        fig.update_layout(legend=dict(x=0.99, y=0.99, xanchor="right", yanchor="top", font_size=9,
                                      bgcolor="rgba(255,255,255,0.8)", traceorder="normal",
                                      tracegroupgap=0, itemwidth=30))
    elif legend == "tidak":
        fig.update_layout(showlegend=False)
    fig.update_xaxes(gridcolor="#ececec", zeroline=False, linecolor=TINTA, title_font_size=11, automargin=True)
    fig.update_yaxes(gridcolor="#ececec", zeroline=False, title_font_size=11, automargin=True)
    return fig


# ---------------------------------------------------------------- GRAFIK (Gambar 7.1 - 7.6)
def fig_peta(df, tinggi=520, warna="Kategori aktivitas", nomor="01"):
    """7.1 Di mana: titik GPS tiap pengunjung."""
    kol, peta_warna, urutan = (
        ("kategori_aktivitas", WARNA_KATEGORI, KATEGORI_ORDER) if warna == "Kategori aktivitas"
        else ("kerumunan_label", WARNA_KERUMUNAN, list(KERUMUNAN_LABEL.values()))
    )
    # zoom dihitung dari sebaran titik supaya semua titik muat di tinggi peta
    rentang = max(df["latitude"].max() - df["latitude"].min(), 0.002) * 1.25
    zoom = min(17.5, math.log2((tinggi - 40) * 360 / (512 * rentang)))  # peta dasar memakai ubin 512 px
    fig = px.scatter_map(
        df, lat="latitude", lon="longitude", color=kol,
        color_discrete_map=peta_warna, category_orders={kol: urutan},
        hover_data={"aktivitas": True, "fasilitas": True, "jam": True, "latitude": False, "longitude": False},
        center=dict(lat=df["latitude"].mean(), lon=df["longitude"].mean()),
        zoom=zoom, map_style="carto-positron",
    )
    fig.update_traces(marker=dict(size=8, opacity=0.85))
    gaya(fig, tinggi, "Di mana pengunjung berada", nomor, legend="dalam")
    fig.update_layout(legend=dict(x=0.01, y=0.99, bgcolor="rgba(255,255,255,0.85)", font_size=10))
    return fig


def _per_jam(df):
    return (df.groupby("jam").agg(pengunjung=("id", "count"), kerumunan=("tingkat_kerumunan", "mean"))
            .reindex(range(6, 23)).reset_index())


def fig_jam_jumlah(df, tinggi=380, nomor="02"):
    """7.2a Kapan: jumlah pengunjung per jam."""
    fig = px.bar(_per_jam(df), x="jam", y="pengunjung", color_discrete_sequence=[AKSEN])
    fig.update_xaxes(dtick=2, title="Jam")
    fig.update_yaxes(title="Pengunjung")
    return gaya(fig, tinggi, "Kapan: pengunjung per jam", nomor, legend="tidak")


def fig_jam_kerumunan(df, tinggi=380, nomor="02"):
    """7.2b Kapan: rata-rata tingkat kerumunan per jam.
    Dibuat grafik terpisah (bukan sumbu Y kedua) supaya tidak salah baca."""
    fig = px.line(_per_jam(df), x="jam", y="kerumunan", markers=True, color_discrete_sequence=[TINTA])
    fig.update_traces(line_width=2, marker_size=7)
    fig.update_xaxes(dtick=2, title="Jam")
    fig.update_yaxes(range=[0.8, 5.2], title="Rata-rata kerumunan (1-5)")
    return gaya(fig, tinggi, "Kapan: kerumunan per jam", nomor, legend="tidak")


def fig_aktivitas(df, tinggi=480, nomor="03"):
    """7.3 Apa: aktivitas diurutkan dari yang terbanyak."""
    g = df.groupby(["aktivitas", "kategori_aktivitas"]).size().reset_index(name="jumlah")
    fig = px.bar(g, x="jumlah", y="aktivitas", orientation="h", color="kategori_aktivitas",
                 color_discrete_map=WARNA_KATEGORI, category_orders={"kategori_aktivitas": KATEGORI_ORDER})
    fig.update_yaxes(categoryorder="total ascending", title="", tickfont_size=10)
    fig.update_xaxes(title="Pengunjung")
    return gaya(fig, tinggi, "Apa: aktivitas pengunjung", nomor, legend="dalam_kanan_bawah")


def fig_fasilitas(df, tinggi=420, nomor="04"):
    """7.4 Fasilitas apa yang dipakai tiap kategori aktivitas (stacked bar).
    Hanya 7 fasilitas teratas yang diberi warna sendiri, sisanya digabung 'Lainnya'."""
    top = df["fasilitas"].value_counts().index[:7].tolist()
    d = df.assign(fasilitas=df["fasilitas"].where(df["fasilitas"].isin(top), "Lainnya"))
    g = d.groupby(["kategori_aktivitas", "fasilitas"]).size().reset_index(name="jumlah")
    urutan_fas = top + ["Lainnya"]
    fig = px.bar(g, x="jumlah", y="kategori_aktivitas", color="fasilitas", orientation="h",
                 color_discrete_map=dict(zip(urutan_fas, PALET + [ABU])),
                 category_orders={"fasilitas": urutan_fas, "kategori_aktivitas": KATEGORI_ORDER[::-1]})
    fig.update_traces(marker_line_width=1.5, marker_line_color="white")
    fig.update_yaxes(title="", tickfont_size=10)
    fig.update_xaxes(title="Pengunjung")
    # Legenda di pojok kanan atas: baris teratas (Ibadah, Rekreasi air) biasanya paling pendek
    return gaya(fig, tinggi, "Apa: fasilitas per kategori", nomor, legend="dalam_kanan_atas")


def fig_cuaca_bar(df, tinggi=380, nomor="05"):
    """7.5a Dalam kondisi apa: rata-rata kerumunan per cuaca (n = jumlah pengunjung)."""
    g = df.groupby("cuaca").agg(kerumunan=("tingkat_kerumunan", "mean"), n=("id", "count")).reset_index()
    fig = px.bar(g, x="cuaca", y="kerumunan", text="n", category_orders={"cuaca": CUACA_ORDER},
                 color_discrete_sequence=[AKSEN])
    fig.update_traces(texttemplate="n=%{text}", textposition="outside", textfont_size=10)
    fig.update_yaxes(range=[0, 5.6], title="Rata-rata kerumunan (1-5)")
    fig.update_xaxes(title="")
    return gaya(fig, tinggi, "Kondisi: kerumunan per cuaca", nomor, legend="tidak")


def fig_cuaca_scatter(df, tinggi=380, variabel="Suhu (°C)", nomor="05", lebar=600):
    """7.5b Pengunjung per jam vs suhu atau kelembapan. Satu titik = satu jam pada satu tanggal."""
    kol = "suhu_c" if variabel.startswith("Suhu") else "kelembapan_pct"
    g = df.groupby(["tanggal", "jam"]).agg(pengunjung=("id", "count"), nilai=(kol, "mean"),
                                           cuaca=("cuaca", "first")).reset_index()
    fig = px.scatter(g, x="nilai", y="pengunjung", color="cuaca", hover_data=["tanggal", "jam"],
                     color_discrete_map=WARNA_CUACA, category_orders={"cuaca": CUACA_ORDER})
    fig.update_traces(marker=dict(size=9, line=dict(width=1.5, color="white")))
    fig.update_xaxes(title=variabel)
    fig.update_yaxes(title="Pengunjung per jam")
    return gaya(fig, tinggi, f"Kondisi: pengunjung vs {variabel.split(' ')[0].lower()}", nomor,
                legend="atas", labels=urut(g["cuaca"], CUACA_ORDER), lebar=lebar)


def fig_heatmap(df, tinggi=520, baris="Fasilitas", nomor="06"):
    """7.6 Siapa: kategori umur per fasilitas atau per jam."""
    kol = "fasilitas" if baris == "Fasilitas" else "jam"
    tabel = pd.crosstab(df[kol], df["kategori_umur"]).reindex(columns=urut(df["kategori_umur"], UMUR_ORDER))
    if kol == "fasilitas":
        tabel = tabel.loc[tabel.sum(axis=1).sort_values(ascending=False).index]
    else:
        tabel.index = [f"{j:02d}.00" for j in tabel.index]
    fig = px.imshow(tabel, text_auto=True, aspect="auto", color_continuous_scale=SKALA_AKSEN,
                    labels=dict(x="", y="", color="Pengunjung"))
    fig.update_traces(textfont_size=10, xgap=2, ygap=2)
    fig.update_yaxes(tickfont_size=10)
    fig.update_xaxes(side="top", tickangle=0, tickfont_size=10)
    gaya(fig, tinggi, f"Siapa: umur per {baris.lower()}", nomor, legend="tidak")
    # angka sudah tertulis di tiap sel, jadi skala warna tidak perlu (lebih banyak ruang untuk kolom)
    fig.update_layout(coloraxis_showscale=False, margin_t=58)
    return fig


# ---------------------------------------------------------------- MOTIF JUDUL
# Judul bergaya desain referensi: kata dipotong garis, misalnya "Sir ——— ing."
CSS = f"""
<style>
.motif {{font-family: 'Inter Tight', Inter, sans-serif; font-weight: 700; color: {TINTA};}}
    #  letter-spacing: -0.03em; line-height: 1; display: flex; align-items: center; gap: .18em; margin: 0;}}
    # .motif .garis {{display: inline-block; width: 1.9em; height: .075em; background: {TINTA};}}
    # .motif .kotak {{display: inline-block; width: .55em; height: .55em; background: {AKSEN}; margin-right: .35em;}}
.sub {{font-family: Inter, sans-serif; font-size: 12px; color: #555; margin-top: 6px; letter-spacing: .02em;}}
.sub b {{color: {AKSEN};}}
/* Bar atas (navigasi halaman + tombol sidebar) disembunyikan, muncul lagi saat mouse diarahkan ke atas.
   Ruang yang tadinya dipakai bar diberikan ke konten. */
[data-testid="stHeader"] {{opacity: 0; transition: opacity .25s ease; background: rgba(255,255,255,.97);
                          border-bottom: 1px solid #e2e2e2;}}
[data-testid="stHeader"]:hover, [data-testid="stHeader"]:focus-within {{opacity: 1;}}
[data-testid="stMainBlockContainer"] {{padding-top: 12px;}}
</style>
"""


def judul_motif(kiri, kanan, ukuran=40, sub=None, kotak=True):
    """HTML judul bermotif. kiri + garis + kanan, dengan kotak oranye di depan."""
    k = "<span class='kotak'></span>" if kotak else ""
    s = f"<div class='sub'>{sub}</div>" if sub else ""
    return (f"<div><div class='motif' style='font-size:{ukuran}px'>{k}{kiri}<span class='garis'></span>{kanan}</div>{s}</div>")
