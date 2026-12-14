# Lampiran Skripsi: Klasifikasi Pola Order Flow Bitcoin

Repositori ini berisi data, kode, dan jawaban model yang dipakai dalam skripsi berikut:

> **Perbandingan *Zero-Shot* dan *Five-Shot Prompting* pada Model DeepSeek-V4-Flash untuk Klasifikasi Pola *Order Flow* Bitcoin**
> Anugerah Gabriel Hutajulu — Sistem Informasi, Fakultas Ilmu Komputer, Universitas Brawijaya

Dengan repositori ini, siapa pun dapat menghitung ulang semua angka hasil skripsi di komputernya sendiri. Nomor bab, tabel, dan gambar di bawah mengikuti naskah skripsi.

## Gambaran singkat penelitian

- **Data:** transaksi BTCUSDT dari Binance, 20–29 Oktober 2026. Data dipotong menjadi "kartu" sepanjang 75 menit: 60 menit pertama sebagai konteks dan 15 menit terakhir sebagai target.
- **Label rujukan:** tiga praktisi trading memberi label pada 30 kartu: akumulasi, distribusi, netral, atau tidak dapat dinilai. Label yang dipilih paling banyak praktisi menjadi jawaban yang dianggap benar.
- **Pengujian:** model DeepSeek-V4-Flash diminta memberi label pada 25 kartu dengan dua cara:
  - ***zero-shot***: model hanya diberi instruksi;
  - ***five-shot***: model diberi instruksi dan lima contoh kartu berlabel (U01, U05, U06, U07, U09).
- Model dipanggil melalui DeepInfra pada 24 November 2026. Ke-50 jawabannya disimpan di repositori ini.

## Cara menjalankan

Kebutuhan: Python 3.11 atau 3.12. Pustaka tambahan dan internet tidak diperlukan.

```shell
python jalankan_alur_penelitian.py
```

Program selesai dalam beberapa detik. Program menjalankan 13 uji fungsi, lalu menghitung ulang semua hasil dari jawaban model yang tersimpan. Setiap hasil dibandingkan dengan hasil penelitian. Jika ada yang berbeda, program langsung berhenti dan menyebut berkasnya. Hasil disimpan di `hasil_pengujian/<tanggal_jam>/`. Mulailah membaca dari `laporan_hasil.md`.

Jika berjalan dengan benar, angka utamanya adalah:

| Hasil | Nilai |
| --- | ---: |
| Kesepakatan antarpraktisi (Fleiss' Kappa) | 761/881 ≈ 0,864 |
| Akurasi *zero-shot* | 15 dari 25 kartu (60%) |
| Akurasi *five-shot* | 18 dari 25 kartu (72%) |
| Nilai *p* uji McNemar | 65/128 ≈ 0,508 |

*Five-shot* benar pada tiga kartu lebih banyak daripada *zero-shot*. Namun, nilai *p* di atas 0,05, sehingga perbedaan ini belum cukup kuat untuk disebut signifikan secara statistik.

Untuk melihat perjalanan satu kartu, dari data sampai jawaban model, jalankan:

```shell
python kode/telusuri_kartu.py U02
```

## Membaca hasil

Berkas berikut ada di `hasil_pengujian/<tanggal_jam>/`. Nama CSV mengikuti nomor tabel di skripsi.

| Ingin melihat | Buka berkas | Di skripsi |
| --- | --- | --- |
| Ringkasan yang mudah dibaca | `laporan_hasil.md` | Bab 5 |
| Kesepakatan praktisi dan label mayoritas | `ringkasan_anotasi.json`, `tabel_5_1_fleiss_kappa.csv` | Tabel 5.1, Tabel B.1 |
| Akurasi dan macro-F1 tiap strategi | `tabel_5_2_ringkasan_kinerja.csv` | Tabel 5.2 |
| Jenis kesalahan per kelas | `tabel_5_3_confusion_matrix.csv`, `tabel_5_4_metrik_per_kelas.csv` | Tabel 5.3–5.4, Gambar 5.1 |
| Contoh empat kartu (U02, U04, U08, U21) | `tabel_5_5_contoh_label.csv` | Tabel 5.5 |
| Jumlah token dan perkiraan biaya | `tabel_5_6_token_dan_estimasi_biaya.csv` | Tabel 5.6, Gambar 5.3 |
| Perbandingan berpasangan untuk uji McNemar | `tabel_5_7_hasil_berpasangan.csv` | Tabel 5.7 |
| Jawaban kedua strategi untuk setiap kartu | `tabel_c_1_label_dan_prediksi.csv` | Tabel C.1 |
| Isi setiap jawaban model dan cara labelnya dibaca | `daftar_respons.csv` | Tabel 4.10, Lampiran C |
| Interval kepercayaan dan biaya per jawaban benar | `analisis_tambahan.json` | Gambar 5.2, Subbab 5.2.3–5.2.4 |
| Kecocokan label dengan aturan tertulis | `tabel_5_8_aturan_tertulis.csv` | Tabel 5.8 |
| Semua angka dalam satu berkas | `ringkasan_pengujian.json` | Bab 5 |
| Isi 50 permintaan yang dikirim ke model | `permintaan_dan_label_rujukan.json` | Subbab 4.5 |
| Catatan jalannya program | `log_pengujian.txt` | — |

**Tentang dua cara membaca jawaban.** Model diminta menjawab dalam format JSON, misalnya `{"label": "netral"}`. Namun, 20 jawaban *zero-shot* dibungkus tanda blok kode Markdown (```` ```json ````).
- Hasil utama (15/25 dan 18/25) didapat setelah tanda itu dibuang.
- Jika jawaban dibaca apa adanya, hasilnya 3/25 dan 18/25.

Kedua hasil dibahas di Subbab 5.2.3.

## Isi repositori

```
kode/                          kode, satu berkas per tahap, ditambah pustaka bantu_*.py
uji/                           uji fungsi inti (dijalankan otomatis)
data_binance/                  berkas .CHECKSUM resmi arsip Binance; ZIP diunduh dengan --dari-arsip
bukti/rujukan/                 fitur 30 kartu, pedoman label, jumlah suara praktisi, hash hasil acuan
bukti/pengujian_model/         50 permintaan dan 50 jawaban model tanggal 24 November 2026
jalankan_alur_penelitian.py    menjalankan semua tahap berurutan
manifest_sumber.json           SHA-256 setiap berkas masukan (dan tautan arsip Binance)
```

| Tahap | Kode di `kode/` | Yang dikerjakan |
| --- | --- | --- |
| 01 | `01_periksa_keutuhan_berkas.py` | Memeriksa keutuhan berkas; mengunduh arsip Binance bila memakai `--dari-arsip` |
| 02 | `02_periksa_data_api_binance.py` | Uji teknis API Binance (Subbab 3.2); dilewati karena bukti halaman API tidak dipublikasikan |
| 03–05 | `03_…`, `04_bentuk_fitur_dan_kandidat.py`, `05_…` | Membentuk data per menit dan memilih 30 kartu (hanya dengan `--dari-arsip`) |
| 06b | `06b_periksa_lembar_kerja.py` | Memeriksa lembar kerja praktisi; dilewati karena lembar kerja tidak dipublikasikan |
| 07 | `07_rekap_label_praktisi.py` | Menghitung label mayoritas dan Fleiss' Kappa |
| 08 | `08_susun_prompt_berpasangan.py` | Menyusun 50 permintaan dan memastikan setiap pasangan hanya berbeda pada contoh berlabel |
| 09 | `09_kirim_ke_model.py` | Mengirim ulang permintaan ke model (opsional, berbayar, perlu kunci API) |
| 10 | `10_evaluasi_respons_tersimpan.py` | Membaca jawaban model, lalu menghitung akurasi, uji McNemar, token, dan biaya |
| 11 | `11_buat_grafik_bab5.py` | Membuat Gambar 5.1–5.3 (dengan `--grafik`) |
| 12 | `12_analisis_tambahan.py` | Interval Wilson, Tabel 5.8, dan pembagian strata Gambar 4.4 |

Bagian atas setiap berkas kode menjelaskan masukan, keluaran, dan bagian skripsi yang terkait. Tahap 06a, yang membangun lembar kerja, hanya ada di paket penelitian lengkap karena memuat nama samaran praktisi.

Algoritme di Bab 4 dapat dicocokkan dengan kode berikut:
- Algoritme 4.1 sama dengan `kode/07_rekap_label_praktisi.py` baris 22–31.
- Algoritme 4.2 baris 1–8 sama dengan `kode/08_susun_prompt_berpasangan.py` baris 52–59. Baris 9–23 dikutip dari skrip pengiriman 24 November 2026, yang hanya ada di paket penelitian lengkap karena memuat nama samaran praktisi. Tahap 09 menjalankan langkah yang sama.
- Algoritme 4.3 sama dengan `kode/10_evaluasi_respons_tersimpan.py` baris 220–237.

Asal kode:
- Tahap 03–05 sama dengan kode yang dijalankan saat penelitian. Perbedaannya hanya lokasi berkas dan pencocokan keluaran dengan arsip.
- Tahap 07, 08, 10, dan 12 disusun setelah pengujian 24 November 2026 untuk menghitung ulang hasil dari arsip. Keluarannya dicocokkan dengan SHA-256 hasil penelitian.

## Pilihan lain

**Membentuk ulang data dari arsip Binance.** Perintah ini mengunduh arsip transaksi (±155 MiB), memeriksa SHA-256-nya, membentuk ulang kartu, lalu menghitung ulang hasil. Arsip yang sudah ada tidak diunduh lagi.

```shell
python jalankan_alur_penelitian.py --dari-arsip
```

**Membuat Gambar 5.1–5.3.** Pilihan ini memerlukan Matplotlib.

```shell
python -m pip install -r requirements-grafik.txt
python jalankan_alur_penelitian.py --grafik
```

**Mengirim ulang permintaan ke model (berbayar).** Kunci API hanya dibaca dari variabel lingkungan dan tidak disimpan.

```shell
export DEEPINFRA_API_KEY="<kunci>"        # PowerShell: $env:DEEPINFRA_API_KEY = "<kunci>"
python jalankan_alur_penelitian.py --kirim-ulang-ke-model
```

Hasil baru bisa berbeda, karena layanan model, *cache*, dan tarif dapat berubah. Angka skripsi selalu memakai jawaban 24 November 2026.

## Catatan

- Pengaturan permintaan: `temperature = 0`, `reasoning_effort = "none"`, dan `max_tokens = 64`.
- Biaya yang dicantumkan adalah perkiraan dari layanan DeepInfra, bukan tagihan akhir.
- Nama folder dan kode ditata ulang pada 14 Desember 2026. Padanan nama lama, yang dipakai commit [`85f21de`](https://github.com/gege010/lampiran-skripsi-order-flow-bitcoin/commit/85f21de0017f6a74cd2e5653630539863c68515e) dan sebelumnya, ada di [PERUBAHAN_NAMA.md](PERUBAHAN_NAMA.md). Data, perhitungan, dan hasilnya tidak berubah.
- Sumber data, atribusi, dan lisensi dijelaskan di [SUMBER_DATA.md](SUMBER_DATA.md).
