"""Pembaca XLSX sederhana tanpa pustaka tambahan (hanya zipfile dan xml.etree).

baca_workbook(path) mengembalikan daftar tab; setiap tab berisi nama, isi sel yang tidak kosong per
baris, dan daftar rumus beserta nilai tersimpannya. Dipakai tahap 06b untuk memeriksa lembar kerja.
"""
import posixpath
import zipfile
from xml.etree import ElementTree

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}


def _teks(elemen):
    return "".join(t.text or "" for t in elemen.findall(".//m:t", NS))


def baca_workbook(path):
    hasil = []
    with zipfile.ZipFile(path) as z:
        teks_bersama = []
        if "xl/sharedStrings.xml" in z.namelist():
            akar = ElementTree.fromstring(z.read("xl/sharedStrings.xml"))
            teks_bersama = [_teks(si) for si in akar.findall("m:si", NS)]
        relasi = {r.attrib["Id"]: r.attrib["Target"]
                  for r in ElementTree.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
        for tab in ElementTree.fromstring(z.read("xl/workbook.xml")).findall("m:sheets/m:sheet", NS):
            target = relasi[tab.attrib["{" + NS["r"] + "}id"]]
            target = target.lstrip("/") if target.startswith("/") else posixpath.normpath("xl/" + target)
            dokumen = ElementTree.fromstring(z.read(target))
            baris_terisi, rumus = [], []
            for baris in dokumen.findall("m:sheetData/m:row", NS):
                sel = {}
                for c in baris.findall("m:c", NS):
                    v = c.find("m:v", NS)
                    nilai = v.text if v is not None else ""
                    if c.attrib.get("t") == "s":
                        nilai = teks_bersama[int(nilai)]
                    elif c.attrib.get("t") == "inlineStr":
                        nilai = _teks(c)
                    if nilai:
                        sel[c.attrib["r"]] = nilai
                    f = c.find("m:f", NS)
                    if f is not None:
                        rumus.append({"cell": c.attrib["r"], "formula": f.text, "cached": nilai})
                if sel:
                    baris_terisi.append({"row": int(baris.attrib["r"]), "cells": sel})
            hasil.append({"sheet": tab.attrib["name"], "rows": baris_terisi, "formulas": rumus})
    return hasil
