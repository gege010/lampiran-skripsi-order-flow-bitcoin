from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path
import hashlib
import subprocess

ROOT = Path("eksperimen/data/paket_panel_20261112")
DAYS = [15,16,*range(20,30)]
def fetch(day):
    name=f"BTCUSDT-aggTrades-2026-10-{day:02}.zip"
    base=f"https://data.binance.vision/data/spot/daily/aggTrades/BTCUSDT/{name}"
    for suffix in (".CHECKSUM", ""):
        dest=ROOT/(name+suffix)
        if not dest.exists():
            tmp=dest.with_suffix(dest.suffix+".partial")
            subprocess.run(["curl.exe","-fLsS","--retry","2","--max-time","80",base+suffix,"-o",str(tmp)],check=True)
            tmp.replace(dest)
    checksum=(ROOT/(name+".CHECKSUM")).read_text().split()[0].lower()
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==checksum, name
    print(name,flush=True)
with ThreadPoolExecutor(max_workers=5) as pool:
    list(pool.map(fetch,DAYS))

