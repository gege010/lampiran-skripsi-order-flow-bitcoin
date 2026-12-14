"""Tahap 09 — kirim ulang 50 permintaan penelitian ke model melalui DeepInfra (opsional, berbayar).

Hasil skripsi TIDAK memakai tahap ini; hasil skripsi memakai 50 respons 24 November 2026 yang
tersimpan di bukti/pengujian_model/respons. Tahap ini disediakan untuk menguji ulang model.

Syarat   : opsi --kirim-ke-deepinfra DAN variabel lingkungan DEEPINFRA_API_KEY. Bila salah satu
           tidak ada, tahap berhenti sebelum membuat folder atau menghubungi jaringan.
           Kunci API tidak pernah ditulis ke berkas, log, atau argumen baris perintah.
Masukan  : permintaan_dan_label_rujukan.json dari tahap 08 (folder hasil yang sama); isinya harus
           identik dengan permintaan 24 November 2026.
Keluaran : <folder hasil>/kirim_ulang/<tanggal_jam>/
             permintaan_dan_label_rujukan.json  salinan 50 permintaan yang dikirim
             konfigurasi_run.json               waktu, alamat API, model, jumlah permintaan
             respons/NN_respons_api.json         status, isi jawaban, token, dan estimasi biaya
Lanjutan : python kode/10_evaluasi_respons_tersimpan.py --run-baru <folder run>
           (otomatis bila memakai: python jalankan_alur_penelitian.py --kirim-ulang-ke-model).
Skripsi  : Subbab 4.5.5 dan 4.6.1. Baris 9–23 Algoritme 4.2 dikutip dari skrip pengiriman 24 November
           2026 (bukti/kode_asli/runner_snapshot.py, tidak ikut repositori publik karena memuat nama
           panggilan praktisi). Tahap ini mengulang langkah yang sama: kirim, simpan respons, lalu
           berhenti bila status bukan 200 atau ID model berbeda.
"""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from bantu_umum import HASIL, RUJUKAN, baca, sidik_json, simpan

URL = "https://api.deepinfra.com/v1/openai/chat/completions"
NAMA_PERMINTAAN = "permintaan_dan_label_rujukan.json"
BATAS_WAKTU_DETIK = 90
PETUNJUK = {401: "Kunci API tidak valid atau kedaluwarsa.", 402: "Saldo DeepInfra tidak cukup.",
            404: "Model tidak lagi tersedia dengan nama ini.",
            400: "Parameter ditolak layanan, misalnya reasoning_effort=\"none\".",
            422: "Parameter ditolak layanan, misalnya reasoning_effort=\"none\".",
            429: "Batas laju terlampaui; tunggu sebentar lalu jalankan ulang."}


def _kirim_langsung(url, payload, key):
    """Satu permintaan HTTP. Badan galat tidak disimpan karena dapat memantulkan data permintaan."""
    headers = {"Content-Type": "application/json", "User-Agent": "Skripsi-OrderFlow/0.1",
               "Authorization": "Bearer " + key}
    data = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    mulai = time.perf_counter()
    try:
        with urlopen(Request(url, data=data, headers=headers), timeout=120) as r:
            body, status = json.loads(r.read()), r.status
        return {"status": status, "elapsed_seconds": time.perf_counter() - mulai, "body": body}
    except HTTPError as e:
        return {"status": e.code, "elapsed_seconds": time.perf_counter() - mulai, "error": "http_error"}
    except (URLError, TimeoutError, OSError) as e:
        return {"status": None, "elapsed_seconds": time.perf_counter() - mulai, "error": "network_error",
                "error_type": type(e).__name__}


def kirim(url, payload, key):
    """Jalankan _kirim_langsung di proses anak dengan batas waktu total 90 detik.

    Batas waktu soket saja dapat terus diperpanjang oleh data yang menetes, jadi seluruh permintaan
    dibatasi dari luar. Kunci dikirim lewat stdin, bukan argumen, agar tidak terlihat di daftar proses.
    """
    mulai = time.perf_counter()
    try:
        p = subprocess.run([sys.executable, str(Path(__file__).resolve()), "_pekerja_http"],
                           input=json.dumps({"url": url, "payload": payload, "key": key}),
                           capture_output=True, text=True, encoding="utf-8", timeout=BATAS_WAKTU_DETIK)
        if p.returncode:
            raise ValueError("pekerja gagal")
        return json.loads(p.stdout)
    except subprocess.TimeoutExpired:
        return {"status": None, "elapsed_seconds": time.perf_counter() - mulai, "error": "network_error",
                "error_type": "total_deadline_90_seconds"}
    except (ValueError, OSError):
        return {"status": None, "elapsed_seconds": time.perf_counter() - mulai, "error": "network_error",
                "error_type": "worker_failed"}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--kirim-ke-deepinfra", action="store_true",
                        help="Kirim 50 permintaan dan simpan respons sebagai run baru. Dapat mengenakan biaya.")
    args = parser.parse_args()
    if not args.kirim_ke_deepinfra:
        parser.error("Tambahkan --kirim-ke-deepinfra jika ingin melakukan pemanggilan baru.")
    key = os.environ.get("DEEPINFRA_API_KEY")
    if not key:
        parser.error("Variabel lingkungan DEEPINFRA_API_KEY belum diisi. "
                     "Di PowerShell: $env:DEEPINFRA_API_KEY = \"<kunci>\"")
    sumber = HASIL / NAMA_PERMINTAAN
    if not sumber.is_file():
        parser.error(f"{NAMA_PERMINTAAN} belum ada di {HASIL}. Jalankan tahap 05–08 lebih dulu, "
                     "atau pakai: python jalankan_alur_penelitian.py --kirim-ulang-ke-model")
    protocol = baca(sumber)
    if sidik_json(protocol) != baca(RUJUKAN / "sha256_keluaran.json")[NAMA_PERMINTAAN]:
        raise SystemExit(f"Permintaan di {sumber} berbeda dari 50 permintaan penelitian. Pengiriman dibatalkan.")
    requests = protocol["requests"]
    mulai = datetime.now().astimezone()
    run = HASIL / "kirim_ulang" / mulai.strftime("%Y-%m-%d_%H-%M-%S")
    run.mkdir(parents=True)
    simpan(run / NAMA_PERMINTAAN, protocol)
    simpan(run / "konfigurasi_run.json", {"mulai": mulai.isoformat(), "url": URL,
                                          "model": requests[0]["payload"]["model"],
                                          "jumlah_permintaan": len(requests)})
    folder_respons = run / "respons"
    folder_respons.mkdir()
    print(f"Mengirim {len(requests)} permintaan ke {requests[0]['payload']['model']}. Run: {run}", flush=True)
    for nomor, entry in enumerate(requests, 1):
        payload = entry["payload"]
        response = kirim(URL, payload, key)
        simpan(folder_respons / f"{nomor:02d}_respons_api.json", response)
        body = response.get("body") or {}
        if response.get("status") != 200 or body.get("model") != payload["model"]:
            if response.get("status") == 200:
                alasan = f"model yang menjawab berbeda: {body.get('model')}"
            elif response.get("status"):
                alasan = f"status HTTP {response.get('status')}"
            else:
                alasan = f"tidak ada respons ({response.get('error_type') or response.get('error')})"
            raise SystemExit(f"Pengujian berhenti pada permintaan {nomor:02d} ({entry['id']} {entry['strategy']}): "
                             f"{alasan}. {PETUNJUK.get(response.get('status'), '')}\n"
                             f"Respons yang sudah diterima tersimpan di {run}")
        print(f"{nomor:02d}/{len(requests)} {entry['id']} {entry['strategy']}-shot selesai", flush=True)
    print(f"Run baru tersimpan di {run}")
    print(f"Evaluasi: python kode/10_evaluasi_respons_tersimpan.py --run-baru \"{run}\"")


if __name__ == "__main__":
    if sys.argv[1:] == ["_pekerja_http"]:
        perintah = json.loads(sys.stdin.read())
        print(json.dumps(_kirim_langsung(perintah["url"], perintah["payload"], perintah["key"])))
    else:
        main()
