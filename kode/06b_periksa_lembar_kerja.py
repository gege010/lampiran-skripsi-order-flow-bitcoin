"""Tahap 06b — periksa tiga workbook anotasi (petunjuk, latihan, 30 kartu, pilihan label, 34 grafik).

Asal    : pemeriksaan paket;
          versi paket yang dipakai 5–12 Desember 2026 untuk menghitung ulang angka naskah
          (arsip kerja penulis), sebelum penataan 14 Desember 2026.
Masukan : lembar_kerja/kosong_A0x.xlsx dan jawaban_A0x.xlsx, fitur dari tahap 03 dan 05.
Keluaran: audit_instrumen.json. Opsi --bandingkan-rekonstruksi juga membandingkan workbook hasil
          06a_buat_lembar_kerja.mjs (folder lembar_kerja_rekonstruksi).
Skripsi : Subbab 4.4.1–4.4.3, Tabel 4.5–4.6, Gambar 4.5–4.6.
"""
import argparse
from decimal import Decimal, ROUND_HALF_UP
from hashlib import sha256
from xml.etree import ElementTree
from zipfile import ZipFile

from bantu_umum import PAKET, HASIL, baca, simpan
from bantu_baca_xlsx import read_book

KODE = ("A04", "A05", "A07")
PILIHAN = ("Akumulasi", "Distribusi", "Netral", "Tidak dapat dinilai")
NS = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}

def sel(sheet):
    return {ref: value for row in sheet["rows"] for ref, value in row["cells"].items()}

def info_gambar(path):
    with ZipFile(path) as entry:
        names=[name for name in entry.namelist() if name.startswith("xl/media/") and not name.endswith("/")]
        return sorted(sha256(entry.read(name)).hexdigest() for name in names)

def desimal(n):
    num = Decimal(str(n)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"{num:,.2f}".translate(str.maketrans(",.", ".,"))

def ringkasan(kartu):
    bars = kartu["minute"]
    konteks = bars[:60]
    awal = bars[60:65]
    def rentang(interval):
        return f"{desimal(min(b['low'] for b in interval))}–{desimal(max(b['high'] for b in interval))}"
    harga_buka, harga_tinggi, harga_rendah, harga_tutup, volume, delta = kartu["bars"][4]
    return (
        f"Rentang konteks {rentang(konteks)} USDT   ·   Rentang 5 menit pertama target {rentang(awal)} USDT",
        f"Target · Buka {desimal(harga_buka)} · Tinggi {desimal(harga_tinggi)} · Rendah {desimal(harga_rendah)} "
        f"· Tutup {desimal(harga_tutup)} USDT   |   Volume {desimal(volume)} BTC "
        f"· Delta {'+' if delta > 0 else ''}{desimal(delta)} BTC",
    )

def buka(path):
    book = read_book(path)
    if [sheet["sheet"] for sheet in book] != ["Mulai", "Latihan", "Anotasi"]:
        raise ValueError(f"Susunan tab berbeda: {path.name}")
    return book

def cek_kartu(sheet, cases, filename):
    content = sel(sheet)
    for i, kartu in enumerate(cases):
        row = 4 + i * 26
        lines = (f"{kartu['id']} · Target {kartu['time']}", *ringkasan(kartu))
        actual = tuple(content.get(f"A{row+offset}") for offset in (0, 21, 22))
        if actual != lines:
            raise ValueError(f"ID, waktu, atau ringkasan berbeda: {filename}, {kartu['id']}")

def cek_template(path, cases):
    workbook = buka(path)
    with ZipFile(path) as z:
        xml=ElementTree.fromstring(z.read("xl/worksheets/sheet3.xml"))
        dd=xml.findall(".//x:dataValidation", NS)
    expected = {f"A{28+26*i}:B{28+26*i}" for i in range(len(cases))}
    refs = {x.get("sqref") for x in dd}
    if refs != expected or len(dd) != len(cases):
        raise ValueError(f"Posisi dropdown berbeda: {path.name}")
    for d in dd:
        raw=(d.findtext("x:formula1", namespaces=NS) or "").strip('"')
        if d.get("type") != "list" or raw.split(",") != list(PILIHAN):
            raise ValueError(f"Opsi label berbeda: {path.name}")
    annotation=sel(workbook[2])
    by_cell={x["cell"]:x["formula"] for x in workbook[2]["formulas"]}
    if any(annotation.get(f"{c}{28+26*i}") for i in range(len(cases)) for c in ("A","C")):
        raise ValueError(f"Template berisi jawaban: {path.name}")
    if any(f"H{28+26*i}" not in by_cell for i in range(len(cases))) or 'COUNTIF' not in by_cell.get("A3",""):
        raise ValueError(f"Rumus status tidak lengkap: {path.name}")
    return workbook

def main():
    tips=argparse.ArgumentParser(description=__doc__)
    tips.add_argument("--bandingkan-rekonstruksi", action="store_true")
    args=tips.parse_args()
    latihan=baca(HASIL/"fitur_kandidat_latihan.json")[:4]
    anotasi=baca(HASIL/"fitur_30_kartu_anotasi.json")
    guide_ref=None
    reports={}
    for code in KODE:
        src=PAKET/"lembar_kerja"/f"kosong_{code}.xlsx"
        out=PAKET/"lembar_kerja"/f"jawaban_{code}.xlsx"
        template=cek_template(src,anotasi)
        returned=buka(out)
        for actual in (template,returned):
            cek_kartu(actual[1],latihan,src.name)
            cek_kartu(actual[2],anotasi,src.name)
            guide={key:val for key,val in sel(actual[0]).items() if key!="A3"}
            if guide_ref is None:
                guide_ref=guide
            if guide_ref!=guide:
                raise ValueError(f"Pedoman berbeda: {code}")
        images=info_gambar(src)
        if len(images)!=34 or images!=info_gambar(out):
            raise ValueError(f"Jumlah atau hash grafik instrumen dan jawaban berbeda: {code}")
        reports[code]={"latihan":len(latihan),"kartu":len(anotasi),"gambar_cocok":len(images)}
        if args.bandingkan_rekonstruksi:
            rebuilt=HASIL/"lembar_kerja_rekonstruksi"/src.name
            generated=cek_template(rebuilt,anotasi)
            if [sel(s) for s in template]!=[sel(s) for s in generated]:
                raise ValueError(f"Isi sel instrumen rekonstruksi berbeda: {code}")
            if [[(f["cell"],f["formula"]) for f in s["formulas"]] for s in template] != [
                [(f["cell"],f["formula"]) for f in s["formulas"]] for s in generated
            ]:
                raise ValueError(f"Rumus instrumen rekonstruksi berbeda: {code}")
            reports[code]["rekonstruksi_sel_dan_rumus_cocok"]=True
            count=len(info_gambar(rebuilt))
            if count!=34:
                raise ValueError(f"Jumlah gambar rekonstruksi berbeda: {code}")
            reports[code]["rekonstruksi_hash_gambar_identik"]=images==info_gambar(rebuilt)
    simpan(HASIL/"audit_instrumen.json",reports)
    print("Instrumen: pedoman, 4 kartu latihan, 30 kartu anotasi dan 34 gambar per workbook diperiksa.")

if __name__ == "__main__":
    main()

