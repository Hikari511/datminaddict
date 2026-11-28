# Instruksi untuk agen coding
- Baca semua markdown dan audit data sebelum implementasi. Dataset mentah immutable; jangan ubah atau hapus. Jangan baca/unggah file pribadi di luar proyek.
- Pertahankan protokol di PROJECT_BLUEPRINT.md dan kontrak docs/CONTRACT.md. Lakukan planning singkat sebelum setiap fase. Jika menemukan kontradiksi, laporkan, perbaiki secara transparan sebelum evaluasi test.
- Jangan mengarang hasil, grafik, kontribusi anggota, referensi, atau klaim deployment. Audit data sudah dijalankan; training belum. Jangan memakai test untuk tuning, feature selection, ID selection, atau pemilihan produk.
- Utamakan MVP offline, gunakan data lokal. Tidak perlu akun/API eksternal. Jangan pasang paket global jika venv dapat dipakai. Dokumentasikan versi dan command aktual.
- Jangan menggunakan target untuk fitur/rekomendasi; pisahkan replay historis dan evaluasi. Jangan menjumlahkan ID yang mungkin tumpang tindih. Gunakan label ID dataset, bukan nama/lokasi yang dikarang.
- Setelah tiap tahap, tampilkan file yang diubah, perintah/test yang dijalankan, output dan blocker. Simpan artefak asli, jangan overwrite data mentah. Laporan Bahasa Indonesia formal, kode jelas, komentar seperlunya. Cantumkan bantuan AI secara transparan.
