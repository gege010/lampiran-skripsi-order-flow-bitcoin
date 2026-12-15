"""Perangkat eksperimen order flow. Tidak membuka rahasia ke log atau stdout.

Asal  : salinan pustaka yang dipakai pada pengujian 24 November 2026
        (bukti/kode_asli/flowlab_snapshot.py). Satu-satunya perubahan: folder run (ROOT) diarahkan
        ke folder hasil pengujian paket, bukan folder eksperimen lama.
Dipakai: tahap 02 (digest, features) dan tahap 08 (LABELS, run_dir, load_key, http_json).
"""
from __future__ import annotations
import argparse, csv, hashlib, json, math, os, platform, subprocess, sys, time, uuid
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

# Folder run diarahkan ke hasil_pengujian/<run> (penyesuaian lokasi untuk paket).
from bantu_umum import HASIL
ROOT = HASIL
LABELS = ('akumulasi', 'distribusi', 'netral')
API = 'https://api.deepseek.com'
PROVIDERS = {
    'deepseek': {'base_url':API, 'key_names':('DEEPSEEK_API_KEY',), 'default_model':'deepseek-v4-flash'},
    'deepinfra': {'base_url':'https://api.deepinfra.com/v1/openai',
                  'key_names':('DEEPINFRA_API_KEY','DEEPINFRA_TOKEN','DEEPSEEK_API_KEY'),
                  'default_model':'deepseek-ai/DeepSeek-V4-Flash-0731'},
}
BINANCE = 'https://api.binance.com/api/v3/aggTrades'

def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))

def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()

def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))

def write_json(path, value):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8') as f:
        json.dump(value, f, ensure_ascii=False, indent=2)

def stamp():
    return datetime.now(timezone.utc).isoformat()

def run_dir(stage):
    p = ROOT/'runs'/(datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'_'+stage+'_'+uuid.uuid4().hex[:8])
    p.mkdir(parents=True)
    (p/'flowlab_snapshot.py').write_bytes(Path(__file__).read_bytes())
    return p

def load_key(provider='deepseek'):
    # Runtime-only loading of the single authorized variable. Never log file contents.
    names=PROVIDERS[provider]['key_names']
    key = next((os.environ[n] for n in names if os.environ.get(n)),None)
    if not key:
        with (ROOT.parent/'.env').open(encoding='utf-8-sig') as f:
            candidates={}
            for line in f:
                name, sep, value = line.strip().removeprefix('export ').partition('=')
                if sep and name.strip() in names:
                    candidates[name.strip()]=value.strip().strip('"\'')
            key=next((candidates[n] for n in names if candidates.get(n)),None)
    if not key:
        raise ValueError('Kunci untuk provider belum tersedia; isi rahasia tidak ditampilkan.')
    return key

def _http_json_worker(url, payload=None, key=None):
    headers = {'Content-Type': 'application/json', 'User-Agent': 'Skripsi-OrderFlow/0.1'}
    if key: headers['Authorization'] = 'Bearer '+key
    req = Request(url, data=None if payload is None else canonical(payload).encode(), headers=headers)
    start = time.perf_counter()
    try:
        with urlopen(req, timeout=120) as r:
            value = json.loads(r.read()); status = r.status
        return {'status':status, 'elapsed_seconds':time.perf_counter()-start, 'body':value}
    except HTTPError as e:
        # Do not persist unknown error bodies which may echo request credentials.
        return {'status':e.code, 'elapsed_seconds':time.perf_counter()-start, 'error':'http_error'}
    except (URLError, TimeoutError, OSError) as e:
        return {'status':None, 'elapsed_seconds':time.perf_counter()-start, 'error':'network_error', 'error_type':type(e).__name__}

def http_json(url, payload=None, key=None):
    # A socket timeout alone may be extended by trickled data. Bound the whole request.
    # Credentials travel through an anonymous stdin pipe, never command-line arguments.
    start=time.perf_counter()
    try:
        p=subprocess.run([sys.executable,str(Path(__file__).resolve()),'_http_worker'],
            input=canonical({'url':url,'payload':payload,'key':key}),capture_output=True,text=True,
            encoding='utf-8',timeout=90)
        if p.returncode:raise ValueError('worker_failed')
        return json.loads(p.stdout)
    except subprocess.TimeoutExpired:
        return {'status':None,'elapsed_seconds':time.perf_counter()-start,'error':'network_error','error_type':'total_deadline_90_seconds'}
    except (ValueError,OSError):
        return {'status':None,'elapsed_seconds':time.perf_counter()-start,'error':'network_error','error_type':'worker_failed'}

def request_payload(provider,model,msg,max_tokens):
    payload={'model':model,'messages':msg,'temperature':0,'max_tokens':max_tokens,
             'response_format':{'type':'json_object'}}
    if provider=='deepseek':payload['thinking']={'type':'disabled'}
    elif provider=='deepinfra':payload['reasoning_effort']='none'
    else:raise ValueError('Provider tidak dikenal.')
    return payload

def probe(model,provider='deepseek'):
    cfg=PROVIDERS[provider];base=cfg['base_url'];model=model or cfg['default_model']
    out=run_dir('technical_probe');started=stamp()
    write_json(out/'started.json',{'stage':'technical_probe_not_research','provider':provider,
        'base_url':base,'requested_model':model,'started_at_utc':started})
    key=load_key(provider)
    models=http_json(base+'/models', key=key)
    write_json(out/'models.json', models)
    payload=request_payload(provider,model,[{'role':'user','content':'Technical connectivity test only. Return JSON {"ok":true}.'}],64)
    write_json(out/'request.json',payload)
    result=http_json(base+'/chat/completions',payload,key)
    write_json(out/'response.json',result)
    body=result.get('body',{});valid=False;reasoning_present=None;finish=None
    if result['status']==200:
        try:
            choice=body['choices'][0];finish=choice.get('finish_reason');message=choice['message']
            valid=json.loads(message['content'])=={'ok':True} and finish=='stop'
            reasoning_present=bool(message.get('reasoning_content') or message.get('reasoning'))
        except (KeyError,IndexError,TypeError,ValueError):pass
    summary={'stage':'technical_probe_not_research','provider':provider,'base_url':base,
             'started_at_utc':started,'finished_at_utc':stamp(), 'requested_model':model,
             'response_model':result.get('body',{}).get('model'), 'http_status':result['status'],
             'models_http_status':models['status'], 'usage':body.get('usage'),'valid_probe_json':valid,
             'finish_reason':finish,'returned_reasoning_present':reasoning_present,
             'python':platform.python_version(), 'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    write_json(out/'manifest.json',summary); print(canonical({'run':str(out),**summary}))
    return summary

def to_ms(s):
    d=datetime.fromisoformat(s.replace('Z','+00:00'))
    if d.tzinfo is None: raise ValueError('Waktu wajib memiliki zona UTC, misalnya 2026-10-14T00:00:00Z.')
    return int(d.timestamp()*1000)

def fetch(start,end,max_pages):
    lo,hi=to_ms(start),to_ms(end)
    if hi<=lo: raise ValueError('Rentang waktu tidak valid.')
    out=run_dir('technical_data'); rows=[]; next_id=None; complete=False
    for page in range(max_pages):
        query=f'symbol=BTCUSDT&limit=1000&'+(f'startTime={lo}&endTime={hi-1}' if next_id is None else f'fromId={next_id}')
        result=http_json(BINANCE+'?'+query)
        write_json(out/f'page_{page:05d}.json', {'url':BINANCE+'?'+query,'received_at_utc':stamp(),**result})
        if result['status']!=200: break
        batch=result['body']
        if not isinstance(batch,list): raise ValueError('Respons Binance bukan daftar.')
        if not batch: complete=True;break
        rows.extend(t for t in batch if lo<=t['T']<hi)
        if batch[-1]['T']>=hi or (next_id is None and len(batch)<1000): complete=True;break
        last=batch[-1]['a']+1
        if next_id is not None and last<=next_id: raise ValueError('Paginasi tidak maju.')
        next_id=last;time.sleep(.25)
    rows=sorted({r['a']:r for r in rows}.values(),key=lambda r:(r['T'],r['a']))
    write_json(out/'trades.json',rows)
    gaps=sum(b['a']!=a['a']+1 for a,b in zip(rows,rows[1:]))
    manifest={'stage':'technical_data_not_evaluation','symbol':'BTCUSDT','start_ms':lo,'end_ms':hi,
              'complete':complete,'aggregate_id_gaps':gaps,'rows':len(rows),'data_sha256':digest(rows),
              'created_at_utc':stamp(),'source':BINANCE}
    write_json(out/'manifest.json',manifest); print(canonical({'run':str(out),**manifest}))

def features(rows, start_ms, end_ms):
    step=900000; day=86400000
    if start_ms%day or end_ms%step: raise ValueError('Input mulai 00.00 UTC dan berakhir pada batas 15 menit.')
    ids=[r['a'] for r in rows]
    if len(ids)!=len(set(ids)):raise ValueError('Duplikasi ID transaksi.')
    ordered=sorted(rows,key=lambda r:(r['T'],r['a']))
    if any(b['a']!=a['a']+1 for a,b in zip(ordered,ordered[1:])):raise ValueError('Celah ID transaksi.')
    buckets=defaultdict(list)
    for r in ordered:
        if type(r['m']) is not bool: raise ValueError('m wajib boolean.')
        if Decimal(r['p'])<=0 or Decimal(r['q'])<=0: raise ValueError('Harga/volume tidak valid.')
        if not start_ms<=r['T']<end_ms:raise ValueError('Transaksi di luar rentang.')
        buckets[r['T']//step*step].append(r)
    bars=[];cvd=Decimal(0)
    for t in range(start_ms,end_ms,step):
        if t%day==0: cvd=Decimal(0)
        b=buckets[t]
        if not b:raise ValueError('Interval kosong: tidak diimputasi sebagai pasar netral.')
        buy=sum((Decimal(r['q']) for r in b if not r['m']),Decimal(0))
        sell=sum((Decimal(r['q']) for r in b if r['m']),Decimal(0));delta=buy-sell;cvd+=delta
        prices=[Decimal(r['p']) for r in b]
        bars.append({'start_ms':t,'end_ms':t+step,'open':str(prices[0]),'high':str(max(prices)),
                     'low':str(min(prices)),'close':str(prices[-1]),'buy_volume_btc':str(buy),
                     'sell_volume_btc':str(sell),'delta_btc':str(delta),'cvd_btc':str(cvd),
                     'price_change_pct':str((prices[-1]/prices[0]-1)*100),'aggregate_trades':len(b)})
    samples=[]
    for i in range(4,len(bars)):
        context=bars[i-4:i]
        if context[0]['start_ms']//day != bars[i]['start_ms']//day:continue
        samples.append({'sample_id':f"BTCUSDT_{bars[i]['start_ms']}",'split':'technical_only',
                        'context_start_ms':context[0]['start_ms'],'target_end_ms':bars[i]['end_ms'],
                        'context':context,'target':bars[i]})
    return bars,samples

def transform(folder):
    p=Path(folder);m=read_json(p/'manifest.json')
    if not m['complete'] or m['aggregate_id_gaps']:raise ValueError('Pengambilan belum lengkap; transformasi ditolak.')
    rows=read_json(p/'trades.json')
    if digest(rows)!=m['data_sha256']:raise ValueError('Hash data tidak sesuai.')
    bars,samples=features(rows,m['start_ms'],m['end_ms']);out=run_dir('features')
    write_json(out/'bars.json',bars);write_json(out/'samples.json',samples)
    write_json(out/'manifest.json',{'stage':'technical_features_not_evaluation','input':str(p.resolve()),
        'input_sha256':m['data_sha256'],'samples_sha256':digest(samples),'bars':len(bars),'samples':len(samples),
        'created_at_utc':stamp(),'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()})
    print(canonical({'run':str(out),'bars':len(bars),'samples':len(samples)}))

def validate_bundle(b):
    if b.get('status')!='frozen' or b.get('expert_review')!='completed':
        raise ValueError('Evaluasi utama dikunci sampai pedoman ahli dan bundle dibekukan.')
    if not b.get('approved_by') or not b.get('frozen_at_utc'):raise ValueError('Catatan keputusan pembekuan wajib.')
    if set(b['label_definitions'])!=set(LABELS) or any(not x.strip() for x in b['label_definitions'].values()):
        raise ValueError('Definisi tiga label wajib lengkap.')
    if len(b['examples'])!=5:raise ValueError('Five-shot harus tepat lima contoh.')
    if set(x['label'] for x in b['examples'])!=set(LABELS):raise ValueError('Lima contoh harus mencakup tiga kelas.')
    for e in b['examples']:
        if e['split']!='development':raise ValueError('Contoh harus dari development.')
    if not b.get('sampling_plan') or not b.get('main_sample_size_justification'):raise ValueError('Rencana sampel wajib.')

def check_test(samples,b):
    validate_bundle(b)
    ids=[s['sample_id'] for s in samples]
    if not samples or len(ids)!=len(set(ids)):raise ValueError('Sampel kosong atau ID berulang.')
    latest=max(e['target_end_ms'] for e in b['examples'])
    if latest>b['development_end_ms']:raise ValueError('Contoh melewati periode pengembangan.')
    for s in samples:
        if s['split']!='test' or s['context_start_ms']<b['development_end_ms']:
            raise ValueError('Kebocoran periode pengembangan ke data uji.')
    return True

def messages(sample,b,strategy):
    system=b['instruction']+'\nDefinisi label: '+canonical(b['label_definitions'])+'\nKeluarkan JSON persis {"label":"akumulasi|distribusi|netral"}. Jangan menambahkan kunci lain.'
    msg=[{'role':'system','content':system}]
    if strategy=='five_shot':
        for e in b['examples']:
            msg.extend([{'role':'user','content':canonical({'context':e['context'],'target':e['target']})},
                        {'role':'assistant','content':canonical({'label':e['label']})}])
    msg.append({'role':'user','content':canonical({'context':sample['context'],'target':sample['target']})})
    return msg

def classify(samples_path,bundle_path,stage,limit):
    b=read_json(bundle_path);samples=read_json(samples_path)
    if set(b['label_definitions'])!=set(LABELS) or any(not x.strip() for x in b['label_definitions'].values()):
        raise ValueError('Definisi label masih kosong; jangan mengarang label untuk menjalankan eksperimen.')
    if len(b['examples'])!=5:raise ValueError('Perbandingan five-shot memerlukan lima contoh berlabel.')
    if stage=='evaluation':check_test(samples,b)
    else:
        if any(s['split']=='test' for s in samples):raise ValueError('Data test tidak boleh untuk eksperimen pengembangan.')
    if limit and len(samples)>limit:
        if stage=='evaluation':raise ValueError('Evaluasi tidak boleh memotong sampel diam-diam.')
        samples=samples[:limit]
    provider=b.get('provider','deepseek')
    if provider not in PROVIDERS:raise ValueError('Provider tidak dikenal.')
    base=PROVIDERS[provider]['base_url']
    out=run_dir(stage);write_json(out/'bundle.json',b);write_json(out/'samples.json',samples)
    manifest={'stage':stage,'started_at_utc':stamp(),'bundle_sha256':digest(b),'dataset_sha256':digest(samples),
              'provider':provider,'base_url':base,'model_requested':b['model'],'code_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'python':platform.python_version(),'purpose':b['purpose'],'hypothesis':b['hypothesis'],
              'parent_experiment':b.get('parent_experiment'),'n':len(samples),'automatic_retries':0}
    write_json(out/'manifest.json',manifest);key=load_key(provider);results=[];response_models=set()
    for i,s in enumerate(samples):
        # Alternating order is deterministic and logged; one call per strategy per sample.
        strategies=('zero_shot','five_shot') if i%2==0 else ('five_shot','zero_shot')
        for strategy in strategies:
            payload=request_payload(provider,b['model'],messages(s,b,strategy),64)
            stem=f'{i:05d}_{strategy}';write_json(out/(stem+'_request.json'),payload)
            response=http_json(base+'/chat/completions',payload,key);write_json(out/(stem+'_response.json'),response)
            body=response.get('body',{});label=None;error=response.get('error');model=body.get('model')
            if model:response_models.add(model)
            if response['status']==200:
                try:
                    choice=body['choices'][0]
                    value=json.loads(choice['message']['content'])
                    if choice.get('finish_reason')!='stop' or set(value)!= {'label'} or value['label'] not in LABELS:
                        raise ValueError()
                    label=value['label']
                except (KeyError,IndexError,TypeError,ValueError):error='invalid_output'
            results.append({'sample_id':s['sample_id'],'strategy':strategy,'label':label,'error':error,
                            'response_model':model,'usage':body.get('usage'),'elapsed_seconds':response['elapsed_seconds']})
            write_json(out/(stem+'_record.json'),results[-1])
            if response['status']!=200 or len(response_models)>1:
                write_json(out/'results.json',results);raise ValueError('Run dihentikan karena kegagalan API atau perubahan identitas model; tidak ada retry tersembunyi.')
    write_json(out/'results.json',results);print(canonical({'run':str(out),'calls':len(results),'invalid_outputs':sum(x['label'] is None for x in results)}))

def register(bundle_path, decision, outcome):
    b=read_json(bundle_path);out=run_dir('decision')
    write_json(out/'bundle.json',b)
    write_json(out/'decision.json',{'created_at_utc':stamp(),'bundle_sha256':digest(b),'decision':decision,
        'outcome':outcome,'purpose':b['purpose'],'hypothesis':b['hypothesis'],'parent_experiment':b.get('parent_experiment'),
        'note':'Catatan keputusan pengembangan; tidak otomatis membekukan protokol.'})
    print(canonical({'run':str(out)}))

def consensus(votes):
    grouped=defaultdict(dict)
    for row in votes:
        sid,rater,label=row['sample_id'],row['rater_id'],row['label']
        if label not in LABELS:raise ValueError('Label di luar tiga kelas.')
        if rater in grouped[sid]:raise ValueError('Duplikasi penilaian.')
        grouped[sid][rater]=label
    if not grouped:raise ValueError('Belum ada penilaian.')
    panels=[set(v) for v in grouped.values()]
    if len(panels[0])<3 or any(p!=panels[0] for p in panels):raise ValueError('Panel lengkap yang sama, minimal tiga ahli, wajib untuk semua sampel.')
    n=len(panels[0]);N=len(grouped);counts=[];out=[]
    for sid,v in grouped.items():
        c=Counter(v.values());counts.append(c)
        label,k=c.most_common(1)[0]
        out.append({'sample_id':sid,'label':label if k>n/2 else None,'votes':dict(c),'included':k>n/2})
    pbar=sum((sum(c[l]**2 for l in LABELS)-n)/(n*(n-1)) for c in counts)/N
    pe=sum((sum(c[l] for c in counts)/(N*n))**2 for l in LABELS)
    return {'kappa':None if pe==1 else (pbar-pe)/(1-pe),'kappa_note':'undefined_when_expected_agreement_is_one' if pe==1 else None,
            'n_samples':N,'n_raters':n,'labels':out,'excluded_no_majority':sum(not x['included'] for x in out)}

def metrics(truth,pred):
    if len(truth)!=len(pred) or not truth:raise ValueError('Pasangan label tidak lengkap.')
    n=len(truth);correct=sum(t==p for t,p in zip(truth,pred));per={};matrix={t:{p:0 for p in LABELS+('invalid',)} for t in LABELS}
    for t,p in zip(truth,pred):matrix[t][p if p in LABELS else 'invalid']+=1
    for l in LABELS:
        tp=sum(t==l and p==l for t,p in zip(truth,pred));fp=sum(t!=l and p==l for t,p in zip(truth,pred));fn=sum(t==l and p!=l for t,p in zip(truth,pred))
        precision=tp/(tp+fp) if tp+fp else 0;recall=tp/(tp+fn) if tp+fn else 0
        per[l]={'precision':precision,'recall':recall,'f1':2*precision*recall/(precision+recall) if precision+recall else 0,'support':truth.count(l)}
    z=1.95996398454;ph=correct/n;den=1+z*z/n;center=(ph+z*z/(2*n))/den;half=z*math.sqrt(ph*(1-ph)/n+z*z/(4*n*n))/den
    return {'accuracy':ph,'accuracy_wilson95':[center-half,center+half],'per_class':per,
            'macro_f1':sum(v['f1'] for v in per.values())/3,'confusion':matrix,'invalid':sum(p not in LABELS for p in pred),
            'zero_division_policy':0}

def evaluate(run,votes_path):
    p=Path(run);m=read_json(p/'manifest.json')
    if m['stage']!='evaluation':raise ValueError('Run pengembangan/teknis tidak boleh dilaporkan sebagai evaluasi utama.')
    samples=read_json(p/'samples.json');b=read_json(p/'bundle.json');check_test(samples,b)
    with Path(votes_path).open(encoding='utf-8-sig',newline='') as f:c=consensus(list(csv.DictReader(f)))
    labels={x['sample_id']:x['label'] for x in c['labels'] if x['included']}
    if set(labels)!=set(s['sample_id'] for s in samples):raise ValueError('ID label mayoritas dan data uji harus identik; eksklusi harus ditetapkan sebelum pemanggilan model.')
    r=read_json(p/'results.json');pairs={}
    for x in r:
        k=(x['sample_id'],x['strategy'])
        if k in pairs:raise ValueError('Pasangan hasil berulang.')
        if x['error'] not in (None,'invalid_output'):raise ValueError('Run API tidak lengkap.')
        pairs[k]=x['label']
    if len(pairs)!=2*len(samples):raise ValueError('Pasangan hasil tidak lengkap.')
    ids=[s['sample_id'] for s in samples];truth=[labels[s] for s in ids];a=[pairs[(s,'zero_shot')] for s in ids];bpred=[pairs[(s,'five_shot')] for s in ids]
    ab=sum(x==t and y!=t for t,x,y in zip(truth,a,bpred));ba=sum(x!=t and y==t for t,x,y in zip(truth,a,bpred));n=ab+ba
    pv=min(1.0,2*sum(math.comb(n,k) for k in range(min(ab,ba)+1))/(2**n)) if n else 1.0
    report={'zero_shot':metrics(truth,a),'five_shot':metrics(truth,bpred),'mcnemar_exact_two_sided':{'b':ab,'c':ba,'p':pv},
            'consensus':c,'votes_sha256':hashlib.sha256(Path(votes_path).read_bytes()).hexdigest(),
            'caution':'Validitas inferensi bergantung pada independensi unit sampel dan rancangan sampling yang disepakati.'}
    out=run_dir('analysis');write_json(out/'report.json',report);print(canonical({'run':str(out)}))

def main():
    if sys.argv[1:]==['_http_worker']:
        try:
            args=json.load(sys.stdin)
            print(canonical(_http_json_worker(**args)))
            return 0
        except Exception:
            # Do not print unknown tracebacks from the credential-bearing worker.
            return 2
    p=argparse.ArgumentParser();s=p.add_subparsers(dest='command',required=True)
    q=s.add_parser('probe');q.add_argument('--model');q.add_argument('--provider',choices=list(PROVIDERS),default='deepseek')
    q=s.add_parser('fetch');q.add_argument('--start',required=True);q.add_argument('--end',required=True);q.add_argument('--max-pages',type=int,default=30)
    q=s.add_parser('transform');q.add_argument('folder')
    q=s.add_parser('classify');q.add_argument('--samples',required=True);q.add_argument('--bundle',required=True);q.add_argument('--stage',choices=['development','evaluation'],default='development');q.add_argument('--limit',type=int,default=1)
    q=s.add_parser('evaluate');q.add_argument('--run',required=True);q.add_argument('--votes',required=True)
    q=s.add_parser('register');q.add_argument('--bundle',required=True);q.add_argument('--decision',required=True);q.add_argument('--outcome',required=True)
    a=p.parse_args()
    try:
        if a.command=='probe':
            result=probe(a.model,a.provider)
            if result['http_status']!=200 or not result['valid_probe_json']:return 2
        elif a.command=='fetch':fetch(a.start,a.end,a.max_pages)
        elif a.command=='transform':transform(a.folder)
        elif a.command=='classify':classify(a.samples,a.bundle,a.stage,a.limit)
        elif a.command=='evaluate':evaluate(a.run,a.votes)
        elif a.command=='register':register(a.bundle,a.decision,a.outcome)
    except (ValueError,FileNotFoundError) as e:
        print('STOP:',str(e));return 2
    return 0

if __name__=='__main__':sys.exit(main())
