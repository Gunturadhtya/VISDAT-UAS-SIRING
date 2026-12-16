"""
Halaman "Eksplorasi": satu tab per pertanyaan (di mana, kapan, apa, kondisi, siapa),
grafik lebih besar dan ada pilihan tampilan (warna peta, suhu/kelembapan, baris heatmap).
"""
import streamlit as st

import siring as s

df = st.session_state["df"]

kiri, *kpi = st.columns([2.2, 1, 1, 1, 1.6], vertical_alignment="center")
kiri.html(s.judul_motif("Eksplo", "rasi.", ukuran=40, sub="Telusuri tiap grafik lebih detail"))
if s.IS_DUMMY:
    st.warning("Angka dan pola di sini belum hasil observasi asli.", title="Data dummy (simulasi)")

if df.empty:
    st.info("Tidak ada data untuk filter ini. Ubah filter di sidebar.")
    st.stop()

kpi[0].metric("Pengunjung", f"{len(df):,}")
kpi[1].metric("Rata-rata kerumunan", f"{df['tingkat_kerumunan'].mean():.1f}/5")
kpi[2].metric("Jam tersibuk", f"{df['jam'].value_counts().idxmax():02d}.00")
kpi[3].metric("Fasilitas terpadat", df["fasilitas"].value_counts().idxmax())

tab = st.tabs(["Di mana", "Kapan", "Apa", "Kondisi", "Siapa", "Data"])

with tab[0]:
    warna = st.segmented_control("Warna titik", ["Kategori aktivitas", "Tingkat kerumunan"],
                                 default="Kategori aktivitas", key="warna_peta")
    st.plotly_chart(s.fig_peta(df, 600, warna or "Kategori aktivitas"), theme=None)

with tab[1]:
    a, b = st.columns(2)
    a.plotly_chart(s.fig_jam_jumlah(df, 440), theme=None)
    b.plotly_chart(s.fig_jam_kerumunan(df, 440), theme=None)

with tab[2]:
    a, b = st.columns(2)
    a.plotly_chart(s.fig_aktivitas(df, 520), theme=None)
    b.plotly_chart(s.fig_fasilitas(df, 520), theme=None)

with tab[3]:
    var = st.segmented_control("Bandingkan dengan", ["Suhu (°C)", "Kelembapan (%)"], default="Suhu (°C)",
                               key="var_cuaca")
    a, b = st.columns(2)
    a.plotly_chart(s.fig_cuaca_bar(df, 440), theme=None)
    b.plotly_chart(s.fig_cuaca_scatter(df, 440, var or "Suhu (°C)"), theme=None)

with tab[4]:
    baris = st.segmented_control("Baris heatmap", ["Fasilitas", "Jam"], default="Fasilitas", key="baris_heatmap")
    st.plotly_chart(s.fig_heatmap(df, 560, baris or "Fasilitas"), theme=None)

with tab[5]:
    tampil = df.drop(columns="kerumunan_label")
    st.dataframe(tampil, hide_index=True)
    st.download_button("Unduh data terfilter (CSV)", tampil.to_csv(index=False), "siring_terfilter.csv",
                       "text/csv", icon=":material/download:")
