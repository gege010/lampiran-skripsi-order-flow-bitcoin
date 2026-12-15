"""Tahap 10 — analisis tambahan Bab 4–5 tanpa pemanggilan API.

Asal    : skrip yang dipakai sejak analisis tambahan Revisi 47 (10 Desember 2026) untuk angka Gambar 4.4,
          interval Wilson, Tabel 5.8, dan McNemar pembacaan langsung; hanya lokasi berkas yang disesuaikan.
Masukan : keluaran tahap 05, 07, dan 09 di folder hasil yang sama; arsip harian 20–29 Oktober 2026
          untuk bagian strata (dilewati bila arsip tidak ada).
Keluaran: analisis_tambahan.json (interval Wilson, biaya per klasifikasi benar, McNemar pembacaan
          langsung), tabel_5_8_aturan_tertulis.csv dan aturan_tertulis_per_kartu.json (kriteria
          Tabel 4.5 diterapkan mekanis), strata_190_jendela.json (Gambar 4.4).
Skripsi : Subbab 4.3.3, Gambar 4.4, Subbab 5.1–5.2, Tabel 5.8.
"""
from bantu_umum import DATA, HASIL, baca, simpan
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
from math import comb, sqrt
import csv
import hashlib
import io
import zipfile

CONTOH = ("U01", "U05", "U06", "U07", "U09")
Z95 = 1.959963984540054


def wilson(benar, n, z=Z95):
    """Interval skor Wilson (1927) untuk proporsi benar/n."""
    p = benar / n
    pusat = (p + z * z / (2 * n)) / (1 + z * z / n)
    lebar = z / (1 + z * z / n) * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return pusat - lebar, pusat + lebar


def aturan(kartu, ketat=True):
    """Kriteria Tabel 4.5 diterapkan apa adanya pada 60 baris konteks dan 15 baris target.
    Mode ketat mensyaratkan arah delta pada jalur kedua akumulasi/distribusi (Tabel 4.5);
    mode longgar mengikuti instruksi sistem yang tidak mensyaratkannya."""
    m = kartu["minute"]
    konteks, target = m[:60], m[60:]
    atas = max(x["high"] for x in konteks)
    bawah = min(x["low"] for x in konteks)
    buka, tutup = target[0]["open"], target[-1]["close"]
    delta = sum(x["delta"] for x in target)
    sentuh_atas = max(x["high"] for x in target) >= atas
    sentuh_bawah = min(x["low"] for x in target) <= bawah
    dalam = bawah <= tutup <= atas
    lima_atas = max(x["high"] for x in target[:5])
    lima_bawah = min(x["low"] for x in target[:5])
    if sentuh_atas and sentuh_bawah:
        return "tidak memenuhi"
    kelas = set()
    if tutup > atas and delta > 0:
        kelas.add("akumulasi")
    if sentuh_bawah and dalam and tutup > buka and (delta < 0 or not ketat):
        kelas.add("akumulasi")
    if tutup < bawah and delta < 0:
        kelas.add("distribusi")
    if sentuh_atas and dalam and tutup < buka and (delta > 0 or not ketat):
        kelas.add("distribusi")
    if not sentuh_atas and not sentuh_bawah and lima_bawah <= tutup <= lima_atas:
        kelas.add("netral")
    return kelas.pop() if len(kelas) == 1 else ("tidak memenuhi" if not kelas else "/".join(sorted(kelas)))


def mcnemar(b, c):
    n = b + c
    return min(Fraction(1), 2 * sum(Fraction(comb(n, j), 2 ** n) for j in range(min(b, c) + 1)))


def strata_190():
    """Total delta target 190 jendela (19 per hari, 20-29 Okt 2026) dihitung langsung dari
    aggTrades, lalu dibagi tiga strata 63/63/64 seperti skrip 04."""
    satuan = 100_000_000
    jendela = []
    for hari in range(20, 30):
        tanggal = f"2026-10-{hari:02}"
        arsip = DATA / "arsip_harian" / f"BTCUSDT-aggTrades-{tanggal}.zip"
        if not arsip.exists():
            return None
        acuan = (arsip.parent / (arsip.name + ".CHECKSUM")).read_text().split()[0].lower()
        if hashlib.sha256(arsip.read_bytes()).hexdigest() != acuan:
            raise ValueError(f"SHA-256 {arsip.name} tidak sesuai.")
        delta = [0] * 1440
        with zipfile.ZipFile(arsip) as z, z.open(arsip.with_suffix(".csv").name) as mentah:
            awal = None
            for baris in csv.reader(io.TextIOWrapper(mentah)):
                _, _, qty, _, _, ts, maker, *_ = baris
                menit = int(ts) // 60_000_000
                awal = menit - menit % 1440 if awal is None else awal
                utuh, pecahan = qty.split(".")
                v = int(utuh) * satuan + int(pecahan.ljust(8, "0"))
                delta[menit - awal] += -v if maker == "True" else v
        for i in range(60, 1426, 75):
            jendela.append((abs(sum(delta[i:i + 15])), tanggal, i))
    jendela.sort()
    hasil = []
    for k, (v, tanggal, i) in enumerate(jendela):
        hasil.append(dict(peringkat=k + 1, tanggal=tanggal, menit_awal_target=i,
                          abs_total_delta_btc=str(Decimal(v) / satuan), strata=1 + (k >= 63) + (k >= 126)))
    return hasil


def main():
    kartu = baca(HASIL / "fitur_30_kartu_anotasi.json")
    with (HASIL / "rekap_anotasi_30_kartu.csv").open(encoding="utf-8", newline="") as f:
        # Paket lokal memakai kolom "Kandidat label mayoritas"; lampiran publik memakai "label_mayoritas".
        mayoritas = {r["ID"]: (r.get("Kandidat label mayoritas") or r["label_mayoritas"]).lower()
                     for r in csv.DictReader(f)}
    normal = {(r["id"], r["strategy"]): r["label_normalized"] for r in baca(HASIL / "hasil_parser_normalisasi.json")}
    langsung = {(r["id"], r["strategy"]): r["prediction"] for r in baca(HASIL / "hasil_parser_ketat.json")}
    ringkasan = baca(HASIL / "ringkasan_pengujian.json")["kinerja"]
    target = [c["id"] for c in kartu if c["id"] not in CONTOH]
    assert len(kartu) == 30 and len(target) == 25

    keluaran = {"interval_wilson_95": {}, "biaya_per_klasifikasi_benar_usd": {}}
    for s in ("zero", "five"):
        benar = sum(normal[i, s] == mayoritas[i] for i in target)
        assert benar == ringkasan[s]["benar"]
        lo, hi = wilson(benar, len(target))
        keluaran["interval_wilson_95"][s] = {"benar": benar, "n": len(target), "bawah": round(lo, 4), "atas": round(hi, 4)}
        biaya = Decimal(ringkasan[s]["estimasi_biaya_usd"])
        keluaran["biaya_per_klasifikasi_benar_usd"][s] = str((biaya / benar).quantize(Decimal("0.00000001"), ROUND_HALF_UP))

    ok = {k: v == mayoritas[k[0]] for k, v in langsung.items()}
    b = sum(ok[i, "zero"] and not ok[i, "five"] for i in target)
    c = sum(not ok[i, "zero"] and ok[i, "five"] for i in target)
    p = mcnemar(b, c)
    keluaran["mcnemar_pembacaan_langsung"] = {
        "benar_zero": sum(ok[i, "zero"] for i in target), "benar_five": sum(ok[i, "five"] for i in target),
        "b": b, "c": c, "nilai_p": float(p), "pecahan": f"{p.numerator}/{p.denominator}"}

    baris_tabel = []
    for mode, nama in ((True, "ketat"), (False, "longgar")):
        hasil = {k["id"]: aturan(k, mode) for k in kartu}
        ringkas = {
            "mayoritas_sesuai_aturan": sum(hasil[i] == mayoritas[i] for i in hasil),
            "kartu_tanpa_kelas": sum(v == "tidak memenuhi" for v in hasil.values()),
            "contoh_sesuai_aturan": sum(hasil[i] == mayoritas[i] for i in CONTOH),
            "zero_sesuai_aturan": sum(normal[i, "zero"] == hasil[i] for i in target),
            "five_sesuai_aturan": sum(normal[i, "five"] == hasil[i] for i in target),
            "sebaran_hasil_aturan": dict(Counter(hasil.values())),
        }
        keluaran[f"aturan_tertulis_{nama}"] = ringkas
        if mode:
            baris_tabel = [("Label mayoritas sesuai dengan aturan tertulis", f"{ringkas['mayoritas_sesuai_aturan']} dari 30 kartu"),
                           ("Kartu yang tidak memenuhi kriteria satu kelas pun", f"{ringkas['kartu_tanpa_kelas']} dari 30 kartu"),
                           ("Contoh berlabel yang memenuhi aturan untuk labelnya", f"{ringkas['contoh_sesuai_aturan']} dari 5 kartu"),
                           ("Prediksi zero-shot yang sesuai dengan hasil aturan", f"{ringkas['zero_sesuai_aturan']} dari 25 target"),
                           ("Prediksi five-shot yang sesuai dengan hasil aturan", f"{ringkas['five_sesuai_aturan']} dari 25 target")]
            simpan(HASIL / "aturan_tertulis_per_kartu.json",
                   [{"id": i, "label_mayoritas": mayoritas[i], "hasil_aturan": hasil[i],
                     "zero": normal.get((i, "zero")), "five": normal.get((i, "five"))} for i in sorted(hasil)])
    with (HASIL / "tabel_5_8_aturan_tertulis.csv").open("w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows([("Ukuran", "Hasil"), *baris_tabel])

    strata = strata_190()
    if strata is None:
        print("Arsip harian 20-29 Oktober tidak tersedia; strata 190 jendela dilewati.")
    else:
        dipilih = {(c["date"], c["target_start_minute"]) for c in baca(HASIL / "manifest_30_kartu.json")["cases"] if c["id"].startswith("U")}
        for r in strata:
            r["kartu_terpilih"] = (r["tanggal"], r["menit_awal_target"]) in dipilih
        per_strata = Counter(r["strata"] for r in strata if r["kartu_terpilih"])
        assert len(strata) == 190 and per_strata == Counter({1: 10, 2: 10, 3: 10})
        batas = {s: (min(Decimal(r["abs_total_delta_btc"]) for r in strata if r["strata"] == s),
                     max(Decimal(r["abs_total_delta_btc"]) for r in strata if r["strata"] == s)) for s in (1, 2, 3)}
        keluaran["strata_190_jendela"] = {str(s): {"jumlah": sum(r["strata"] == s for r in strata),
                                                   "terpilih": per_strata[s], "min_btc": str(lo), "maks_btc": str(hi)}
                                          for s, (lo, hi) in batas.items()}
        simpan(HASIL / "strata_190_jendela.json", strata)

    simpan(HASIL / "analisis_tambahan.json", keluaran)
    w = keluaran["interval_wilson_95"]
    t = keluaran["aturan_tertulis_ketat"]
    m = keluaran["mcnemar_pembacaan_langsung"]
    # Pemeriksaan terhadap angka yang tertulis pada naskah (Revisi 45 dan seterusnya).
    assert [round(w[s][k], 2) for s in ("zero", "five") for k in ("bawah", "atas")] == [0.41, 0.77, 0.52, 0.86]
    assert (t["mayoritas_sesuai_aturan"], t["kartu_tanpa_kelas"], t["contoh_sesuai_aturan"],
            t["zero_sesuai_aturan"], t["five_sesuai_aturan"]) == (7, 17, 0, 9, 7)
    assert (m["b"], m["c"], m["pecahan"]) == (1, 16, "9/32768")
    print("Interval Wilson 95%:", {s: (round(w[s]["bawah"], 2), round(w[s]["atas"], 2)) for s in w})
    print("Biaya per klasifikasi benar (USD):", keluaran["biaya_per_klasifikasi_benar_usd"])
    print("Tabel 5.8 (aturan ketat):", [v for _, v in baris_tabel])
    print("McNemar pembacaan langsung: b =", m["b"], "c =", m["c"], "p =", m["pecahan"])
    print("Analisis tambahan selesai dan cocok dengan angka naskah.")


if __name__ == "__main__":
    main()
