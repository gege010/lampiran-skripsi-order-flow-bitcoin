"""Tahap 08 — susun 50 permintaan berpasangan, lalu (opsional) kirim ke model melalui DeepInfra.

Asal    : skrip pengiriman yang dijalankan pada 24 November 2026 (bukti/kode_asli/runner_snapshot.py,
          tersimpan di folder run 20261124T045415Z_evaluasi_eksploratif_anotasi_1e739ced).
          Urutan dan isi pernyataannya dipertahankan. Penyesuaian hanya pada:
          (1) lokasi berkas masukan, disesuaikan dengan susunan paket;
          (2) penulisan baris dipecah agar mudah dibaca, sama dengan Algoritme 4.2 skripsi;
          (3) penjaga pengiriman: tanpa opsi --kirim-ke-deepinfra, skrip berhenti setelah permintaan
              disusun dan dicocokkan dengan preflight.json 24 November 2026, tanpa akses jaringan.
Masukan : rekap_anotasi_30_kartu.csv (tahap 07), fitur_30_kartu_anotasi.json (tahap 05), pedoman sel
          C5–C11 tab Mulai pada lembar_kerja/kosong_A04.xlsx.
Keluaran: permintaan_dan_label_rujukan.json di folder hasil. Dengan --kirim-ke-deepinfra (berbayar,
          memerlukan DEEPINFRA_API_KEY): folder run baru berisi preflight.json, NN_response.json, dan
          results.json, lalu evaluasi dengan: python kode/09_evaluasi_respons_tersimpan.py --run-baru <run>.
Skripsi : Subbab 4.5.2–4.5.5, Tabel 4.7–4.9, Algoritme 4.2.
"""
import sys
import csv
import json
from pathlib import Path
# Pustaka ini bernama flowlab.py saat pengujian 24 November 2026. Alias dipertahankan
# agar baris pengiriman tetap sama dengan skrip asli dan Algoritme 4.2.
import bantu_eksperimen as flowlab

from bantu_umum import HASIL, LEMBAR_KERJA, RUJUKAN, RUN_ASLI, baca, simpan


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')


# --- Bagian 1: baca rekap label praktisi, fitur 30 kartu, dan pedoman ---------------------------
# Rekap dari tahap 07 (isi sama dengan rekap terverifikasi 24 November 2026, bukti/rujukan/rekap_anotasi_30_kartu.csv).
rekap = HASIL / 'rekap_anotasi_30_kartu.csv'
if not rekap.is_file():
    rekap = RUJUKAN / 'rekap_anotasi_30_kartu.csv'
with open(rekap, encoding='utf-8-sig') as stream:
    rows = {r['ID']: r for r in csv.DictReader(stream)}
cases = {x['id']: x for x in json.loads((HASIL / 'fitur_30_kartu_anotasi.json').read_text(encoding='utf-8'))}
from bantu_baca_xlsx import read_book
guide_file = LEMBAR_KERJA / 'kosong_A04.xlsx'
guide = read_book(guide_file)[0]['rows']
rules = '\n'.join(r['cells'][f"C{r['row']}"] for r in guide if 5 <= r['row'] <= 11)

# --- Bagian 2: tetapkan lima contoh berlabel dan label rujukan ------------------------------------
example_ids = ['U01', 'U05', 'U06', 'U07', 'U09']
assert all(len({rows[i][k] for k in ('Jordan', 'Gambit', 'Se7en')}) == 1 for i in example_ids)
labels = {i: r['Kandidat label mayoritas'].lower() for i, r in rows.items()}
assert {labels[i] for i in example_ids} == set(flowlab.LABELS)


def sample(i):
    # Deret 75 menit (60 konteks + 15 target) dalam bentuk JSON ringkas.
    case = cases[i]
    keys = ('open', 'high', 'low', 'close', 'volume', 'delta', 'cvd')
    assert len(case['minute']) == 75
    return json.dumps({'columns': keys, 'target_starts_at_index': 60,
                       'candles': [[c[k] for k in keys] for c in case['minute']]}, separators=(',', ':'))


# --- Bagian 3: susun 50 permintaan (25 target x zero-shot dan five-shot) --------------------------
model = 'deepseek-ai/DeepSeek-V4-Flash-0731'
requests = []
for index, i in enumerate(sorted(set(rows) - set(example_ids))):
    # Urutan strategi berselang-seling antarkartu.
    for strategy in (('zero', 'five') if index % 2 == 0 else ('five', 'zero')):
        messages = [{'role': 'system', 'content': 'Klasifikasikan order flow BTCUSDT. ' + rules +
                     '\nKeluarkan hanya JSON dengan kunci label dan salah satu nilai akumulasi, distribusi, '
                     'netral, atau tidak dapat dinilai sesuai pedoman.'}]
        # Algoritme 4.2 baris 1-8: lima pasangan contoh berlabel hanya pada five-shot.
        if strategy == 'five':
            for j in example_ids:
                messages += [
                    {'role': 'user', 'content': sample(j)},
                    {'role': 'assistant',
                     'content': json.dumps({'label': labels[j]})},
                ]
        messages.append({'role': 'user', 'content': sample(i)})
        requests.append({'id': i, 'strategy': strategy,
                         'payload': {'model': model, 'temperature': 0, 'reasoning_effort': 'none',
                                     'max_tokens': 64, 'messages': messages}})
assert len(requests) == 50 and not set(example_ids) & {r['id'] for r in requests}
preflight = {'examples': {i: labels[i] for i in example_ids},
             'targets': {r['id']: labels[r['id']] for r in requests}, 'requests': requests}

# --- Penjaga paket: cocokkan dengan preflight 24 November, lalu berhenti bila tidak diminta kirim ---
if preflight != baca(RUN_ASLI / 'permintaan_dan_label_rujukan.json'):
    raise SystemExit('Permintaan yang disusun berbeda dari 50 permintaan 24 November 2026.')
simpan(HASIL / 'permintaan_dan_label_rujukan.json', preflight)
print('Preflight: 5 contoh berlabel, 25 target, dan 50 permintaan identik dengan 24 November 2026.')
if '--kirim-ke-deepinfra' not in sys.argv[1:]:
    sys.exit(0)

# --- Bagian 4: kirim permintaan, simpan respons, dan baca label (berbayar) -----------------------
run = flowlab.run_dir('evaluasi_eksploratif_anotasi')
(run / 'runner_snapshot.py').write_bytes(Path(__file__).read_bytes())
save(run / 'preflight.json', preflight)
print(run, flush=True)
results = []
key = flowlab.load_key('deepinfra')
# Algoritme 4.2 baris 9-23: kirim, simpan respons, berhenti bila status atau model tidak sesuai.
for index, request in enumerate(requests, 1):
    response = flowlab.http_json(
        'https://api.deepinfra.com/v1/openai/chat/completions',
        request['payload'], key,
    )
    save(run / f'{index:02d}_response.json', response)
    body = response.get('body') or {}
    if (
        response.get('status') != 200
        or body.get('model') != model
    ):
        print('STOP', response.get('status'),
              response.get('error'), len(results), flush=True)
        sys.exit(2)
    # Pembacaan label: JSON dengan satu kunci label dan nilai yang diizinkan (Subbab 4.6.2).
    label = None
    try:
        choice = body['choices'][0]
        value = json.loads(choice['message']['content'])
        if choice['finish_reason'] == 'stop' and set(value) == {'label'} and value['label'] in (*flowlab.LABELS, 'tidak dapat dinilai'):
            label = value['label']
    except (TypeError, ValueError, IndexError, KeyError):
        pass
    results.append({'id': request['id'], 'strategy': request['strategy'], 'reference': labels[request['id']],
                    'prediction': label, 'usage': body.get('usage'), 'estimated_cost': body.get('estimated_cost')})
    save(run / 'results.json', results)
    if index % 10 == 0: print(index, flush=True)
