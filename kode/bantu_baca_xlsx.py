"""Pembaca XLSX tanpa pustaka tambahan (zipfile dan xml.etree).

Asal  : fungsi read_book dari inspect_practitioner_returns.py (salinan di bukti/kode_asli), yang
        dipakai untuk memeriksa jawaban praktisi dan membaca pedoman pada skrip pengiriman 24 November
        2026. Bagian contoh pemakaian (__main__) yang membaca folder Downloads tidak disalin.
Dipakai: tahap 06b, 07, dan 08.
"""
import json,zipfile,posixpath
from pathlib import Path
from xml.etree import ElementTree as E
NS={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
def read_book(path):
    out=[]
    with zipfile.ZipFile(path) as z:
        strings=[]
        if 'xl/sharedStrings.xml' in z.namelist():strings=[''.join(t.text or '' for t in si.findall('.//m:t',NS)) for si in E.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si',NS)]
        rel={r.attrib['Id']:r.attrib['Target'] for r in E.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
        for sh in E.fromstring(z.read('xl/workbook.xml')).findall('m:sheets/m:sheet',NS):
            target=rel[sh.attrib['{'+NS['r']+'}id']];target=target.lstrip('/') if target.startswith('/') else posixpath.normpath('xl/'+target)
            doc=E.fromstring(z.read(target));rows=[];forms=[]
            for row in doc.findall('m:sheetData/m:row',NS):
                cells={}
                for c in row.findall('m:c',NS):
                    v=c.find('m:v',NS);val=v.text if v is not None else ''
                    if c.attrib.get('t')=='s':val=strings[int(val)]
                    elif c.attrib.get('t')=='inlineStr':val=''.join(t.text or '' for t in c.findall('.//m:t',NS))
                    if val:cells[c.attrib['r']]=val
                    if c.find('m:f',NS) is not None:forms.append({'cell':c.attrib['r'],'formula':c.find('m:f',NS).text,'cached':val})
                if cells:rows.append({'row':int(row.attrib['r']),'cells':cells})
            out.append({'sheet':sh.attrib['name'],'rows':rows,'formulas':forms})
    return out
