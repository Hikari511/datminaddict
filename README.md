# ParkWise — Team-Based Project Data Mining

**Pengembangan Sistem Prediksi Ketersediaan Slot Parkir dan Rekomendasi Lokasi Parkir Menggunakan Perbandingan Algoritma Machine Learning pada Dataset Parking Birmingham**

Deadline 30 November 2026. Pipeline data, eksperimen dan dashboard replay offline telah dijalankan. XGBoost dipilih dari validasi. Lihat [hasil eksperimen](docs/PHASE2.md), [panduan dashboard](app/README.md) dan [hasil QA fase 3](docs/PHASE3.md). Laporan akhir dan presentasi dijadwalkan pada fase 4.

## Mulai dari clone privat

Setelah mendapat akses, ganti OWNER dengan akun atau organisasi pemilik. Dari PowerShell:

```powershell
git clone https://github.com/OWNER/parkwise-data-mining.git
cd parkwise-data-mining
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-lock.txt
.\.venv\Scripts\python -m pytest -q
```

Gunakan Python 3.12.14 untuk mencocokkan eksperimen. Jika launcher py tidak tersedia, panggil executable Python 3.12 langsung. Di Linux/macOS gunakan python3.12 untuk membuat venv dan .venv/bin/python untuk menjalankan perintah. Untuk mereproduksi pipeline setelah setup, jalankan dari root:

```powershell
.\.venv\Scripts\python -m src.train select --out reproductions/run-01
.\.venv\Scripts\python -m src.train evaluate --out reproductions/run-01
```

Gunakan direktori baru untuk setiap percobaan. Keluaran acuan tersedia di outputs/. Lihat [aturan kontribusi](CONTRIBUTING.md).

## Membuka aplikasi lokal

Dari root proyek pada Windows, gunakan virtual environment yang sudah disiapkan:

```powershell
.\.venv\Scripts\python -m streamlit run app/streamlit_app.py
```

Buka [ParkWise lokal](http://127.0.0.1:8501). Di Linux/macOS, jalankan `.venv/bin/python -m streamlit run app/streamlit_app.py`. Panduan aplikasi memuat langkah instalasi pada mesin baru dan contoh replay tanpa label.

## Mulai
1. Baca `AGENTS.md`, `PROJECT_BLUEPRINT.md`, `DATA_AUDIT.md`, `RESEARCH.md`, `TASKS.md` dan `docs/CONTRACT.md`.
2. Gunakan Python 3.11 atau 3.12 dan virtual environment (`python -m venv .venv`). Aktifkan sesuai OS.
3. `python -m pip install -r requirements-lock.txt` untuk reproduksi lingkungan Windows/Python 3.12.14. Rentang dependensi langsung tersedia di `requirements.txt`.
4. Audit awal tersedia di `outputs/data_audit.json`. Untuk mengulang `python src/audit_data.py`, gunakan salinan proyek terpisah karena skrip menulis ulang dua artefak audit.
5. Jalankan `python -m pytest -q` dari root untuk memeriksa data dan artefak tersimpan. Ikuti `docs/CONTRACT.md` untuk integrasi. `PROMPT_CODEX.md` menyimpan prompt onboarding historis.

Dataset: Daniel Stolfi, Parking Birmingham, UCI Machine Learning Repository, https://doi.org/10.24432/C51K5Z. Sumber data Birmingham City Council, UK Open Government Licence sebagaimana tercantum di UCI. Simpan atribusi saat mendistribusikan ulang. CSV asli tidak diubah. Tidak ada data pengguna atau informasi login.

Prototype wajib diberi label replay data historis 2016, bukan layanan parkir langsung. Tidak ada reservasi atau jaminan slot.

## Atribusi distribusi dataset

Stolfi, D. (2017). *Parking Birmingham*. UCI Machine Learning Repository. Data berasal dari Birmingham City Council. UCI mencantumkan CC BY 4.0 pada bagian License dan UK Open Government Licence pada keterangan sumber. CSV didistribusikan dalam bentuk asli. Pembersihan, fitur, prediksi, dan grafik merupakan hasil pengolahan ParkWise. Pertahankan atribusi, tautan lisensi, dan keterangan perubahan ketika membagikan kembali data. [Halaman dataset UCI](https://archive.ics.uci.edu/dataset/482/parking+birmingham) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [UK Open Government Licence](https://www.nationalarchives.gov.uk/doc/open-government-licence/).
