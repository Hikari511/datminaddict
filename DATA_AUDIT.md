# Audit dataset asli

Sumber: `data/dataset.csv`, SHA-256 tercatat pada `outputs/data_audit.json`. Audit dapat diulang via `python src/audit_data.py`. Data asli berisi 4 kolom SystemCodeNumber, Capacity, Occupancy, LastUpdated; 35.717 baris; 30 ID; 73 tanggal pengamatan, dari 4 Oktober 2016 07:46:28 hingga 19 Desember 2016 16:30:35. Tidak ada sel kosong, kapasitas nonpositif atau perubahan kapasitas per ID; tidak ada konflik ID/timestamp setelah deduplikasi. Deduplikasi menghapus 216 baris. Setelah itu terdapat 12 okupansi negatif dan 373 di atas kapasitas. Mengecualikannya menyisakan 35.116 observasi valid.

## Pemeriksaan grid dan cakupan
Aturan as-of backward 15 menit dengan grid 30 menit pada 08:05–16:35, dua input dan satu label wajib tersedia pada tanggal dan ID sama. Total kandidat sebelum seleksi ID 29.055. Kriteria train >=100 sampel dan >=10 hari menyingkirkan BHMBRTARC01 (0 sampel train) dan NIA North (99 sampel train). Hasil 28.871 sampel untuk 28 ID.

| Split | Target dates | Baris | Hari teramati | ID |
|---|---|---:|---:|---:|
| Train | 4 Okt–24 Nov | 20.275 | 50 | 28 |
| Validation | 25 Nov–5 Des | 3.274 | 9 | 28 |
| Test | 6–19 Des | 5.322 | 14 | 28 |

Skrip memeriksa timestamp input tidak melampaui issue time, label terletak setelah issue time dan tidak melewati target time, serta umur observasi maksimal 15 menit. Ini audit pembentukan sampel, **bukan hasil akurasi**. Periksa kembali satuan okupansi dan kemungkinan agregasi ID sebelum rekomendasi dunia nyata; data tidak mencakup semua jam. Audit awal tidak menguji sensitivitas terhadap toleransi atau perubahan jadwal. EDA pengembangan berikutnya menggunakan train.
