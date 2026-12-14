# Perubahan nama — penataan 14 Desember 2026

Penataan ini membuat nama folder dan kode lebih mudah dibaca. Isi setiap berkas data dan bukti tidak berubah: SHA-256-nya tetap, dan hanya jalurnya yang berganti di `manifest_sumber.json`. Dokumen lama di luar folder ini (catatan revisi, audit, log hasil lama) masih memakai nama di kolom kiri.

## Folder

| Sebelum | Sesudah | Alasan |
|---|---|---|
| `01_kode/` | `kode/` | Nomor folder bertabrakan dengan nomor tahap (`01_kode/01_…`) |
| `02_data/` | `data_binance/` | Menyebut sumber datanya |
| `03_instrumen/instrumen_kosong_A0x.xlsx` | `lembar_kerja/kosong_A0x.xlsx` | Naskah memakai istilah "lembar kerja" |
| `04_jawaban/jawaban_praktisi_A0x.xlsx` | `lembar_kerja/jawaban_A0x.xlsx` | Lembar kosong dan lembar jawaban disatukan dalam satu folder |
| `05_bukti/` | `bukti/` | Sama dengan alasan pertama |
| `hasil_pengujian/<YYYYMMDDTHHMMSS…Z>/` | `hasil_pengujian/<YYYY-MM-DD_HH-MM-SS>/` | Lebih mudah dibaca. Dua folder hasil lama tidak diganti namanya |
| `…/inferensi_baru/<waktu>/` | `…/kirim_ulang/<tanggal_jam>/` | Menyebut tindakannya |

## Kode

| Sebelum | Sesudah | Keterangan |
|---|---|---|
| `01_periksa_dan_ambil_arsip.py` | `01_periksa_keutuhan_berkas.py` | Tugas utamanya memeriksa; pengunduhan hanya opsi |
| `02_audit_endpoint_dan_uji_fitur.py` | `02_periksa_data_api_binance.py` | Istilah "endpoint" tidak dipakai di naskah |
| `06_bangun_workbook_anotasi.mjs` | `06a_buat_lembar_kerja.mjs` | Sebelumnya ada dua berkas bernomor 06 |
| `06_periksa_instrumen.py` | `06b_periksa_lembar_kerja.py` | Sama; kini juga menurunkan dan memeriksa `pedoman.txt` dan `jumlah_suara_per_kartu.csv` |
| `09_jalankan_inferensi_api.py` | `09_kirim_ke_model.py` | Menyebut fungsinya |
| `11_buat_grafik_recall.py` | `11_buat_grafik_bab5.py` | Kini membuat Gambar 5.1–5.3 |
| `lokasi.py` | `bantu_umum.py` | Awalan `bantu_` mengumpulkan pustaka pendukung |
| `pustaka_baca_workbook.py` | `bantu_baca_xlsx.py` | Fungsi `read_book` menjadi `baca_workbook` |
| `pustaka_flowlab.py` | dihapus | Hanya empat bagiannya yang dipakai. Fungsi fitur 15 menit dipindah ke tahap 02, fungsi HTTP ke tahap 09, dan sisanya ke `bantu_umum.py`. Versi asli tetap ada di `bukti/kode_asli/flowlab_snapshot.py` |
| — | `telusuri_kartu.py`, `uji/uji_fungsi_utama.py` | Baru |

Nama yang disebut di naskah dipertahankan:
- kode `04_bentuk_fitur_dan_kandidat.py`, `07_rekap_label_praktisi.py`, `10_evaluasi_respons_tersimpan.py`, `12_analisis_tambahan.py`, dan `jalankan_alur_penelitian.py`;
- data `permintaan_dan_label_rujukan.json`, `NN_respons_api.json`, `strata_190_jendela.json`, `analisis_tambahan.json`, `hasil_parser_normalisasi.json`, dan `tabel_5_6_token_dan_estimasi_biaya.csv`.

## Opsi perintah

| Sebelum | Sesudah |
|---|---|
| `--inferensi-baru` | `--kirim-ulang-ke-model` (nama lama tetap diterima) |
| `--bangun-instrumen` | `--bangun-lembar-kerja` |

## Penyatuan dengan versi publik

Sebelum penataan, paket ini dan repositori publik (commit `85f21de`) memiliki dua versi kode yang berbeda. Kini keduanya memakai kode yang sama.

| Bagian | Sumber | Alasan |
|---|---|---|
| Nama CSV | versi publik (`tabel_5_2` … `tabel_5_7`, `tabel_c_1`) | Versi internal memakai nomor tabel lama (`tabel_5_1_ringkasan_kinerja`, dan seterusnya) |
| Masukan tahap 07–08 | versi publik (`jumlah_suara_per_kartu.csv`, `pedoman.txt`) | Tanpa nama samaran praktisi. Tahap 06b membuktikan kedua berkas itu sama dengan lembar kerja |
| `laporan_hasil.md`, `--run-baru`, dan pemeriksaan subset suara bulat | versi internal | Fitur ini sebelumnya tidak ada di versi publik |

Salinan kode kedua versi sebelum penataan disimpan di paket penelitian lengkap; versi publik sebelumnya ada pada commit `85f21de`.
