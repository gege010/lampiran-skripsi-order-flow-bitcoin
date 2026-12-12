"""Tahap 07 — label mayoritas dan Fleiss' Kappa dari jumlah suara tiga praktisi per kartu.

Masukan : 05_bukti/rujukan/jumlah_suara_per_kartu.csv.
Keluaran: ringkasan_anotasi.json dan tabel_5_1_fleiss_kappa.csv (Kappa 761/881 ≈ 0,864).
Skripsi : Subbab 4.4.4–4.4.5, Algoritme 4.1, Tabel 5.1, Tabel B.1.
"""

from collections import Counter
import csv
from fractions import Fraction

from lokasi import HASIL, LABELS, RUJUKAN, baca, cocok_json, simpan


def main():
    with (RUJUKAN / "jumlah_suara_per_kartu.csv").open(encoding="utf-8", newline="") as stream:
        source = list(csv.DictReader(stream))
    ids = [card["id"] for card in baca(HASIL / "fitur_30_kartu_anotasi.json")]
    if ids != [row["ID"] for row in source] or len(ids) != 30 or len(set(ids)) != 30:
        raise ValueError("ID rekap dan fitur 30 kartu berbeda.")

    marginals = Counter()
    majorities = Counter()
    observed = Fraction(0)
    cards = []
    for row in source:
        votes = Counter({label: int(row[label]) for label in LABELS})
        label, count = votes.most_common(1)[0]
        if min(votes.values()) < 0 or sum(votes.values()) != 3 or count < 2:
            raise ValueError(f"Jumlah suara atau mayoritas tidak sah pada {row['ID']}.")
        observed += Fraction(sum(n * (n - 1) for n in votes.values()), 6)
        marginals.update(votes)
        majorities[label.capitalize()] += 1
        cards.append((row["ID"], *(votes[label] for label in LABELS), label, int(count == 3)))

    total = sum(marginals.values())
    observed /= len(cards)
    expected = sum(Fraction(n, total) ** 2 for n in marginals.values())
    kappa = (observed - expected) / (1 - expected)
    with (HASIL / "rekap_anotasi_30_kartu.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("ID", *LABELS, "label_mayoritas", "suara_bulat"))
        writer.writerows(cards)
    simpan(HASIL / "ringkasan_anotasi.json", {
        "kartu": len(cards), "suara": total, "bulat": sum(row[-1] for row in cards),
        "kelas_mayoritas": majorities, "fleiss_kappa": float(kappa), "pecahan": str(kappa),
    })
    cocok_json("ringkasan_anotasi.json")
    with (HASIL / "tabel_5_1_fleiss_kappa.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("ukuran", "nilai"))
        writer.writerows((
            ("jumlah_kartu", len(cards)), ("jumlah_penilai", 3), ("jumlah_suara", total),
            ("kesepakatan_teramati", float(observed)), ("kesepakatan_harapan", float(expected)),
            ("fleiss_kappa", float(kappa)),
        ))
    print(f"Fleiss' Kappa = {kappa} ({float(kappa):.3f}).")


if __name__ == "__main__":
    main()
