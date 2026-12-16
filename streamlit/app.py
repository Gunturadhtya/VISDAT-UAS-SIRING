"""
Dashboard Aktivitas Pengunjung Kawasan Siring.

Struktur aplikasi:
  app.py                 <- file ini: muat data, filter di sidebar, navigasi halaman
  siring.py              <- data, warna, dan semua fungsi grafik (dipakai kedua halaman)
  app_pages/satu_layar.py  <- semua grafik dalam satu layar penuh tanpa scroll
  app_pages/eksplorasi.py  <- grafik per tab, lebih besar, dengan pilihan tampilan
  .streamlit/config.toml <- tema (warna, font)

Jalankan lokal:  streamlit run app.py
"""
import streamlit as st

import siring as s

st.set_page_config(page_title="Pengunjung Siring", layout="wide", initial_sidebar_state="collapsed")
st.html(s.CSS)  # gaya judul bermotif (garis dan kotak oranye)


@st.cache_data  # CSV hanya dibaca sekali, tidak setiap kali filter diubah
def muat():
    return s.load_data()


try:
    data = muat()
except (FileNotFoundError, ValueError) as e:
    st.error(str(e))
    st.stop()

# ---------------------------------------------------------------- FILTER (berlaku di semua halaman)
with st.sidebar:
    st.html(s.judul_motif("Fil", "ter.", ukuran=26))
    tgl_min, tgl_max = data["tanggal"].min(), data["tanggal"].max()
    tgl = st.date_input("Tanggal", (tgl_min, tgl_max), min_value=tgl_min, max_value=tgl_max)
    jam = st.slider("Jam", 6, 22, (6, 22))
    pilihan = {
        "cuaca": ("Cuaca", s.CUACA_ORDER),
        "kategori_umur": ("Kategori umur", s.UMUR_ORDER),
        "kategori_aktivitas": ("Kategori aktivitas", s.KATEGORI_ORDER),
    }
    dipilih = {}
    for kol, (label, urutan) in pilihan.items():
        opsi = s.urut(data[kol], urutan)
        dipilih[kol] = st.pills(label, opsi, default=opsi, selection_mode="multi", key=f"f_{kol}")

tgl_awal, tgl_akhir = (tgl if len(tgl) == 2 else (tgl[0], tgl[0]))  # saat baru memilih 1 tanggal
mask = data["tanggal"].between(tgl_awal, tgl_akhir) & data["jam"].between(*jam)
for kol, nilai in dipilih.items():
    mask &= data[kol].isin(nilai)

# Data terfilter dititipkan ke session_state supaya bisa dibaca oleh halaman yang aktif.
st.session_state["df"] = data[mask]

# ---------------------------------------------------------------- NAVIGASI
halaman = st.navigation(
    [
        st.Page("app_pages/satu_layar.py", title="Satu layar", icon=":material/dashboard:", default=True),
        st.Page("app_pages/eksplorasi.py", title="Eksplorasi", icon=":material/travel_explore:"),
    ],
    position="top",
)
halaman.run()
