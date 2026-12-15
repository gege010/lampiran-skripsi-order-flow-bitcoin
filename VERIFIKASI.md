# Pemeriksaan berkas penelitian

Catatan terbaru ada di atas. Jalur `eksperimen/`, `output/`, dan `tools/` pada catatan merujuk folder kerja penulis di luar paket ini. Rujukan bab, tabel, dan gambar mengikuti naskah skripsi terbaru. Catatan lama memakai nama folder dan kode sebelum penataan 14 Desember 2026 (lihat [PERUBAHAN_NAMA.md](PERUBAHAN_NAMA.md)).

## 15 Desember 2026 — kode dikembalikan ke kode yang dijalankan

**Alasan.** Pengguna meminta isi `kode/` sama dengan kode yang dijalankan dalam penelitian, cukup dirapikan, dengan nama berkas yang mudah dibaca. Nama panggilan praktisi boleh dipakai di artefak. Rincian padanan nama ada di [PERUBAHAN_NAMA.md](PERUBAHAN_NAMA.md).

**Perbandingan dengan sumber.** Setiap tahap dibandingkan token demi token dengan sumbernya, setelah spasi, komentar, dan docstring diabaikan. Perbedaan yang tersisa:

| Kode | Sumber | Perbedaan |
|---|---|---|
| 03, 04, 05 | `real.py`, `prepare_full.py`, `compact.py` | Lokasi masukan dan keluaran; pencocokan keluaran dengan arsip (`cocok_json`) |
| 06a | `build_compact.mjs` | Lokasi `node_modules`, masukan, dan keluaran |
| 08 | `runner_snapshot.py` | `import flowlab` menjadi `import bantu_eksperimen as flowlab`; lokasi rekap, fitur, dan lembar kerja; penjaga tanpa `--kirim-ke-deepinfra` (berhenti setelah permintaan dicocokkan dengan `preflight.json` 24 November) |
| `bantu_eksperimen.py` | `flowlab_snapshot.py` | Nama berkas; folder run diarahkan ke folder hasil |
| `bantu_baca_xlsx.py` | `inspect_practitioner_returns.py` | Bagian `__main__` yang membaca folder Downloads tidak disalin |
| 01, 02, 06b, 07, 10 | versi paket 5–12 Desember | Nama pustaka dan lokasi folder; tahap 01 melewati ZIP Binance dan bukti uji API yang tidak ada pada salinan publik |
| 09 | versi paket 5–12 Desember | Nama pustaka dan lokasi folder; `--run-baru` membaca susunan run asli (`preflight.json`, `NN_response.json`) |
| 11 | `plot_recall.py`, `buat_grafik_k3.py` | Lokasi masukan dan keluaran; impor disatukan; `plt.close` setelah Gambar 5.1 |

Baris Algoritme 4.1 (tahap 07), Algoritme 4.2 baris 1–23 (tahap 08), dan Algoritme 4.3 (tahap 09) kini terdapat pada kode. Pernyataannya sama dengan sumber; hanya pemenggalan barisnya yang mengikuti naskah.

**Uji jalan.**
- `python jalankan_alur_penelitian.py` (Python 3.11.6) lulus ([log](hasil_pengujian/2026-12-15_08-47-51/log_pengujian.txt)): 182 berkas cocok dengan manifest; 11 keluaran cocok dengan `sha256_keluaran.json`; Kappa 761/881; 15/25 dan 18/25; *p* = 65/128; analisis tambahan cocok dengan angka naskah.
- Tahap 08 menyusun 50 permintaan yang identik dengan `preflight.json` 24 November. Pedoman dibaca dari `lembar_kerja/kosong_A04.xlsx`, seperti pada skrip asli.
- Tahap 11 dengan Python 3.13.5 dan Matplotlib 3.10.0 menghasilkan Gambar 5.1–5.3 yang identik piksel dengan gambar di naskah.
- `09_evaluasi_respons_tersimpan.py --run-baru` diuji pada salinan 50 respons arsip yang disusun seperti run asli. Hasilnya 15/25, 18/25, dan *p* = 65/128. Tidak ada pemanggilan API.

**Uji unit pustaka flowlab.** Sepuluh uji di `bukti/kode_asli/test_flowlab.py` (berkas 15 Oktober 2026, dirujuk Tabel 4.11 untuk uji 4 November 2026) dijalankan ulang terhadap `flowlab_snapshot.py` 24 November dengan `python -m unittest` (Python 3.11.6). Pustaka disalin sebagai `flowlab.py` di samping folder uji, sesuai baris impor berkas uji. Hasilnya: 10 uji lulus.

**Yang tidak lagi ada.** Ada 13 uji fungsi (`uji/`) dan `telusuri_kartu.py` yang ditambahkan pada penataan 14 Desember. Keduanya bukan bagian dari penelitian, jadi tidak disertakan. Pemeriksaan hasil tetap dilakukan setiap tahap terhadap arsip.

## 14 Desember 2026 (lanjutan) — baris kode disamakan dengan Algoritme 4.1–4.3

**Masalah.** Setelah penataan, nama variabel di tahap 07 (`teramati`, `harapan`) tidak lagi sama dengan Algoritme 4.1 Revisi 60 (`per_kartu`, `counts`, `observed`, `expected_agreement`). Baris Algoritme 4.2 (baris 1–8) dan 4.3 juga hanya sama maknanya, belum sama tulisannya.

**Perubahan.** Isi perhitungan tidak berubah. Hanya penulisannya yang diubah:
- tahap 07, fungsi `fleiss_kappa(per_kartu)`: baris 22–31 sama persis dengan Algoritme 4.1;
- tahap 08: baris 52–59 sama persis dengan Algoritme 4.2 baris 1–8;
- tahap 10: baris 220–237 sama persis dengan Algoritme 4.3, dan hasilnya dicocokkan dengan `mcnemar_eksak`;
- tahap 09: keterangan kini menyebut bahwa Algoritme 4.2 baris 9–23 dikutip dari `bukti/kode_asli/runner_snapshot.py`, yaitu skrip pengiriman 24 November 2026.

Kecocokan baris diperiksa dengan membandingkan isi sel tabel algoritme di DOCX Revisi 60 dengan kode setelah indentasi disamakan.

**Uji ulang.**
- `python jalankan_alur_penelitian.py` dengan Python 3.11.6 ([log](hasil_pengujian/2026-12-14_22-37-54/log_pengujian.txt)): 13 uji OK, semua tahap cocok dengan arsip, Kappa 761/881, 15/25 dan 18/25, *p* = 65/128.
- Alur `--grafik` pada Python 3.13.5 dengan Matplotlib 3.10.0: Gambar 5.1–5.3 identik per piksel dengan gambar naskah. Folder hasil uji ini dihapus.

## 14 Desember 2026 — penataan nama, penyatuan kode, dan pemeriksaan baru

**Perubahan.** Folder dan kode diganti namanya (lihat PERUBAHAN_NAMA.md). Kode paket ini disatukan dengan versi publik. Isi berkas data dan bukti tidak berubah, dan SHA-256-nya tetap.

Tambahan:
- `bukti/rujukan/`:
  - `pedoman.txt`, `jumlah_suara_per_kartu.csv`, dan `sha256_keluaran.json`, ketiganya dari versi publik `85f21de`;
  - `fitur_30_kartu_anotasi.json`, identik per bita dengan keluaran tahap 05.
- `bukti/pengujian_model/daftar_respons.csv`: indeks 50 berkas respons yang dibuat tahap 10.
- `manifest_sumber.json` kini mencatat 182 berkas beserta tautan unduh arsip Binance.

**Pemeriksaan baru di kode:**
- tahap 06b menghitung 90 jawaban dari tiga lembar jawaban dan mencocokkannya dengan `jumlah_suara_per_kartu.csv`, serta mencocokkan sel C5–C11 dengan `pedoman.txt`;
- tahap 08 memastikan setiap pasangan zero-shot/five-shot memakai model, parameter, instruksi sistem, dan pesan target yang sama, sehingga perbedaannya hanya pada lima contoh berlabel. Pemeriksaan ini dijalankan pada 50 permintaan arsip. Skrip asli 24 November 2026 (`runner_snapshot.py`) hanya memeriksa jumlah permintaan dan tidak adanya tumpang tindih dengan contoh berlabel;
- tahap 10 mencocokkan `daftar_respons.csv` dengan bukti;
- `uji/uji_fungsi_utama.py` berisi 13 uji fungsi inti: pembacaan label, pagar Markdown, McNemar eksak, Fleiss' Kappa, Wilson, aturan Tabel 4.5, dan pasangan permintaan.

**Uji jalan paket lengkap.** Perintah `python jalankan_alur_penelitian.py --grafik` dijalankan dengan Python 3.11.6; tahap 11 memakai Python terpisah dengan Matplotlib 3.10.0. Alur selesai dalam 48 detik. [Log](hasil_pengujian/2026-12-14_22-16-10/log_pengujian.txt). Hasilnya:
- 13 uji OK dan 182 berkas masukan cocok;
- API Binance 35.762 rekaman, 5 interval, 1 sampel;
- tahap 03–05, 06b, 07, 08, dan 10 cocok dengan arsip;
- Kappa 761/881; 15/25 dan 18/25; *p* = 65/128;
- Wilson 0,41–0,77 dan 0,52–0,86;
- Tabel 5.8 (7, 17, 0, 9, 7); McNemar pembacaan langsung 9/32768;
- Gambar 5.2 dan 5.3 identik per bita dengan gambar Revisi 55 (`output/Skripsi_Revisi_55_2026-12-12/`);
- Gambar 5.1 identik per piksel dengan `bukti/rujukan/gambar_5_1_recall_per_kelas.png`; bitanya berbeda hanya karena kompresi PNG.

**Uji salinan repositori publik.** Salinan kerja disusun dengan `tools/salin_ke_repo_lampiran.py` dan belum di-commit.
- Tanpa arsip ZIP: alur lulus dalam 1,6 detik. Tahap 02, 03–05, dan 06b dilewati dengan pesan; 73 berkas cocok.
- Dengan 14 ZIP dari paket ini: alur lulus dalam 47 detik dan 87 berkas cocok. Tahap 03–05 dan strata tahap 12 cocok.
- Pengaman tahap 09:
  - tanpa `--kirim-ke-deepinfra` atau tanpa `DEEPINFRA_API_KEY`, tahap 09 menolak berjalan dan tidak membuat folder;
  - `jalankan_alur_penelitian.py --kirim-ulang-ke-model` tanpa kunci juga menolak.
- Simulasi run baru: 50 respons arsip disalin, lalu jawaban 06 (U04 *five-shot*) diubah menjadi distribusi. Tahap 10 `--run-baru` tetap menghitung 18/25, karena rujukan U04 adalah netral sehingga jawaban itu salah sebelum dan sesudah diubah. Laporan menandai satu label yang berubah. API tidak dipanggil.
- `telusuri_kartu.py` dan `--grafik` berjalan.

**Belum diuji:** pengiriman nyata ke DeepInfra (berbayar) dan `--bangun-lembar-kerja` (memerlukan `@oai/artifact-tool`).

## 12 Desember 2026 — dokumentasi dan jalur pengujian ulang model

- **Perubahan kode, tanpa perubahan perhitungan.**
  - `jalankan_alur_penelitian.py --inferensi-baru` menjalankan alur luring, tahap 09, dan evaluasi run baru dalam satu perintah.
  - Tahap 09 kini memberi pesan galat per status HTTP. Bila permintaan tahap 08 belum ada, tahap 09 memakai salinan terverifikasi di `05_bukti/pengujian_model`.
  - Tahap 10 `--run-baru` tidak lagi bergantung pada `SKRIPSI_HASIL`. Tahap ini menulis ke `<run>/evaluasi` dan membuat `laporan_hasil.md`, yang berisi perbandingan dengan skripsi.
  - Kepala setiap skrip kini memuat masukan, keluaran, dan bagian skripsi. Komentar "Tabel 4.6" di tahap 12 diganti menjadi Tabel 4.5.
- **Uji luring** pada salinan paket dengan Python 3.11: lulus. Angka yang dihasilkan: Kappa 761/881, 15/25 dan 18/25, *p* = 65/128, Wilson 0,41–0,77 dan 0,52–0,86, Tabel 5.8 (7, 17, 0, 9, 7), McNemar pembacaan langsung 9/32768.
- **Simulasi run baru.** 50 respons arsip disalin dan satu jawaban sengaja diubah. Tahap 10 `--run-baru` menghitung 17/25 untuk *five-shot* dan menandai U03 sebagai satu-satunya label yang berubah. API tidak dipanggil.
- **Repositori publik.** Dokumentasi diperjelas dan di-push sebagai `bfe2853`, lalu `85f21de`. Commit `85f21de` kini dirujuk Lampiran D Revisi 57 dan 58. Alur publik pada salinan kerja lulus dengan angka yang sama. Data dan kode perhitungannya sama dengan `3267f32`.
- **Belum diuji:** pengiriman nyata ke DeepInfra. Laman model `deepseek-ai/DeepSeek-V4-Flash-0731` masih tersedia (diperiksa 12 Desember 2026), dengan tarif dasar USD 0,06 / 0,015 / 0,18 per sejuta token. Model card kini hanya menyebut tingkat `reasoning_effort` `low`, `high`, dan `max`. Nilai `none` yang dipakai pada 24 November 2026 mungkin ditolak; tahap 09 akan berhenti dengan status 400 atau 422 bila itu terjadi.

## Riwayat — 5 Desember 2026

Berkas mencakup data, anotasi, dan pengujian DeepSeek-V4-Flash yang disajikan dalam Skripsi Revisi 29. Inventaris disusun dari jalur aktual Bab 4–5 dan memakai pengelompokan lampiran berdasarkan fungsi sebagaimana ditampilkan pada *Contoh Skripsi*, halaman xiv dan 44–59.

### Pelaksanaan verifikasi

- **Uji lengkap.** Perintah `jalankan_alur_penelitian.py` dijalankan dari luar folder paket dengan Python 3.12.16, Node.js 24.22.3, `@oai/artifact-tool` 2.8.210, dan `sharp` 0.35.5. Pembuatan grafik memakai Python 3.13.5 dan Matplotlib 3.10.0. [Log dan keluaran uji lengkap](hasil_pengujian/20261205T102655954111Z/log_pengujian.txt).
- **Uji inti.** Perintah tanpa opsi workbook dan grafik juga berhasil dengan Python 3.11.6. [Log uji inti](hasil_pengujian/log_uji_python_3_11.txt).
- **Sumber.** Seluruh 177 berkas yang disalin cocok dengan SHA-256 pada manifest. Dua arsip endpoint dapat digabungkan kembali sesuai status lengkap dan parsial. Dua manifest pemilihan dan JSON fitur cocok secara struktur dan nilai, termasuk 217 jendela antara serta 30 kartu anotasi U01–U30.
- **Instrumen.** Ketiga workbook yang dibangun kembali cocok isi sel dan rumusnya dengan arsip. SHA-256 dari 34 gambar di setiap workbook juga identik. Pilihan label, posisi pengisian, dan rumus status diperiksa. Hasil render kartu diperiksa secara visual. [Audit instrumen](hasil_pengujian/20261205T102655954111Z/audit_instrumen.json).
- **Anotasi dan permintaan.** Semua 90 pilihan dan alasan cocok berdasarkan ID kartu. Fleiss’ Kappa diperoleh kembali sebagai 761/881. Lima demonstrasi, 25 target, konfigurasi, dan 50 payload cocok dengan preflight. Jawaban praktisi berasal dari workbook yang telah diterima.
- **Tahap 12 (10 Desember 2026).** Alur lengkap tanpa opsi workbook dan grafik dijalankan ulang dengan Python 3.11.6 dan tahap 12. Tahap 01–10 tetap cocok dengan arsip. Tahap 12 menghasilkan interval Wilson 0,41–0,77 dan 0,52–0,86, biaya per klasifikasi benar USD 0,00029256 dan 0,00059004, Tabel 5.8 (7, 17, 0, 9, 7), McNemar pembacaan langsung *p* = 9/32768, serta strata 63/63/64 dengan 10 kartu terpilih per strata. Tahap 12 juga lulus pada salinan repositori publik (commit 4221167). [Log](hasil_pengujian/20261210T120750911577Z/log_pengujian.txt).
- **Commit 3267f32 (11 Desember 2026).** Repositori lampiran dibuat ulang dengan nama yang sama dan satu commit tanpa riwayat lama, lalu diterbitkan pada 11 Desember 2026. `git ls-remote` menunjukkan `main` = 3267f32, dan satu-satunya kontributor adalah gege010. Commit 4221167 dan 69ff980 di bawah ini tidak lagi tersedia daring (API GitHub: "No commit found"). Alur publik pada clone bersih commit 3267f32 lulus: Kappa 761/881, 15/25, 18/25, *p* = 0,50781250, Wilson 0,41–0,77 dan 0,52–0,86, Tabel 5.8 (7, 17, 0, 9, 7), McNemar pembacaan langsung 9/32768.
- **Commit 69ff980 (10 Desember 2026).** Komentar `12_analisis_tambahan.py` diselaraskan dengan penomoran naskah (Tabel 4.6, Gambar 4.4); perhitungan tidak berubah. Alur publik pada clone commit ini lulus dengan angka yang sama.
- **Hasil.** Kedua parser menghasilkan rekaman yang cocok dengan arsip. Parser normalisasi menghasilkan 15/25 klasifikasi benar untuk *zero-shot* dan 18/25 untuk *five-shot*. Uji McNemar dua sisi menghasilkan 0,5078125. Subset 21 kartu dengan suara bulat menghasilkan 12 dan 16 klasifikasi benar. Nilai Tabel 5.4 dan Tabel 5.6 juga dicocokkan dengan Revisi 28 dan kedua tabel tersebut sama pada Revisi 29. SHA-256 Gambar 5.1 dari alur penelitian identik dengan arsip. [Ringkasan pengujian](hasil_pengujian/20261205T102655954111Z/ringkasan_pengujian.json).

### Sumber hasil dan catatan satuan waktu

Pada 5 Desember 2026, alur lengkap dijalankan dari luar folder **Berkas Penelitian Skripsi** setelah folder dipindahkan ke akar proyek. Pemeriksaan mencocokkan 177 berkas sumber, tiga workbook, dan 25 keluaran CSV, JSON, serta PNG dengan hasil terdokumentasi. Jalur absolut di log terdahulu menunjukkan tempat pengujian saat itu. Gunakan jalur relatif pada README dan indeks untuk membuka berkas di lokasi sekarang.

Pemeriksaan hasil menggunakan respons DeepInfra tanggal 24 November 2026. Skrip pemanggilan baru disertakan sebagai opsi terpisah. Respons, biaya, dan penggunaan token dari pemanggilan baru bergantung pada layanan saat pengiriman. Biaya historis dalam hasil penelitian adalah estimasi layanan, dengan tarif publik saat audit sebagai pemeriksaan silang.

Subbab 4.3.2 Revisi 29 mengikuti kode agregasi arsip. Indeks menit ditentukan dari cap waktu dalam mikrodetik. Milidetik dipakai pada jalur uji endpoint.
