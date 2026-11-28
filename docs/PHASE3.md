# ParkWise | Dashboard replay dan hasil pengujian

Dashboard fase 3 berjalan lokal menggunakan Streamlit 1.67.0, Plotly 6.9.0 dan Python 3.12.14. Pengguna dapat membandingkan ketersediaan pada 28 ID dataset Birmingham 2016. XGBoost berasal dari keputusan validasi fase 2. [Panduan penggunaan](../app/README.md) memuat cara menjalankan, contoh replay dan penanganan masalah.

## Alur data

| Halaman | Sumber | Perilaku |
|---|---|---|
| Ringkasan | Audit data, CSV mentah yang diverifikasi, metadata, metrik test, cakupan dan input replay | Menampilkan periode, horizon yang dihitung dari timestamp, ID eligible, model, MAE dan profil rerata okupansi. |
| Prediksi & Rekomendasi | replay_inputs.csv, dataset mentah, metadata dan bundle tepercaya | Pilihan waktu berasal dari input valid. Engine membatasi observasi hingga issue time dan melakukan inferensi langsung. Tabel mempertahankan urutan slot kosong, rasio kosong dan ID. |
| Analitik Data | CSV lokal, grid dan fitur fase 2, daftar ID eligible | Plotly menampilkan tren, profil hari kerja/akhir pekan, heatmap, distribusi serta tabel per-ID. Missing dihitung terhadap 18 titik per hari kalender untuk ID pilihan. Duplikat dan okupansi invalid dihitung pada ID dan tanggal terpilih. |
| Evaluasi Model | Artefak validation dan test, CSV per ID, prediksi, coverage, metadata dan importance | Membandingkan empat metode, menampilkan MAE/RMSE slot dan rasio serta MAE makro. Pilihan ID dan tanggal mengatur lintasan aktual–prediksi. Histogram residual menggunakan seluruh split. |

Data dan tabel menggunakan cache data Streamlit. Loader model menggunakan cache resource dan pemeriksaan hash dari engine. Tidak ada upload bundle. Kalender memakai waktu lokal dataset. Rekomendasi hanya membandingkan ID pilihan pengguna dan tidak menghitung jumlah kapasitas antar-ID.

Halaman analitik secara default membatasi data pada 28 ID eligible. Karena itu penghitung duplikat train untuk pilihan default adalah 151, sedangkan notebook EDA mencatat 154 pada semua ID mentah train. Kedua penghitung memiliki cakupan berbeda. Pemilihan model, hyperparameter, split, toleransi waktu dan eligibility tetap mengikuti fase 2.

## Verifikasi

| Pemeriksaan | Hasil aktual |
|---|---|
| Regresi fase 2 | 13 tes fase 2 lulus. |
| Dashboard | Tujuh tes tambahan lulus. AppTest memeriksa ringkasan, filter, hasil dan ranking, kasus input kosong/basi, bundle hilang, analitik train/retrospektif dan angka evaluasi. |
| Seluruh replay | Pada setiap issue time, engine beku hanya menerima riwayat sampai waktu itu. Seluruh 5.456 pasangan menghasilkan prediksi. Semua 5.322 prediksi slot berlabel cocok dengan CSV pada toleransi absolut 10⁻⁸. Sisanya 134 pasangan tetap menghasilkan prediksi. |
| Contoh UI | Kasus BHMNCPPLS01, 6 Desember 08:35, ikut diurutkan menggunakan hasil engine. Prediksi target 09:05 adalah 415,536 slot sebelum pembulatan. Tes membatasi riwayat sampai 08:35 serta memblokir pembacaan tabel evaluasi dari halaman prediksi. |
| Integritas | SHA-256 untuk 33 file sebelum dan sesudah fase 3 cocok. Manifest meliputi dataset, semua file outputs termasuk grafik, modul Python fase 2 dan dua notebook. |
| Runtime | Endpoint kesehatan Streamlit memberi respons ok. pip check melaporkan dependensi konsisten. |
| Browser | Chrome headless pada Windows membuka empat halaman melalui loopback di viewport 1440 × 1000 dan 390 × 844. Navigasi dan render diperiksa dengan DNS eksternal diblokir, HTTPS/WSS eksternal dibatasi, dan pemantauan permintaan aplikasi. Tidak teramati permintaan eksternal atau luapan horizontal pada tingkat halaman. Tabel lebar dapat digeser di dalam komponen. |

Perintah utama dari root:

```powershell
uv pip install --python .venv\Scripts\python.exe --no-cache --constraint requirements-lock.txt "plotly>=6,<7"
.\.venv\Scripts\python -m pip check
.\.venv\Scripts\python -m pytest -q tests/test_data.py tests/test_forecast_and_metrics.py
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python -m streamlit run app/streamlit_app.py --server.port=8501
```

Plotly adalah satu-satunya paket baru pada .venv. Lockfile menyimpan versi 6.9.0 dan penanda platform untuk pywinpty. Seluruh suite menghasilkan **20 passed**. Uji browser memakai Chrome DevTools dengan profil sementara dan server lokal. Margin grafik disesuaikan setelah pemeriksaan pertama, kemudian screenshot diambil kembali.

## Bukti tampilan

[Ringkasan desktop](screenshots/01-ringkasan.png) · [Prediksi desktop](screenshots/02-prediksi.png) · [Analitik desktop](screenshots/03-analitik.png) · [Evaluasi desktop](screenshots/04-evaluasi.png) · [Prediksi layar sempit](screenshots/02-prediksi-seluler.png)

## Interpretasi dan batasan

XGBoost dipilih berdasarkan MAE validasi. Selisih MAE test dengan Random Forest sekitar 0,155 slot. Signifikansi statistik selisih ini belum diuji. Pada test, rerata residual slot kosong XGBoost positif sekitar 4,776 slot, sehingga rata-rata ketersediaan diperkirakan terlalu tinggi. MAE rasio memakai satuan proporsi. Data mencakup jam dan periode berlabel terbatas. Label mewakili pengamatan terakhir dalam toleransi usia 15 menit pada grid target.

Uji layar sempit menggunakan viewport Chrome desktop. Pengujian pada ponsel fisik, Safari, Linux dan macOS belum dilakukan. Hasil fase 2, bukti QA dan screenshot siap menjadi bahan fase 4. Codex membantu perencanaan, implementasi, eksekusi tes, inspeksi browser serta pencatatan hasil; kontribusi anggota manusia dicatat oleh tim.
