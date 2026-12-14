"""Tahap 01 — periksa bahwa semua berkas masukan sama persis dengan yang dipakai penelitian.

Masukan : manifest_sumber.json (jalur, SHA-256, dan untuk arsip Binance juga tautan unduhnya).
Keluaran: tidak ada berkas; mencetak jumlah berkas yang cocok dan berhenti bila ada SHA-256 berbeda.
Opsi    : --unduh-arsip-hilang mengunduh ZIP Binance yang belum ada dari data.binance.vision,
          lalu memeriksanya sebelum disimpan. Tanpa opsi ini, ZIP yang belum ada hanya dilaporkan.
Skripsi : Subbab 4.3.1 dan Lampiran A.
"""
import argparse
from hashlib import file_digest
from pathlib import Path
from shutil import copyfileobj
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

from bantu_umum import PAKET, baca


def sha256_berkas(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def unduh(path, url, harapan):
    """Unduh ke berkas sementara, periksa SHA-256, baru pindahkan ke tempatnya."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, suffix=".unduhan", delete=False) as stream:
        sementara = Path(stream.name)
    try:
        with urlopen(url, timeout=120) as response, sementara.open("wb") as stream:
            copyfileobj(response, stream, length=1024 * 1024)
        if sha256_berkas(sementara) != harapan:
            raise ValueError(f"Unduhan tidak sama dengan arsip penelitian: {path.name}")
        sementara.replace(path)
    finally:
        sementara.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--unduh-arsip-hilang", action="store_true")
    args = parser.parse_args()
    daftar = baca(PAKET / "manifest_sumber.json")
    cocok, belum_diunduh = 0, []
    for jalur, item in daftar.items():
        path = PAKET / jalur
        if not path.is_file() and "url" in item:
            if not args.unduh_arsip_hilang:
                belum_diunduh.append(jalur)
                continue
            print(f"Mengunduh {path.name} …", flush=True)
            unduh(path, item["url"], item["sha256"])
        if not path.is_file():
            raise FileNotFoundError(f"Berkas masukan tidak ada: {jalur}")
        if sha256_berkas(path) != item["sha256"]:
            raise ValueError(f"SHA-256 tidak cocok: {jalur}")
        cocok += 1
    print(f"{cocok} berkas masukan cocok dengan manifest_sumber.json.")
    if belum_diunduh:
        print(f"{len(belum_diunduh)} arsip Binance belum diunduh; tahap 03–05 memakai kartu dari bukti/rujukan. "
              "Jalankan dengan --dari-arsip untuk mengunduh dan membentuk ulang kartu.")


if __name__ == "__main__":
    main()
