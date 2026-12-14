"""Pustaka bantu yang dipakai semua tahap: letak folder, baca/simpan JSON, dan pencocokan dengan arsip.

Folder keluaran setiap tahap ditentukan oleh variabel lingkungan SKRIPSI_HASIL, yang diisi oleh
jalankan_alur_penelitian.py. Bila sebuah tahap dijalankan sendiri, keluarannya masuk ke
hasil_pengujian/manual.
"""
from hashlib import sha256
import json
import os
from pathlib import Path

PAKET = Path(__file__).resolve().parents[1]
DATA = PAKET / "data_binance"
LEMBAR_KERJA = PAKET / "lembar_kerja"
BUKTI = PAKET / "bukti"
RUJUKAN = BUKTI / "rujukan"
RUN_ASLI = BUKTI / "pengujian_model"
LABELS = ("akumulasi", "distribusi", "netral")

KELUARAN = (PAKET / "hasil_pengujian").resolve()
HASIL = Path(os.environ.get("SKRIPSI_HASIL", KELUARAN / "manual")).resolve()
if HASIL == KELUARAN or not HASIL.is_relative_to(KELUARAN):
    raise ValueError("Folder keluaran harus berada di dalam hasil_pengujian.")
HASIL.mkdir(parents=True, exist_ok=True)


def baca(path, **opsi):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"), **opsi)


def simpan(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sidik_json(data):
    """SHA-256 dari bentuk kanonis JSON (kunci terurut, tanpa spasi)."""
    kanonis = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return sha256(kanonis.encode("utf-8")).hexdigest()


def cocok_json(nama):
    """Hentikan alur bila isi HASIL/nama berbeda dari hasil penelitian yang diarsipkan."""
    harapan = baca(RUJUKAN / "sha256_keluaran.json")[nama]
    if sidik_json(baca(HASIL / nama)) != harapan:
        raise ValueError(f"Keluaran {nama} berbeda dari arsip penelitian.")
    print(f"Cocok dengan arsip: {nama}")
