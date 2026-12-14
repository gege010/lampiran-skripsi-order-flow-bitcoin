"""Uji fungsi inti alur penelitian dengan contoh kecil yang hasilnya dapat dihitung dengan tangan.

Jalankan dari folder paket:  python -m unittest discover -s uji -p "uji_*.py"
(otomatis dijalankan pertama oleh jalankan_alur_penelitian.py). Tidak memerlukan internet atau arsip.

Yang diuji: pembacaan label dari jawaban model (tahap 10), pembuangan pagar blok kode Markdown,
uji McNemar eksak (tahap 10 dan 12), Fleiss' Kappa (tahap 07), interval Wilson dan aturan tertulis
Tabel 4.5 (tahap 12), serta pemeriksaan pasangan permintaan zero-shot/five-shot (tahap 08).
"""
from collections import Counter
from fractions import Fraction
import importlib
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kode"))
tahap07 = importlib.import_module("07_rekap_label_praktisi")
tahap08 = importlib.import_module("08_susun_prompt_berpasangan")
tahap10 = importlib.import_module("10_evaluasi_respons_tersimpan")
tahap12 = importlib.import_module("12_analisis_tambahan")


class UjiPembacaanLabel(unittest.TestCase):
    def test_json_sah_terbaca(self):
        self.assertEqual(tahap10.ekstrak('{"label":"netral"}', "stop"), "netral")
        self.assertEqual(tahap10.ekstrak('{"label":"tidak dapat dinilai"}', "stop"), "tidak dapat dinilai")

    def test_jawaban_tidak_sah_menjadi_none(self):
        self.assertIsNone(tahap10.ekstrak('{"label":"netral"}', "length"))          # terpotong
        self.assertIsNone(tahap10.ekstrak('{"label":"bullish"}', "stop"))           # di luar pilihan
        self.assertIsNone(tahap10.ekstrak('{"label":"netral","alasan":"x"}', "stop"))  # kunci tambahan
        self.assertIsNone(tahap10.ekstrak("netral", "stop"))                        # bukan JSON
        self.assertIsNone(tahap10.ekstrak(None, "stop"))

    def test_pagar_markdown_hanya_dibuang_bila_membungkus_seluruh_jawaban(self):
        berpagar = '```json\n{"label":"akumulasi"}\n```'
        self.assertIsNone(tahap10.ekstrak(berpagar, "stop"))                        # dibaca apa adanya
        isi, ada_pagar = tahap10.normalisasi(berpagar)
        self.assertTrue(ada_pagar)
        self.assertEqual(tahap10.ekstrak(isi, "stop"), "akumulasi")
        isi, ada_pagar = tahap10.normalisasi('Jawaban: ```json\n{"label":"akumulasi"}\n```')
        self.assertFalse(ada_pagar)
        self.assertIsNone(tahap10.ekstrak(isi, "stop"))


class UjiStatistik(unittest.TestCase):
    def test_mcnemar_eksak(self):
        # b = 3 dan c = 6: p = 2 × [C(9,0)+C(9,1)+C(9,2)+C(9,3)] / 2^9 = 2 × 130/512 = 65/128 (Bab 5).
        self.assertEqual(tahap10.mcnemar_eksak(3, 6), Fraction(65, 128))
        self.assertEqual(tahap10.mcnemar_eksak(6, 3), Fraction(65, 128))
        self.assertEqual(tahap10.mcnemar_eksak(0, 0), 1)
        self.assertEqual(tahap12.mcnemar(3, 6), tahap10.mcnemar_eksak(3, 6))

    def test_fleiss_kappa(self):
        bulat = [Counter(akumulasi=3), Counter(distribusi=3)]
        self.assertEqual(tahap07.fleiss_kappa(bulat)[0], 1)
        # Setiap kartu terbelah 1-1-1: P̄ = 0, P̄e = 1/3, κ = (0 − 1/3)/(1 − 1/3) = −1/2.
        terbelah = [Counter(akumulasi=1, distribusi=1, netral=1)] * 4
        self.assertEqual(tahap07.fleiss_kappa(terbelah), (Fraction(-1, 2), 0, Fraction(1, 3)))

    def test_interval_wilson_sesuai_naskah(self):
        self.assertEqual([round(x, 2) for x in tahap12.wilson(15, 25)], [0.41, 0.77])
        self.assertEqual([round(x, 2) for x in tahap12.wilson(18, 25)], [0.52, 0.86])


def kartu(konteks_rendah, konteks_tinggi, target):
    """Kartu sintetis: 60 menit konteks datar lalu 15 menit target dari daftar (open, high, low, close, delta)."""
    datar = [dict(open=100, high=konteks_tinggi, low=konteks_rendah, close=100, delta=0)] * 60
    bar = [dict(open=o, high=h, low=l, close=c, delta=d) for o, h, l, c, d in target]
    return {"minute": datar + bar}


class UjiAturanTertulis(unittest.TestCase):
    def test_tembus_atas_dengan_delta_positif_adalah_akumulasi(self):
        target = [(100, 101, 99, 100, 1)] * 14 + [(100, 112, 100, 111, 5)]
        self.assertEqual(tahap12.aturan(kartu(90, 110, target)), "akumulasi")

    def test_tembus_bawah_dengan_delta_negatif_adalah_distribusi(self):
        target = [(100, 101, 99, 100, -1)] * 14 + [(100, 100, 88, 89, -5)]
        self.assertEqual(tahap12.aturan(kartu(90, 110, target)), "distribusi")

    def test_tetap_di_dalam_rentang_adalah_netral(self):
        target = [(100, 102, 98, 100, 0)] * 15
        self.assertEqual(tahap12.aturan(kartu(90, 110, target)), "netral")

    def test_menyentuh_kedua_batas_tidak_memenuhi(self):
        target = [(100, 111, 89, 100, 0)] + [(100, 101, 99, 100, 0)] * 14
        self.assertEqual(tahap12.aturan(kartu(90, 110, target)), "tidak memenuhi")


class UjiPasanganPermintaan(unittest.TestCase):
    def protokol(self):
        sistem = {"role": "system", "content": "pedoman"}
        target = {"role": "user", "content": "kartu target"}
        contoh = [{"role": "user", "content": "c"}, {"role": "assistant", "content": "l"}] * 5
        payload = {"model": "m", "temperature": 0, "max_tokens": 64}
        permintaan = []
        for i in range(25):
            permintaan.append({"id": f"T{i}", "strategy": "zero", "payload": {**payload, "messages": [sistem, target]}})
            permintaan.append({"id": f"T{i}", "strategy": "five",
                               "payload": {**payload, "messages": [sistem, *contoh, target]}})
        return {"requests": permintaan}

    def test_pasangan_sebanding_lolos(self):
        tahap08.periksa_pasangan(self.protokol())

    def test_pesan_target_berbeda_ditolak(self):
        protokol = self.protokol()
        protokol["requests"][1]["payload"]["messages"][-1] = {"role": "user", "content": "kartu lain"}
        with self.assertRaises(ValueError):
            tahap08.periksa_pasangan(protokol)

    def test_parameter_berbeda_ditolak(self):
        protokol = self.protokol()
        protokol["requests"][1]["payload"]["temperature"] = 1
        with self.assertRaises(ValueError):
            tahap08.periksa_pasangan(protokol)


if __name__ == "__main__":
    unittest.main()
