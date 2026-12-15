"""Tahap 02 — ulangi uji teknis pengambilan data melalui API publik Binance.

Asal    : pemeriksaan paket;
          versi paket yang dipakai 5–12 Desember 2026 untuk menghitung ulang angka naskah
          (arsip kerja penulis), sebelum penataan 14 Desember 2026.
          Fungsi features berasal dari pustaka flowlab (kini bantu_eksperimen.py) yang dipakai pada uji teknis.
Masukan : bukti/endpoint_lengkap, bukti/endpoint_tidak_lengkap (halaman respons tersimpan),
          bukti/fitur_uji_teknis.
Keluaran: ringkasan_uji_endpoint.json (jumlah rekaman, celah ID, perbandingan lima interval 15 menit).
Skripsi : Subbab 3.2 dan pengantar Subbab 4.3. Kartu penelitian tidak memakai jalur ini.
"""
from bantu_umum import BUKTI, HASIL, baca, simpan
from bantu_eksperimen import digest, features

def rekonstruksi(folder):
    manifest = baca(folder / "manifest.json")
    rows = {}
    paths = sorted(folder.glob("page_*.json"))
    if not paths:
        raise ValueError(f"Arsip halaman endpoint kosong: {folder.name}")
    for path in paths:
        response = baca(path)
        if response["status"] != 200:
            raise ValueError(f"Respons tidak sukses: {path.name}")
        for trade in response["body"]:
            if manifest["start_ms"] <= trade["T"] < manifest["end_ms"]:
                rows[trade["a"]] = trade
    sorted_rows = sorted(rows.values(), key=lambda trade: (trade["T"], trade["a"]))
    gaps = sum(b["a"] != a["a"] + 1 for a, b in zip(sorted_rows, sorted_rows[1:]))
    if (digest(sorted_rows), len(sorted_rows), gaps) != (
        manifest["data_sha256"], manifest["rows"], manifest["aggregate_id_gaps"]
    ) or sorted_rows != baca(folder / "trades.json"):
        raise ValueError(f"Hasil gabungan halaman tidak cocok: {folder.name}")
    return manifest, sorted_rows

def main():
    lengkap, transaksi = rekonstruksi(BUKTI / "endpoint_lengkap")
    parsial, _ = rekonstruksi(BUKTI / "endpoint_tidak_lengkap")
    if not lengkap["complete"] or parsial["complete"] or lengkap["aggregate_id_gaps"]:
        raise ValueError("Status kelengkapan arsip endpoint tidak sesuai.")
    bars, samples = features(transaksi, lengkap["start_ms"], lengkap["end_ms"])
    ref = BUKTI / "fitur_uji_teknis"
    if bars != baca(ref / "bars.json") or samples != baca(ref / "samples.json"):
        raise ValueError("Fitur uji teknis berbeda dari arsip.")
    simpan(HASIL / "ringkasan_uji_endpoint.json", {
        "lengkap": lengkap["rows"], "parsial": parsial["rows"],
        "celah_id_agregat": lengkap["aggregate_id_gaps"], "interval_15_menit": len(bars),
        "kartu_uji_teknis": len(samples)})
    print(f"Endpoint: {lengkap['rows']} rekaman lengkap, {len(bars)} interval, {len(samples)} sampel.")

if __name__ == "__main__":
    main()

