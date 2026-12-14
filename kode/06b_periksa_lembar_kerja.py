"""Tahap 06b — periksa tiga lembar kerja anotasi dan turunkan dua masukan publik darinya.

Masukan : lembar_kerja/kosong_A0x.xlsx dan lembar_kerja/jawaban_A0x.xlsx (A04, A05, A07 adalah
          kode samaran praktisi), fitur dari tahap 03 dan 05.
Pemeriksaan:
  1. susunan tab, ID dan ringkasan 4 kartu latihan dan 30 kartu, pilihan label, rumus status, dan
     34 grafik sama pada lembar kosong dan lembar jawaban ketiga praktisi;
  2. pedoman di sel C5–C11 tab Mulai sama dengan bukti/rujukan/pedoman.txt, yaitu teks yang dipakai
     tahap 08 sebagai instruksi sistem;
  3. jumlah suara per kelas yang dihitung dari sel jawaban sama dengan
     bukti/rujukan/jumlah_suara_per_kartu.csv, yaitu masukan tahap 07.
Keluaran: audit_lembar_kerja.json. Opsi --bandingkan-rekonstruksi juga membandingkan lembar kerja
          buatan tahap 06a (folder lembar_kerja_rekonstruksi).
Skripsi : Subbab 4.4.1–4.4.3, Tabel 4.5–4.6, Gambar 4.5–4.6.
Catatan : lembar kerja memuat nama samaran praktisi dan tidak dipublikasikan; tanpa folder
          lembar_kerja, tahap ini dilewati dan tahap 07–08 memakai dua berkas turunan di atas.
"""
import argparse
from collections import Counter
import csv
from decimal import Decimal, ROUND_HALF_UP
from hashlib import sha256
from xml.etree import ElementTree
from zipfile import ZipFile

from bantu_baca_xlsx import baca_workbook
from bantu_umum import HASIL, LABELS, LEMBAR_KERJA, RUJUKAN, baca, simpan

KODE = ("A04", "A05", "A07")
PILIHAN = ("Akumulasi", "Distribusi", "Netral", "Tidak dapat dinilai")
NS = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def isi_sel(sheet):
    return {ref: value for row in sheet["rows"] for ref, value in row["cells"].items()}


def sidik_gambar(path):
    with ZipFile(path) as arsip:
        nama = [n for n in arsip.namelist() if n.startswith("xl/media/") and not n.endswith("/")]
        return sorted(sha256(arsip.read(n)).hexdigest() for n in nama)


def desimal(n):
    angka = Decimal(str(n)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"{angka:,.2f}".translate(str.maketrans(",.", ".,"))


def ringkasan(kartu):
    """Dua baris ringkasan angka yang tercetak di bawah grafik setiap kartu."""
    konteks, awal = kartu["minute"][:60], kartu["minute"][60:65]

    def rentang(interval):
        return f"{desimal(min(b['low'] for b in interval))}–{desimal(max(b['high'] for b in interval))}"
    buka, tinggi, rendah, tutup, volume, delta = kartu["bars"][4]
    return (
        f"Rentang konteks {rentang(konteks)} USDT   ·   Rentang 5 menit pertama target {rentang(awal)} USDT",
        f"Target · Buka {desimal(buka)} · Tinggi {desimal(tinggi)} · Rendah {desimal(rendah)} "
        f"· Tutup {desimal(tutup)} USDT   |   Volume {desimal(volume)} BTC "
        f"· Delta {'+' if delta > 0 else ''}{desimal(delta)} BTC",
    )


def buka(path):
    book = baca_workbook(path)
    if [sheet["sheet"] for sheet in book] != ["Mulai", "Latihan", "Anotasi"]:
        raise ValueError(f"Susunan tab berbeda: {path.name}")
    return book


def cek_kartu(sheet, cases, nama):
    isi = isi_sel(sheet)
    for i, kartu in enumerate(cases):
        baris = 4 + i * 26
        harapan = (f"{kartu['id']} · Target {kartu['time']}", *ringkasan(kartu))
        if tuple(isi.get(f"A{baris + d}") for d in (0, 21, 22)) != harapan:
            raise ValueError(f"ID, waktu, atau ringkasan berbeda: {nama}, {kartu['id']}")


def cek_lembar_kosong(path, cases):
    workbook = buka(path)
    with ZipFile(path) as z:
        xml = ElementTree.fromstring(z.read("xl/worksheets/sheet3.xml"))
        dropdown = xml.findall(".//x:dataValidation", NS)
    if {d.get("sqref") for d in dropdown} != {f"A{28 + 26 * i}:B{28 + 26 * i}" for i in range(len(cases))} \
            or len(dropdown) != len(cases):
        raise ValueError(f"Posisi pilihan label berbeda: {path.name}")
    for d in dropdown:
        opsi = (d.findtext("x:formula1", namespaces=NS) or "").strip('"')
        if d.get("type") != "list" or opsi.split(",") != list(PILIHAN):
            raise ValueError(f"Opsi label berbeda: {path.name}")
    anotasi = isi_sel(workbook[2])
    rumus = {x["cell"]: x["formula"] for x in workbook[2]["formulas"]}
    if any(anotasi.get(f"{c}{28 + 26 * i}") for i in range(len(cases)) for c in ("A", "C")):
        raise ValueError(f"Lembar kosong sudah berisi jawaban: {path.name}")
    if any(f"H{28 + 26 * i}" not in rumus for i in range(len(cases))) or "COUNTIF" not in rumus.get("A3", ""):
        raise ValueError(f"Rumus status tidak lengkap: {path.name}")
    return workbook


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--bandingkan-rekonstruksi", action="store_true")
    args = parser.parse_args()
    if not LEMBAR_KERJA.is_dir():
        print("Folder lembar_kerja tidak tersedia di salinan ini; tahap 06b dilewati.")
        return
    latihan = baca(HASIL / "fitur_kandidat_latihan.json")[:4]
    anotasi = baca(HASIL / "fitur_30_kartu_anotasi.json")
    pedoman_acuan = None
    suara = {kartu["id"]: Counter() for kartu in anotasi}
    laporan = {}
    for kode in KODE:
        kosong = LEMBAR_KERJA / f"kosong_{kode}.xlsx"
        jawaban = LEMBAR_KERJA / f"jawaban_{kode}.xlsx"
        template = cek_lembar_kosong(kosong, anotasi)
        diisi = buka(jawaban)
        for book in (template, diisi):
            cek_kartu(book[1], latihan, kosong.name)
            cek_kartu(book[2], anotasi, kosong.name)
            pedoman = {k: v for k, v in isi_sel(book[0]).items() if k != "A3"}
            pedoman_acuan = pedoman_acuan or pedoman
            if pedoman != pedoman_acuan:
                raise ValueError(f"Pedoman berbeda: {kode}")
        isi_jawaban = isi_sel(diisi[2])
        for i, kartu in enumerate(anotasi):
            label = (isi_jawaban.get(f"A{28 + 26 * i}") or "").lower()
            if label not in LABELS:
                raise ValueError(f"Jawaban {kode} pada {kartu['id']} kosong atau di luar tiga kelas.")
            suara[kartu["id"]][label] += 1
        gambar = sidik_gambar(kosong)
        if len(gambar) != 34 or gambar != sidik_gambar(jawaban):
            raise ValueError(f"Jumlah atau isi grafik lembar kosong dan jawaban berbeda: {kode}")
        laporan[kode] = {"latihan": len(latihan), "kartu": len(anotasi), "gambar_cocok": len(gambar)}
        if args.bandingkan_rekonstruksi:
            buatan = HASIL / "lembar_kerja_rekonstruksi" / kosong.name
            hasil_buatan = cek_lembar_kosong(buatan, anotasi)
            if [isi_sel(s) for s in template] != [isi_sel(s) for s in hasil_buatan]:
                raise ValueError(f"Isi sel lembar kerja rekonstruksi berbeda: {kode}")
            if [[(f["cell"], f["formula"]) for f in s["formulas"]] for s in template] != [
                    [(f["cell"], f["formula"]) for f in s["formulas"]] for s in hasil_buatan]:
                raise ValueError(f"Rumus lembar kerja rekonstruksi berbeda: {kode}")
            if len(sidik_gambar(buatan)) != 34:
                raise ValueError(f"Jumlah gambar rekonstruksi berbeda: {kode}")
            laporan[kode]["rekonstruksi_sel_dan_rumus_cocok"] = True
            laporan[kode]["rekonstruksi_hash_gambar_identik"] = gambar == sidik_gambar(buatan)

    teks = "\n".join(pedoman_acuan[f"C{baris}"] for baris in range(5, 12))
    if teks != (RUJUKAN / "pedoman.txt").read_text(encoding="utf-8").removesuffix("\n"):
        raise ValueError("Sel C5–C11 lembar kerja berbeda dari bukti/rujukan/pedoman.txt.")
    with (RUJUKAN / "jumlah_suara_per_kartu.csv").open(encoding="utf-8", newline="") as stream:
        rekap = {r["ID"]: {k: int(r[k]) for k in LABELS} for r in csv.DictReader(stream)}
    if rekap != {i: {k: suara[i][k] for k in LABELS} for i in suara}:
        raise ValueError("Jumlah suara dari lembar jawaban berbeda dari bukti/rujukan/jumlah_suara_per_kartu.csv.")
    laporan["pedoman_sama_dengan_pedoman_txt"] = True
    laporan["suara_sama_dengan_jumlah_suara_per_kartu_csv"] = True
    simpan(HASIL / "audit_lembar_kerja.json", laporan)
    print("Lembar kerja: pedoman, 4 kartu latihan, 30 kartu, 34 grafik, dan 90 jawaban praktisi cocok.")


if __name__ == "__main__":
    main()
