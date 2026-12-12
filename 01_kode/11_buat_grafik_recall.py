"""Tahap 11 (opsi --grafik) — buat ulang Gambar 5.1 (recall per kelas) dengan Matplotlib.

Masukan : hasil_parser_normalisasi.json dari tahap 10.
Keluaran: gambar_5_1_recall_per_kelas.png.
Skripsi : Subbab 5.1.3, Gambar 5.1.
"""
from lokasi import HASIL
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from collections import Counter

run=HASIL
rows=json.loads((run/'hasil_parser_normalisasi.json').read_text(encoding='utf8'))
labels=('akumulasi','distribusi','netral')
fig,ax=plt.subplots(figsize=(6.8,3.28),layout='constrained')
for k,(label,color,name) in enumerate([('zero','#595959','Zero-shot'),('five','#d9d9d9','Five-shot')]):
    sub=[r for r in rows if r['strategy']==label]
    counts=Counter(r['reference'] for r in sub)
    tp=Counter(r['reference'] for r in sub if r['reference']==r['label_normalized'])
    values=[tp[c]/counts[c] for c in labels]
    ys=[i+(-.17,.17)[k] for i in range(3)]
    ax.barh(ys,values,height=.29,color=color,edgecolor='#333333',linewidth=.65,label=name)
    for y,v,c in zip(ys,values,labels):
        ax.text(v+.026,y,f'{tp[c]}/{counts[c]}',va='center',fontsize=10)
ax.set_yticks(range(3),[c.capitalize() for c in labels])
ax.set_xlim(0,1.12)
ax.set_xticks([0,.25,.5,.75,1])
ax.xaxis.set_major_formatter(PercentFormatter(1,decimals=0))
ax.set_xlabel('Recall')
ax.invert_yaxis()
ax.set_axisbelow(True)
ax.grid(axis='x',color='#e2e2e2')
ax.spines[['top','right','left']].set_visible(False)
ax.legend(loc='upper center',bbox_to_anchor=(.5,1.23),ncol=2,frameon=False)
fig.savefig(HASIL/'gambar_5_1_recall_per_kelas.png',dpi=260)
