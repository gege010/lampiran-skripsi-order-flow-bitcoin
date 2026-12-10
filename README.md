# Lampiran Skripsi Klasifikasi Pola Order Flow Bitcoin

Lampiran untuk skripsi **Perbandingan *Zero-Shot* dan *Five-Shot Prompting* pada Model DeepSeek-V4-Flash untuk Klasifikasi Pola *Order Flow* Bitcoin** oleh Anugerah Gabriel Hutajulu, Program Studi Sistem Informasi, Fakultas Ilmu Komputer, Universitas Brawijaya. Rujukan tabel dan gambar mengikuti Revisi 50. Pengujian model berlangsung pada 24 November 2026.

## Jalankan penghitungan hasil

Gunakan Python 3.11 atau 3.12. Dari folder repositori, jalankan perintah berikut. Proses ini memakai pustaka standar Python dan 50 respons historis. Proses berjalan secara luring.

```shell
python jalankan_alur_penelitian.py
```

Program memverifikasi SHA-256 berkas masukan, menghitung label mayoritas dan Fleiss’ Kappa, menyusun ulang 50 permintaan, membaca respons, lalu menghitung akurasi, metrik per kelas, exact McNemar test, penggunaan token, dan estimasi biaya. SHA-256 isi JSON dipakai untuk mencocokkan permintaan, hasil pembacaan, dan ringkasan dengan arsip penelitian. Keluaran tersimpan di subfolder bertanda waktu UTC dalam `hasil_pengujian/`.

| Hasil utama | Nilai |
| --- | ---: |
| Fleiss’ Kappa pada 30 kartu | 761/881 ≈ 0,864 |
| Akurasi *zero-shot* | 15/25 = 60% |
| Akurasi *five-shot* | 18/25 = 72% |
| Nilai *p* exact McNemar test dua sisi | 65/128 = 0,5078125 |

## Data dan kode

| Letak | Isi |
| --- | --- |
| [02_data](02_data) | Tautan dan SHA-256 arsip Binance untuk Lampiran A serta opsi pengolahan ulang |
| [05_bukti/rujukan](05_bukti/rujukan) | Fitur 30 kartu, pedoman label, jumlah suara per kelas per kartu untuk Lampiran B, dan SHA-256 keluaran |
| [05_bukti/pengujian_model/respons](05_bukti/pengujian_model/respons) | Isi jawaban, status, model, alasan penghentian, serta statistik token dan biaya yang dipakai dalam penghitungan |
| [01_kode](01_kode) | Pengolahan fitur, rekap suara, penyusunan permintaan, evaluasi, dan pembuatan grafik |

Versi publik membaca jumlah suara agregat dan pedoman dalam berkas teks. Bab 4 mendokumentasikan pengisian instrumen dan pemanggilan model asli. Program di repositori ini menyusun kembali permintaan dan menghitung hasil dengan respons yang tercatat. Nama berkas respons mengikuti urutan permintaan historis. Teks jawaban dipertahankan termasuk penanda blok kode yang dipakai untuk membedakan hasil parser ketat dan parser yang menormalkan format.

Keluaran CSV mencakup Tabel 5.1–5.7 dan Tabel C.1. Skrip `12_analisis_tambahan.py` menambahkan interval Wilson, biaya per klasifikasi benar, Tabel 5.8, pembacaan langsung pada exact McNemar test, dan strata 190 kandidat pada Gambar 4.4 bila arsip harian tersedia. Data Tabel 5.5 memuat label serta fitur harga dan delta untuk U02, U04, U08, dan U21. Estimasi biaya berasal dari respons DeepInfra yang diarsipkan.

## Olah ulang fitur dari arsip transaksi

Perintah ini mengunduh arsip Binance yang belum tersedia, memeriksa SHA-256, membentuk kembali kartu latihan dan fitur, kemudian mengulangi penghitungan hasil. Unduhan pertama sekitar 155 MiB. Data yang sudah tersedia diverifikasi dan digunakan kembali.

```shell
python jalankan_alur_penelitian.py --dari-arsip
```

Gambar 5.1 dapat dibuat dari keluaran evaluasi dengan Matplotlib.

```shell
python -m pip install -r requirements-grafik.txt
python jalankan_alur_penelitian.py --grafik
```

Sumber, atribusi, dan ketentuan data tercantum di [Sumber dan ketentuan data](SUMBER_DATA.md).
