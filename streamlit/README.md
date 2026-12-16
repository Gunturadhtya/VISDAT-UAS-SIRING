# Dashboard Streamlit: Aktivitas Pengunjung Siring (prototipe, data dummy)

## Isi folder

| File | Fungsi |
|---|---|
| `app.py` | Pintu masuk: muat data, filter di sidebar, navigasi dua halaman |
| `siring.py` | Data, warna, dan semua fungsi grafik (dipakai kedua halaman) |
| `app_pages/satu_layar.py` | Halaman **Satu layar**: semua grafik dalam satu layar penuh tanpa scroll |
| `app_pages/eksplorasi.py` | Halaman **Eksplorasi**: grafik per tab, lebih besar, dengan pilihan tampilan |
| `.streamlit/config.toml` | Tema: warna, font, ukuran angka |
| `make_dummy_data.py` | Membuat `data/dummy_clean.csv` (700 baris simulasi) |
| `data/dummy_clean.csv` | Data dummy, kolomnya sama dengan Tabel 3.1 (dataset bersih) |
| `requirements.txt` | Library yang perlu di-install (lokal dan saat deploy) |

## Menjalankan di laptop

```powershell
conda activate visualisasi-data
cd "D:\04_University\05_Semester_5\Visualisasi Data\UAS\AI-output\streamlit"
streamlit run app.py
```

Browser terbuka di http://localhost:8501. Setelah mengubah `app.py` atau halaman, klik **Rerun**. Setelah mengubah `siring.py` atau `config.toml`, hentikan (Ctrl+C) lalu jalankan ulang supaya perubahan pasti terbaca.

### Menampilkan "Satu layar" tanpa scroll

1. Tekan **F11** (browser layar penuh).
2. Arahkan mouse ke tepi paling atas layar: bar atas (navigasi halaman dan tombol `>>` untuk sidebar) muncul. Bar ini sengaja disembunyikan saat tidak dipakai. Buka sidebar dengan `>>`, pilih **Ukuran layar** yang sama dengan resolusi monitor (mis. 1920×1080 atau 1366×768), lalu tutup lagi sidebar.

Streamlit tidak bisa membaca ukuran layar sendiri, jadi tinggi grafik dihitung dari pilihan ini. Sudah dicek tanpa scroll di 1920×1080 dan 1366×768. Kalau laptop memakai scaling Windows 125%, pilih 1536×864.

## Cara kerja kodenya

Streamlit menjalankan ulang skrip dari atas setiap kali filter diubah.

1. **`app.py`** membaca CSV (sekali saja, berkat `@st.cache_data`), membuat filter di sidebar, menyaring data, lalu menitipkan hasilnya di `st.session_state["df"]`. Terakhir, `st.navigation` menjalankan halaman yang sedang dibuka. Karena filter ada di `app.py`, filter tetap sama saat pindah halaman.
2. **Halaman** (`app_pages/`) hanya mengatur tata letak: kolom, baris, dan ukuran. Isinya memanggil fungsi grafik dari `siring.py`.
3. **`siring.py`** berisi satu fungsi per gambar Bab 7. Setiap fungsi menerima data dan tinggi grafik, lalu mengembalikan grafik Plotly. Karena kedua halaman memanggil fungsi yang sama, grafiknya selalu identik. Fungsi `gaya()` memberi semua grafik gaya yang sama (judul bernomor oranye, font, grid tipis).

| Fungsi di `siring.py` | Gambar | Pertanyaan | Jenis grafik |
|---|---|---|---|
| `fig_peta()` | 7.1 | Di mana | Peta titik GPS, warna kategori aktivitas atau kerumunan |
| `fig_jam_jumlah()`, `fig_jam_kerumunan()` | 7.2 | Kapan | Bar pengunjung per jam + garis rata-rata kerumunan |
| `fig_aktivitas()` | 7.3 | Apa | Bar horizontal terurut |
| `fig_fasilitas()` | 7.4 | Apa | Stacked bar (7 fasilitas teratas, sisanya "Lainnya") |
| `fig_cuaca_bar()`, `fig_cuaca_scatter()` | 7.5 | Dalam kondisi apa | Bar kerumunan per cuaca + scatter pengunjung vs suhu/kelembapan |
| `fig_heatmap()` | 7.6 | Siapa | Heatmap kategori umur per fasilitas atau per jam |

Grafik per jam sengaja dibuat dua grafik, bukan satu grafik dengan dua sumbu Y, karena dua sumbu Y mudah disalahbaca.

## Desain

Mengikuti referensi: latar putih, teks hitam tebal, satu aksen oranye-merah (`#eb4a1e`), sudut kotak tanpa lengkung, kotak oranye kecil, dan judul yang dipotong garis ("Sir —— ing."). Font Inter dan Inter Tight (Google Fonts). Peta dasar berwarna abu-abu, mirip foto grayscale di referensi.

Supaya grafik tetap akurat, beberapa hal tidak ikut dibuat monokrom:
- **Kategori** (aktivitas, fasilitas, cuaca) memakai warna berbeda dengan oranye-merah sebagai warna pertama. Kalau semuanya diberi gradasi oranye, kategori akan sulit dibedakan. Palet ini sudah dicek aman untuk buta warna.
- **Nilai berurutan** (tingkat kerumunan, angka heatmap) memakai gradasi satu warna oranye, dari terang ke gelap.
- Grafik dengan satu seri data memakai oranye-merah atau hitam.

Pengaturan warna dan font ada di `.streamlit/config.toml` dan di bagian WARNA & GAYA `siring.py`. CSS hanya dipakai untuk judul bermotif dan untuk menyembunyikan bar atas sampai mouse diarahkan ke sana (`CSS` dan `judul_motif()` di `siring.py`).

## Kenapa Plotly

- Interaktif tanpa kode tambahan: hover menampilkan nilai, bisa zoom, dan bisa diunduh sebagai PNG (berguna untuk Gambar 7.x di laporan).
- Satu library untuk semua grafik, termasuk peta titik (`scatter_map`, peta dasar CARTO tanpa API key).
- `plotly.express` cukup beberapa baris per grafik.

## Mengganti data dummy dengan data asli

1. Simpan CSV bersih di folder `data/`, misalnya `data/siring_clean.csv`.
2. Pastikan nama kolomnya sama dengan Tabel 3.1: `id, tanggal, jam, latitude, longitude, kategori_aktivitas, aktivitas, kategori_umur, tingkat_kerumunan, fasilitas, cuaca, suhu_c, kelembapan_pct, ukuran_kelompok`. Format `tanggal` YYYY-MM-DD, `tingkat_kerumunan` angka 1–5.
3. Ubah satu baris di **`siring.py`**:
   ```python
   DATA_FILE = Path(__file__).parent / "data" / "siring_clean.csv"
   ```
   Label "DATA DUMMY" otomatis hilang karena nama file tidak lagi mengandung kata `dummy`. Kalau ada kolom yang kurang, dashboard menampilkan nama kolomnya.
4. Baris yang ditandai kurang andal (GPS > batas atau cuaca `stale`, Subbab 3.2 langkah 7) sebaiknya sudah dibuang dari CSV.

## Deploy ke Streamlit Community Cloud (gratis)

1. Buat repository GitHub baru (misalnya `siring-dashboard`) berisi isi folder ini, **termasuk folder `.streamlit/` dan `app_pages/`**.
2. Buka https://share.streamlit.io, masuk dengan akun GitHub.
3. Klik **Create app**, pilih repository, branch `main`, dan *Main file path* `app.py`.
4. Klik **Deploy**. Beberapa menit kemudian dashboard punya alamat `https://<nama>.streamlit.app`.
5. Setiap `git push` ke repository otomatis memperbarui dashboard.

Catatan privasi: kalau repository publik, CSV di dalamnya juga publik. Data dummy aman. Untuk data asli dengan koordinat GPS, pertimbangkan repository private.
