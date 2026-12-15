"""Tahap 05 — pilih 10 kartu per strata, urutkan menurut waktu, dan beri ID U01–U30.

Asal    : skrip yang dijalankan saat penelitian (bukti/kode_asli/compact.py); hanya lokasi berkas dan
          pencocokan keluaran dengan arsip yang disesuaikan.
Masukan : fitur_217_jendela.json dan manifest_217_jendela.json dari tahap 04.
Keluaran: manifest_30_kartu.json dan fitur_30_kartu_anotasi.json (30 kartu U01–U30), serta
          fitur_60_jendela_antara.json (30 jendela pilot P ditambah 30 kartu U; dipakai tahap 06a
          untuk menggambar grafik lembar kerja). Semua dicocokkan dengan arsip.
Skripsi : Subbab 4.3.3, Gambar 4.3–4.4, Tabel 4.3.
"""
from bantu_umum import HASIL, cocok_json
import json
import random
from pathlib import Path
root = HASIL
manifest=json.loads((root/"manifest_217_jendela.json").read_text(encoding="utf-8"))
data=json.loads((HASIL / "fitur_217_jendela.json").read_text(encoding="utf-8"))
by_id={c["id"]:c for c in data}
rng=random.Random(20261113)
chosen=[]
for tier in (1,2,3):
    pool=[c for c in manifest["cases"] if c["id"].startswith("U") and c["stratum"]==tier]
    chosen.extend(rng.sample(pool,10))
chosen.sort(key=lambda c:(c["date"],c["target_start_minute"]))
pilot=[c for c in manifest["cases"] if c["id"].startswith("P")]
output=[by_id[c["id"]] for c in pilot]
mapping=[]
for n,c in enumerate(chosen,1):
    new=f"U{n:02}"
    mapping.append(dict(c,id=new,source_id=c["id"]))
    output.append(dict(by_id[c["id"]],id=new))
assert len(output)==60 and len({c["id"] for c in output})==60
for a,b in zip(pilot+mapping,(pilot+mapping)[1:]):
    assert a["date"]!=b["date"] or a["end_exclusive_minute"]<=b["context_start_minute"]
(root/"manifest_30_kartu.json").write_text(json.dumps(dict(parent="Manifest_Sampel.json",seed=20261113,cases=pilot+mapping),indent=2),encoding="utf-8")
(HASIL / "fitur_60_jendela_antara.json").write_text(json.dumps(output,ensure_ascii=False),encoding="utf-8")
cocok_json("manifest_30_kartu.json")
cocok_json("fitur_60_jendela_antara.json")
(HASIL/"fitur_30_kartu_anotasi.json").write_text(json.dumps([case for case in output if case["id"].startswith("U")],ensure_ascii=False),encoding="utf-8")
cocok_json("fitur_30_kartu_anotasi.json")
