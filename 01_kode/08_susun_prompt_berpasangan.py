"""Tahap 08 — susun 50 permintaan (25 target × zero-shot dan five-shot).

Masukan : 05_bukti/rujukan/pedoman.txt, fitur_30_kartu_anotasi.json, label mayoritas tahap 07.
          Contoh berlabel: U01, U05, U06, U07, U09.
Keluaran: permintaan_dan_label_rujukan.json; berhenti bila berbeda dari permintaan 24 November 2026.
Skripsi : Subbab 4.5.2–4.5.5, Tabel 4.7–4.9, Algoritme 4.2.
"""
import csv
import json
from lokasi import HASIL, LABELS, RUJUKAN, baca, cocok_json, simpan

DEMONSTRASI = ("U01","U05","U06","U07","U09")
MODEL = "deepseek-ai/DeepSeek-V4-Flash-0731"

def bangun():
    with (HASIL/"rekap_anotasi_30_kartu.csv").open(encoding="utf-8",newline="") as stream:
        rows={r["ID"]:r for r in csv.DictReader(stream)}
    cases={x["id"]:x for x in baca(HASIL/"fitur_30_kartu_anotasi.json")}
    rules=(RUJUKAN/"pedoman.txt").read_text(encoding="utf-8").removesuffix("\n")
    if not all(rows[i]["suara_bulat"]=="1" for i in DEMONSTRASI):
        raise ValueError("Demonstrasi harus berasal dari kartu dengan kesepakatan bulat.")
    labels={i:r["label_mayoritas"] for i,r in rows.items()}
    demos={i:labels[i] for i in DEMONSTRASI}
    if set(demos.values())!=set(LABELS) or set(rows)!=set(cases):
        raise ValueError("Ruang label atau ID kartu berbeda.")
    columns=("open","high","low","close","volume","delta","cvd")
    def sample(i):
        minute=cases[i]["minute"]
        if len(minute)!=75:
            raise ValueError(f"Panjang konteks/target salah: {i}")
        return json.dumps({"columns":columns,"target_starts_at_index":60,
                           "candles":[[c[k] for k in columns] for c in minute]},separators=(",",":"))
    targets={i:labels[i] for i in sorted(set(rows)-set(DEMONSTRASI))}
    requests=[]
    for index,i in enumerate(targets):
        for strategy in (("zero","five") if index%2==0 else ("five","zero")):
            messages=[{"role":"system","content":"Klasifikasikan order flow BTCUSDT. "+rules+
                       "\nKeluarkan hanya JSON dengan kunci label dan salah satu nilai akumulasi, distribusi, netral, atau tidak dapat dinilai sesuai pedoman."}]
            if strategy=="five":
                for j in DEMONSTRASI:
                    messages.extend([{"role":"user","content":sample(j)},
                                     {"role":"assistant","content":json.dumps({"label":demos[j]})}])
            messages.append({"role":"user","content":sample(i)})
            requests.append({"id":i,"strategy":strategy,"payload":{"model":MODEL,"temperature":0,
                             "reasoning_effort":"none","max_tokens":64,"messages":messages}})
    return {"examples":demos,"targets":targets,"requests":requests}

def main():
    result=bangun()
    simpan(HASIL/"permintaan_dan_label_rujukan.json",result)
    cocok_json("permintaan_dan_label_rujukan.json")
    print("Preflight: 5 demonstrasi, 25 target, dan 50 payload identik.")

if __name__ == "__main__":
    main()
