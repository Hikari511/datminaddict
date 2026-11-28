# ParkWise | Hasil fase 2

**Pengembangan Sistem Prediksi Ketersediaan Slot Parkir dan Rekomendasi Lokasi Parkir Menggunakan Perbandingan Algoritma Machine Learning pada Dataset Parking Birmingham**

XGBoost dipilih dari delapan percobaan validasi dengan MAE 17,437 slot. Sesudah refit, MAE test mencapai 17,271 slot pada 5.322 pasangan ID dan waktu. Hasil ini berlaku untuk replay Birmingham 2016 pada cakupan waktu dan ID yang diteliti.

## Data dan cakupan

CSV lokal memiliki SHA-256 `f1e28b9c697769a1a05cd20148241b60b1a73fee4907611163efc6fd9d12770a`. Dari 35.717 baris dengan 30 ID, pembersihan mengeluarkan 216 duplikat identik, 12 okupansi negatif dan 373 okupansi di atas kapasitas. Tersisa 35.116 observasi. Seleksi memakai minimal 100 sampel berlabel dan 10 hari train. BHMBRTARC01 memiliki 0 sampel train dan NIA North memiliki 99 pada 8 hari.

| Split berdasarkan tanggal target | Hari teramati | ID | Input valid | Berlabel | Input tanpa label |
|---|---:|---:|---:|---:|---:|
| Train sebelum 25 November | 50 | 28 | 20.639 | 20.275 | 364 |
| Validasi 25 November–5 Desember | 9 | 28 | 3.406 | 3.274 | 132 |
| Test mulai 6 Desember | 14 | 28 | 5.456 | 5.322 | 134 |

Grid per ID dan tanggal berjarak 30 menit pada 08:05–16:35. Pencocokan mundur memakai pengamatan valid terakhir berusia maksimal 15 menit, inklusif. Waktu prediksi yang dapat dilayani adalah 08:35–16:05. Kedua input harus tersedia. Target adalah pengamatan yang memenuhi toleransi pada grid 30 menit setelah waktu prediksi. Usia observasi input diperoleh dari `issue_time - observed_at`, usia lag dari `issue_time - 30 menit - prev_observed_at`. LastUpdated dianggap sebagai waktu data tersedia karena waktu penerimaan tidak dicatat.

## EDA pada training

Pada 24.498 observasi mentah train terdapat 154 duplikat, lalu 10 okupansi negatif dan 108 di atas kapasitas setelah deduplikasi. Sebanyak 2.524 dari 26.208 titik grid kalender untuk 28 ID tidak memiliki observasi valid, termasuk dua tanggal penuh. Dalam sampel berlabel, rerata okupansi pada waktu prediksi mencapai 0,544 pada hari kerja (15.323 sampel) dan 0,354 pada akhir pekan (4.952 sampel). Perbandingan ini berbobot sampel yang tersedia. Korelasi Pearson rasio okupansi saat ini dengan target adalah 0,985 dan korelasi lag dengan target 0,948. Heatmap, profil jam, distribusi kapasitas dan karakteristik tiap ID tersedia di [notebook EDA](../notebooks/01_eda_train.ipynb).

## Eksperimen

Seluruh ML menggunakan pipeline one-hot untuk ID dan standardisasi numerik, termasuk fitur kalender issue time, kapasitas, rasio saat ini, rasio lag dan selisihnya. Transformasi dipelajari dalam fit pipeline pada data pengembangan yang diizinkan pada setiap tahap. Linear Regression memakai konfigurasi default. Random Forest menguji 100 pohon dengan kedalaman 8 atau tanpa batas. XGBoost menguji 100 atau 200 pohon, kedalaman 3 atau 5, learning rate 0,05 dan objective reg:squarederror. Kedua keluarga pohon memakai seed 42 dan 2 thread. Persistence memprediksi rasio saat ini.

Prediksi rasio dibatasi ke [0, 1]. Estimasi slot kosong adalah kapasitas dikalikan satu dikurangi rasio prediksi. Perhitungan metrik memakai presisi penuh. Pemeringkatan validasi memakai MAE slot, RMSE slot, urutan keluarga dalam blueprint, kemudian urutan konfigurasi. Pemenang per keluarga dan pilihan produk disimpan ke [keputusan seleksi](../outputs/selection.json) sebelum refit pada 23.549 sampel train+validation dan evaluasi test.

| Split | Model | MAE slot | RMSE slot | MAE rasio | RMSE rasio | MAE makro slot |
|---|---|---:|---:|---:|---:|---:|
| Validasi | Persistence | 52,558 | 92,039 | 0,03775 | 0,05311 | 51,332 |
| Validasi | Linear Regression | 20,344 | 34,065 | 0,01611 | 0,02391 | 19,893 |
| Validasi | Random Forest | 17,983 | 30,955 | 0,01439 | 0,02158 | 17,684 |
| Validasi | XGBoost | 17,437 | 29,632 | 0,01382 | 0,02042 | 17,130 |
| Test | Persistence | 52,025 | 92,373 | 0,03748 | 0,05286 | 49,730 |
| Test | Linear Regression | 19,988 | 33,958 | 0,01577 | 0,02297 | 19,211 |
| Test | Random Forest | 17,426 | 29,806 | 0,01410 | 0,02064 | 16,770 |
| Test | XGBoost | 17,271 | 29,502 | 0,01362 | 0,01927 | 16,564 |

Rasio dinyatakan dalam proporsi 0–1. MAE makro merata-ratakan MAE slot per ID dengan bobot setara. Konfigurasi terbaik RF memakai kedalaman tanpa batas. XGBoost terpilih dengan 200 pohon dan kedalaman 5. Selisih MAE test dengan RF hanya 0,155 slot. Eksperimen memakai satu periode validasi dan satu periode test tanpa estimasi ketidakpastian selisih antarmodel.

## Interpretasi kesalahan

- Residual slot didefinisikan sebagai prediksi dikurangi aktual. Pada test, rerata residual XGBoost **+4,776 slot**, median +1,938 dan persentil 5–95 sebesar −30,526 hingga +46,866. Bias positif berarti prediksi rata-rata melebihkan slot kosong.
- Pada jam prediksi 10, MAE XGBoost 24,213 slot (700 sampel). Pada jam 13, MAE 14,359 (593 sampel). MAE harian antara lain 22,065 pada 11 Desember dan 14,043 pada 14 Desember. Jumlah dan komposisi ID dapat berbeda. Lintasan aktual–prediksi ditampilkan untuk ID pertama menurut alfabet pada tiga tanggal pertama test.
- Ambang okupansi tinggi ditetapkan pada rasio aktual target minimal 0,85 sebelum evaluasi. Pada validasi terdapat 560 sampel tinggi dengan MAE XGBoost 12,809 slot. Pada test terdapat 770 sampel tinggi dari 15 ID dengan MAE 12,691 slot dan MAE rasio 0,01509. Untuk 4.552 sampel di bawah ambang, MAE 18,046 slot dan MAE rasio 0,01337. Kelompok okupansi tinggi memiliki galat slot lebih kecil tetapi galat proporsi lebih besar.
- MAE test XGBoost per ID berkisar dari 3,304 slot pada BHMEURBRD02 (kapasitas 220) hingga 62,264 slot pada Others-CCCPS133 (kapasitas 4.675). Keduanya memiliki 213 sampel. Tabel per ID memuat keempat metode dan jumlah sampel.
- Pada model refit, occupancy_rate memiliki importance 0,957 pada XGBoost dan 0,972 pada RF. Ukuran ini menggambarkan penggunaan fitur oleh masing-masing model. Korelasi dengan lag dan delta membatasi interpretasi kontribusi individual serta kesimpulan kausal.

## Integrasi replay

Daftar `outputs/replay_inputs.csv` mencakup 5.456 pasangan. Sebanyak 97,54% memiliki label untuk evaluasi. Untuk mencoba salah satu dari 134 kasus tanpa label, jalankan dari root dengan .venv:

```python
from src.forecast import forecast, load_product
from src.preprocessing import read_raw

ranking, unavailable = forecast(
    read_raw(), "2016-12-06 08:35", ["BHMNCPPLS01"], load_product()
)
print(ranking[["parking_id", "target_time", "predicted_rate", "free_slots"]])
```

Pada bundle tersimpan, target 09:05 menghasilkan estimasi **415,536 slot** dari kapasitas 450. Ini prediksi historis. Peringkat menggunakan slot kosong dan rasio kosong menurun, kemudian ID menaik. ID yang kekurangan input mendapat status terpisah. Dataset hanya mencakup jam terbatas, pemetaan fisik antar-ID belum terverifikasi, dan kapasitas lintas ID tidak boleh dijumlahkan. Evaluasi rekomendasi pada fase ini menguji urutan dan ketersediaan input. Kegunaan bagi pengemudi di lapangan belum diukur.

## Lingkungan, perintah dan artefak

Eksperimen dijalankan di Windows dengan Python 3.12.14. Versi impor terverifikasi adalah pandas 2.3.3, NumPy 2.5.5, scikit-learn 1.9.1, XGBoost 3.4.1, joblib 1.6.0, Matplotlib 3.11.2, seaborn 0.13.2, Streamlit 1.67.0 dan pytest 9.2.0. [Lockfile](../requirements-lock.txt) memuat dependensi transitif dari lingkungan aktual.

Perintah inti yang dijalankan dari root menggunakan PowerShell:

```powershell
uv --no-cache python list --only-installed --offline
uv python install 3.12 --install-dir .python-runtime --no-bin --no-registry --no-cache
.\.python-runtime\cpython-3.12.14-windows-x86_64-none\python.exe -m venv .venv
uv pip install --python .venv\Scripts\python.exe -r requirements.txt --no-cache
.\.venv\Scripts\python -m pip freeze | Set-Content -Encoding ascii requirements-lock.txt
.\.venv\Scripts\python -m pytest -q tests/test_data.py
.\.venv\Scripts\python -m src.train select
.\.venv\Scripts\python -m src.train evaluate
.\.venv\Scripts\python -m pip check
.\.venv\Scripts\python -m pytest -q
```

Pada mesin lain gunakan Python 3.12.14 dan pasang `requirements-lock.txt` ke .venv baru. Untuk mereproduksi eksperimen ke direktori terpisah, tambahkan `--out <direktori>` yang sama pada select dan evaluate. Eksekusi notebook dari root memakai kernel .venv:

```powershell
$env:PATH = (Resolve-Path .venv\Scripts).Path + ';' + $env:PATH
$env:MPLCONFIGDIR = Join-Path $env:TEMP 'parkwise-mpl'
$env:JUPYTER_CONFIG_DIR = Join-Path $env:TEMP 'parkwise-jupyter-config'
$env:JUPYTER_RUNTIME_DIR = Join-Path $env:TEMP 'parkwise-jupyter'
$env:IPYTHONDIR = Join-Path $env:TEMP 'parkwise-ipython'
.\.venv\Scripts\python -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 notebooks\01_eda_train.ipynb
.\.venv\Scripts\python -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 notebooks\02_modeling.ipynb
```

Model, metadata, keputusan, cakupan, delapan percobaan validasi, prediksi dan metrik kedua split tersimpan di [outputs](../outputs/). Pada setiap split tersedia metrik keseluruhan, per ID dan per kelompok okupansi. [Notebook evaluasi](../notebooks/02_modeling.ipynb) memuat tabel per ID, per jam dan per tanggal. Tujuh grafik PNG tersimpan di [direktori grafik](../outputs/figures/).

Hasil akhir pytest adalah **13 lulus**. Pengujian memverifikasi sumber dan timestamp, seleksi ID, fitur sebelum dan sesudah pemotongan riwayat, ketersediaan inferensi tanpa label, model yang dimuat ulang, jalur persistence, ranking dan perhitungan ulang metrik. pip check melaporkan seluruh dependensi terpasang konsisten. Delapan sel kode pada kedua notebook menyimpan hasil eksekusi.

Eksperimen juga dijalankan ulang ke direktori sementara dengan opsi `--out`. Keputusan produk, konfigurasi seluruh keluarga dan metrik keseluruhan kedua split cocok. Perbandingan 12 CSV menemukan selisih numerik terbesar sekitar 1,14 × 10⁻¹² pada tabel prediksi test. Angka yang ditampilkan pada laporan tetap sama.

Codex membantu implementasi, eksekusi serta dokumentasi. Pembagian kontribusi manusia dicatat oleh tim berdasarkan pekerjaan aktual.
