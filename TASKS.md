# Rencana kerja (6+ anggota)

## Kesiapan kolaborasi Git, 28 November 2026

Repositori lokal diinisialisasi pada branch main. Aturan branch, PR, review, dan bukti kontribusi tersedia di CONTRIBUTING.md. Codex membantu persiapan Git, verifikasi artefak dan panduan onboarding. Pembuatan atau konfirmasi remote privat parkwise-data-mining, push pertama dan undangan anggota masih menunggu pemilik GitHub.

## Status setelah fase 3

- Dashboard replay Streamlit selesai. Empat halaman memakai data lokal, Plotly dan engine fase 2. Pilihan replay mencakup seluruh input valid, termasuk kasus tanpa label.
- QA selesai pada Windows. Seluruh 20 tes lulus, 33 hash cocok, dan navigasi empat halaman telah diperiksa pada dua ukuran viewport Chrome. Lima screenshot tersedia di docs/screenshots/.
- Panduan penggunaan tersedia di app/README.md dan bukti pengujian di docs/PHASE3.md. Codex membantu implementasi, pengujian, perbaikan tata letak grafik dan dokumentasi.
- Fase 4 dapat menggunakan artefak fase 2, hasil QA dan screenshot untuk laporan akademik serta presentasi. Tim tetap perlu memverifikasi bibliografi, identitas dan kontribusi aktual.

## Status setelah fase 2, 27 November 2026

- Selesai dan terverifikasi: penyelarasan judul, kontrak replay, Python 3.12.14 di .venv, snapshot dan label terpisah, EDA train serta notebook eksperimen yang telah dijalankan.
- Keputusan validasi disimpan sebelum test. Empat metode telah dievaluasi. Bundle XGBoost, metadata, CSV prediksi, metrik per ID, daftar replay, dan tujuh grafik tersedia di outputs/.
- Engine forecast dan ranking telah lulus pengujian dengan bundle nyata, jalur persistence, dan data yang dipotong pada waktu prediksi. Ringkasan hasil ada di docs/PHASE2.md.
- Pekerjaan berikutnya: desain UI/UX dan dashboard replay pada fase 3, pengujian demo, laporan akhir, slide dan verifikasi bibliografi. Status pendaftaran judul dan pembagian kontribusi anggota perlu diisi tim.
- Codex membantu penulisan kode, eksekusi eksperimen, pengujian dan pencatatan hasil fase 2. Daftar peran di bawah merupakan rencana tim.

Nama belum diisi; setiap anggota mengisi nama, tanggung jawab, bukti commit/file dan kontribusi aktual. Jika lebih dari 6, bagi role ML dan QA atau aplikasi dan presentasi.

| Role | Output | Target internal |
|---|---|---|
| 1 Lead & integration | Kunci scope, daftarkan judul, review protokol dan integrasi, final QA | 27–29 Nov |
| 2 Data engineer | Preprocessing/grid, fitur bersama, unit tests timestamp, data dictionary | 27–28 Nov |
| 3 Data analyst | Notebook EDA train, grafik, data audit dan pola okupansi | 27–28 Nov |
| 4 ML engineer | Baseline, 3 model, validasi, test, model bundle dan metrik | 28 Nov |
| 5 App developer | Streamlit dengan kontrak data dummy berlabel, integrasikan bundle nyata | 27–29 Nov |
| 6 Documentation & QA | Literatur, laporan, slide, pengujian, disclosure AI; verifikasi angka | 27–29 Nov |

## Milestone
- 27 Nov: persetujuan tim dan daftar judul terbaru, pembagian tugas, setup Git lokal/private repo, protokol dan kontrak. Mulai EDA dan UI secara paralel.
- 28 Nov: pipeline fitur, EDA, validasi semua model, kunci keputusan sebelum test, ekspor hasil dan model. Integrasi UI.
- 29 Nov: aplikasi berjalan end-to-end, review leakage, cek angka dari CSV, laporan + slide, uji demo offline, latihan semua anggota. Target selesai malam.
- 30 Nov: buffer, isi identitas, pengumpulan sesuai instruksi dosen. Tidak tambah fitur.

## Definition of done
- Data asli tersimpan, cleaning dapat diulang, tidak ada future leakage, pembagian waktu konsisten.
- Notebook dijalankan dan menyimpan output. Metrik dapat dihitung ulang dari CSV prediksi. Model terpilih pada validasi; baseline ikut dibandingkan.
- Aplikasi menerima input yang valid dan menolak data stale/missing; prediksi berasal dari bundle, tidak hardcode; tidak tampil sebagai live. Demo tanpa internet dapat dijalankan.
- Laporan/slide mengacu pada output aktual, ada referensi dan batasan, kontribusi serta disclosure AI.

Gunakan branch per pekerjaan, commit kecil, review sebelum merge. Lead bukan pengerja tunggal. Jika waktu sempit, prioritaskan pipeline, evaluasi, satu dashboard replay dengan hasil model, laporan dan presentasi; hindari fitur tambahan.
