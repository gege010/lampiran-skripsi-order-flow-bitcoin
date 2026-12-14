"""Tahap 08 — susun 50 permintaan (25 kartu target × zero-shot dan five-shot).

Masukan : bukti/rujukan/pedoman.txt (teks sel C5–C11 lembar kerja, diperiksa tahap 06b),
          fitur_30_kartu_anotasi.json (tahap 05), rekap_anotasi_30_kartu.csv (tahap 07).
          Contoh berlabel five-shot: U01, U05, U06, U07, U09.
Keluaran: permintaan_dan_label_rujukan.json; berhenti bila berbeda dari 50 permintaan yang dikirim
          pada 24 November 2026 (bukti/pengujian_model).
Pemeriksaan pasangan: untuk setiap kartu target, permintaan zero-shot dan five-shot harus memakai
          model, parameter, instruksi sistem, dan pesan kartu target yang sama; yang berbeda hanya
          lima pasangan contoh berlabel pada five-shot.
Skripsi : Subbab 4.5.2–4.5.5, Tabel 4.7–4.9, Algoritme 4.2.
"""
import csv
import json

from bantu_umum import HASIL, LABELS, RUJUKAN, baca, cocok_json, simpan

DEMONSTRASI = ("U01", "U05", "U06", "U07", "U09")
MODEL = "deepseek-ai/DeepSeek-V4-Flash-0731"


def bangun():
    with (HASIL / "rekap_anotasi_30_kartu.csv").open(encoding="utf-8", newline="") as stream:
        rows = {r["ID"]: r for r in csv.DictReader(stream)}
    cases = {x["id"]: x for x in baca(HASIL / "fitur_30_kartu_anotasi.json")}
    rules = (RUJUKAN / "pedoman.txt").read_text(encoding="utf-8").removesuffix("\n")
    if not all(rows[i]["suara_bulat"] == "1" for i in DEMONSTRASI):
        raise ValueError("Demonstrasi harus berasal dari kartu dengan kesepakatan bulat.")
    labels = {i: r["label_mayoritas"] for i, r in rows.items()}
    demos = {i: labels[i] for i in DEMONSTRASI}
    if set(demos.values()) != set(LABELS) or set(rows) != set(cases):
        raise ValueError("Ruang label atau ID kartu berbeda.")
    columns = ("open", "high", "low", "close", "volume", "delta", "cvd")

    def sample(i):
        minute = cases[i]["minute"]
        if len(minute) != 75:
            raise ValueError(f"Panjang konteks/target salah: {i}")
        return json.dumps({"columns": columns, "target_starts_at_index": 60,
                           "candles": [[c[k] for k in columns] for c in minute]}, separators=(",", ":"))

    example_ids = list(DEMONSTRASI)
    targets = {i: labels[i] for i in sorted(set(rows) - set(example_ids))}
    requests = []
    for index, i in enumerate(targets):
        # Urutan strategi berselang-seling agar zero-shot tidak selalu dikirim lebih dulu.
        for strategy in (("zero", "five") if index % 2 == 0 else ("five", "zero")):
            messages = [{"role": "system", "content": "Klasifikasikan order flow BTCUSDT. " + rules +
                         "\nKeluarkan hanya JSON dengan kunci label dan salah satu nilai akumulasi, distribusi, "
                         "netral, atau tidak dapat dinilai sesuai pedoman."}]
            # Baris berikut sama dengan Algoritme 4.2 skripsi (baris 1-8).
            if strategy == 'five':
                for j in example_ids:
                    messages += [
                        {'role': 'user', 'content': sample(j)},
                        {'role': 'assistant',
                         'content': json.dumps({'label': labels[j]})},
                    ]
            messages.append({'role': 'user', 'content': sample(i)})
            requests.append({"id": i, "strategy": strategy, "payload": {
                "model": MODEL, "temperature": 0, "reasoning_effort": "none", "max_tokens": 64,
                "messages": messages}})
    return {"examples": demos, "targets": targets, "requests": requests}


def periksa_pasangan(protocol):
    """Pastikan pasangan zero/five hanya berbeda pada lima contoh berlabel."""
    pasangan = {}
    for q in protocol["requests"]:
        pasangan.setdefault(q["id"], {})[q["strategy"]] = q["payload"]
    if len(pasangan) != 25 or any(set(p) != {"zero", "five"} for p in pasangan.values()):
        raise ValueError("Setiap kartu target harus punya tepat satu permintaan zero-shot dan five-shot.")
    for i, p in pasangan.items():
        zero, five = p["zero"], p["five"]
        tanpa_pesan = lambda payload: {k: v for k, v in payload.items() if k != "messages"}
        contoh = five["messages"][1:-1]
        if (tanpa_pesan(zero) != tanpa_pesan(five) or len(zero["messages"]) != 2
                or zero["messages"][0] != five["messages"][0]
                or zero["messages"][-1] != five["messages"][-1] or len(contoh) != 10
                or [m["role"] for m in contoh] != ["user", "assistant"] * 5):
            raise ValueError(f"Pasangan permintaan {i} tidak sebanding.")


def main():
    result = bangun()
    periksa_pasangan(result)
    simpan(HASIL / "permintaan_dan_label_rujukan.json", result)
    cocok_json("permintaan_dan_label_rujukan.json")
    print("Preflight: 5 contoh berlabel, 25 kartu target, dan 50 permintaan identik dengan 24 November 2026; "
          "setiap pasangan hanya berbeda pada contoh berlabel.")


if __name__ == "__main__":
    main()
