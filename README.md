# Lampiran Skripsi: Klasifikasi Pola Order Flow Bitcoin

Repositori ini berisi data, kode, dan jawaban model yang dipakai dalam skripsi berikut:

> **Perbandingan *Zero-Shot* dan *Five-Shot Prompting* pada Model DeepSeek-V4-Flash untuk Klasifikasi Pola *Order Flow* Bitcoin**
> Anugerah Gabriel Hutajulu — Sistem Informasi, Fakultas Ilmu Komputer, Universitas Brawijaya

Dengan repositori ini, siapa pun bisa menghitung ulang semua angka hasil skripsi di komputernya sendiri. Nomor bab, tabel, dan gambar di bawah mengikuti naskah Revisi 57.

## Gambaran singkat penelitian

- **Data:** transaksi BTCUSDT dari Binance, 20–29 Oktober 2026. Data dipotong menjadi "kartu" sepanjang 75 menit: 60 menit pertama sebagai konteks dan 15 menit terakhir sebagai target.
- **Label rujukan:** tiga praktisi trading memberi label pada 30 kartu: akumulasi, distribusi, netral, atau tidak dapat dinilai. Label yang dipilih paling banyak praktisi menjadi jawaban yang dianggap benar.
- **Pengujian:** model DeepSeek-V4-Flash diminta memberi label pada 25 kartu dengan dua cara:
  - ***zero-shot***: model hanya diberi instruksi;
  - ***five-shot***: model diberi instruksi dan lima contoh kartu yang sudah berlabel (U01, U05, U06, U07, U09).
- Model dipanggil melalui DeepInfra pada 24 November 2026. Ke-50 jawabannya disimpan di repositori ini.

## Cara menjalankan

Kebutuhan: Python 3.11 atau 3.12. Tidak perlu memasang pustaka tambahan, dan tidak perlu internet.

```shell
python jalankan_alur_penelitian.py
```

Program selesai dalam beberapa detik. Program menghitung ulang semua hasil dari jawaban model yang tersimpan, lalu membandingkan setiap hasil dengan hasil penelitian. Jika ada yang berbeda, program langsung berhenti dan menyebut berkasnya. Hasil disimpan di folder `hasil_pengujian/<tanggal dan jam>/`.

Jika berjalan dengan benar, angka utamanya adalah:

| Hasil | Nilai |
| --- | ---: |
| Kesepakatan antarpraktisi (Fleiss’ Kappa) | 761/881 ≈ 0,864 |
| Akurasi *zero-shot* | 15 dari 25 kartu (60%) |
| Akurasi *five-shot* | 18 dari 25 kartu (72%) |
| Nilai *p* uji McNemar | 65/128 ≈ 0,508 |

*Five-shot* benar pada tiga kartu lebih banyak daripada *zero-shot*. Namun nilai *p* di atas 0,05, sehingga perbedaan ini belum cukup kuat untuk disebut signifikan secara statistik.

## Membaca hasil

Berkas-berkas berikut ada di folder `hasil_pengujian/<tanggal dan jam>/`. Nama CSV mengikuti nomor tabel di skripsi.

| Ingin melihat | Buka berkas | Di skripsi |
| --- | --- | --- |
| Kesepakatan praktisi dan label mayoritas | `ringkasan_anotasi.json`, `tabel_5_1_fleiss_kappa.csv` | Tabel 5.1, Tabel B.1 |
| Akurasi dan macro-F1 tiap strategi | `tabel_5_2_ringkasan_kinerja.csv` | Tabel 5.2 |
| Jenis kesalahan per kelas | `tabel_5_3_confusion_matrix.csv`, `tabel_5_4_metrik_per_kelas.csv` | Tabel 5.3–5.4, Gambar 5.1 |
| Contoh empat kartu (U02, U04, U08, U21) | `tabel_5_5_contoh_label.csv` | Tabel 5.5 |
| Jumlah token dan perkiraan biaya | `tabel_5_6_token_dan_estimasi_biaya.csv` | Tabel 5.6, Gambar 5.3 |
| Perbandingan berpasangan untuk uji McNemar | `tabel_5_7_hasil_berpasangan.csv` | Tabel 5.7 |
| Jawaban kedua strategi untuk setiap kartu | `tabel_c_1_label_dan_prediksi.csv` | Tabel C.1 |
| Interval kepercayaan dan biaya per jawaban benar | `analisis_tambahan.json` | Gambar 5.2, Subbab 5.2.3–5.2.4 |
| Kecocokan label dengan aturan tertulis | `tabel_5_8_aturan_tertulis.csv` | Tabel 5.8 |
| Semua angka dalam satu berkas | `ringkasan_pengujian.json` | Bab 5 |
| Isi 50 permintaan yang dikirim ke model | `permintaan_dan_label_rujukan.json` | Subbab 4.5 |
| Catatan jalannya program | `log_pengujian.txt` | — |

**Tentang dua cara membaca jawaban.** Model diminta menjawab dalam format JSON, misalnya `{"label": "netral"}`. Namun sebagian besar jawaban *zero-shot* dibungkus tanda blok kode Markdown (```` ```json ````).
- Hasil utama (15/25 dan 18/25) didapat setelah tanda itu dibuang.
- Jika jawaban dibaca apa adanya, hasilnya 3/25 dan 18/25.

Kedua hasil dibahas di Subbab 5.2.3, dan label per jawaban dari kedua cara ada di `hasil_parser_normalisasi.json` dan `hasil_parser_ketat.json`.

## Isi repositori

```
01_kode/                 kode, satu berkas per tahap
02_data/                 tautan resmi dan SHA-256 arsip transaksi Binance (Lampiran A)
05_bukti/rujukan/        fitur 30 kartu, pedoman label, jumlah suara praktisi (Lampiran B)
05_bukti/pengujian_model/respons/   50 jawaban model tanggal 24 November 2026
jalankan_alur_penelitian.py         menjalankan semua tahap berurutan
```

| Tahap | Kode | Yang dikerjakan |
| --- | --- | --- |
| 01 | `01_periksa_dan_ambil_arsip.py` | Memeriksa keutuhan berkas; mengunduh arsip Binance bila memakai `--dari-arsip` |
| 03–05 | `03_…`, `04_…`, `05_…` | Membentuk data per menit dan memilih 30 kartu (hanya dengan `--dari-arsip`) |
| 07 | `07_rekap_label_praktisi.py` | Menghitung label mayoritas dan Fleiss’ Kappa |
| 08 | `08_susun_prompt_berpasangan.py` | Menyusun 50 permintaan *zero-shot* dan *five-shot* |
| 10 | `10_evaluasi_respons_tersimpan.py` | Membaca jawaban model, lalu menghitung akurasi, uji McNemar, token, dan biaya |
| 11 | `11_buat_grafik_recall.py` | Membuat Gambar 5.1 (dengan `--grafik`) |
| 12 | `12_analisis_tambahan.py` | Interval Wilson, Tabel 5.8, dan pembagian strata Gambar 4.4 |

Bagian atas setiap berkas kode menjelaskan masukan, keluaran, dan bagian skripsi yang terkait.

Nomor tahap sama dengan paket penelitian lengkap, jadi ada nomor yang terlewat:
- Tahap 02 adalah uji teknis API Binance.
- Tahap 06 memeriksa lembar kerja jawaban praktisi. Lembar kerja itu tidak dipublikasikan, sehingga repositori ini memakai jumlah suara per kartu.
- Tahap 09 mengirim permintaan ke model dan memerlukan kunci API.

## Pilihan lain

**Membentuk ulang data dari arsip Binance.** Perintah ini mengunduh arsip transaksi (±155 MiB), memeriksa SHA-256-nya, membentuk ulang kartu, lalu menghitung ulang hasil. Arsip yang sudah ada tidak diunduh lagi.

```shell
python jalankan_alur_penelitian.py --dari-arsip
```

**Membuat Gambar 5.1.** Pilihan ini memerlukan Matplotlib.

```shell
python -m pip install -r requirements-grafik.txt
python jalankan_alur_penelitian.py --grafik
```

## Catatan

- Repositori ini tidak mengirim permintaan baru ke model. Ke-50 permintaan disusun ulang oleh tahap 08 dan dicocokkan dengan permintaan asli. Pengaturannya: `temperature = 0`, `reasoning_effort = "none"`, dan `max_tokens = 64`. Mengirim ulang permintaan memerlukan kunci API DeepInfra. Hasilnya pun bisa berbeda, karena layanan model, *cache*, dan tarif dapat berubah. Angka skripsi selalu memakai jawaban 24 November 2026.
- Biaya yang dicantumkan adalah perkiraan dari layanan DeepInfra, bukan tagihan akhir.
- Versi pertama lampiran ada pada commit [`3267f32`](https://github.com/gege010/lampiran-skripsi-order-flow-bitcoin/commit/3267f320d23c3849a7e9f65a2c6e9b2b625e89bc). Versi sesudahnya hanya memperjelas dokumentasi; data, kode perhitungan, dan hasilnya sama.
- Sumber data, atribusi, dan lisensi dijelaskan di [SUMBER_DATA.md](SUMBER_DATA.md).
