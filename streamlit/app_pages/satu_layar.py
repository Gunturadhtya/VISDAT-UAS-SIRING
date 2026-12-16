"""
Halaman "Satu layar": semua grafik (Gambar 7.1 - 7.6) dalam satu layar penuh tanpa scroll.

Tata letak (4 kolom x 2 baris):
  baris atas : 01 peta | 02 pengunjung per jam | 02 kerumunan per jam | 05 kerumunan per cuaca
  baris bawah: 03 aktivitas | 04 fasilitas per kategori | 05 pengunjung vs suhu | 06 umur per fasilitas

Streamlit tidak tahu ukuran layar, jadi tinggi grafik dihitung dari pilihan
"Ukuran layar" di sidebar. Cara pakai: tekan F11 (layar penuh), tutup sidebar,
lalu pilih ukuran yang sama dengan resolusi layar.
"""
import streamlit as st

import siring as s

df = st.session_state["df"]

UKURAN = {"1366×768": (1366, 768), "1536×864": (1536, 864), "1920×1080": (1920, 1080), "2560×1440": (2560, 1440)}
with st.sidebar:
    pilih = st.segmented_control(
        "Ukuran layar (F11)", list(UKURAN), default="1920×1080", key="ukuran_layar",
        help="Resolusi layar saat browser layar penuh (F11) dan sidebar ditutup. "
             "Ukuran grafik disesuaikan agar semuanya muat tanpa scroll.")
lebar_layar, tinggi_layar = UKURAN[pilih or "1920×1080"]
# Sisa tinggi untuk 2 baris grafik: layar dikurangi tepi atas, baris judul, dan jarak antarbaris.
# (Bar navigasi atas tersembunyi dan hanya muncul saat mouse di atas, jadi tidak memakan tempat.)
tinggi = int((tinggi_layar - 40 - 84 - 48) / 2)  # 40 = tepi atas + cadangan
lebar_utama = lebar_layar - 100  # lebar area utama (tanpa sidebar), dikurangi tepi kiri-kanan


def lebar_kolom(rasio):
    """Perkiraan lebar tiap kolom dalam px, dipakai untuk menyusun legenda."""
    return [int(lebar_utama * r / sum(rasio)) - 16 for r in rasio]


# ---------------------------------------------------------------- BARIS JUDUL + ANGKA UTAMA
kiri, *kpi = st.columns([2.2, 1, 1.1, 1, 1.7], vertical_alignment="center")
label_data = "<b>DATA DUMMY</b> · simulasi, bukan hasil observasi" if s.IS_DUMMY else "Observasi lapangan"
kiri.html(s.judul_motif("Sir", "ing.", ukuran=44, sub=f"Aktivitas pengunjung kawasan Siring · {label_data}"))

if df.empty:
    st.info("Tidak ada data untuk filter ini. Ubah filter di sidebar.")
    st.stop()

kpi[0].metric("Pengunjung", f"{len(df):,}")
kpi[1].metric("Rata-rata kerumunan", f"{df['tingkat_kerumunan'].mean():.1f}/5")
kpi[2].metric("Jam tersibuk", f"{df['jam'].value_counts().idxmax():02d}.00")
kpi[3].metric("Fasilitas terpadat", df["fasilitas"].value_counts().idxmax())

# ---------------------------------------------------------------- GRAFIK
opsi = dict(config={"displaylogo": False}, theme=None)  # theme=None: pakai gaya dari siring.py

rasio_atas = [1.35, 1, 1, 1]
atas = st.columns(rasio_atas, gap="small")
atas[0].plotly_chart(s.fig_peta(df, tinggi), **opsi)
atas[1].plotly_chart(s.fig_jam_jumlah(df, tinggi), **opsi)
atas[2].plotly_chart(s.fig_jam_kerumunan(df, tinggi), **opsi)
atas[3].plotly_chart(s.fig_cuaca_bar(df, tinggi), **opsi)

rasio_bawah = [1.05, 1.2, 0.9, 1.2]
lb = lebar_kolom(rasio_bawah)
bawah = st.columns(rasio_bawah, gap="small")
bawah[0].plotly_chart(s.fig_aktivitas(df, tinggi), **opsi)
bawah[1].plotly_chart(s.fig_fasilitas(df, tinggi), **opsi)
bawah[2].plotly_chart(s.fig_cuaca_scatter(df, tinggi, lebar=lb[2]), **opsi)
bawah[3].plotly_chart(s.fig_heatmap(df, tinggi), **opsi)
