"""Jalankan seluruh alur penelitian dan simpan hasilnya di hasil_pengujian/<tanggal_jam>/.

Perintah dasar (tanpa internet, tanpa biaya, ±1 menit):
    python jalankan_alur_penelitian.py

Setiap tahap mengulang perhitungan dari arsip lalu mencocokkannya dengan hasil penelitian; alur
berhenti pada tahap pertama yang berbeda. Hasil utamanya dapat dibaca di laporan_hasil.md.

Pilihan:
    --dari-arsip             unduh arsip transaksi Binance yang belum ada (±155 MiB), lalu bentuk
                             ulang kartu dari transaksi mentah (tahap 03–05)
    --grafik                 buat Gambar 5.1–5.3 (perlu Matplotlib: pip install -r requirements-grafik.txt)
    --kirim-ulang-ke-model   kirim ulang 50 permintaan ke DeepInfra (berbayar, perlu DEEPINFRA_API_KEY),
                             lalu evaluasi jawaban baru dan bandingkan dengan hasil skripsi
    --bangun-lembar-kerja    buat ulang tiga lembar kerja dengan Node.js (perlu @oai/artifact-tool)
"""
import argparse
from datetime import datetime
import json
import os
from pathlib import Path
from shutil import copyfile
import subprocess
import sys

PAKET = Path(__file__).resolve().parent
KODE = PAKET / "kode"
TAHAP = {
    "01": "01_periksa_keutuhan_berkas.py", "02": "02_periksa_data_api_binance.py",
    "03": "03_bentuk_kartu_latihan.py", "04": "04_bentuk_fitur_dan_kandidat.py",
    "05": "05_pilih_30_kartu_anotasi.py", "06a": "06a_buat_lembar_kerja.mjs",
    "06b": "06b_periksa_lembar_kerja.py", "07": "07_rekap_label_praktisi.py",
    "08": "08_susun_dan_kirim_permintaan.py", "09": "09_evaluasi_respons_tersimpan.py",
    "10": "10_analisis_tambahan.py", "11": "11_buat_grafik_bab5.py",
}


def arsip_binance_lengkap():
    manifest = json.loads((PAKET / "manifest_sumber.json").read_text(encoding="utf-8"))
    return all((PAKET / jalur).is_file() for jalur, item in manifest.items() if "url" in item)


def folder_baru():
    nama = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    folder = PAKET / "hasil_pengujian" / nama
    n = 2
    while folder.exists():
        folder = PAKET / "hasil_pengujian" / f"{nama}_{n}"
        n += 1
    folder.mkdir(parents=True)
    return folder


def main():
    # Ringkasan memuat karakter non-ASCII; pastikan tetap tercetak bila keluaran diarahkan ke berkas.
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dari-arsip", action="store_true", help="Unduh arsip Binance yang belum ada dan bentuk ulang kartu.")
    ap.add_argument("--grafik", action="store_true", help="Buat Gambar 5.1–5.3 dengan Matplotlib.")
    ap.add_argument("--kirim-ulang-ke-model", "--inferensi-baru", dest="kirim_ulang", action="store_true",
                    help="Kirim ulang 50 permintaan ke DeepInfra lalu evaluasi (berbayar).")
    ap.add_argument("--bangun-lembar-kerja", action="store_true", help="Buat ulang lembar kerja dengan Node.js.")
    ap.add_argument("--node", default="node", help="Program Node.js untuk --bangun-lembar-kerja.")
    ap.add_argument("--node-modules", default=os.environ.get("SKRIPSI_NODE_MODULES"),
                    help="Folder node_modules yang berisi @oai/artifact-tool dan sharp.")
    ap.add_argument("--python-grafik", default=sys.executable, help="Python yang memiliki Matplotlib.")
    args = ap.parse_args()
    if args.bangun_lembar_kerja and not args.node_modules:
        ap.error("--bangun-lembar-kerja memerlukan --node-modules atau SKRIPSI_NODE_MODULES.")
    if args.kirim_ulang and not os.environ.get("DEEPINFRA_API_KEY"):
        ap.error("--kirim-ulang-ke-model memerlukan DEEPINFRA_API_KEY. Di PowerShell: $env:DEEPINFRA_API_KEY = \"<kunci>\"")

    folder = folder_baru()
    env = dict(os.environ, SKRIPSI_HASIL=str(folder), PYTHONIOENCODING="utf-8", PYTHONUTF8="1",
               PYTHONDONTWRITEBYTECODE="1")
    if args.node_modules:
        env["SKRIPSI_NODE_MODULES"] = str(Path(args.node_modules).resolve())

    with (folder / "log_pengujian.txt").open("w", encoding="utf-8") as log:
        def jalankan(judul, perintah, cwd=KODE):
            header = f"\n=== {judul} ==="
            print(header, flush=True)
            log.write(header + "\n")
            with subprocess.Popen(perintah, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True, encoding="utf-8", errors="replace") as proses:
                for baris in proses.stdout:
                    print(baris, end="", flush=True)
                    log.write(baris)
                if proses.wait() != 0:
                    raise SystemExit(f"\nAlur berhenti pada: {judul}. Catatan lengkap: {folder / 'log_pengujian.txt'}")

        def tahap(kode, *opsi, python=sys.executable):
            jalankan(f"Tahap {kode} · {TAHAP[kode]}", [python, str(KODE / TAHAP[kode]), *opsi])

        tahap("01", *(["--unduh-arsip-hilang"] if args.dari_arsip else []))
        if (PAKET / "bukti" / "endpoint_lengkap").is_dir():
            tahap("02")
        else:
            pesan = "\n=== Tahap 02 dilewati ===\nBukti uji API Binance (bukti/endpoint_*) tidak disertakan pada salinan ini.\n"
            print(pesan, flush=True)
            log.write(pesan)
        if arsip_binance_lengkap():
            tahap("03")
            tahap("04")
            tahap("05")
        else:
            for nama in ("fitur_30_kartu_anotasi.json", "fitur_kandidat_latihan.json"):
                if (PAKET / "bukti" / "rujukan" / nama).is_file():
                    copyfile(PAKET / "bukti" / "rujukan" / nama, folder / nama)
            pesan = ("\n=== Tahap 03–05 dilewati ===\nArsip Binance belum diunduh; kartu diambil dari bukti/rujukan. "
                     "Pakai --dari-arsip untuk membentuk ulang kartu dari transaksi.\n")
            print(pesan, flush=True)
            log.write(pesan)
        if args.bangun_lembar_kerja:
            jalankan(f"Tahap 06a · {TAHAP['06a']}", [args.node, str(KODE / TAHAP["06a"])])
        tahap("06b", *(["--bandingkan-rekonstruksi"] if args.bangun_lembar_kerja else []))
        for kode in ("07", "08", "09", "10"):
            tahap(kode)
        if args.grafik:
            tahap("11", python=args.python_grafik)
        laporan = [folder / "laporan_hasil.md"]
        if args.kirim_ulang:
            tahap("08", "--kirim-ke-deepinfra")
            run = sorted((folder / "runs").iterdir())[-1]
            tahap("09", "--run-baru", str(run))
            laporan.append(run / "evaluasi" / "laporan_hasil.md")
        log.write("\nAlur selesai.\n")

    ringkasan = json.loads((folder / "ringkasan_pengujian.json").read_text(encoding="utf-8"))
    anotasi = json.loads((folder / "ringkasan_anotasi.json").read_text(encoding="utf-8"))
    k = ringkasan["kinerja"]
    print("\nAlur selesai; semua tahap cocok dengan hasil penelitian.")
    print(f"  Fleiss' Kappa      : {anotasi['pecahan']} ≈ {anotasi['fleiss_kappa']:.3f}")
    print(f"  Akurasi zero-shot  : {k['zero']['benar']}/25    five-shot: {k['five']['benar']}/25")
    print(f"  McNemar (dua sisi) : p = {ringkasan['mcnemar_exact_dua_sisi']['pecahan']} "
          f"≈ {ringkasan['mcnemar_exact_dua_sisi']['nilai_p']:.3f}")
    print(f"Folder hasil: {folder}")
    for path in laporan:
        print(f"Baca ringkasan: {path}")


if __name__ == "__main__":
    main()
