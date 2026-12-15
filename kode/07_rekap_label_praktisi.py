"""Tahap 07 — rekap jawaban tiga praktisi, label mayoritas, dan Fleiss' Kappa.

Asal    : skrip penghitungan Kappa 24 November 2026 tidak tersimpan;
          ini versi paket yang dipakai 5–12 Desember 2026 untuk menghitung ulang angka naskah
          (arsip kerja penulis), sebelum penataan 14 Desember 2026.
          Baris Kappa hanya dipecah agar sama dengan Algoritme 4.1.
Masukan : lembar_kerja/jawaban_A04/A05/A07.xlsx dan fitur_30_kartu_anotasi.json.
Keluaran: rekap_anotasi_30_kartu.csv (suara per kelas dan label mayoritas) dan ringkasan_anotasi.json
          (Kappa 761/881 ≈ 0,864).
Skripsi : Subbab 4.4.4–4.4.5, Algoritme 4.1, Subbab 5.1.2, Tabel B.1.
"""
import csv
from collections import Counter
from fractions import Fraction
from bantu_umum import PAKET, RUJUKAN, HASIL, baca, simpan
from bantu_baca_xlsx import read_book

PRAKTISI={"A04":"Jordan","A05":"Gambit","A07":"Se7en"}

def main():
    layout=baca(HASIL/"fitur_30_kartu_anotasi.json")
    ids=[d["id"] for d in layout]
    book={}
    for kode,nama in PRAKTISI.items():
        path=PAKET/"lembar_kerja"/f"jawaban_{kode}.xlsx"
        annotation = next(s for s in read_book(path) if s["sheet"]=="Anotasi")
        book[nama]={ref:val for row in annotation["rows"] for ref,val in row["cells"].items()}
    rows=[]
    per_kartu=[]
    for i,id_kartu in enumerate(ids):
        row={"ID":id_kartu}
        for nama, cells in book.items():
            if cells[f"A{4+26*i}"].split(" · ")[0]!=id_kartu:
                raise ValueError(f"Urutan ID tidak sesuai: {nama}, {id_kartu}")
            vote=cells[f"A{28+26*i}"].strip().capitalize()
            if vote not in ("Akumulasi","Distribusi","Netral"):
                raise ValueError(f"Kategori tidak cocok dengan rekap penelitian: {id_kartu}")
            row[nama]=vote
            row[f"Alasan {nama}"]=" ".join(cells[f"C{28+26*i}"].split())
        votes=Counter(row[n] for n in book)
        label,agreement=votes.most_common(1)[0]
        if agreement<2:
            raise ValueError(f"Mayoritas tidak tersedia: {id_kartu}")
        row["Kandidat label mayoritas"]=label
        per_kartu.append(votes)
        rows.append(row)
    reference=RUJUKAN/"rekap_anotasi_30_kartu.csv"
    with reference.open(encoding="utf-8-sig",newline="") as stream:
        table=csv.DictReader(stream)
        fields=table.fieldnames
        expected=[{key:" ".join(val.split()) for key,val in row.items()} for row in table]
    if rows!=expected:
        raise ValueError("Label, alasan, atau mayoritas tidak cocok dengan rekap historis.")
    with (HASIL/"rekap_anotasi_30_kartu.csv").open("w",encoding="utf-8",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    # Fleiss' Kappa (Algoritme 4.1): kesepakatan teramati, kesepakatan harapan, lalu kappa.
    counts = sum(per_kartu, Counter())
    total = sum(counts.values())
    observed = sum(
        Fraction(sum(n * (n - 1) for n in c.values()), 6)
        for c in per_kartu
    ) / len(per_kartu)
    expected_agreement = sum(
        Fraction(n, total)**2 for n in counts.values()
    )
    kappa = (observed - expected_agreement) / (1 - expected_agreement)
    if kappa!=Fraction(761,881):
        raise ValueError("Fleiss' Kappa berbeda dari hasil penelitian.")
    simpan(HASIL/"ringkasan_anotasi.json",{
        "kartu":len(rows),"suara":total,"bulat":sum(len(x)==1 for x in per_kartu),
        "kelas_mayoritas":Counter(r["Kandidat label mayoritas"] for r in rows),
        "fleiss_kappa":float(kappa),"pecahan":str(kappa)})
    print(f"Anotasi: {total} label dan alasan cocok, Fleiss' Kappa {kappa}.")

if __name__ == "__main__":
    main()

