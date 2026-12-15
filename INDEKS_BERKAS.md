# Indeks berkas dan peta lampiran

Nomor kode mengikuti urutan pelaksanaan. Arsip Binance dan checksum memakai nama resminya agar sumbernya dapat diperiksa. Urutan tahap dan cara menjalankannya ada di [README](README.md). Padanan nama lama ada di [PERUBAHAN_NAMA.md](PERUBAHAN_NAMA.md).

## Kode dan bagian skripsi

Gambar 4.1 merangkum alur dari arsip transaksi sampai kinerja klasifikasi, token, dan estimasi biaya. Diagram alir rincinya dikerjakan oleh tahap-tahap berikut:
- pembentukan fitur (Gambar 4.2): tahap 04;
- penarikan sampel (Gambar 4.3): tahap 04–05;
- lembar kerja dan label rujukan (Gambar 4.5): tahap 06b–07;
- pembacaan respons (Gambar 4.7): tahap 08 (saat pengiriman) dan tahap 09 (respons tersimpan).

| Tahap | Kode | Masukan utama | Keluaran atau pemeriksaan | Letak di skripsi |
|---|---|---|---|---|
| 01 | [`01_periksa_keutuhan_berkas.py`](kode/01_periksa_keutuhan_berkas.py) | `manifest_sumber.json` | SHA-256 semua berkas masukan; unduh arsip Binance yang belum ada (`--dari-arsip`) | §4.3.1, Lampiran A |
| 02 | [`02_periksa_data_api_binance.py`](kode/02_periksa_data_api_binance.py) | Halaman respons API tersimpan (`bukti/endpoint_*`) | Penggabungan transaksi API, celah ID, lima interval 15 menit dibandingkan dengan arsip | §3.2, pengantar §4.3 |
| 03 | [`03_bentuk_kartu_latihan.py`](kode/03_bentuk_kartu_latihan.py) | aggTrades dan kline pemeriksa 12 Oktober | `fitur_kandidat_latihan.json` (R01–R05; lembar kerja memakai R01–R04) | §4.3.1, §4.4.1 |
| 04 | [`04_bentuk_fitur_dan_kandidat.py`](kode/04_bentuk_fitur_dan_kandidat.py) | Arsip aggTrades 15–16 dan 20–29 Oktober | OHLC, volume, delta, CVD per menit; 30 jendela kelompok P dan 187 dari 190 kandidat U | §4.3.2–4.3.3, Tabel 4.4 |
| 05 | [`05_pilih_30_kartu_anotasi.py`](kode/05_pilih_30_kartu_anotasi.py) | Kandidat U dari tahap 04 | 10 kartu per strata, ID U01–U30 | §4.3.3, Tabel 4.3 |
| 06a | [`06a_buat_lembar_kerja.mjs`](kode/06a_buat_lembar_kerja.mjs) | Fitur latihan dan kartu | Tiga lembar kerja dengan tab "Mulai", "Latihan", dan "Anotasi" (opsional) | §4.4.1–4.4.3 |
| 06b | [`06b_periksa_lembar_kerja.py`](kode/06b_periksa_lembar_kerja.py) | `lembar_kerja/`, fitur tahap 03 dan 05 | Pedoman, kartu latihan, 30 kartu, posisi dan pilihan label, rumus status, 34 grafik | §4.4.1–4.4.3, Tabel 4.5–4.6 |
| 07 | [`07_rekap_label_praktisi.py`](kode/07_rekap_label_praktisi.py) | `lembar_kerja/jawaban_A0x.xlsx` | 90 jawaban Jordan, Gambit, Se7en; label mayoritas; Fleiss' Kappa | §4.4.4–4.4.5, Algoritme 4.1, §5.1.2, Tabel B.1 |
| 08 | [`08_susun_dan_kirim_permintaan.py`](kode/08_susun_dan_kirim_permintaan.py) | Pedoman `kosong_A04.xlsx`, fitur 30 kartu, rekap tahap 07 | 50 permintaan, dicocokkan dengan permintaan 24 November; pengiriman dengan `--kirim-ke-deepinfra` (berbayar) | §4.5.2–4.5.5, Tabel 4.7–4.9, Algoritme 4.2 |
| 09 | [`09_evaluasi_respons_tersimpan.py`](kode/09_evaluasi_respons_tersimpan.py) | 50 respons, permintaan, rekap anotasi | Label terbaca, metrik, pasangan, McNemar, token, biaya, `laporan_hasil.md` | §4.6.2–4.6.4, Algoritme 4.3, Bab 5, Lampiran C |
| 10 | [`10_analisis_tambahan.py`](kode/10_analisis_tambahan.py) | Keluaran tahap 05, 07, 09; arsip 20–29 Oktober | Interval Wilson, biaya per jawaban benar, Tabel 5.8, McNemar pembacaan langsung, strata 190 jendela | §4.3.3, Gambar 4.4, §5.1–5.2, Tabel 5.8 |
| 11 | [`11_buat_grafik_bab5.py`](kode/11_buat_grafik_bab5.py) | Keluaran tahap 09 dan 10 | Gambar 5.1–5.3 | §5.1.3, §5.2.3–5.2.4 |

Pustaka pendukung:
- [`bantu_umum.py`](kode/bantu_umum.py) mengatur letak folder, baca/simpan JSON, dan pencocokan keluaran dengan `bukti/rujukan/sha256_keluaran.json`.
- [`bantu_baca_xlsx.py`](kode/bantu_baca_xlsx.py) berisi fungsi `read_book` yang dipakai saat penelitian untuk membaca XLSX.
- [`bantu_eksperimen.py`](kode/bantu_eksperimen.py) adalah pustaka eksperimen yang dipakai pada pengujian 24 November 2026; saat itu namanya `flowlab.py`. Tahap 08 mengimpornya dengan alias `flowlab` agar baris pengiriman sama dengan Algoritme 4.2.

## Asal kode

Kode di `kode/` adalah kode yang dijalankan dalam penelitian. Kode itu hanya dirapikan: lokasi berkas disesuaikan, baris panjang dipecah, dan komentar ditambahkan. Setiap tahap juga mencocokkan keluarannya dengan arsip. Salinan apa adanya ada di `bukti/kode_asli/`.

| Kode paket | Sumber | Dijalankan |
|---|---|---|
| 03, 04, 05 | [`real.py`](bukti/kode_asli/real.py), [`prepare_full.py`](bukti/kode_asli/prepare_full.py), [`compact.py`](bukti/kode_asli/compact.py) | 11–12 November 2026 |
| 06a | [`build_compact.mjs`](bukti/kode_asli/build_compact.mjs) | 12 November 2026 |
| 08 dan `bantu_eksperimen.py` | [`runner_snapshot.py`](bukti/kode_asli/runner_snapshot.py) dan [`flowlab_snapshot.py`](bukti/kode_asli/flowlab_snapshot.py) dari folder run 24 November 2026 | 24 November 2026 |
| `bantu_baca_xlsx.py` | `read_book` pada [`inspect_practitioner_returns.py`](bukti/kode_asli/inspect_practitioner_returns.py) | Oktober–November 2026 |
| 11 | [`plot_recall.py`](bukti/kode_asli/plot_recall.py) (Gambar 5.1) dan [`buat_grafik_k3.py`](bukti/kode_asli/buat_grafik_k3.py) (Gambar 5.2–5.3) | 4 dan 12 Desember 2026 |
| 07, 09 | Versi paket 5–12 Desember 2026. Skrip penghitungan Kappa dan pembacaan label yang dipakai pada 24 November 2026 tidak tersimpan; hasilnya tersimpan sebagai [`rekap_anotasi_30_kartu.csv`](bukti/rujukan/rekap_anotasi_30_kartu.csv) dan [`hasil_parser_normalisasi.json`](bukti/pengujian_model/hasil_parser_normalisasi.json) (salinan identik `results_format_sensitivity.json` dari folder run 24 November). Keluaran kedua tahap ini cocok dengan kedua berkas tersebut. | sejak 5 Desember 2026 |
| Uji unit (Tabel 4.11) | [`test_flowlab.py`](bukti/kode_asli/test_flowlab.py), sepuluh uji untuk pustaka flowlab (kini `bantu_eksperimen.py`) dengan data buatan | 15 Oktober–4 November 2026 |
| 01, 02, 06b, 10 | Versi paket 5–12 Desember 2026 (pemeriksaan paket; tahap 10 adalah analisis tambahan Revisi 47) | sejak 5 atau 10 Desember 2026 |

Letak baris algoritme pada kode:
- Algoritme 4.1: tahap 07, bagian yang diawali komentar "Fleiss' Kappa (Algoritme 4.1)".
- Algoritme 4.2: tahap 08. Baris 1–8 ada di Bagian 3, dan baris 9–23 di Bagian 4.
- Algoritme 4.3: tahap 09, Bagian 3.

## Peta angka skripsi ke berkas hasil

Berkas di bawah berada di folder hasil setiap eksekusi (`hasil_pengujian/<tanggal_jam>/`). Nama CSV tahap 09 memakai penomoran tabel lama; kolom "Letak di skripsi" menyebut nomor yang berlaku.

| Angka di skripsi | Letak di skripsi | Berkas | Kunci atau kolom | Tahap |
|---|---|---|---|---|
| Fleiss' Kappa 761/881 ≈ 0,864; mayoritas 12 akumulasi, 10 distribusi, 8 netral | Tabel 5.1, §4.4.5, §5.1.2 | `ringkasan_anotasi.json` | `pecahan`, `kelas_mayoritas` | 07 |
| Jawaban tiga praktisi dan label mayoritas per kartu | Tabel B.1 | `rekap_anotasi_30_kartu.csv` | baris per ID kartu | 07 |
| 50 permintaan, lima contoh berlabel | §4.5, Tabel 4.7–4.9 | `permintaan_dan_label_rujukan.json` | `examples`, `requests` | 08 |
| Isi jawaban dan berkas respons per permintaan | Tabel 4.10 | `bukti/pengujian_model/daftar_respons.csv` | `nomor`, `berkas_respons`, `isi_jawaban` | — |
| Akurasi 15/25 dan 18/25; macro-F1 | Tabel 5.2, §6.1 | `tabel_5_1_ringkasan_kinerja.csv`, `ringkasan_pengujian.json` | `kinerja.zero/five.benar` | 09 |
| Pembacaan langsung 3/25 dan 18/25; 20 respons berpagar | Tabel 5.2, §5.2.3 | `ringkasan_pengujian.json` | `benar_parser_ketat`, `respons_berpagar` | 09 |
| *Confusion matrix* dan metrik per kelas | Tabel 5.3–5.4, Gambar 5.1 | `tabel_5_3_confusion_matrix.csv`, `tabel_5_4_metrik_per_kelas.csv` | — | 09, 11 |
| Contoh label U02, U04, U08, U21 | Tabel 5.5 | `tabel_5_5_contoh_label.csv` (U02, U04, U08), `laporan_hasil.md` (U21) | — | 09 |
| Token dan estimasi biaya (USD 0,00438834 dan 0,01062066) | Tabel 5.6, Gambar 5.3, §5.2.4, §5.2.6 | `tabel_5_6_token_dan_estimasi_biaya.csv` | — | 09 |
| Empat kelompok pasangan; *p* = 65/128 ≈ 0,508 | Tabel 5.7, §5.2.3 | `tabel_5_2_hasil_berpasangan.csv`, `ringkasan_pengujian.json` | `pasangan`, `mcnemar_exact_dua_sisi` | 09 |
| 21 kartu suara bulat: 12 dan 16 benar | §5.2.3 | `ringkasan_pengujian.json` | `subset_suara_bulat` | 09 |
| Label dan prediksi per kartu | Tabel C.1 | `laporan_hasil.md`, bagian "Hasil per kartu" | — | 09 |
| Interval Wilson 0,41–0,77 dan 0,52–0,86 | Gambar 5.2, §5.1.3, §5.2.3 | `analisis_tambahan.json` | `interval_wilson_95` | 10 |
| Biaya per klasifikasi benar (USD 0,00029256 dan 0,00059004) | Tabel 5.6, §5.2.4 | `analisis_tambahan.json` | `biaya_per_klasifikasi_benar_usd` | 10 |
| McNemar pembacaan langsung *p* = 9/32768 | §5.2.3 | `analisis_tambahan.json` | `mcnemar_pembacaan_langsung` | 10 |
| Kesesuaian dengan aturan tertulis (7, 17, 0, 9, 7) | Tabel 5.8 | `tabel_5_8_aturan_tertulis.csv`, `aturan_tertulis_per_kartu.json` | — | 10 |
| Kesalahan menurut aturan tertulis: 11 kartu memenuhi kriteria, 14 tidak | §5.2.1–5.2.2 | `aturan_tertulis_per_kartu.json` | `hasil_aturan`, `zero`, `five`, `label_mayoritas` | 10 |
| Strata 190 jendela (63/63/64) | §4.3.3, Gambar 4.4 | `strata_190_jendela.json` | — | 10 |

## Lampiran skripsi dan berkasnya

| Lampiran | Berkas utama | Fungsi |
|---|---|---|
| A Data Transaksi BTCUSDT (Tabel A.1–A.2) | `data_binance/`, tahap 01 dan 04 | ZIP dan checksum per hari, kode pemeriksaan, dan pembentukan fitur. Tabel A.2 memuat dua transaksi pertama target U02 dari arsip 20 Oktober 2026. |
| B Rekap Suara dan Label Rujukan | `lembar_kerja/jawaban_*.xlsx`, `bukti/rujukan/rekap_anotasi_30_kartu.csv`, tahap 06b dan 07 | Jawaban tiga praktisi dan label mayoritas untuk 30 kartu |
| C Hasil Klasifikasi per Kartu | `bukti/pengujian_model/`, tahap 09 | Label rujukan dan prediksi kedua strategi untuk setiap kartu target |
| D Kode Penelitian | `kode/`, repositori publik | Kode pengolahan transaksi, penyusunan dan pengiriman permintaan, dan evaluasi |

*Confusion matrix* CSV menyertakan kolom "tidak valid" untuk pemeriksaan. Kolom itu bernilai nol pada hasil setelah normalisasi. Tabel 5.3 menyajikan tiga kelas dan kolom "Tidak dapat dinilai".

Folder hasil lama `hasil_pengujian/20261205T102655954111Z` (uji lengkap 5 Desember 2026, sumber angka Bab 5) dan `hasil_pengujian/20261210T120750911577Z` (analisis tambahan, 10 Desember 2026) dipertahankan karena dirujuk catatan revisi.
