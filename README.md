# Berkas penelitian skripsi — Klasifikasi pola *order flow* Bitcoin

Folder ini berisi semua bahan penelitian: data transaksi Binance, lembar kerja praktisi, kode, dan 50 jawaban model. Semua angka di Bab 4–5 dan Lampiran A–D skripsi dapat dihitung ulang dari sini.

> **Perbandingan *Zero-Shot* dan *Five-Shot Prompting* pada Model DeepSeek-V4-Flash untuk Klasifikasi Pola *Order Flow* Bitcoin**
> Anugerah Gabriel Hutajulu — Sistem Informasi, FILKOM Universitas Brawijaya

## Mulai di sini

Kebutuhan: Python 3.11 atau 3.12. Pustaka tambahan tidak diperlukan. Jalankan dari folder ini di PowerShell.

| Tujuan | Perintah | Internet / biaya |
|---|---|---|
| Menghitung ulang semua angka skripsi | `python .\jalankan_alur_penelitian.py` | tidak / tidak |
| Membuat ulang Gambar 5.1–5.3 | `python .\jalankan_alur_penelitian.py --grafik` | perlu Matplotlib |
| Mengirim ulang 50 permintaan ke model dan membandingkan hasilnya | `python .\jalankan_alur_penelitian.py --kirim-ulang-ke-model` | ya / ±USD 0,015 |

Perintah pertama berjalan sekitar satu menit dan menjalankan tahap 01–10 secara berurutan. Setiap tahap membandingkan hasilnya dengan hasil penelitian dan langsung berhenti bila ada yang berbeda. Jika semuanya cocok, layar menampilkan:

```
Alur selesai; semua tahap cocok dengan hasil penelitian.
  Fleiss' Kappa      : 761/881 ≈ 0.864
  Akurasi zero-shot  : 15/25    five-shot: 18/25
  McNemar (dua sisi) : p = 65/128 ≈ 0.508
Folder hasil: ...\hasil_pengujian\2026-12-15_08-47-51
Baca ringkasan: ...\hasil_pengujian\2026-12-15_08-47-51\laporan_hasil.md
```

Mulailah membaca dari `laporan_hasil.md`. Berkas itu merangkum akurasi, token, biaya, hasil uji McNemar beserta artinya, dan jawaban untuk setiap kartu.

## Kode yang dipakai

Folder `kode/` berisi kode yang benar-benar dijalankan dalam penelitian. Kode itu hanya dirapikan: lokasi berkas disesuaikan dengan folder ini, baris panjang dipecah, dan komentar ditambahkan. Setiap tahap juga mencocokkan keluarannya dengan arsip. Bagian atas setiap berkas memuat baris **Asal** yang menyebut sumbernya. Salinan apa adanya dari kode saat penelitian ada di `bukti/kode_asli/`.

| Tahap | Asal kode |
|---|---|
| 03, 04, 05 | `real.py`, `prepare_full.py`, `compact.py` (Oktober–November 2026) |
| 06a | `build_compact.mjs` (lembar kerja, November 2026) |
| 08 | `runner_snapshot.py`, skrip yang mengirim 50 permintaan pada 24 November 2026, beserta pustaka `bantu_eksperimen.py` (dahulu `flowlab.py`) |
| 11 | `plot_recall.py` (Gambar 5.1) dan skrip Gambar 5.2–5.3 Revisi 55 |
| 07, 09 | Skrip penghitungan Fleiss' Kappa dan pembacaan label pada 24 November 2026 tidak tersimpan; hanya hasilnya yang tersimpan. Kedua tahap ini adalah versi paket yang dipakai sejak 5 Desember 2026 untuk menghitung ulang hasil tersebut. Keluarannya sama dengan arsip 24 November. |
| 01, 02, 06b, 10 | Pemeriksaan paket dan analisis tambahan yang disusun pada Desember 2026 (tahap 10 sejak 10 Desember 2026) |

Perbedaan setiap tahap dengan sumbernya dicatat di `VERIFIKASI.md`.

Letak baris algoritme skripsi pada kode:
- Algoritme 4.1 (Fleiss' Kappa): `07_rekap_label_praktisi.py`, bagian yang diawali komentar "Fleiss' Kappa (Algoritme 4.1)";
- Algoritme 4.2 (penyusunan dan pengiriman permintaan): `08_susun_dan_kirim_permintaan.py`, baris 1–8 di Bagian 3 dan baris 9–23 di Bagian 4;
- Algoritme 4.3 (exact McNemar test): `09_evaluasi_respons_tersimpan.py`, Bagian 3.

## Alur penelitian

```
data_binance/ ──01──► 03, 04 ──► 05 ──► lembar_kerja/ (06a, 06b) ──► 07 ──► 08 ──► 09 ──► 10 ──► 11
 transaksi       periksa  bentuk   pilih     lembar kerja dan          label    susun   nilai   analisis grafik
 per hari        hash     fitur    30 kartu  jawaban 3 praktisi        rujukan  (dan    jawaban tambahan Bab 5
                                                                                kirim)
```

| Tahap | Berkas di `kode/` | Yang dikerjakan | Keluaran utama | Di skripsi |
|---|---|---|---|---|
| 01 | `01_periksa_keutuhan_berkas.py` | Mencocokkan SHA-256 semua berkas masukan dengan `manifest_sumber.json`; dengan `--dari-arsip`, mengunduh arsip Binance yang belum ada | — | §4.3.1, Lampiran A |
| 02 | `02_periksa_data_api_binance.py` | Mengulang uji teknis API Binance yang menjadi alasan penelitian memakai arsip harian | `ringkasan_uji_endpoint.json` | §3.2 |
| 03 | `03_bentuk_kartu_latihan.py` | Membentuk kartu latihan R01–R05 dari transaksi 12 Oktober 2026 | `fitur_kandidat_latihan.json` | §4.4.1 |
| 04 | `04_bentuk_fitur_dan_kandidat.py` | Mengubah transaksi menjadi candle 1 menit (OHLC, volume, delta, CVD) dan mengundi jendela kandidat | `fitur_217_jendela.json` | §4.3.2–4.3.3 |
| 05 | `05_pilih_30_kartu_anotasi.py` | Memilih 10 kartu per strata dan memberi ID U01–U30 | `fitur_30_kartu_anotasi.json` | §4.3.3, Tabel 4.3 |
| 06a | `06a_buat_lembar_kerja.mjs` | (Opsional, Node.js) membuat ulang tiga lembar kerja | `lembar_kerja_rekonstruksi/` | §4.4.1–4.4.3 |
| 06b | `06b_periksa_lembar_kerja.py` | Memeriksa pedoman, kartu latihan, 30 kartu, pilihan label, dan 34 grafik pada lembar kerja | `audit_instrumen.json` | §4.4.1–4.4.3 |
| 07 | `07_rekap_label_praktisi.py` | Merekap 90 jawaban Jordan, Gambit, dan Se7en, label mayoritas, dan Fleiss' Kappa | `rekap_anotasi_30_kartu.csv`, `ringkasan_anotasi.json` | Algoritme 4.1, Tabel 5.1, B.1 |
| 08 | `08_susun_dan_kirim_permintaan.py` | Menyusun 50 permintaan *zero-shot* dan *five-shot* dan mencocokkannya dengan permintaan 24 November; dengan `--kirim-ke-deepinfra`, mengirimnya ke model (berbayar) | `permintaan_dan_label_rujukan.json` | §4.5, Algoritme 4.2 |
| 09 | `09_evaluasi_respons_tersimpan.py` | Membaca label dari jawaban model, lalu menghitung akurasi, macro-F1, uji McNemar, token, dan biaya | `laporan_hasil.md`, `tabel_5_*.csv` | §4.6, Algoritme 4.3, Bab 5, Lampiran C |
| 10 | `10_analisis_tambahan.py` | Menghitung interval Wilson, biaya per jawaban benar, Tabel 5.8, McNemar pembacaan langsung, dan strata Gambar 4.4 | `analisis_tambahan.json` | Gambar 4.4, §5.2, Tabel 5.8 |
| 11 | `11_buat_grafik_bab5.py` | (Dengan `--grafik`) membuat Gambar 5.1–5.3 | `gambar_5_*.png` | Gambar 5.1–5.3 |

Pustaka pendukung tidak bernomor:
- `bantu_umum.py`: letak folder, baca/simpan JSON, dan pencocokan dengan arsip;
- `bantu_baca_xlsx.py`: pembaca XLSX yang dipakai saat penelitian (`read_book`);
- `bantu_eksperimen.py`: pustaka eksperimen yang dipakai pada pengujian 24 November 2026 (dahulu `flowlab.py`).

## Membaca hasil

Semua berkas berikut ada di `hasil_pengujian/<tanggal_jam>/`. Nomor pada nama CSV tahap 09 mengikuti penomoran tabel lama. Padanannya dengan nomor tabel skripsi ada di kolom kanan dan di bagian akhir `laporan_hasil.md`.

| Ingin melihat | Berkas | Di skripsi |
|---|---|---|
| Ringkasan yang mudah dibaca, termasuk hasil per kartu | `laporan_hasil.md` | Bab 5, Tabel C.1 |
| Kesepakatan praktisi dan label mayoritas | `ringkasan_anotasi.json`, `rekap_anotasi_30_kartu.csv` | Tabel 5.1, B.1 |
| Akurasi dan macro-F1 | `tabel_5_1_ringkasan_kinerja.csv` | Tabel 5.2 |
| Benar/salah per kartu untuk uji McNemar | `tabel_5_2_hasil_berpasangan.csv` | Tabel 5.7 |
| Jenis kesalahan per kelas | `tabel_5_3_confusion_matrix.csv`, `tabel_5_4_metrik_per_kelas.csv` | Tabel 5.3–5.4, Gambar 5.1 |
| Contoh kartu U02, U04, U08 | `tabel_5_5_contoh_label.csv` | Tabel 5.5 |
| Token dan perkiraan biaya | `tabel_5_6_token_dan_estimasi_biaya.csv` | Tabel 5.6, Gambar 5.3 |
| Label setiap jawaban model | `hasil_parser_ketat.json`, `hasil_parser_normalisasi.json` | Tabel 4.10, Lampiran C |
| Interval Wilson, biaya per jawaban benar, McNemar pembacaan langsung | `analisis_tambahan.json` | Gambar 5.2, §5.2.3–5.2.4 |
| Kecocokan label dengan aturan tertulis | `tabel_5_8_aturan_tertulis.csv`, `aturan_tertulis_per_kartu.json` | Tabel 5.8 |
| Strata 190 kandidat | `strata_190_jendela.json` | Gambar 4.4 |
| 50 permintaan yang dikirim ke model | `permintaan_dan_label_rujukan.json` | §4.5, Tabel 4.7–4.9 |
| Catatan jalannya program | `log_pengujian.txt` | — |

Peta setiap angka skripsi ke kunci JSON atau kolom CSV ada di [`INDEKS_BERKAS.md`](INDEKS_BERKAS.md). Isi setiap jawaban model dan berkas responsnya tercantum di `bukti/pengujian_model/daftar_respons.csv`.

**Dua cara membaca jawaban.** Model diminta menjawab dalam JSON, misalnya `{"label": "netral"}`. Sebanyak 20 jawaban *zero-shot* dibungkus tanda blok kode Markdown (```` ```json ````). Hasil utama (15/25 dan 18/25) dihitung setelah tanda itu dibuang. Jika jawaban dibaca apa adanya, hasilnya 3/25 dan 18/25 (Subbab 5.2.3).

## Isi folder

| Folder/berkas | Isi |
|---|---|
| `kode/` | Kode tahap 01–11 dan pustaka pendukung |
| `data_binance/` | Arsip transaksi aggTrades Binance per hari beserta berkas `.CHECKSUM` resminya (Lampiran A) |
| `lembar_kerja/` | `kosong_A0x.xlsx` dan `jawaban_A0x.xlsx` dari tiga praktisi: A04 Jordan, A05 Gambit, dan A07 Se7en (nama panggilan) |
| `bukti/rujukan/` | Hasil acuan untuk mencocokkan setiap tahap (`sha256_keluaran.json`) dan rekap jawaban praktisi 24 November 2026 (`rekap_anotasi_30_kartu.csv`) |
| `bukti/pengujian_model/` | 50 permintaan dan 50 jawaban model tanggal 24 November 2026 (`respons/NN_respons_api.json`), dengan indeksnya di `daftar_respons.csv` (berkas 01 = U02 zero-shot, dan seterusnya) |
| `bukti/kode_asli/` | Kode yang dijalankan saat pengambilan data dan pengujian asli, disimpan apa adanya |
| `bukti/endpoint_*`, `bukti/fitur_uji_teknis/` | Bukti uji teknis API Binance (Subbab 3.2) |
| `hasil_pengujian/` | Satu subfolder untuk setiap kali alur dijalankan |
| `manifest_sumber.json` | Jalur, asal, dan SHA-256 setiap berkas masukan; dipakai tahap 01 |
| `INDEKS_BERKAS.md` | Peta angka skripsi ke berkas hasil, dan peta lampiran |
| `VERIFIKASI.md` | Catatan pemeriksaan paket ini |
| `PERUBAHAN_NAMA.md` | Padanan nama lama dan baru |

**Dua kelompok jendela di tahap 04.** Tahap 04 mengundi 217 jendela dengan satu pembangkit acak (seed 20261112). Sebanyak 30 jendela kelompok **P** (15–16 Oktober) berasal dari rancangan awal dan tidak dipakai dalam Bab 4–5. Sebanyak 187 jendela kelompok **U** (20–29 Oktober) menjadi sumber 30 kartu penelitian. Kelompok P tetap diundi lebih dahulu agar urutan undian, dan karenanya 30 kartu U, sama persis dengan arsip.

## Mengirim ulang permintaan ke model (berbayar)

Langkah ini mengirim ulang 50 permintaan yang sama persis dengan pengujian 24 November 2026, memakai skrip pengiriman yang sama.

```powershell
$env:DEEPINFRA_API_KEY = "<kunci API DeepInfra>"
python .\jalankan_alur_penelitian.py --kirim-ulang-ke-model
```

Alur luring dijalankan dahulu untuk memastikan permintaannya sama dengan permintaan asli. Setelah itu, tahap 08 mengirim 50 permintaan dan tahap 09 menilai jawabannya. Respons tersimpan di `hasil_pengujian\<tanggal_jam>\runs\<run>\` dengan susunan yang sama dengan run asli (`preflight.json`, `NN_response.json`, `results.json`). Ringkasannya ada di `evaluasi\laporan_hasil.md` pada folder run itu, termasuk bagian **"Dibandingkan dengan hasil skripsi"**.

Hasil baru bisa berbeda, karena layanan model, *cache*, dan tarif dapat berubah. Angka skripsi tetap memakai jawaban 24 November 2026.

Skrip berhenti dan mencetak `STOP` bila status HTTP bukan 200 atau model yang menjawab berbeda. Respons yang sudah diterima tetap tersimpan. Setiap permintaan dibatasi 90 detik.

## Pilihan lanjutan

- `--grafik` memerlukan Matplotlib: `python -m pip install -r requirements-grafik.txt`. Bila Matplotlib terpasang di Python lain, tambahkan `--python-grafik "C:\lokasi\python.exe"`.
- `--bangun-lembar-kerja --node-modules "C:\lokasi\node_modules"` membuat ulang lembar kerja. Pilihan ini memerlukan Node.js, `sharp`, dan `@oai/artifact-tool`. Alat terakhir berasal dari lingkungan kerja saat lembar kerja asli dibuat, sehingga belum tentu tersedia di komputer lain. Pemeriksaan lembar kerja yang tersimpan (06b) tidak memerlukannya.
- `--dari-arsip` hanya diperlukan bila arsip Binance di `data_binance/` belum ada. Tanpa arsip itu, tahap 03–05 dilewati dan kartu diambil dari `bukti/rujukan`.
- Satu tahap dapat dijalankan sendiri, misalnya `python .\kode\07_rekap_label_praktisi.py`. Keluarannya masuk ke `hasil_pengujian\manual` kecuali variabel `SKRIPSI_HASIL` menunjuk folder lain di dalam `hasil_pengujian`.

## Versi publik

Lampiran D merujuk repositori publik [lampiran-skripsi-order-flow-bitcoin](https://github.com/gege010/lampiran-skripsi-order-flow-bitcoin). Isinya sama dengan folder ini, kecuali arsip ZIP Binance (diunduh dengan `--dari-arsip`) dan halaman respons API Binance (`bukti/endpoint_*`). Tanpa halaman respons API, tahap 02 dilewati; tahap lain berjalan seperti di folder ini. Ketentuan data dan anotasi ada di [SUMBER_DATA.md](SUMBER_DATA.md).
