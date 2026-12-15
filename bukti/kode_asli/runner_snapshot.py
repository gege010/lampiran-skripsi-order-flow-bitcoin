import sys
import csv
import json
from pathlib import Path
import flowlab

def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')

with open('output/Rekap_Anotasi_Terverifikasi_2026-11-24.csv', encoding='utf-8-sig') as stream:
    rows = {r['ID']: r for r in csv.DictReader(stream)}
cases = {x['id']: x for x in json.loads(Path('tmp/paket_review/compact_cases.json').read_text(encoding='utf-8'))}
from inspect_practitioner_returns import read_book
guide_file = next(Path('output').glob('Paket_Penilaian_A04_*_v04.xlsx'))
guide = read_book(guide_file)[0]['rows']
rules = '\n'.join(r['cells'][f"C{r['row']}"] for r in guide if 5 <= r['row'] <= 11)
example_ids = ['U01','U05','U06','U07','U09']
assert all(len({rows[i][k] for k in ('Jordan','Gambit','Se7en')}) == 1 for i in example_ids)
labels = {i: r['Kandidat label mayoritas'].lower() for i,r in rows.items()}
assert {labels[i] for i in example_ids} == set(flowlab.LABELS)
def sample(i):
    case=cases[i]
    keys=('open','high','low','close','volume','delta','cvd')
    assert len(case['minute'])==75
    return json.dumps({'columns':keys,'target_starts_at_index':60,'candles':[[c[k] for k in keys] for c in case['minute']]},separators=(',',':'))
model='deepseek-ai/DeepSeek-V4-Flash-0731'
requests=[]
for index,i in enumerate(sorted(set(rows)-set(example_ids))):
    for strategy in (('zero','five') if index%2==0 else ('five','zero')):
        messages=[{'role':'system','content':'Klasifikasikan order flow BTCUSDT. '+rules+'\nKeluarkan hanya JSON dengan kunci label dan salah satu nilai akumulasi, distribusi, netral, atau tidak dapat dinilai sesuai pedoman.'}]
        if strategy=='five':
            for j in example_ids:
                messages += [{'role':'user','content':sample(j)},{'role':'assistant','content':json.dumps({'label':labels[j]})}]
        messages.append({'role':'user','content':sample(i)})
        requests.append({'id':i,'strategy':strategy,'payload':{'model':model,'temperature':0,'reasoning_effort':'none','max_tokens':64,'messages':messages}})
assert len(requests)==50 and not set(example_ids)&{r['id'] for r in requests}
run=flowlab.run_dir('evaluasi_eksploratif_anotasi')
(run/'runner_snapshot.py').write_bytes(Path(__file__).read_bytes())
save(run/'preflight.json',{'examples':{i:labels[i] for i in example_ids},'targets':{r['id']:labels[r['id']] for r in requests},'requests':requests})
print(run,flush=True)
results=[]
key=flowlab.load_key('deepinfra')
for index,request in enumerate(requests,1):
    response=flowlab.http_json('https://api.deepinfra.com/v1/openai/chat/completions',request['payload'],key)
    save(run/f'{index:02d}_response.json',response)
    body=response.get('body') or {}
    if response.get('status')!=200 or body.get('model')!=model:
        print('STOP',response.get('status'),response.get('error'),len(results),flush=True)
        sys.exit(2)
    label=None
    try:
        choice=body['choices'][0]
        value=json.loads(choice['message']['content'])
        if choice['finish_reason']=='stop' and set(value)=={'label'} and value['label'] in (*flowlab.LABELS, 'tidak dapat dinilai'):
            label=value['label']
    except (TypeError,ValueError,IndexError,KeyError):
        pass
    results.append({'id':request['id'],'strategy':request['strategy'],'reference':labels[request['id']],'prediction':label,'usage':body.get('usage'),'estimated_cost':body.get('estimated_cost')})
    save(run/'results.json',results)
    if index%10==0: print(index,flush=True)


