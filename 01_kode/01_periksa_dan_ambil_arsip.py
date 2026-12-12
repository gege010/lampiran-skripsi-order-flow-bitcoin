"""Tahap 01 — periksa keutuhan berkas lampiran; dengan --dari-arsip, unduh dan periksa arsip Binance.

Masukan : 02_data/arsip_binance.json (tautan resmi dan SHA-256), berkas di 05_bukti.
Keluaran: tidak ada berkas; berhenti bila ada SHA-256 yang berbeda.
Skripsi : Subbab 4.3.1 dan Lampiran A.
"""

import argparse
from hashlib import file_digest
from pathlib import Path
from shutil import copyfileobj
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

from lokasi import DATA, PAKET, baca


def periksa(path, expected):
    with path.open("rb") as stream:
        actual = file_digest(stream, "sha256").hexdigest()
    if actual != expected:
        raise ValueError(f"SHA-256 berbeda: {path.name}")


def unduh(path, url, expected):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, suffix=".unduhan", delete=False) as stream:
        temporary = Path(stream.name)
    try:
        with urlopen(url, timeout=120) as response, temporary.open("wb") as stream:
            copyfileobj(response, stream, length=1024 * 1024)
        periksa(temporary, expected)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--unduh-arsip-hilang", action="store_true")
    args = parser.parse_args()
    sources = baca(PAKET / "manifest_sumber.json")
    for name, expected in sources.items():
        periksa(PAKET / name, expected)
    print(f"{len(sources)} berkas masukan publik cocok dengan manifest.")
    if args.unduh_arsip_hilang:
        archives = baca(DATA / "arsip_binance.json")
        for name, item in archives.items():
            archive = PAKET / name
            if not archive.is_file():
                unduh(archive, item["url"], item["sha256"])
            else:
                periksa(archive, item["sha256"])
        print(f"{len(archives)} arsip Binance lolos SHA-256.")


if __name__ == "__main__":
    main()
