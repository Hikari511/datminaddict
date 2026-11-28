# Kolaborasi tim ParkWise

Gunakan repositori privat bersama. Setelah menerima undangan, clone proyek dan ikuti README untuk memasang lingkungan lokal. Konfigurasikan nama serta email commit milik sendiri. Alamat noreply GitHub dapat digunakan.

## Branch dan commit

Mulai dari main terbaru dengan `git switch main` dan `git pull --ff-only`. Buat branch singkat per pekerjaan, misalnya `git switch -c docs/metode-evaluasi`. Gunakan awalan feat/, fix/, test/ atau docs/. Pisahkan perubahan menurut tujuan. Tulis pesan seperti `docs: jelaskan definisi target 30 menit` atau `test: periksa batas usia observasi`.

## Pembagian pekerjaan

Pilih pekerjaan dari TASKS.md dan catat penanggung jawab setelah anggota menyetujuinya. Pemilik data menjaga CSV dan grid, pemilik ML menjaga keputusan validasi dan bundle, pemilik aplikasi memakai kontrak forecast, dan QA memverifikasi hasil. Penulis laporan dan slide mengambil angka dari artefak. Catat kontribusi aktual melalui file, commit atau PR, termasuk bantuan AI yang digunakan.

## Pull Request dan integrasi

1. Tinjau `git diff`, jalankan `python -m pytest -q`, lalu stage file yang relevan. Tinjau `git diff --cached --check` dan `git diff --cached --stat` sebelum commit.
2. Push branch dengan `git push -u origin HEAD` dan buka PR ke main. Cantumkan tujuan, file utama, perintah uji dan hasilnya, serta dampak terhadap kontrak atau reproduksi.
3. Minta anggota lain meninjau PR. Selesaikan konflik di branch pekerjaan dan jalankan ulang tes. Integrator melakukan merge setelah review dan pengujian lulus. Sinkronkan main sesudah merge.
4. Pertahankan data mentah dan keluaran eksperimen acuan. Gunakan direktori reproduksi terpisah. Perubahan protokol perlu alasan tertulis sebelum evaluasi. Simpan kredensial di luar Git dan gunakan bundle model dari checkout tepercaya.
