# Sumber dan ketentuan data

## Binance Vision

Fitur harga dan transaksi BTCUSDT Spot berasal dari [Binance Vision](https://data.binance.vision/). Pengolahan dalam penelitian mencakup agregasi per menit, penentuan volume beli dan jual agresif, serta penghitungan delta dan CVD. Daftar lengkap tautan resmi dan SHA-256 tiap arsip yang digunakan tersedia pada [daftar arsip Binance](02_data/arsip_binance.json).

Fitur transaksi yang dibagikan di repositori ini diatribusikan kepada Binance Vision dan tersedia dengan [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) sesuai [ketentuan Binance Vision](https://github.com/binance/binance-public-data/blob/master/TERMS_AND_CONDITIONS.md). Ketentuan tersebut juga berlaku pada data pasar Binance yang diunduh dari sumbernya.

## Anotasi dan respons model

Jumlah suara per kelas disajikan menurut ID kartu. Data ini menjadi masukan penghitungan kesepakatan, label mayoritas, dan subset suara bulat.

Arsip DeepInfra memuat bagian respons yang dipakai untuk penghitungan, yaitu status, model, alasan penghentian, teks jawaban, dan statistik penggunaan. Label dinilai terhadap suara mayoritas pada 25 kartu target. Informasi organisasi data dan cara menjalankan kode tercantum di [README](README.md).
