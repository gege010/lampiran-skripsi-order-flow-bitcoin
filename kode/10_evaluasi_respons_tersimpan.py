"""Tahap 10 — baca label dari jawaban model, lalu hitung kinerja, uji McNemar, token, dan biaya.

Masukan : permintaan_dan_label_rujukan.json (tahap 08), rekap_anotasi_30_kartu.csv (tahap 07),
          fitur_30_kartu_anotasi.json (tahap 05), dan jawaban model:
          - tanpa opsi: 50 respons 24 November 2026 di bukti/pengujian_model/respons (hasil skripsi);
          - --run-baru <folder>: respons hasil tahap 09, ditulis ke <folder>/evaluasi.
Keluaran: laporan_hasil.md          ringkasan dalam bahasa Indonesia, dapat dibaca tanpa membuka JSON/CSV
          daftar_respons.csv        satu baris per jawaban: nomor berkas, kartu, strategi, isi, label, benar
          ringkasan_pengujian.json  semua angka Bab 5 dalam satu berkas
          hasil_parser_ketat.json, hasil_parser_normalisasi.json   label dibaca apa adanya / setelah
                                    tanda blok kode Markdown dibuang
          tabel_5_2 … tabel_5_7 dan tabel_c_1 (CSV), dinamai menurut nomor tabel di skripsi.
          Pada mode arsip, setiap keluaran dicocokkan dengan arsip dan angka naskah.
Skripsi : Subbab 4.6.2–4.6.4, Algoritme 4.3, Bab 5, Lampiran C.
"""
import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from fractions import Fraction
import json
from math import comb
from pathlib import Path
import re

from bantu_umum import HASIL, LABELS, RUN_ASLI, baca, cocok_json, sidik_json, simpan, RUJUKAN

ABSTENSI = "tidak dapat dinilai"
STRATEGI = ("zero", "five")
NAMA = {"zero": "Zero-shot", "five": "Five-shot"}
# Jawaban yang seluruhnya dibungkus ```json … ``` (atau ``` … ```); hanya pembungkus luar yang dibuang.
PAGAR = re.compile(r"\A\s*\x60{3}(?:json)?[ \t]*\r?\n(.*?)\r?\n\x60{3}[ \t]*\s*\Z", re.I | re.S)
# Tarif USD per sejuta token yang dipakai untuk mengaudit estimated_cost (masukan luar cache, cache, keluaran).
TARIF_AUDIT = (Decimal("0.06"), Decimal("0.015"), Decimal("0.18"))
NASKAH = {"zero": 15, "five": 18, "p": Fraction(65, 128), "biaya": ["0.00438834", "0.01062066"],
          "suara_bulat": {"target": 21, "benar": {"zero": 12, "five": 16}}}


def ekstrak(isi, selesai):
    """Label bila jawaban adalah objek JSON {"label": ...} yang sah dan generasi berhenti normal."""
    try:
        item = json.loads(isi)
    except (TypeError, ValueError):
        return None
    if selesai == "stop" and isinstance(item, dict) and set(item) == {"label"}:
        if item["label"] in (*LABELS, ABSTENSI):
            return item["label"]
    return None


def normalisasi(isi):
    """Buang pagar blok kode Markdown bila pagar itu membungkus seluruh jawaban."""
    pagar = PAGAR.fullmatch(isi) if isinstance(isi, str) else None
    return (pagar.group(1) if pagar else isi), pagar is not None


def rasio(a, b):
    return Fraction(a, b) if b else Fraction(0)


def mcnemar_eksak(b, c):
    """Nilai p dua sisi exact McNemar (uji binomial pada b + c pasangan sumbang)."""
    n = b + c
    return min(Fraction(1), 2 * sum(Fraction(comb(n, j), 2 ** n) for j in range(min(b, c) + 1)))


def ekspor(folder, name, headers, rows):
    with (folder / name).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(headers)
        writer.writerows(rows)


def baca_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.reader(stream))


def persen(x):
    return f"{float(x) * 100:.1f}".replace(".", ",") + "%"


def koma(x, d=4):
    return f"{float(x):.{d}f}".replace(".", ",")


def tulis_laporan(folder, sumber, baru, protocol, clean, result, ringkas, p_value):
    model = protocol["requests"][0]["payload"]["model"]
    pas = result["pasangan"]
    baris = [f"# Laporan hasil pengujian {'run baru' if baru else 'arsip 24 November 2026'}", "",
             f"- Jawaban dibaca dari: `{sumber}`",
             f"- Model: `{model}`; 25 kartu target, setiap kartu dikirim dengan kedua strategi (50 permintaan).",
             "- Jawaban model dianggap benar bila labelnya sama dengan label yang dipilih mayoritas tiga praktisi (Lampiran B).",
             "- Sebelum label dibaca, tanda blok kode Markdown (```) di sekitar jawaban dibuang (Subbab 4.6.2). "
             "Kolom *dibaca apa adanya* menunjukkan hasil jika tanda itu tidak dibuang.", "",
             "## Kinerja klasifikasi dan biaya (Tabel 5.2 dan 5.6)", "",
             "| Strategi | Benar | Akurasi | Macro-F1 | Benar (dibaca apa adanya) | Jawaban bertanda blok kode | Token masukan | Token keluaran | Perkiraan biaya (USD) |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for k in STRATEGI:
        v = ringkas[k]
        baris.append(f"| {NAMA[k]} | {v['benar']}/{v['target']} | {persen(v['akurasi'])} | {koma(v['macro_f1'], 3)} | "
                     f"{v['benar_parser_ketat']}/{v['target']} | {v['respons_berpagar']} | {v['token_masukan']} | "
                     f"{v['token_keluaran']} | {v['estimasi_biaya_usd']} |")
    signifikan = p_value < Fraction(5, 100)
    baris += ["", "## Perbandingan berpasangan (Tabel 5.7)", "",
              f"- Keduanya benar: {pas['keduanya_benar']} kartu; keduanya salah: {pas['keduanya_salah']} kartu.",
              f"- Hanya *zero-shot* benar (b): {pas['hanya_zero_benar']} kartu; hanya *five-shot* benar (c): {pas['hanya_five_benar']} kartu.",
              f"- Exact McNemar test dua sisi: *p* = {p_value} = {koma(p_value, 4)}.",
              "- Pada taraf 0,05: " + ("proporsi klasifikasi benar kedua strategi berbeda secara signifikan." if signifikan else
                                       "bukti belum cukup untuk menyatakan bahwa proporsi klasifikasi benar kedua strategi berbeda secara signifikan."), ""]
    if baru:
        lama = {(r["id"], r["strategy"]): r["label_normalized"] for r in baca(RUN_ASLI / "hasil_parser_normalisasi.json")}
        baris += ["## Dibandingkan dengan hasil skripsi (jawaban 24 November 2026)", "",
                  "| Ukuran | Skripsi | Run ini |", "|---|---:|---:|"]
        for k in STRATEGI:
            baris.append(f"| Benar {NAMA[k]} | {NASKAH[k]}/25 | {ringkas[k]['benar']}/25 |")
        baris.append(f"| Nilai *p* McNemar | {koma(NASKAH['p'])} | {koma(p_value)} |")
        for k, biaya in zip(STRATEGI, NASKAH["biaya"]):
            baris.append(f"| Perkiraan biaya {NAMA[k]} (USD) | {biaya} | {ringkas[k]['estimasi_biaya_usd']} |")
        ubah = [(r["id"], r["strategy"], lama[r["id"], r["strategy"]], r["label_normalized"]) for r in clean
                if r["label_normalized"] != lama[r["id"], r["strategy"]]]
        baris += ["", f"Label yang berubah dibanding 24 November: {len(ubah)} dari 50 jawaban."]
        if ubah:
            baris += ["", "| Kartu | Strategi | 24 November | Run ini |", "|---|---|---|---|"]
            baris += [f"| {i} | {NAMA[s]} | {a or 'tidak valid'} | {b or 'tidak valid'} |" for i, s, a, b in ubah]
        baris += ["", "Layanan model, *cache*, dan tarif dapat berubah dari waktu ke waktu, sehingga hasil baru bisa berbeda. "
                  "Angka skripsi tetap memakai jawaban 24 November 2026.", ""]
    pred = {(r["id"], r["strategy"]): r["label_normalized"] for r in clean}
    baris += ["## Hasil per kartu (Tabel C.1)", "", "| Kartu | Label rujukan | Zero-shot | Five-shot |", "|---|---|---|---|"]
    for i, ref in protocol["targets"].items():
        sel = [(pred[i, s] or "tidak valid") + (" ✓" if pred[i, s] == ref else " ✗") for s in STRATEGI]
        baris.append(f"| {i} | {ref} | {sel[0]} | {sel[1]} |")
    baris += ["", "## Berkas lain di folder ini", "",
              "| Berkas | Isi | Di skripsi |", "|---|---|---|",
              "| `daftar_respons.csv` | Satu baris per jawaban: nomor berkas respons, kartu, strategi, isi jawaban, label, benar/salah | Tabel 4.10, Lampiran C |",
              "| `ringkasan_pengujian.json` | Semua angka di atas dalam satu berkas | Bab 5 |",
              "| `hasil_parser_ketat.json`, `hasil_parser_normalisasi.json` | Label setiap jawaban, dibaca apa adanya dan setelah tanda blok kode dibuang | Tabel C.1, Subbab 5.2.3 |",
              "| `tabel_5_2_ringkasan_kinerja.csv` | Benar, akurasi, dan macro-F1 per strategi | Tabel 5.2 |",
              "| `tabel_5_3_confusion_matrix.csv` | Label rujukan × prediksi per strategi | Tabel 5.3 |",
              "| `tabel_5_4_metrik_per_kelas.csv` | Precision, recall, dan F1 per kelas | Tabel 5.4, Gambar 5.1 |",
              "| `tabel_5_5_contoh_label.csv` | Label dan ringkasan harga kartu U02, U04, U08, U21 | Tabel 5.5 |",
              "| `tabel_5_6_token_dan_estimasi_biaya.csv` | Token dan perkiraan biaya per strategi | Tabel 5.6, Gambar 5.3 |",
              "| `tabel_5_7_hasil_berpasangan.csv` | Tabel silang benar/salah kedua strategi | Tabel 5.7 |",
              "| `tabel_c_1_label_dan_prediksi.csv` | Label rujukan dan jawaban kedua strategi per kartu | Tabel C.1 |", ""]
    (folder / "laporan_hasil.md").write_text("\n".join(baris), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run-baru", type=Path, help="Folder run tahap 09 (berisi permintaan dan subfolder respons).")
    args = parser.parse_args()
    arsip = args.run_baru is None
    nama_permintaan = "permintaan_dan_label_rujukan.json"
    if arsip:
        folder, delivery = RUN_ASLI, HASIL
        cocok_json(nama_permintaan)
        protocol = baca(HASIL / nama_permintaan)
    else:
        folder = args.run_baru.resolve()
        if not (folder / nama_permintaan).is_file() or not (folder / "respons").is_dir():
            raise SystemExit(f"Folder run tidak lengkap: {folder}\n"
                             "Folder harus berisi permintaan_dan_label_rujukan.json dan subfolder respons dari tahap 09.")
        delivery = folder / "evaluasi"
        protocol = baca(folder / nama_permintaan)
        if sidik_json(protocol) != baca(RUJUKAN / "sha256_keluaran.json")[nama_permintaan]:
            raise SystemExit("Permintaan pada run baru berbeda dari 50 permintaan penelitian. Evaluasi dihentikan.")
    delivery.mkdir(parents=True, exist_ok=True)

    strict, clean, daftar = [], [], []
    normalized = Counter()
    costs = defaultdict(lambda: {"input": 0, "cache": 0, "output": 0, "usd": Decimal(0), "rekonstruksi_usd": Decimal(0)})
    for number, query in enumerate(protocol["requests"], 1):
        src = folder / "respons" / f"{number:02d}_respons_api.json"
        if not src.is_file():
            raise SystemExit(f"Respons {src.name} tidak ada. Run belum lengkap; jalankan ulang tahap 09.")
        response = baca(src)
        body = response.get("body") or {}
        if response.get("status") != 200 or body.get("model") != query["payload"]["model"]:
            raise ValueError(f"Status atau model respons berbeda: {src.name}")
        choice = body["choices"][0]
        answer = choice["message"].get("content")
        finish = choice.get("finish_reason")
        isi_bersih, berpagar = normalisasi(answer)
        key = query["strategy"]
        record = {"id": query["id"], "strategy": key, "reference": protocol["targets"][query["id"]],
                  "prediction": ekstrak(answer, finish), "usage": body.get("usage"),
                  "estimated_cost": body.get("estimated_cost")}
        strict.append(record)
        clean.append({**record, "label_normalized": ekstrak(isi_bersih, finish)})
        normalized[key] += int(berpagar)
        daftar.append((number, src.name, query["id"], key, record["reference"], answer, finish,
                       record["prediction"] or "tidak valid", clean[-1]["label_normalized"] or "tidak valid",
                       int(record["reference"] == clean[-1]["label_normalized"])))
        usage = baca(src, parse_float=Decimal)["body"]["usage"]
        cache = usage["prompt_tokens_details"]["cached_tokens"]
        tokens_in, tokens_out = usage["prompt_tokens"], usage["completion_tokens"]
        fee = Decimal(str(usage["estimated_cost"]))
        audit = ((tokens_in - cache) * TARIF_AUDIT[0] + cache * TARIF_AUDIT[1] + tokens_out * TARIF_AUDIT[2]) / 10 ** 6
        if arsip and abs(fee - audit) > Decimal("1e-19"):
            raise ValueError(f"Estimasi biaya respons berbeda dari audit tarif: {src.name}")
        s = costs[key]
        s["input"] += tokens_in
        s["cache"] += cache
        s["output"] += tokens_out
        s["usd"] += fee
        s["rekonstruksi_usd"] += audit

    simpan(delivery / "hasil_parser_ketat.json", strict)
    simpan(delivery / "hasil_parser_normalisasi.json", clean)
    ekspor(delivery, "daftar_respons.csv",
           ("nomor", "berkas_respons", "ID", "strategi", "label_rujukan", "isi_jawaban", "finish_reason",
            "label_dibaca_apa_adanya", "label_setelah_normalisasi", "benar"), daftar)
    if arsip:
        cocok_json("hasil_parser_ketat.json")
        cocok_json("hasil_parser_normalisasi.json")
        if baca_csv(delivery / "daftar_respons.csv") != baca_csv(RUN_ASLI / "daftar_respons.csv"):
            raise ValueError("daftar_respons.csv berbeda dari bukti/pengujian_model/daftar_respons.csv.")

    # Baris berikut sama dengan Algoritme 4.3 skripsi (baris 1-18).
    votes = {
        (row["id"], row["strategy"]):
            row["reference"] == row["label_normalized"]
        for row in clean
    }
    pair_count = Counter(
        (votes[i, "zero"], votes[i, "five"])
        for i in protocol["targets"]
    )
    if len(votes) != 50 or len(protocol["targets"]) != 25:
        raise ValueError("Jumlah pasangan pengujian tidak sesuai.")
    b, c = pair_count[True, False], pair_count[False, True]
    n = b + c
    p_value = min(
        Fraction(1),
        2 * sum(Fraction(comb(n, j), 2**n)
                for j in range(min(b, c) + 1)),
    )
    if p_value != mcnemar_eksak(b, c):
        raise ValueError("Perhitungan McNemar tidak konsisten.")

    ringkas, detail, matrices = {}, [], []
    columns = (*LABELS, ABSTENSI, "tidak valid")
    for mode in STRATEGI:
        samples = [row for row in clean if row["strategy"] == mode]
        correct = sum(row["reference"] == row["label_normalized"] for row in samples)
        strict_correct = sum(row["reference"] == row["prediction"] for row in samples)
        matrix = Counter((row["reference"], row["label_normalized"] or "tidak valid") for row in samples)
        f1 = []
        for label in LABELS:
            ref_count = sum(matrix[label, k] for k in columns)
            pred_count = sum(matrix[k, label] for k in LABELS)
            true = matrix[label, label]
            hit = rasio(2 * true, pred_count + ref_count)
            detail.append((mode, label, ref_count, float(rasio(true, pred_count)), float(rasio(true, ref_count)), float(hit)))
            f1.append(hit)
            matrices.append((mode, label, *(matrix[label, k] for k in columns)))
        usage = costs[mode]
        ringkas[mode] = {
            "benar": correct, "target": len(samples), "akurasi": float(rasio(correct, len(samples))),
            "macro_f1": float(sum(f1) / len(f1)),
            "benar_parser_ketat": strict_correct, "respons_berpagar": normalized[mode],
            "abstensi": sum(row["label_normalized"] == ABSTENSI for row in samples),
            "token_masukan": usage["input"], "token_masukan_cache": usage["cache"],
            "token_masukan_luar_cache": usage["input"] - usage["cache"], "token_keluaran": usage["output"],
            "estimasi_biaya_usd": format(usage["usd"].quantize(Decimal("0.00000001")), "f"),
            "estimasi_respons_tanpa_pembulatan_usd": format(usage["usd"], "f"),
            "rekonstruksi_tarif_audit_usd": format(usage["rekonstruksi_usd"], "f")}
    with (HASIL / "rekap_anotasi_30_kartu.csv").open(encoding="utf-8", newline="") as stream:
        unanimous = [r["ID"] for r in csv.DictReader(stream)
                     if r["ID"] in protocol["targets"] and r["suara_bulat"] == "1"]
    subset = {"target": len(unanimous), "benar": {s: sum(votes[i, s] for i in unanimous) for s in STRATEGI}}
    result = {
        "subset_suara_bulat": subset,
        "regime": "arsip_24_november_2026" if arsip else "inferensi_baru",
        "kinerja": ringkas, "pasangan": {"keduanya_benar": pair_count[True, True],
                                         "hanya_zero_benar": b, "hanya_five_benar": c,
                                         "keduanya_salah": pair_count[False, False]},
        "mcnemar_exact_dua_sisi": {"nilai_p": float(p_value), "pecahan": str(p_value)},
        "tarif_audit_usd_per_juta": {"masukan_luar_cache": "0.06", "masukan_cache": "0.015", "keluaran": "0.18"},
    }
    simpan(delivery / "ringkasan_pengujian.json", result)
    if arsip:
        if (ringkas["zero"]["benar"], ringkas["five"]["benar"], p_value) != (NASKAH["zero"], NASKAH["five"], NASKAH["p"]):
            raise ValueError("Angka akurasi atau McNemar berbeda dari naskah.")
        if [ringkas[k]["estimasi_biaya_usd"] for k in STRATEGI] != NASKAH["biaya"]:
            raise ValueError("Estimasi biaya berbeda dari naskah.")
        if subset != NASKAH["suara_bulat"]:
            raise ValueError("Analisis 21 kartu suara bulat berbeda dari Bab 5.")
        cocok_json("ringkasan_pengujian.json")

    ekspor(delivery, "tabel_5_2_ringkasan_kinerja.csv", ("strategi", "benar", "target", "akurasi", "macro_f1"),
           [(k, v["benar"], v["target"], v["akurasi"], v["macro_f1"]) for k, v in ringkas.items()])
    ekspor(delivery, "tabel_5_3_confusion_matrix.csv", ("strategi", "rujukan", *columns), matrices)
    ekspor(delivery, "tabel_5_4_metrik_per_kelas.csv", ("strategi", "kelas", "jumlah_kartu", "precision", "recall", "F1"), detail)
    label_bersih = {(row["id"], row["strategy"]): row["label_normalized"] for row in clean}
    features = {card["id"]: card["minute"] for card in baca(HASIL / "fitur_30_kartu_anotasi.json")}
    examples = []
    for i in ("U02", "U04", "U08", "U21"):
        context, target = features[i][:60], features[i][60:]
        examples.append((
            i, protocol["targets"][i], label_bersih[i, "zero"], label_bersih[i, "five"],
            min(bar["low"] for bar in context), max(bar["high"] for bar in context),
            min(bar["low"] for bar in target), max(bar["high"] for bar in target),
            min(bar["low"] for bar in target[:5]), max(bar["high"] for bar in target[:5]),
            target[0]["open"], target[-1]["close"], sum(Decimal(str(bar["delta"])) for bar in target)))
    ekspor(delivery, "tabel_5_5_contoh_label.csv",
           ("ID", "label_rujukan", "zero_shot", "five_shot", "konteks_terendah", "konteks_tertinggi",
            "target_terendah", "target_tertinggi", "lima_menit_terendah", "lima_menit_tertinggi",
            "target_buka", "target_tutup", "delta_btc"), examples)
    ekspor(delivery, "tabel_5_6_token_dan_estimasi_biaya.csv",
           ("strategi", "token_masukan", "token_luar_cache", "token_cache", "token_keluaran", "estimasi_biaya_usd"),
           [(s, v["token_masukan"], v["token_masukan_luar_cache"], v["token_masukan_cache"],
             v["token_keluaran"], v["estimasi_biaya_usd"]) for s, v in ringkas.items()])
    ekspor(delivery, "tabel_5_7_hasil_berpasangan.csv", ("zero_shot", "five_shot_benar", "five_shot_salah"),
           ((status, pair_count[key, True], pair_count[key, False]) for status, key in (("benar", True), ("salah", False))))
    ekspor(delivery, "tabel_c_1_label_dan_prediksi.csv",
           ("ID", "label_rujukan", "zero_shot", "five_shot", "zero_shot_benar", "five_shot_benar"),
           [(i, label, label_bersih[i, "zero"], label_bersih[i, "five"], votes[i, "zero"], votes[i, "five"])
            for i, label in protocol["targets"].items()])
    tulis_laporan(delivery, folder, not arsip, protocol, clean, result, ringkas, p_value)
    print(f"Hasil: zero-shot {ringkas['zero']['benar']}/25, five-shot {ringkas['five']['benar']}/25, "
          f"p = {p_value} ≈ {float(p_value):.8f}.")
    print(f"Ringkasan yang dapat dibaca: {delivery / 'laporan_hasil.md'}")


if __name__ == "__main__":
    main()
