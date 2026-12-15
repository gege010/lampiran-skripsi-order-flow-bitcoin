"""Tahap 01 — periksa keutuhan bahan penelitian.

Asal    : pemeriksaan paket;
          versi paket yang dipakai 5–12 Desember 2026 untuk menghitung ulang angka naskah
          (arsip kerja penulis), sebelum penataan 14 Desember 2026.
Masukan : manifest_sumber.json dan seluruh berkas yang dicatatnya (arsip Binance, bukti, instrumen).
Keluaran: tidak ada berkas; mencetak jumlah berkas yang cocok dan berhenti bila ada SHA-256 berbeda.
Opsi    : --unduh-arsip-hilang mengunduh ZIP Binance yang belum ada dari data.binance.vision lalu memeriksanya.
Skripsi : Subbab 4.3.1 dan Lampiran A.
"""
import argparse
import hashlib
from urllib.request import urlopen

from bantu_umum import PAKET, baca

def get_url(path):
    nama = path.name
    tipe = "15m" if "-15m-" in nama else "aggTrades"
    direktori = "klines/BTCUSDT/15m" if tipe == "15m" else "aggTrades/BTCUSDT"
    return f"https://data.binance.vision/data/spot/daily/{direktori}/{nama}"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--unduh-arsip-hilang", action="store_true")
    args = parser.parse_args()
    entries = baca(PAKET / "manifest_sumber.json")
    lewati = 0
    for key, entry in entries.items():
        path = PAKET / key
        # Salinan publik tidak memuat ZIP Binance (unduh dengan --unduh-arsip-hilang) dan bukti uji API.
        dikecualikan = key.startswith(("data_binance/", "bukti/endpoint_"))
        if not path.exists() and not args.unduh_arsip_hilang and dikecualikan:
            lewati += 1
            continue
        if not path.exists() and args.unduh_arsip_hilang and key.startswith("data_binance/"):
            with urlopen(get_url(path), timeout=120) as response:
                content = response.read()
            if hashlib.sha256(content).hexdigest() != entry["sha256"]:
                raise ValueError(f"Unduhan tidak cocok dengan arsip penelitian: {key}")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        if not path.is_file():
            raise FileNotFoundError(key)
        with path.open("rb") as source:
            digest = hashlib.file_digest(source, "sha256").hexdigest()
        if digest != entry["sha256"]:
            raise ValueError(f"SHA-256 tidak cocok: {key}")
    print(f"{len(entries) - lewati} berkas sumber lolos SHA-256; "
          f"{lewati} berkas tidak tersedia di salinan ini.")

if __name__ == "__main__":
    main()

