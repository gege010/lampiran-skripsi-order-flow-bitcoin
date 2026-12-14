# Sumber dan ketentuan data

## Binance Vision

Fitur harga dan transaksi BTCUSDT Spot berasal dari [Binance Vision](https://data.binance.vision/). Pengolahan dalam penelitian mencakup agregasi per menit, penentuan volume beli dan jual agresif, serta penghitungan delta dan CVD. Tautan resmi dan SHA-256 setiap arsip yang digunakan tercantum di [manifest_sumber.json](manifest_sumber.json), pada entri `data_binance/…zip`. Berkas `.CHECKSUM` resminya ada di folder [data_binance](data_binance).

Fitur transaksi yang dibagikan di repositori ini diatribusikan kepada Binance Vision dan tersedia dengan lisensi [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) sesuai [ketentuan Binance Vision](https://github.com/binance/binance-public-data/blob/master/TERMS_AND_CONDITIONS.md). Ketentuan tersebut juga berlaku pada data pasar Binance yang diunduh dari sumbernya.

## Anotasi dan respons model

Jumlah suara per kelas disajikan menurut ID kartu di [bukti/rujukan/jumlah_suara_per_kartu.csv](bukti/rujukan/jumlah_suara_per_kartu.csv). Data ini menjadi masukan penghitungan kesepakatan, label mayoritas, dan subset suara bulat. Lembar kerja praktisi tidak dipublikasikan. Di paket penelitian lengkap, tahap 06b membuktikan bahwa berkas ini dan [pedoman.txt](bukti/rujukan/pedoman.txt) sama dengan isi lembar kerja.

Arsip DeepInfra memuat bagian respons yang dipakai untuk penghitungan: status, model, alasan penghentian, teks jawaban, dan statistik penggunaan. Label dinilai terhadap suara mayoritas pada 25 kartu target. Organisasi data dan cara menjalankan kode dijelaskan di [README](README.md).
