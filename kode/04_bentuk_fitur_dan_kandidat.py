"""Tahap 04 — agregasi transaksi per menit dan bentuk 217 jendela kandidat.

Asal    : skrip yang dijalankan saat penelitian (bukti/kode_asli/prepare_full.py); hanya lokasi berkas
          dan pencocokan keluaran dengan arsip yang disesuaikan.
Masukan : data_binance/arsip_harian (ZIP aggTrades 15–16 dan 20–29 Oktober 2026).
Keluaran: fitur_217_jendela.json dan manifest_217_jendela.json, dicocokkan dengan arsip.
          Isinya dua kelompok yang diundi dengan satu pembangkit acak (seed 20261112):
          P = 30 jendela 15–16 Oktober untuk uji coba awal (pilot), tidak dipakai di Bab 4–5;
          U = 187 dari 190 kandidat 20–29 Oktober, sumber 30 kartu penelitian (tahap 05).
Skripsi : Subbab 4.3.2–4.3.3, Gambar 4.2–4.3, Tabel 4.4.
"""
from bantu_umum import DATA, HASIL, cocok_json
import csv, hashlib, io, json, random, zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = DATA / "arsip_harian"
UNIT = 100_000_000
STEP = 60_000_000
GROUPS = {"P": ([15, 16], 30), "U": (list(range(20, 30)), 187)}
def fixed(s):
    whole, frac = s.split(".")
    return int(whole)*UNIT + int(frac.ljust(8,"0"))
def load(day):
    date = f"2026-10-{day:02}"
    p = ROOT / f"BTCUSDT-aggTrades-{date}.zip"
    sha=hashlib.sha256(p.read_bytes()).hexdigest()
    assert sha==Path(str(p)+".CHECKSUM").read_text().split()[0].lower()
    origin=int(datetime.fromisoformat(date).replace(tzinfo=timezone.utc).timestamp())//60
    bars=[None]*1440
    cumulative=0
    prior=(-1,-1)
    count=0
    with zipfile.ZipFile(p) as z, z.open(p.with_suffix(".csv").name) as raw:
        for row in csv.reader(io.TextIOWrapper(raw)):
            ident, price, qty, _, _, ts, maker, *_ = row
            key=(int(ts),int(ident))
            assert key>prior and maker in ("True","False")
            prior=key
            i=key[0]//STEP-origin
            assert 0<=i<1440
            px, vol=fixed(price), fixed(qty)
            delta=-vol if maker=="True" else vol
            cumulative+=delta
            if bars[i] is None:
                bars[i]=[px,px,px,px,vol,delta,cumulative]
            else:
                b=bars[i]
                b[1]=max(b[1],px)
                b[2]=min(b[2],px)
                b[3]=px
                b[4]+=vol
                b[5]+=delta
                b[6]=cumulative
            count+=1
    assert all(b is not None and abs(b[5])<=b[4] for b in bars)
    assert sum(b[5] for b in bars)==bars[-1][6]
    print(date,count,flush=True)
    return date,bars,dict(date=date,sha256=sha,trade_count=count,minutes=1440)
def aggregate(b):
    return [b[0][0],max(x[1] for x in b),min(x[2] for x in b),b[-1][3],sum(x[4] for x in b),sum(x[5] for x in b)]
def clock(i):
    return f"{i//60:02}:{i%60:02}"
manifest={"seed":20261112,"strata":"tertiles of absolute target delta, ranked within block","archives":[],"cases":[]}
payload=[]
rng=random.Random(manifest["seed"])
for group,(days,size) in GROUPS.items():
    pool=[]
    for day in days:
        date,bars,source=load(day)
        manifest["archives"].append(source)
        for i in range(60,1426,75):
            pool.append((abs(aggregate(bars[i:i+15])[5]),date,i,bars))
    pool.sort(key=lambda r:r[:3])
    chosen=[]
    for k in range(3):
        stratum=pool[k*len(pool)//3:(k+1)*len(pool)//3]
        chosen.extend((row,k+1) for row in rng.sample(stratum,size//3 + (k < size%3)))
    chosen.sort(key=lambda item:item[0][1:3])
    for n,((_,date,i,bars),stratum) in enumerate(chosen,1):
        id=f"{group}{n:02}"
        window=bars[i-60:i+15]
        payload.append(dict(id=id,time=f"{date} · {clock(i)}–{clock(i+15)} UTC",
            minute=[dict(zip(("open","high","low","close","volume","delta","cvd"),(v/UNIT for v in b))) for b in window],
            bars=[[v/UNIT for v in aggregate(window[j:j+15])] for j in range(0,75,15)]))
        manifest["cases"].append(dict(id=id,date=date,context_start_minute=i-60,target_start_minute=i,end_exclusive_minute=i+15,stratum=stratum))
assert len(payload)==217
for prev,nxt in zip(manifest["cases"],manifest["cases"][1:]):
    assert prev["date"]!=nxt["date"] or prev["end_exclusive_minute"]<=nxt["context_start_minute"]
(HASIL / "fitur_217_jendela.json").write_text(json.dumps(payload,ensure_ascii=False),encoding="utf-8")
(HASIL / "manifest_217_jendela.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
cocok_json("manifest_217_jendela.json")
cocok_json("fitur_217_jendela.json")
