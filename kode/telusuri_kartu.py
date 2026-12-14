"""Telusuri satu kartu dari data sampai jawaban model, hanya dari berkas di bukti/ (tanpa menjalankan alur).

Contoh   : python kode/telusuri_kartu.py U02
Menampilkan: waktu dan strata kartu, ringkasan harga dan delta, suara tiga praktisi dan label
           mayoritas, hasil aturan tertulis Tabel 4.5, peran kartu (contoh berlabel atau target), dan
           untuk kartu target: nomor berkas respons, isi jawaban model, label yang terbaca, dan benar/salah
           untuk zero-shot dan five-shot.
"""
from collections import Counter
import csv
import importlib
import sys

from bantu_umum import LABELS, RUJUKAN, RUN_ASLI, baca

aturan = importlib.import_module("12_analisis_tambahan").aturan


def angka(x, des=2):
    """Format Indonesia: titik ribuan, koma desimal."""
    return f"{x:,.{des}f}".translate(str.maketrans(",.", ".,"))


def baca_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Pemakaian: python kode/telusuri_kartu.py U02")
    kode = sys.argv[1].upper()
    kartu = {k["id"]: k for k in baca(RUJUKAN / "fitur_30_kartu_anotasi.json")}
    if kode not in kartu:
        raise SystemExit(f"{kode} tidak ada; pilih U01–U30.")
    k = kartu[kode]
    asal = next(c for c in baca(RUJUKAN / "manifest_30_kartu.json")["cases"] if c["id"] == kode)
    konteks, target = k["minute"][:60], k["minute"][60:]
    print(f"Kartu {kode} · {k['time']}")
    print(f"  Asal: kandidat {asal['source_id']} pada {asal['date']}, strata {asal['stratum']} "
          f"(menurut |total delta| target; tahap 04–05)")
    print(f"  Konteks 60 menit: rentang {angka(min(b['low'] for b in konteks))}–{angka(max(b['high'] for b in konteks))} USDT")
    print(f"  Target 15 menit : buka {angka(target[0]['open'])}, tutup {angka(target[-1]['close'])} USDT, "
          f"total delta {'+' if sum(b['delta'] for b in target) > 0 else ''}{angka(sum(b['delta'] for b in target), 4)} BTC")

    suara = next(r for r in baca_csv(RUJUKAN / "jumlah_suara_per_kartu.csv") if r["ID"] == kode)
    hitung = Counter({label: int(suara[label]) for label in LABELS})
    mayoritas, n = hitung.most_common(1)[0]
    print(f"\nSuara praktisi (tahap 07): " + ", ".join(f"{label} {hitung[label]}" for label in LABELS))
    print(f"  Label rujukan = {mayoritas} ({n} dari 3{', suara bulat' if n == 3 else ''})")
    print(f"  Aturan tertulis Tabel 4.5 diterapkan mekanis (tahap 12): {aturan(k)}")

    protokol = baca(RUN_ASLI / "permintaan_dan_label_rujukan.json")
    if kode in protokol["examples"]:
        print(f"\nPeran: contoh berlabel five-shot (label {protokol['examples'][kode]}); tidak diuji sebagai target.")
        return
    print("\nPeran: kartu target. Jawaban model 24 November 2026 (tahap 10):")
    for baris in baca_csv(RUN_ASLI / "daftar_respons.csv"):
        if baris["ID"] != kode:
            continue
        permintaan = protokol["requests"][int(baris["nomor"]) - 1]
        pesan = permintaan["payload"]["messages"]
        print(f"  {baris['strategi']}-shot · permintaan ke-{baris['nomor']} ({len(pesan)} pesan) · "
              f"respons/{baris['berkas_respons']}")
        print(f"    isi jawaban : {baris['isi_jawaban']!r}")
        print(f"    label dibaca: apa adanya = {baris['label_dibaca_apa_adanya']}, "
              f"setelah normalisasi = {baris['label_setelah_normalisasi']}")
        print(f"    hasil       : {'BENAR' if baris['benar'] == '1' else 'SALAH'} (rujukan {baris['label_rujukan']})")


if __name__ == "__main__":
    main()
