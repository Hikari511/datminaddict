# Panduan pengguna ParkWise

Dashboard menyajikan replay historis Birmingham 2016. Semua halaman, grafik, dan prediksi memakai sumber daya lokal. Buka terminal di root ParkWise agar tema proyek ikut dimuat.

## Windows

Pada lingkungan proyek yang sudah disiapkan:

```powershell
.\.venv\Scripts\python -m streamlit run app/streamlit_app.py
```

Pada mesin baru, siapkan Python 3.12.14, lalu jalankan `python -m venv .venv` dan `.\.venv\Scripts\python -m pip install -r requirements-lock.txt` sebelum menjalankan aplikasi.

## Linux atau macOS

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt
.venv/bin/python -m streamlit run app/streamlit_app.py
```

Instruksi Unix ini belum diuji di mesin Linux/macOS. Ketersediaan wheel dan runtime OpenMP mengikuti platform. Pemasangan awal membutuhkan paket yang sudah tersedia lokal atau akses ke indeks paket. Untuk demo offline, siapkan dependensi terlebih dahulu.

## Menjelajahi replay

1. Buka [ParkWise lokal](http://127.0.0.1:8501), atau alamat lokal yang dicetak Streamlit jika port tersebut sedang dipakai. Pada layar sempit, buka sidebar dari tombol di kiri atas.
2. **Ringkasan** menyajikan periode data, jumlah ID, model, horizon, cakupan test dan galat. Garis profil memperlihatkan rerata okupansi pada setiap jam replay yang tersedia.
3. **Prediksi & Rekomendasi** dibuka pada waktu dengan jumlah ID valid terbanyak. Ganti tanggal, waktu lokal dan ID. Hasil otomatis diperbarui. Tabel memakai urutan engine sebelum pembulatan. Buka detail waktu sumber untuk melihat usia kedua input terhadap grid masing-masing. ID dengan input kurang mendapat alasan tersendiri.
4. Untuk demo kasus tanpa label, pilih **6 Desember 2016, 08:35, BHMNCPPLS01**. Model beku memperkirakan sekitar **416 slot kosong** dari kapasitas 450 untuk target 09:05. Tanpa label, galat untuk kasus ini tidak dapat dihitung.
5. **Analitik Data** dibuka pada train. Pilih rentang kalender, ID, atau periode retrospektif untuk menelusuri pola dan kehilangan grid. Filter ID kosong menggunakan semua ID eligible.
6. **Evaluasi Model** memperlihatkan tabel empat metode. Pilih split, ID dan tanggal untuk lintasan aktual–prediksi. Histogram dan bias tetap mencakup seluruh split yang dipilih. Buka panel bawah untuk metrik per ID, cakupan, konfigurasi dan kepentingan fitur.

Jika artefak hilang atau hash model berbeda, pulihkan paket fase 2 yang tepercaya, kemudian mulai ulang proses agar cache diperbarui. Gunakan Ctrl+C di terminal untuk menghentikan server. Dashboard membandingkan ID pada waktu yang sama. Jarak, harga, tumpang tindih fasilitas dan ketersediaan langsung belum diverifikasi.
