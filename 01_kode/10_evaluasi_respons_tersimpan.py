"""Tahap 10 — baca label dari 50 respons 24 November 2026, lalu hitung kinerja, McNemar, token, dan biaya.

Masukan : 05_bukti/pengujian_model/respons dan keluaran tahap 07–08.
Keluaran: ringkasan_pengujian.json, hasil_parser_ketat.json, hasil_parser_normalisasi.json,
          tabel_5_2 … tabel_5_7 dan tabel_c_1 (CSV), sesuai nomor tabel pada skripsi.
Skripsi : Subbab 4.6.2–4.6.4, Algoritme 4.3, Bab 5, Lampiran C.
"""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from fractions import Fraction
from math import comb
import re

from lokasi import HASIL, LABELS, RUN_ASLI, baca, cocok_json, simpan

ABSTENSI="tidak dapat dinilai"
STRATEGI=("zero","five")
PAGAR=re.compile(r"\A\s*\x60{3}(?:json)?[ \t]*\r?\n(.*?)\r?\n\x60{3}[ \t]*\s*\Z",re.I|re.S)
TARIF_AUDIT=(Decimal("0.06"),Decimal("0.015"),Decimal("0.18"))

def ekstrak(isi, selesai):
    import json
    try:
        item=json.loads(isi)
    except (TypeError,ValueError):
        return None
    if selesai=="stop" and isinstance(item,dict) and set(item)=={"label"}:
        val=item["label"]
        if val in (*LABELS,ABSTENSI):
            return val
    return None

def rasio(a,b):
    return Fraction(a,b) if b else Fraction(0)

def ekspor(folder, name, headers, rows):
    with (folder/name).open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(headers)
        writer.writerows(rows)

def main():
    delivery=HASIL
    cocok_json("permintaan_dan_label_rujukan.json")
    protocol=baca(HASIL/"permintaan_dan_label_rujukan.json")
    strict=[]
    clean=[]
    normalized=Counter()
    costs=defaultdict(lambda:{"input":0,"cache":0,"output":0,"usd":Decimal(0),"rekonstruksi_usd":Decimal(0)})
    for number,query in enumerate(protocol["requests"],1):
        src=RUN_ASLI/"respons"/f"{number:02d}_respons_api.json"
        response=baca(src)
        body=response.get("body") or {}
        if response.get("status")!=200 or body.get("model")!=query["payload"]["model"]:
            raise ValueError(f"Status atau model respons berbeda: {src.name}")
        choice=body["choices"][0]
        answer=choice["message"].get("content")
        finish=choice.get("finish_reason")
        fenced=PAGAR.fullmatch(answer) if isinstance(answer,str) else None
        key=query["strategy"]
        record={
            "id":query["id"],"strategy":key,"reference":protocol["targets"][query["id"]],
            "prediction":ekstrak(answer,finish),"usage":body.get("usage"),
            "estimated_cost":body.get("estimated_cost")}
        strict.append(record)
        clean.append({**record,"label_normalized":ekstrak(fenced.group(1) if fenced else answer,finish)})
        normalized[key]+=int(fenced is not None)
        usage=baca(src,parse_float=Decimal)["body"]["usage"]
        cache=usage["prompt_tokens_details"]["cached_tokens"]
        tokens_in,tokens_out=usage["prompt_tokens"],usage["completion_tokens"]
        fee=Decimal(str(usage["estimated_cost"]))
        audit=((tokens_in-cache)*TARIF_AUDIT[0]+cache*TARIF_AUDIT[1]+tokens_out*TARIF_AUDIT[2])/10**6
        if abs(fee-audit)>Decimal("1e-19"):
            raise ValueError(f"Estimasi respons berbeda dari audit historis: {src.name}")
        s=costs[key]
        s["input"]+=tokens_in
        s["cache"]+=cache
        s["output"]+=tokens_out
        s["usd"]+=fee
        s["rekonstruksi_usd"]+=audit

    simpan(delivery/"hasil_parser_ketat.json",strict)
    simpan(delivery/"hasil_parser_normalisasi.json",clean)
    cocok_json("hasil_parser_ketat.json")
    cocok_json("hasil_parser_normalisasi.json")
    votes={(row["id"],row["strategy"]):row["reference"]==row["label_normalized"] for row in clean}
    pair_count=Counter((votes[i,"zero"],votes[i,"five"]) for i in protocol["targets"])
    if len(votes)!=50 or len(protocol["targets"])!=25:
        raise ValueError("Jumlah pasangan pengujian tidak sesuai.")
    b,c=pair_count[True,False],pair_count[False,True]
    n=b+c
    p_value=min(Fraction(1),2*sum(Fraction(comb(n,j),2**n) for j in range(min(b,c)+1)))

    ringkas={}
    detail=[]
    matrices=[]
    columns=(*LABELS,ABSTENSI,"tidak valid")
    for mode in STRATEGI:
        samples=[row for row in clean if row["strategy"]==mode]
        correct=sum(row["reference"]==row["label_normalized"] for row in samples)
        strict_correct=sum(row["reference"]==row["prediction"] for row in samples)
        matrix=Counter((row["reference"],row["label_normalized"] or "tidak valid") for row in samples)
        f1=[]
        for label in LABELS:
            ref_count=sum(matrix[label,k] for k in columns)
            pred_count=sum(matrix[k,label] for k in LABELS)
            true=matrix[label,label]
            hit=rasio(2*true,pred_count+ref_count)
            detail.append((mode,label,ref_count,float(rasio(true,pred_count)),float(rasio(true,ref_count)),float(hit)))
            f1.append(hit)
            matrices.append((mode,label,*(matrix[label,k] for k in columns)))
        usage=costs[mode]
        ringkas[mode]={
            "benar":correct,"target":len(samples),"akurasi":float(rasio(correct,len(samples))),
            "macro_f1":float(sum(f1)/len(f1)),
            "benar_parser_ketat":strict_correct,"respons_berpagar":normalized[mode],
            "abstensi":sum(row["label_normalized"]==ABSTENSI for row in samples),
            "token_masukan":usage["input"],"token_masukan_cache":usage["cache"],
            "token_masukan_luar_cache":usage["input"]-usage["cache"],"token_keluaran":usage["output"],
            "estimasi_biaya_usd":format(usage["usd"].quantize(Decimal("0.00000001")),"f"),
            "estimasi_respons_tanpa_pembulatan_usd":format(usage["usd"],"f")}
        ringkas[mode]["rekonstruksi_tarif_audit_usd"]=format(usage["rekonstruksi_usd"],"f")
    with (HASIL/"rekap_anotasi_30_kartu.csv").open(encoding="utf-8",newline="") as stream:
        unanimous=[r["ID"] for r in csv.DictReader(stream) if r["ID"] in protocol["targets"]
                   and r["suara_bulat"]=="1"]
    subset={"target":len(unanimous),
            "benar":{s:sum(votes[i,s] for i in unanimous) for s in STRATEGI}}
    result={
        "subset_suara_bulat":subset,
        "regime":"arsip_24_november_2026",
        "kinerja":ringkas,"pasangan":{"keduanya_benar":pair_count[True,True],
        "hanya_zero_benar":b,"hanya_five_benar":c,"keduanya_salah":pair_count[False,False]},
        "mcnemar_exact_dua_sisi":{"nilai_p":float(p_value),"pecahan":str(p_value)},
        "tarif_audit_usd_per_juta":{"masukan_luar_cache":"0.06","masukan_cache":"0.015","keluaran":"0.18"}
    }
    simpan(delivery/"ringkasan_pengujian.json",result)
    cocok_json("ringkasan_pengujian.json")
    ekspor(delivery,"tabel_5_2_ringkasan_kinerja.csv",
           ("strategi","benar","target","akurasi","macro_f1"),
           [(k,v["benar"],v["target"],v["akurasi"],v["macro_f1"]) for k,v in ringkas.items()])
    ekspor(delivery,"tabel_5_3_confusion_matrix.csv",("strategi","rujukan",*columns),matrices)
    ekspor(delivery,"tabel_5_4_metrik_per_kelas.csv",("strategi","kelas","jumlah_kartu","precision","recall","F1"),detail)
    normalized_labels={(row["id"],row["strategy"]): row["label_normalized"] for row in clean}
    predictions=[
        (i, label, normalized_labels[i,"zero"], normalized_labels[i,"five"], votes[i,"zero"], votes[i,"five"])
        for i,label in protocol["targets"].items()
    ]
    features={card["id"]:card["minute"] for card in baca(HASIL/"fitur_30_kartu_anotasi.json")}
    examples=[]
    for i in ("U02","U04","U08","U21"):
        context, target = features[i][:60], features[i][60:]
        examples.append((
            i, protocol["targets"][i], normalized_labels[i,"zero"], normalized_labels[i,"five"],
            min(bar["low"] for bar in context), max(bar["high"] for bar in context),
            min(bar["low"] for bar in target), max(bar["high"] for bar in target),
            min(bar["low"] for bar in target[:5]), max(bar["high"] for bar in target[:5]),
            target[0]["open"], target[-1]["close"],
            sum(Decimal(str(bar["delta"])) for bar in target),
        ))
    ekspor(delivery,"tabel_5_5_contoh_label.csv",
           ("ID","label_rujukan","zero_shot","five_shot","konteks_terendah","konteks_tertinggi",
            "target_terendah","target_tertinggi","lima_menit_terendah","lima_menit_tertinggi",
            "target_buka","target_tutup","delta_btc"),examples)
    ekspor(delivery,"tabel_5_6_token_dan_estimasi_biaya.csv",
           ("strategi","token_masukan","token_luar_cache","token_cache","token_keluaran","estimasi_biaya_usd"),
           [(s,v["token_masukan"],v["token_masukan_luar_cache"],v["token_masukan_cache"],
              v["token_keluaran"],v["estimasi_biaya_usd"]) for s,v in ringkas.items()])
    ekspor(delivery,"tabel_5_7_hasil_berpasangan.csv",
           ("zero_shot","five_shot_benar","five_shot_salah"),
           ((status,pair_count[key,True],pair_count[key,False]) for status,key in (
               ("benar",True),("salah",False))))
    ekspor(delivery,"tabel_c_1_label_dan_prediksi.csv",
           ("ID","label_rujukan","zero_shot","five_shot","zero_shot_benar","five_shot_benar"),
           predictions)
    print(f"Hasil: zero-shot {ringkas['zero']['benar']}/25, five-shot {ringkas['five']['benar']}/25, p={float(p_value):.8f}.")

if __name__ == "__main__":
    main()
