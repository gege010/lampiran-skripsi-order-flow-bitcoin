"""Jalur paket dan pemeriksaan isi JSON terhadap hasil historis."""

from hashlib import sha256
import json
import os
from pathlib import Path

PAKET = Path(__file__).resolve().parents[1]
DATA = PAKET / "02_data"
BUKTI = PAKET / "05_bukti"
RUJUKAN = BUKTI / "rujukan"
RUN_ASLI = BUKTI / "pengujian_model"
LABELS = ("akumulasi", "distribusi", "netral")
HASIL = Path(os.environ.get("SKRIPSI_HASIL", PAKET / "hasil_pengujian" / "manual")).resolve()


def baca(path, **opsi):
    return json.loads(path.read_text(encoding="utf-8-sig"), **opsi)


def simpan(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def cocok_json(nama):
    canonical = json.dumps(
        baca(HASIL / nama), ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    actual = sha256(canonical.encode("utf-8")).hexdigest()
    expected = baca(RUJUKAN / "sha256_keluaran.json")[nama]
    if actual != expected:
        raise ValueError(f"Keluaran {nama} berbeda dari bukti penelitian.")
    print(f"Cocok dengan arsip: {nama}.")
