# Kontrak integrasi fase 2

Judul akademik: Pengembangan Sistem Prediksi Ketersediaan Slot Parkir dan Rekomendasi Lokasi Parkir Menggunakan Perbandingan Algoritma Machine Learning pada Dataset Parking Birmingham

Replay memakai `outputs/replay_inputs.csv`, satu baris per ID dan issue time dengan dua observasi valid. Waktu prediksi 08:35–16:05, horizon 30 menit. Kalender dihitung dari issue time. Label didefinisikan dari observasi terakhir pada atau sebelum target dengan usia maksimal 15 menit. Daftar replay dibentuk sebelum bergabung dengan label. `outputs/test_predictions.csv` hanya memuat pasangan berlabel untuk evaluasi.

`src.forecast.load_product()` membaca metadata lokal. Field `kind` bernilai `ml` atau `persistence`. Untuk ML, loader memuat pipeline lokal model.joblib. Untuk persistence, loader memakai occupancy_rate. Fungsi `forecast(raw, issue_time, parking_ids, product)` mengembalikan tabel peringkat dan tabel status ID yang gagal. Urutan menggunakan slot kosong dan rasio kosong menurun sebelum pembulatan, kemudian ID menaik.

Pemilihan produk memakai MAE slot validasi, RMSE slot, lalu urutan Persistence, Linear Regression, Random Forest, XGBoost. Konfigurasi setiap keluarga dan pemenang dibekukan di `outputs/selection.json` sebelum refit dan evaluasi test. Analisis okupansi tinggi menggunakan rasio aktual target minimal 0,85.

Data engineer mengekspor fungsi fitur yang dapat digunakan ML dan app (tanpa label pada inference). Kolom input minimal: parking_id, capacity, issue_time, observed_at, prev_observed_at, occupancy_rate, lag_1_rate, delta_rate, hour, day_of_week, is_weekend. target_time = issue_time+30 menit. Nama internal boleh disesuaikan bersama; dokumentasikan satu sumber kebenaran.

ML engineer mengekspor `outputs/model.joblib` (pipeline preprocessing + estimator; jika baseline terpilih gunakan artefak metadata dan fungsi persistence), `outputs/model_metadata.json` (model terpilih, fitur, konfigurasi, versi, ID eligible, hash, split, kebijakan clipping, metrik), `outputs/validation_metrics.csv`, `outputs/test_metrics.csv`, `outputs/test_predictions.csv`, `outputs/test_metrics_by_id.csv`, grafik. Prediksi test minimal memuat parking_id, issue_time, observed_at, target_time, capacity, aktual okupansi/slot, prediksi masing-masing model dalam rasio dan slot. Model app hanya memuat artefak tepercaya lokal, jangan membuka joblib dari upload pengguna.

Aplikasi: fungsi forecast menggunakan data pengamatan <= issue time, tanpa mengakses target. Filter snapshot per ID, reject timestamp basi, input di luar rentang atau ID tak didukung. Jika mode replay membaca prediksi yang sudah disimpan, tampilkan sebagai replay offline dan jangan gunakan target untuk menentukan ranking. Tampilkan ranking ID dengan slot kosong paling banyak (ties: rasio kosong, ID), tanpa klaim kedekatan. Jangan tampilkan total lintas ID. Pisahkan halaman model performance untuk aktual dan kesalahan historis. Tidak ada data live.

Tes penerimaan: t+30 tepat; tidak ada lintas tanggal, lintas ID atau future observations; uji batas usia 15 menit; fitur identik train/inference; prediksi slot 0..capacity; missing/invalid input ditolak; model bundle dapat dimuat ulang dan menghasilkan output sama; test metrics dihitung ulang independen. EDA dan tuning tidak menggunakan test. Dokumentasikan setiap perubahan protokol dan alasan sebelum melihat hasil test.
