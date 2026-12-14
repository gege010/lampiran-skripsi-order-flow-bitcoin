"""Tahap 11 — buat ulang Gambar 5.1, 5.2, dan 5.3 dengan Matplotlib (opsi --grafik).

Masukan : hasil_parser_normalisasi.json dan tabel_5_6_token_dan_estimasi_biaya.csv dari tahap 10;
          analisis_tambahan.json dari tahap 12 (bila ada) untuk mencocokkan interval Wilson.
Keluaran: gambar_5_1_recall_per_kelas.png, gambar_5_2_akurasi_interval_wilson.png,
          gambar_5_3_token_dan_biaya.png. Semua angka dihitung dari keluaran tahap 10 dan berhenti
          bila berbeda dengan tabel; tidak ada angka baru.
Skripsi : Subbab 5.1.3, 5.2.3, dan 5.2.4; Gambar 5.1–5.3.
"""
from collections import Counter
import csv
from decimal import Decimal
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, PercentFormatter

from bantu_umum import HASIL, LABELS, baca

STRATEGI = [("zero", "Zero-shot", "#595959"), ("five", "Five-shot", "#d9d9d9")]


def wilson(k, n, z=1.959963984540054):
    p = k / n
    pusat = (p + z * z / (2 * n)) / (1 + z * z / n)
    lebar = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return pusat - lebar, pusat + lebar


def angka_id(x, des=0):
    """Format angka Indonesia: titik pemisah ribuan, koma desimal."""
    return f"{x:,.{des}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def rapikan(ax):
    ax.set_axisbelow(True)
    ax.grid(axis="x", color="#e2e2e2")
    ax.spines[["top", "right", "left"]].set_visible(False)


def gambar_5_1(rows):
    fig, ax = plt.subplots(figsize=(6.8, 3.28), layout="constrained")
    for k, (s, nama, warna) in enumerate(STRATEGI):
        sub = [r for r in rows if r["strategy"] == s]
        jumlah = Counter(r["reference"] for r in sub)
        benar = Counter(r["reference"] for r in sub if r["reference"] == r["label_normalized"])
        nilai = [benar[c] / jumlah[c] for c in LABELS]
        ys = [i + (-.17, .17)[k] for i in range(3)]
        ax.barh(ys, nilai, height=.29, color=warna, edgecolor="#333333", linewidth=.65, label=nama)
        for y, v, c in zip(ys, nilai, LABELS):
            ax.text(v + .026, y, f"{benar[c]}/{jumlah[c]}", va="center", fontsize=10)
    ax.set_yticks(range(3), [c.capitalize() for c in LABELS])
    ax.set_xlim(0, 1.12)
    ax.set_xticks([0, .25, .5, .75, 1])
    ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.set_xlabel("Recall")
    ax.invert_yaxis()
    rapikan(ax)
    ax.legend(loc="upper center", bbox_to_anchor=(.5, 1.23), ncol=2, frameon=False)
    fig.savefig(HASIL / "gambar_5_1_recall_per_kelas.png", dpi=260)
    plt.close(fig)


def gambar_5_2(hasil):
    fig, ax = plt.subplots(figsize=(6.8, 2.6), layout="constrained")
    for i, (s, _, warna) in enumerate(STRATEGI):
        h = hasil[s]
        akurasi = h["benar"] / 25
        ax.barh(i, akurasi, height=0.5, color=warna, edgecolor="#333333", linewidth=0.65)
        ax.errorbar(akurasi, i, xerr=[[akurasi - h["bawah"]], [h["atas"] - akurasi]], fmt="none",
                    ecolor="#000000", elinewidth=1.1, capsize=5)
        ax.text(h["atas"] + 0.02, i, f"{h['benar']}/25 ({angka_id(akurasi * 100)}%); interval "
                f"{angka_id(h['bawah'], 2)}–{angka_id(h['atas'], 2)}", va="center", fontsize=9.5)
    ax.set_yticks(range(2), [n for _, n, _ in STRATEGI])
    ax.set_xlim(0, 1.45)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1])
    ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.set_xlabel("Akurasi terhadap label mayoritas praktisi (garis: interval Wilson 95%)")
    ax.invert_yaxis()
    rapikan(ax)
    fig.savefig(HASIL / "gambar_5_2_akurasi_interval_wilson.png", dpi=260)
    plt.close(fig)


def gambar_5_3(hasil):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.8, 3.0), layout="constrained", width_ratios=[1.35, 1])
    y = range(2)
    luar = [hasil[s]["luar"] for s, _, _ in STRATEGI]
    cache = [hasil[s]["cache"] for s, _, _ in STRATEGI]
    a1.barh(y, luar, height=0.5, color="#595959", edgecolor="#333333", linewidth=0.65, label="Di luar cache")
    a1.barh(y, cache, left=luar, height=0.5, color="#d9d9d9", edgecolor="#333333", linewidth=0.65, label="Dari cache")
    for i, (s, _, _) in enumerate(STRATEGI):
        a1.text(hasil[s]["masuk"] + 8000, i, angka_id(hasil[s]["masuk"]), va="center", fontsize=9.5)
    a1.set_yticks(list(y), [n for _, n, _ in STRATEGI])
    a1.set_xlim(0, 540000)
    a1.set_xticks([0, 100000, 200000, 300000, 400000])
    a1.xaxis.set_major_formatter(FuncFormatter(lambda v, _: angka_id(v / 1000) + " rb" if v else "0"))
    a1.set_xlabel("Token masukan (25 permintaan)")
    a1.invert_yaxis()
    a1.legend(loc="upper center", bbox_to_anchor=(0.5, 1.22), ncol=2, frameon=False, fontsize=9)
    biaya = [float(hasil[s]["biaya"]) for s, _, _ in STRATEGI]
    a2.barh(y, biaya, height=0.5, color="#a6a6a6", edgecolor="#333333", linewidth=0.65)
    for i, (s, _, _) in enumerate(STRATEGI):
        a2.text(biaya[i] + 0.0003, i, angka_id(float(hasil[s]["biaya"]), 5), va="center", fontsize=9.5)
    a2.set_yticks(list(y), ["", ""])
    a2.set_xlim(0, 0.0145)
    a2.set_xticks([0, 0.004, 0.008, 0.012])
    a2.xaxis.set_major_formatter(FuncFormatter(lambda v, _: angka_id(v, 3) if v else "0"))
    a2.set_xlabel("Estimasi biaya API (USD)")
    a2.invert_yaxis()
    for ax in (a1, a2):
        rapikan(ax)
    fig.savefig(HASIL / "gambar_5_3_token_dan_biaya.png", dpi=260)
    plt.close(fig)


def main():
    rows = baca(HASIL / "hasil_parser_normalisasi.json")
    with (HASIL / "tabel_5_6_token_dan_estimasi_biaya.csv").open(encoding="utf-8", newline="") as f:
        tabel_5_6 = {r["strategi"]: r for r in csv.DictReader(f)}
    tambahan = baca(HASIL / "analisis_tambahan.json") if (HASIL / "analisis_tambahan.json").is_file() else None
    hasil = {}
    for s, _, _ in STRATEGI:
        sub = [r for r in rows if r["strategy"] == s]
        benar = sum(r["reference"] == r["label_normalized"] for r in sub)
        bawah, atas = wilson(benar, len(sub))
        masuk = sum(r["usage"]["prompt_tokens"] for r in sub)
        cache = sum(r["usage"]["prompt_tokens_details"]["cached_tokens"] or 0 for r in sub)
        biaya = sum(Decimal(str(r["usage"]["estimated_cost"])) for r in sub)
        hasil[s] = dict(benar=benar, bawah=bawah, atas=atas, masuk=masuk, cache=cache, luar=masuk - cache, biaya=biaya)
        t = tabel_5_6[s]
        cek = [(len(sub), 25), (masuk, int(t["token_masukan"])), (cache, int(t["token_cache"])),
               (masuk - cache, int(t["token_luar_cache"])),
               (biaya.quantize(Decimal("1e-8")), Decimal(t["estimasi_biaya_usd"]))]
        if tambahan:
            w = tambahan["interval_wilson_95"][s]
            cek += [(benar, w["benar"]), (round(bawah, 4), w["bawah"]), (round(atas, 4), w["atas"])]
        for a, b in cek:
            if a != b:
                raise ValueError(f"Angka grafik {s} berbeda dari tabel: {a} != {b}")
    gambar_5_1(rows)
    gambar_5_2(hasil)
    gambar_5_3(hasil)
    print("Gambar 5.1–5.3 dibuat: gambar_5_1_recall_per_kelas.png, gambar_5_2_akurasi_interval_wilson.png, "
          "gambar_5_3_token_dan_biaya.png.")


if __name__ == "__main__":
    main()
