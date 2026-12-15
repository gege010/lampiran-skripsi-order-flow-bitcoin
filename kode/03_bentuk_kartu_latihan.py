"""Tahap 03 — bentuk kandidat kartu latihan R01–R05 dari transaksi 12 Oktober 2026.

Asal    : skrip yang dijalankan saat penelitian (bukti/kode_asli/real.py); hanya lokasi berkas dan
          pencocokan keluaran dengan arsip yang disesuaikan.
Masukan : data_binance/arsip_latihan (aggTrades; kline 15 menit dipakai sebagai pemeriksa).
Keluaran: fitur_kandidat_latihan.json, dicocokkan dengan arsip. Lembar kerja memakai R01–R04.
Skripsi : Subbab 4.3.1 dan 4.4.1.
"""
from bantu_umum import DATA, HASIL, cocok_json
import csv
import hashlib
import io
import json
import zipfile
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

ROOT = DATA / "arsip_latihan"
DATE = "2026-10-12"
MINUTE = 60_000_000


def rows(kind):
    archive = ROOT / f"BTCUSDT-{kind}-{DATE}.zip"
    expected = Path(f"{archive}.CHECKSUM").read_text().split()[0].lower()
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == expected
    with zipfile.ZipFile(archive) as source:
        with source.open(archive.with_suffix(".csv").name) as raw:
            yield from csv.reader(io.TextIOWrapper(raw))


def aggregate(bars):
    return [
        bars[0]["open"], max(m["high"] for m in bars),
        min(m["low"] for m in bars), bars[-1]["close"],
        sum(m["volume"] for m in bars), sum(m["delta"] for m in bars),
    ]


minute = []
cvd = Decimal(0)
previous = None
first = None
count = 0
for row in rows("aggTrades"):
    trade_id, price, qty, _, _, timestamp, maker, *_ = row
    order = (int(timestamp), int(trade_id))
    assert previous is None or order > previous
    previous = order
    bucket = order[0] // MINUTE
    price, qty = Decimal(price), Decimal(qty)
    assert maker in {"True", "False"}
    delta = -qty if maker == "True" else qty
    cvd += delta
    if first is None:
        first = bucket
    if bucket == first + len(minute):
        minute.append(dict(open=price, high=price, low=price, close=price,
                           volume=qty, delta=delta, cvd=cvd))
    else:
        assert bucket == first + len(minute) - 1
        bar = minute[-1]
        bar["high"] = max(bar["high"], price)
        bar["low"] = min(bar["low"], price)
        bar["close"] = price
        bar["volume"] += qty
        bar["delta"] += delta
        bar["cvd"] = cvd
    count += 1

assert len(minute) == 1440 and first % 1440 == 0
checked = 0
for index, row in enumerate(rows("15m")):
    ts, o, h, l, c, v, *rest = row
    buy = Decimal(rest[3])
    volume = Decimal(v)
    assert int(ts) // MINUTE == first + index * 15
    assert aggregate(minute[index * 15:(index + 1) * 15]) == [
        *map(Decimal, (o, h, l, c)), volume, 2 * buy - volume,
    ]
    checked += 1
assert checked == 96

candidates = {"up": [], "down": [], "inside": [], "conflict": [], "recovery": []}
for i in range(60, 1426, 15):
    context, target = minute[i - 60:i], minute[i:i + 15]
    _, hi, lo, _, _, _ = aggregate(context)
    o, h, l, c, v, d = aggregate(target)
    span = hi - lo
    if c > hi and d < 0 and l > lo:
        candidates["conflict"].append(((c - hi) / span, i))
    if l <= lo and lo < c < hi and c > o and h < hi and d < 0:
        candidates["recovery"].append(((c - l) / span, i))
    if c > hi and d > 0:
        candidates["up"].append(((c - hi) / span, i))
    if c < lo and d < 0:
        candidates["down"].append(((lo - c) / span, i))
    if hi > h and lo < l and min(m["low"] for m in target[:5]) <= c <= max(m["high"] for m in target[:5]):
        candidates["inside"].append(((h - l) / span, i))

examples = []
for key in [*candidates, "inside"]:
    best = sorted(candidates[key], reverse=key != "inside")
    i = next((i for _, i in best if all(abs(i - used) >= 75 for used, _ in examples)), None)
    if i is None:
        continue
    start = datetime.fromtimestamp((first + i) * 60, tz=timezone.utc)
    end = datetime.fromtimestamp((first + i + 15) * 60, tz=timezone.utc)
    examples.append((i, dict(id=f"R{len(examples)+1:02}", minute=minute[i-60:i+15],
                            time=f"{DATE} · {start:%H:%M}–{end:%H:%M} UTC",
                            bars=[aggregate(minute[j:j+15]) for j in range(i-60,i+15,15)])))

payload = [case for _, case in examples]
(HASIL / "fitur_kandidat_latihan.json").write_text(json.dumps(payload, default=float), encoding="utf-8")
print(f"{count} transaksi agregat; {len(minute)} candle 1m; {checked} bar 15m cocok")
for case in payload:
    print(case["id"], case["time"])
cocok_json("fitur_kandidat_latihan.json")
