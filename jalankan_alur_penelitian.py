"""Ulangi penghitungan hasil skripsi dengan masukan dan respons arsip."""

import argparse
from datetime import datetime, timezone
import os
from pathlib import Path
from shutil import copyfile
import subprocess
import sys

PAKET = Path(__file__).resolve().parent
KODE = PAKET / "01_kode"
FITUR = "fitur_30_kartu_anotasi.json"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dari-arsip", action="store_true",
                        help="Olah arsip transaksi, unduh arsip Binance yang belum tersedia.")
    parser.add_argument("--grafik", action="store_true", help="Buat Gambar 5.1 dengan Matplotlib.")
    args = parser.parse_args()
    folder = PAKET / "hasil_pengujian" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    folder.mkdir(parents=True)
    env = dict(os.environ, SKRIPSI_HASIL=str(folder), PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1")

    pemeriksaan = ["01_periksa_dan_ambil_arsip.py"]
    if args.dari_arsip:
        pemeriksaan.append("--unduh-arsip-hilang")
    steps = [pemeriksaan]
    if args.dari_arsip:
        steps += [[name] for name in (
            "03_bentuk_kartu_latihan.py", "04_bentuk_fitur_dan_kandidat.py", "05_pilih_30_kartu_anotasi.py",
        )]
    else:
        copyfile(PAKET / "05_bukti" / "rujukan" / FITUR, folder / FITUR)
    steps += [[name] for name in (
        "07_rekap_label_praktisi.py", "08_susun_prompt_berpasangan.py", "10_evaluasi_respons_tersimpan.py",
        "12_analisis_tambahan.py",
    )]
    if args.grafik:
        steps.append(["11_buat_grafik_recall.py"])
    for name, *options in steps:
        print(f"\n{name}", flush=True)
        subprocess.run([sys.executable, str(KODE / name), *options], env=env, check=True)
    print(f"\nKeluaran tersimpan pada {folder.relative_to(PAKET)}.")


if __name__ == "__main__":
    main()
