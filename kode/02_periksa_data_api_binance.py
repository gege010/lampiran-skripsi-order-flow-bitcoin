"""Tahap 02 — ulangi uji teknis pengambilan transaksi melalui API publik Binance (aggTrades).

Masukan : bukti/endpoint_lengkap dan bukti/endpoint_tidak_lengkap (halaman respons API yang
          disimpan saat uji), bukti/fitur_uji_teknis (fitur 15 menit hasil uji).
Keluaran: ringkasan_uji_endpoint.json (jumlah rekaman, celah ID, jumlah interval 15 menit).
Skripsi : Subbab 3.2 dan pengantar Subbab 4.3. Uji ini menjadi alasan kartu penelitian memakai
          arsip harian Binance Vision, bukan API; kartu penelitian tidak memakai jalur ini.
Catatan : bukti halaman API tidak dipublikasikan, sehingga tahap ini hanya berjalan di paket lengkap.
"""
from collections import defaultdict
from decimal import Decimal

from bantu_umum import BUKTI, HASIL, baca, sidik_json, simpan

LANGKAH_MS = 900_000      # 15 menit
HARI_MS = 86_400_000


def gabung_halaman(folder):
    """Gabungkan semua page_NNN.json, buang duplikat, lalu cocokkan dengan manifest dan trades.json."""
    manifest = baca(folder / "manifest.json")
    rows = {}
    paths = sorted(folder.glob("page_*.json"))
    if not paths:
        raise ValueError(f"Arsip halaman API kosong: {folder.name}")
    for path in paths:
        response = baca(path)
        if response["status"] != 200:
            raise ValueError(f"Respons tidak sukses: {path.name}")
        for trade in response["body"]:
            if manifest["start_ms"] <= trade["T"] < manifest["end_ms"]:
                rows[trade["a"]] = trade
    urut = sorted(rows.values(), key=lambda trade: (trade["T"], trade["a"]))
    celah = sum(b["a"] != a["a"] + 1 for a, b in zip(urut, urut[1:]))
    if (sidik_json(urut), len(urut), celah) != (
        manifest["data_sha256"], manifest["rows"], manifest["aggregate_id_gaps"]
    ) or urut != baca(folder / "trades.json"):
        raise ValueError(f"Hasil gabungan halaman tidak cocok: {folder.name}")
    return manifest, urut


def fitur_15_menit(rows, start_ms, end_ms):
    """Fitur 15 menit dan sampel 4+1 interval seperti pada uji teknis 4 November 2026."""
    if start_ms % HARI_MS or end_ms % LANGKAH_MS:
        raise ValueError("Rentang harus mulai pukul 00.00 UTC dan berakhir pada batas 15 menit.")
    ids = [r["a"] for r in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplikasi ID transaksi.")
    ordered = sorted(rows, key=lambda r: (r["T"], r["a"]))
    if any(b["a"] != a["a"] + 1 for a, b in zip(ordered, ordered[1:])):
        raise ValueError("Celah ID transaksi.")
    buckets = defaultdict(list)
    for r in ordered:
        if type(r["m"]) is not bool:
            raise ValueError("m wajib boolean.")
        if Decimal(r["p"]) <= 0 or Decimal(r["q"]) <= 0:
            raise ValueError("Harga/volume tidak valid.")
        if not start_ms <= r["T"] < end_ms:
            raise ValueError("Transaksi di luar rentang.")
        buckets[r["T"] // LANGKAH_MS * LANGKAH_MS].append(r)
    bars = []
    cvd = Decimal(0)
    for t in range(start_ms, end_ms, LANGKAH_MS):
        if t % HARI_MS == 0:
            cvd = Decimal(0)
        b = buckets[t]
        if not b:
            raise ValueError("Interval kosong: tidak diimputasi sebagai pasar netral.")
        buy = sum((Decimal(r["q"]) for r in b if not r["m"]), Decimal(0))
        sell = sum((Decimal(r["q"]) for r in b if r["m"]), Decimal(0))
        delta = buy - sell
        cvd += delta
        prices = [Decimal(r["p"]) for r in b]
        bars.append({"start_ms": t, "end_ms": t + LANGKAH_MS, "open": str(prices[0]), "high": str(max(prices)),
                     "low": str(min(prices)), "close": str(prices[-1]), "buy_volume_btc": str(buy),
                     "sell_volume_btc": str(sell), "delta_btc": str(delta), "cvd_btc": str(cvd),
                     "price_change_pct": str((prices[-1] / prices[0] - 1) * 100), "aggregate_trades": len(b)})
    samples = []
    for i in range(4, len(bars)):
        context = bars[i - 4:i]
        if context[0]["start_ms"] // HARI_MS != bars[i]["start_ms"] // HARI_MS:
            continue
        samples.append({"sample_id": f"BTCUSDT_{bars[i]['start_ms']}", "split": "technical_only",
                        "context_start_ms": context[0]["start_ms"], "target_end_ms": bars[i]["end_ms"],
                        "context": context, "target": bars[i]})
    return bars, samples


def main():
    folder_lengkap = BUKTI / "endpoint_lengkap"
    if not folder_lengkap.is_dir():
        print("Bukti halaman API Binance tidak tersedia di salinan ini; tahap 02 dilewati.")
        return
    lengkap, transaksi = gabung_halaman(folder_lengkap)
    parsial, _ = gabung_halaman(BUKTI / "endpoint_tidak_lengkap")
    if not lengkap["complete"] or parsial["complete"] or lengkap["aggregate_id_gaps"]:
        raise ValueError("Status kelengkapan arsip API tidak sesuai.")
    bars, samples = fitur_15_menit(transaksi, lengkap["start_ms"], lengkap["end_ms"])
    ref = BUKTI / "fitur_uji_teknis"
    if bars != baca(ref / "bars.json") or samples != baca(ref / "samples.json"):
        raise ValueError("Fitur uji teknis berbeda dari arsip.")
    simpan(HASIL / "ringkasan_uji_endpoint.json", {
        "lengkap": lengkap["rows"], "parsial": parsial["rows"],
        "celah_id_agregat": lengkap["aggregate_id_gaps"], "interval_15_menit": len(bars),
        "kartu_uji_teknis": len(samples)})
    print(f"API Binance: {lengkap['rows']} rekaman lengkap, {len(bars)} interval, {len(samples)} sampel.")


if __name__ == "__main__":
    main()
