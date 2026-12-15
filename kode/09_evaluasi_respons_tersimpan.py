"""Tahap 09 — baca label dari respons model, lalu hitung kinerja, uji McNemar, token, dan biaya.

Asal    : skrip normalisasi 24 November 2026 tidak tersimpan;
          ini versi paket yang dipakai 5–12 Desember 2026 untuk menghitung ulang angka naskah
          (arsip kerja penulis), sebelum penataan 14 Desember 2026.
          Baris McNemar hanya dipecah agar sama dengan Algoritme 4.3.
Masukan : tanpa opsi, 50 respons 24 November 2026 di bukti/pengujian_model;
          dengan --run-baru <folder>, respons hasil tahap 08 --kirim-ke-deepinfra.
Keluaran: laporan_hasil.md (ringkasan dalam bahasa Indonesia), ringkasan_pengujian.json,
          hasil_parser_ketat.json, hasil_parser_normalisasi.json, tabel_5_1 … tabel_5_6 (CSV).
          Run baru menulis ke <folder run>/evaluasi dan membandingkan hasilnya dengan skripsi.
Skripsi : Subbab 4.6.2–4.6.4, Algoritme 4.3, Bab 5, Lampiran C.
"""
import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from fractions import Fraction
from math import comb
from pathlib import Path
import re

from bantu_umum import HASIL, RUN_ASLI, RUJUKAN, baca, simpan
from bantu_eksperimen import LABELS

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

SKRIPSI={"zero":{"benar":15,"biaya":"0.00438834"},"five":{"benar":18,"biaya":"0.01062066"},"p":Fraction(65,128)}
NAMA={"zero":"Zero-shot","five":"Five-shot"}

def persen(x):
    return f"{float(x)*100:.1f}".replace(".",",")+"%"

def koma(x,d=4):
    return f"{float(x):.{d}f}".replace(".",",")

def tulis_laporan(folder,sumber,baru,protocol,clean,result,ringkas,p_value):
    """Tulis laporan_hasil.md: ringkasan dalam bahasa Indonesia untuk dibaca tanpa membuka JSON/CSV."""
    model=protocol["requests"][0]["payload"]["model"]
    pas=result["pasangan"]
    baris=[f"# Laporan hasil pengujian {'run baru' if baru else 'arsip 24 November 2026'}","",
        f"- Respons dibaca dari: `{sumber}`",
        f"- Model: `{model}`; 25 kartu target, setiap kartu dikirim dengan kedua strategi (50 permintaan).",
        "- Jawaban model dianggap benar bila labelnya sama dengan label yang dipilih mayoritas tiga praktisi (Lampiran B).",
        "- Sebelum label dibaca, tanda blok kode Markdown (```) di sekitar jawaban dibuang (Subbab 4.6.2). "
        "Kolom *dibaca apa adanya* menunjukkan hasil jika tanda itu tidak dibuang.","",
        "## Kinerja klasifikasi dan biaya (padanan Tabel 5.2 dan 5.6)","",
        "| Strategi | Benar | Akurasi | Macro-F1 | Benar (dibaca apa adanya) | Jawaban bertanda blok kode | Token masukan | Token keluaran | Perkiraan biaya (USD) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for k in STRATEGI:
        v=ringkas[k]
        baris.append(f"| {NAMA[k]} | {v['benar']}/{v['target']} | {persen(v['akurasi'])} | {koma(v['macro_f1'],3)} | "
            f"{v['benar_parser_ketat']}/{v['target']} | {v['respons_berpagar']} | {v['token_masukan']} | {v['token_keluaran']} | {v['estimasi_biaya_usd']} |")
    sig=p_value<Fraction(5,100)
    baris+=["","## Perbandingan berpasangan (padanan Tabel 5.7)","",
        f"- Keduanya benar: {pas['keduanya_benar']} kartu; keduanya salah: {pas['keduanya_salah']} kartu.",
        f"- Hanya *zero-shot* benar (b): {pas['hanya_zero_benar']} kartu; hanya *five-shot* benar (c): {pas['hanya_five_benar']} kartu.",
        f"- Exact McNemar test dua sisi: *p* = {p_value} = {koma(p_value,4)}.",
        "- Pada taraf 0,05: "+("proporsi klasifikasi benar kedua strategi berbeda secara signifikan." if sig else
          "bukti belum cukup untuk menyatakan bahwa proporsi klasifikasi benar kedua strategi berbeda secara signifikan."),""]
    if baru:
        lama={(r["id"],r["strategy"]):r["label_normalized"] for r in baca(RUN_ASLI/"hasil_parser_normalisasi.json")}
        baris+=["## Dibandingkan dengan hasil skripsi (jawaban 24 November 2026)","",
            "| Ukuran | Skripsi | Run ini |","|---|---:|---:|"]
        for k in STRATEGI:
            baris.append(f"| Benar {NAMA[k]} | {SKRIPSI[k]['benar']}/25 | {ringkas[k]['benar']}/25 |")
        baris.append(f"| Nilai *p* McNemar | {koma(SKRIPSI['p'])} | {koma(p_value)} |")
        for k in STRATEGI:
            baris.append(f"| Perkiraan biaya {NAMA[k]} (USD) | {SKRIPSI[k]['biaya']} | {ringkas[k]['estimasi_biaya_usd']} |")
        ubah=[(r["id"],r["strategy"],lama[r["id"],r["strategy"]],r["label_normalized"]) for r in clean
              if r["label_normalized"]!=lama[r["id"],r["strategy"]]]
        baris+=["",f"Label yang berubah dibanding 24 November: {len(ubah)} dari 50 jawaban."]
        if ubah:
            baris+=["","| Kartu | Strategi | 24 November | Run ini |","|---|---|---|---|"]
            baris+=[f"| {i} | {NAMA[s]} | {a or 'tidak valid'} | {b or 'tidak valid'} |" for i,s,a,b in ubah]
        baris+=["","Layanan model, *cache*, dan tarif dapat berubah dari waktu ke waktu, sehingga hasil baru bisa berbeda. "
            "Angka skripsi tetap memakai jawaban 24 November 2026.",""]
    pred={(r["id"],r["strategy"]):r["label_normalized"] for r in clean}
    baris+=["## Hasil per kartu (padanan Lampiran C)","","| Kartu | Label rujukan | Zero-shot | Five-shot |","|---|---|---|---|"]
    for i,ref in protocol["targets"].items():
        sel=[(pred[i,s] or "tidak valid")+(" ✓" if pred[i,s]==ref else " ✗") for s in STRATEGI]
        baris.append(f"| {i} | {ref} | {sel[0]} | {sel[1]} |")
    baris+=["","## Berkas lain di folder ini","",
        "Nama CSV mengikuti nomor tabel versi lama. Nomor tabel pada skripsi ada di kolom kanan.","",
        "| Berkas | Isi | Padanan di skripsi |","|---|---|---|",
        "| `ringkasan_pengujian.json` | Semua angka di atas dalam satu berkas | Bab 5 |",
        "| `hasil_parser_ketat.json`, `hasil_parser_normalisasi.json` | Label setiap jawaban, dibaca apa adanya dan setelah tanda blok kode dibuang | Tabel C.1 |",
        "| `tabel_5_1_ringkasan_kinerja.csv` | Benar, akurasi, dan macro-F1 per strategi | Tabel 5.2 |",
        "| `tabel_5_2_hasil_berpasangan.csv` | Benar/salah per kartu untuk kedua strategi | Tabel 5.7 |",
        "| `tabel_5_3_confusion_matrix.csv` | Label rujukan × prediksi per strategi | Tabel 5.3 |",
        "| `tabel_5_4_metrik_per_kelas.csv` | Precision, recall, dan F1 per kelas | Tabel 5.4, Gambar 5.1 |",
        "| `tabel_5_5_contoh_label.csv` | Label U02, U04, U08 | Tabel 5.5 (U21 ada di tabel per kartu di atas) |",
        "| `tabel_5_6_token_dan_estimasi_biaya.csv` | Token dan perkiraan biaya per strategi | Tabel 5.6, Gambar 5.3 |",""]
    (folder/"laporan_hasil.md").write_text("\n".join(baris),encoding="utf-8")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-baru",type=Path,
        help="Folder inferensi baru dengan preflight dan subfolder respons.")
    args=parser.parse_args()
    # --- Bagian 1: pilih sumber respons (arsip 24 November atau run baru) dan permintaannya ---
    if args.run_baru is None:
        folder,delivery=RUN_ASLI,HASIL
        protocol=baca(HASIL/"permintaan_dan_label_rujukan.json")
        if protocol!=baca(folder/"permintaan_dan_label_rujukan.json"):
            raise ValueError("Preflight respons dan preflight rekonstruksi berbeda.")
    else:
        folder=args.run_baru.resolve()
        if not (folder/"preflight.json").is_file():
            raise SystemExit(f"Folder run tidak lengkap: {folder}\n"
                "Folder harus berisi preflight.json dan NN_response.json dari tahap 08.")
        delivery=folder/"evaluasi"
        protocol=baca(folder/"preflight.json")
        if protocol!=baca(RUN_ASLI/"permintaan_dan_label_rujukan.json"):
            raise SystemExit("Permintaan pada run baru berbeda dari 50 permintaan penelitian. Evaluasi dihentikan.")
    delivery.mkdir(parents=True,exist_ok=True)
    # --- Bagian 2: baca label setiap respons (parser ketat dan setelah pagar Markdown dilepas) ---
    strict=[]
    clean=[]
    normalized=Counter()
    costs=defaultdict(lambda:{"input":0,"cache":0,"output":0,"usd":Decimal(0),"rekonstruksi_usd":Decimal(0)})
    for number,query in enumerate(protocol["requests"],1):
        # Arsip 24 November memakai respons/NN_respons_api.json; run baru memakai NN_response.json.
        src=folder/"respons"/f"{number:02d}_respons_api.json" if args.run_baru is None else folder/f"{number:02d}_response.json"
        if not src.is_file():
            raise SystemExit(f"Respons {src.name} tidak ada. Run belum lengkap; jalankan ulang tahap 08.")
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
        if args.run_baru is None and abs(fee-audit)>Decimal("1e-19"):
            raise ValueError(f"Estimasi respons berbeda dari audit historis: {src.name}")
        s=costs[key]
        s["input"]+=tokens_in
        s["cache"]+=cache
        s["output"]+=tokens_out
        s["usd"]+=fee
        s["rekonstruksi_usd"]+=audit

    if args.run_baru is None:
        if strict!=baca(RUN_ASLI/"hasil_parser_ketat.json") or clean!=baca(RUN_ASLI/"hasil_parser_normalisasi.json"):
            raise ValueError("Hasil parser ketat atau normalisasi berbeda dari arsip.")
    simpan(delivery/"hasil_parser_ketat.json",strict)
    simpan(delivery/"hasil_parser_normalisasi.json",clean)
    # --- Bagian 3: exact McNemar test (Algoritme 4.3): pasangan benar/salah per kartu,
    #     lalu peluang binomial dua sisi.: pasangan benar/salah per kartu, lalu peluang binomial dua sisi.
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

    # --- Bagian 4: akurasi, macro-F1, confusion matrix, token, dan biaya per strategi ---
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
        if args.run_baru is None:
            ringkas[mode]["rekonstruksi_tarif_audit_usd"]=format(usage["rekonstruksi_usd"],"f")
    if args.run_baru is None:
        if (ringkas["zero"]["benar"],ringkas["five"]["benar"],p_value)!=(15,18,Fraction(65,128)):
            raise ValueError("Angka akurasi atau McNemar berbeda dari naskah.")
        if [ringkas[k]["estimasi_biaya_usd"] for k in STRATEGI]!=["0.00438834","0.01062066"]:
            raise ValueError("Estimasi biaya berbeda dari naskah.")
    # --- Bagian 5: subset kartu bersuara bulat, lalu simpan ringkasan dan tabel Bab 5 ---
    rekap=HASIL/"rekap_anotasi_30_kartu.csv"
    if not rekap.is_file():
        rekap=RUJUKAN/"rekap_anotasi_30_kartu.csv"
    with rekap.open(encoding="utf-8-sig",newline="") as stream:
        unanimous=[r["ID"] for r in csv.DictReader(stream) if r["ID"] in protocol["targets"]
                   and len({r[k] for k in ("Jordan","Gambit","Se7en")})==1]
    subset={"target":len(unanimous),
            "benar":{s:sum(votes[i,s] for i in unanimous) for s in STRATEGI}}
    if args.run_baru is None and subset!={"target":21,"benar":{"zero":12,"five":16}}:
        raise ValueError("Analisis 21 kartu suara bulat berbeda dari Bab 5.")
    result={
        "subset_suara_bulat":subset,
        "regime":"arsip_24_november_2026" if args.run_baru is None else "inferensi_baru",
        "kinerja":ringkas,"pasangan":{"keduanya_benar":pair_count[True,True],
        "hanya_zero_benar":b,"hanya_five_benar":c,"keduanya_salah":pair_count[False,False]},
        "mcnemar_exact_dua_sisi":{"nilai_p":float(p_value),"pecahan":str(p_value)},
        "tarif_audit_usd_per_juta":{"masukan_luar_cache":"0.06","masukan_cache":"0.015","keluaran":"0.18"}
    }
    simpan(delivery/"ringkasan_pengujian.json",result)
    ekspor(delivery,"tabel_5_1_ringkasan_kinerja.csv",
           ("strategi","benar","target","akurasi","macro_f1"),
           [(k,v["benar"],v["target"],v["akurasi"],v["macro_f1"]) for k,v in ringkas.items()])
    ekspor(delivery,"tabel_5_2_hasil_berpasangan.csv",
           ("ID","zero_shot_benar","five_shot_benar"),
           [(i,votes[i,"zero"],votes[i,"five"]) for i in protocol["targets"]])
    ekspor(delivery,"tabel_5_3_confusion_matrix.csv",("strategi","rujukan",*columns),matrices)
    ekspor(delivery,"tabel_5_4_metrik_per_kelas.csv",("strategi","kelas","jumlah_kartu","precision","recall","F1"),detail)
    ekspor(delivery,"tabel_5_5_contoh_label.csv",("ID","label_rujukan","zero_shot","five_shot"),
           [(i,protocol["targets"][i],*(next(r["label_normalized"] for r in clean if r["id"]==i and r["strategy"]==s)
              for s in STRATEGI)) for i in ("U02","U04","U08")])
    ekspor(delivery,"tabel_5_6_token_dan_estimasi_biaya.csv",
           ("strategi","token_masukan","token_luar_cache","token_cache","token_keluaran","estimasi_biaya_usd"),
           [(s,v["token_masukan"],v["token_masukan_luar_cache"],v["token_masukan_cache"],
              v["token_keluaran"],v["estimasi_biaya_usd"]) for s,v in ringkas.items()])
    tulis_laporan(delivery,folder,args.run_baru is not None,protocol,clean,result,ringkas,p_value)
    print(f"Laporan yang dapat dibaca: {delivery/'laporan_hasil.md'}")
    print(f"Hasil: zero-shot {ringkas['zero']['benar']}/25; five-shot {ringkas['five']['benar']}/25; p={float(p_value):.8f}.")

if __name__ == "__main__":
    main()

