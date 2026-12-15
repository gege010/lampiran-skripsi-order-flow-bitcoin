import json
import random
from pathlib import Path
root=Path("eksperimen/data/paket_panel_20261112")
manifest=json.loads((root/"Manifest_Sampel.json").read_text(encoding="utf-8"))
data=json.loads(Path("tmp/paket_review/full_cases.json").read_text(encoding="utf-8"))
by_id={c["id"]:c for c in data}
rng=random.Random(20261113)
chosen=[]
for tier in (1,2,3):
    pool=[c for c in manifest["cases"] if c["id"].startswith("U") and c["stratum"]==tier]
    chosen.extend(rng.sample(pool,10))
chosen.sort(key=lambda c:(c["date"],c["target_start_minute"]))
pilot=[c for c in manifest["cases"] if c["id"].startswith("P")]
output=[by_id[c["id"]] for c in pilot]
mapping=[]
for n,c in enumerate(chosen,1):
    new=f"U{n:02}"
    mapping.append(dict(c,id=new,source_id=c["id"]))
    output.append(dict(by_id[c["id"]],id=new))
assert len(output)==60 and len({c["id"] for c in output})==60
for a,b in zip(pilot+mapping,(pilot+mapping)[1:]):
    assert a["date"]!=b["date"] or a["end_exclusive_minute"]<=b["context_start_minute"]
(root/"Manifest_Sampel_v03.json").write_text(json.dumps(dict(parent="Manifest_Sampel.json",seed=20261113,cases=pilot+mapping),indent=2),encoding="utf-8")
Path("tmp/paket_review/compact_cases.json").write_text(json.dumps(output,ensure_ascii=False),encoding="utf-8")
