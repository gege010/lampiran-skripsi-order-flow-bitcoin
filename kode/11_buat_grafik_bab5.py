"""Tahap 11 — buat Gambar 5.1, 5.2, dan 5.3 dengan Matplotlib (opsi --grafik).

Asal    : Bagian 1 adalah skrip Gambar 5.1 (bukti/kode_asli/plot_recall.py).
          Bagian 2 adalah skrip Gambar 5.2–5.3 (bukti/kode_asli/buat_grafik_k3.py).
          Isi kedua skrip dipertahankan; yang disesuaikan hanya lokasi masukan dan keluaran.
Masukan : hasil_parser_normalisasi.json (tahap 09 dan arsip bukti/pengujian_model),
          analisis_tambahan.json (tahap 10), tabel_5_6_token_dan_estimasi_biaya.csv (tahap 09).
Keluaran: gambar_5_1_recall_per_kelas.png, gambar_5_2_akurasi_interval_wilson.png,
          gambar_5_3_token_dan_biaya.png. Bagian 2 berhenti bila angka grafik berbeda dari tabel.
Skripsi : Subbab 5.1.3, 5.2.3, dan 5.2.4; Gambar 5.1–5.3.
"""
from collections import Counter
import csv
from decimal import Decimal
import json
import math
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, PercentFormatter

from bantu_umum import HASIL, RUN_ASLI

# --- Bagian 1: Gambar 5.1, recall per kelas -------------------------------------------------------
run=HASIL
rows=json.loads((run/'hasil_parser_normalisasi.json').read_text(encoding='utf8'))
labels=('akumulasi','distribusi','netral')
fig,ax=plt.subplots(figsize=(6.8,3.28),layout='constrained')
for k,(label,color,name) in enumerate([('zero','#595959','Zero-shot'),('five','#d9d9d9','Five-shot')]):
    sub=[r for r in rows if r['strategy']==label]
    counts=Counter(r['reference'] for r in sub)
    tp=Counter(r['reference'] for r in sub if r['reference']==r['label_normalized'])
    values=[tp[c]/counts[c] for c in labels]
    ys=[i+(-.17,.17)[k] for i in range(3)]
    ax.barh(ys,values,height=.29,color=color,edgecolor='#333333',linewidth=.65,label=name)
    for y,v,c in zip(ys,values,labels):
        ax.text(v+.026,y,f'{tp[c]}/{counts[c]}',va='center',fontsize=10)
ax.set_yticks(range(3),[c.capitalize() for c in labels])
ax.set_xlim(0,1.12)
ax.set_xticks([0,.25,.5,.75,1])
ax.xaxis.set_major_formatter(PercentFormatter(1,decimals=0))
ax.set_xlabel('Recall')
ax.invert_yaxis()
ax.set_axisbelow(True)
ax.grid(axis='x',color='#e2e2e2')
ax.spines[['top','right','left']].set_visible(False)
ax.legend(loc='upper center',bbox_to_anchor=(.5,1.23),ncol=2,frameon=False)
fig.savefig(HASIL/'gambar_5_1_recall_per_kelas.png',dpi=260)
plt.close(fig)


# --- Bagian 2: Gambar 5.2 (akurasi dan interval Wilson 95%) dan Gambar 5.3 (token dan biaya) ------
rows = json.loads((RUN_ASLI / "hasil_parser_normalisasi.json").read_text(encoding="utf-8-sig"))
tambahan = json.loads((HASIL / "analisis_tambahan.json").read_text(encoding="utf-8"))
tabel56 = {r["strategi"]: r for r in csv.DictReader(open(HASIL / "tabel_5_6_token_dan_estimasi_biaya.csv", encoding="utf-8"))}

STRAT = [("zero", "Zero-shot", "#595959"), ("five", "Five-shot", "#d9d9d9")]


def wilson(k, n, z=1.959963984540054):
    p = k / n
    pusat = (p + z * z / (2 * n)) / (1 + z * z / n)
    lebar = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return pusat - lebar, pusat + lebar


def id_angka(x, des=0):
    s = f"{x:,.{des}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


hasil = {}
for s, _, _ in STRAT:
    sub = [r for r in rows if r["strategy"] == s]
    assert len(sub) == 25, (s, len(sub))
    benar = sum(r["reference"] == r["label_normalized"] for r in sub)
    bawah, atas = wilson(benar, 25)
    masuk = sum(r["usage"]["prompt_tokens"] for r in sub)
    cache = sum(r["usage"]["prompt_tokens_details"]["cached_tokens"] or 0 for r in sub)
    biaya = sum(Decimal(str(r["usage"]["estimated_cost"])) for r in sub)
    hasil[s] = dict(benar=benar, bawah=bawah, atas=atas, masuk=masuk, cache=cache, luar=masuk - cache, biaya=biaya)
    w = tambahan["interval_wilson_95"][s]
    t = tabel56[s]
    cek = [
        (benar, w["benar"]), (round(bawah, 4), w["bawah"]), (round(atas, 4), w["atas"]),
        (masuk, int(t["token_masukan"])), (cache, int(t["token_cache"])), (masuk - cache, int(t["token_luar_cache"])),
        (biaya.quantize(Decimal("1e-8")), Decimal(t["estimasi_biaya_usd"])),
    ]
    for a, b in cek:
        if a != b:
            sys.exit(f"Selisih pada {s}: {a} != {b}")
    print(s, hasil[s])

# Gambar 5.2 — akurasi dengan interval Wilson 95%
fig, ax = plt.subplots(figsize=(6.8, 2.6), layout="constrained")
for i, (s, nama, warna) in enumerate(STRAT):
    h = hasil[s]
    akurasi = h["benar"] / 25
    ax.barh(i, akurasi, height=0.5, color=warna, edgecolor="#333333", linewidth=0.65)
    ax.errorbar(akurasi, i, xerr=[[akurasi - h["bawah"]], [h["atas"] - akurasi]], fmt="none",
                ecolor="#000000", elinewidth=1.1, capsize=5)
    ax.text(h["atas"] + 0.02, i,
            f"{h['benar']}/25 ({id_angka(akurasi * 100)}%); interval {id_angka(h['bawah'], 2)}–{id_angka(h['atas'], 2)}",
            va="center", fontsize=9.5)
ax.set_yticks(range(2), [n for _, n, _ in STRAT])
ax.set_xlim(0, 1.45)
ax.set_xticks([0, 0.25, 0.5, 0.75, 1])
ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
ax.set_xlabel("Akurasi terhadap label mayoritas praktisi (garis: interval Wilson 95%)")
ax.invert_yaxis()
ax.set_axisbelow(True)
ax.grid(axis="x", color="#e2e2e2")
ax.spines[["top", "right", "left"]].set_visible(False)
fig.savefig(HASIL / "gambar_5_2_akurasi_interval_wilson.png", dpi=260)
plt.close(fig)

# Gambar 5.3 — token masukan menurut jenis dan estimasi biaya
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.8, 3.0), layout="constrained", width_ratios=[1.35, 1])
y = range(2)
luar = [hasil[s]["luar"] for s, _, _ in STRAT]
cache = [hasil[s]["cache"] for s, _, _ in STRAT]
a1.barh(y, luar, height=0.5, color="#595959", edgecolor="#333333", linewidth=0.65, label="Di luar cache")
a1.barh(y, cache, left=luar, height=0.5, color="#d9d9d9", edgecolor="#333333", linewidth=0.65, label="Dari cache")
for i, (s, _, _) in enumerate(STRAT):
    h = hasil[s]
    a1.text(h["masuk"] + 8000, i, id_angka(h["masuk"]), va="center", fontsize=9.5)
a1.set_yticks(list(y), [n for _, n, _ in STRAT])
a1.set_xlim(0, 540000)
a1.set_xticks([0, 100000, 200000, 300000, 400000])
a1.xaxis.set_major_formatter(FuncFormatter(lambda v, _: id_angka(v / 1000) + " rb" if v else "0"))
a1.set_xlabel("Token masukan (25 permintaan)")
a1.invert_yaxis()
a1.legend(loc="upper center", bbox_to_anchor=(0.5, 1.22), ncol=2, frameon=False, fontsize=9)
biaya = [float(hasil[s]["biaya"]) for s, _, _ in STRAT]
a2.barh(y, biaya, height=0.5, color="#a6a6a6", edgecolor="#333333", linewidth=0.65)
for i, (s, _, _) in enumerate(STRAT):
    a2.text(biaya[i] + 0.0003, i, id_angka(float(hasil[s]["biaya"]), 5), va="center", fontsize=9.5)
a2.set_yticks(list(y), ["", ""])
a2.set_xlim(0, 0.0145)
a2.set_xticks([0, 0.004, 0.008, 0.012])
a2.xaxis.set_major_formatter(FuncFormatter(lambda v, _: id_angka(v, 3) if v else "0"))
a2.set_xlabel("Estimasi biaya API (USD)")
a2.invert_yaxis()
for ax in (a1, a2):
    ax.set_axisbelow(True)
    ax.grid(axis="x", color="#e2e2e2")
    ax.spines[["top", "right", "left"]].set_visible(False)
fig.savefig(HASIL / "gambar_5_3_token_dan_biaya.png", dpi=260)
plt.close(fig)
print("Selesai")
