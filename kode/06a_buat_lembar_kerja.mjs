// Tahap 06a — buat ulang tiga lembar kerja kosong (XLSX) dari fitur kartu. Opsional: memerlukan
// Node.js, @oai/artifact-tool, dan sharp (SKRIPSI_NODE_MODULES). Keluaran: <hasil>/lembar_kerja_rekonstruksi/
// kosong_A0x.xlsx dan grafik PNG; tahap 06b --bandingkan-rekonstruksi membandingkannya dengan lembar_kerja/.
// Skrip asli 24 November 2026: bukti/kode_asli/build_compact.mjs.
import {createRequire} from 'node:module';
import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const root = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const hasilParent = path.join(root,'hasil_pengujian');
const hasil = path.resolve(process.env.SKRIPSI_HASIL || path.join(hasilParent,'manual'));
if (!hasil.startsWith(hasilParent + path.sep)) throw Error('Keluaran harus di dalam hasil_pengujian.');
const deps = process.env.SKRIPSI_NODE_MODULES;
if (!deps) throw Error('Tetapkan SKRIPSI_NODE_MODULES ke node_modules yang berisi @oai/artifact-tool dan sharp.');
const require = createRequire(path.join(path.resolve(deps), '..', 'package.json'));
const instrumen = path.join(hasil, 'lembar_kerja_rekonstruksi');
await fs.mkdir(instrumen, {recursive:true});
const {Workbook,SpreadsheetFile}=require('@oai/artifact-tool');
const sharp=require('sharp');
const book=Workbook.create();
const labels=['Akumulasi','Distribusi','Netral','Tidak dapat dinilai'];
const navy='#18304C', pale='#E9F0F7', yellow='#FFF0BD', ink='#20354A', teal='#D7F2EE';
function cell(s,range,value,height,fill,bold=false,size=11){
 const r=s.getRange(range); if(range.includes(':')) r.merge();
 s.getRange(range.split(':')[0]).values=[[value]];
 r.format.fill=fill; r.format.font.name='Calibri'; r.format.font.size=size; r.format.font.bold=bold;
 r.format.font.color=fill===navy?'#FFFFFF':ink;
 r.format.wrapText=true; r.format.verticalAlignment='center'; r.format.rowHeightPx=height;
 return r;
}
function sheet(name,title,subtitle){
 const s=book.worksheets.add(name); s.showGridLines=false;
 s.getRange('A:I').format.columnWidthPx=113;


 cell(s,'A1:I1',title,42,navy,true,20);
 cell(s,'A2:I2',subtitle,30,pale,true);
 return s;
}
const guide=sheet('Mulai','Paket penilaian BTC/USDT','30 kartu anotasi · satu kali pengembalian');
const guideRows=[
 ['Cara mengerjakan','Baca Latihan, lalu isi tab Anotasi secara mandiri. Pilih satu jawaban per kartu dan tulis satu alasan singkat. Sebelum mengembalikan file, cek bahwa pilihan label sesuai alasan dan ID kartu. Kembalikan file ini saat 30 kartu lengkap.'],
 ['Bagian yang dinilai','Nilai keseluruhan 15 menit di area hijau. Grafik menampilkan 75 candle 1 menit: 60 konteks di kiri dan 15 target di kanan. Garis vertikal putus-putus menandai awal target. Pada pedoman ini, T berarti seluruh target. Gunakan informasi sampai akhir T. Abaikan grafik eksternal, timeframe lain, dan perkiraan arah setelah T.'],
 ['Cara membaca kartu','Mulai dari struktur harga. Rentang konteks adalah harga terendah sampai tertinggi dari 60 candle sebelum target. Angkanya ada di bawah grafik. Lihat apakah target menembus batas, kembali masuk, atau bergerak mendatar. Lalu bandingkan volume dan arah delta pada menit yang sama. Sebutkan level atau candle yang menentukan jawaban dan bagaimana harga meresponsnya. Gunakan ringkasan delta di bawah grafik jika relevan.'],
 ['Akumulasi','T ditutup di atas batas atas konteks dengan delta total positif, atau low T menyentuh atau menembus batas bawah lalu ditutup kembali di antara kedua batas dan di atas harga bukanya meskipun delta negatif. Pola kedua menunjukkan indikasi tekanan jual diserap.'],
 ['Distribusi','T ditutup di bawah batas bawah konteks dengan delta total negatif, atau high T menyentuh atau menembus batas atas lalu ditutup kembali di antara kedua batas dan di bawah harga bukanya meskipun delta positif. Pola kedua menunjukkan indikasi tekanan beli diserap.'],
 ['Netral','T tetap di dalam rentang konteks tanpa menyentuh batas atas maupun bawah, dan harga tutup kembali ke rentang lima menit pertama target (lima candle pertama pada area target). Jika harga tutup di luar rentang lima menit pertama dan tidak ada pola arah yang memenuhi aturan, pilih Tidak dapat dinilai.'],
 ['Tidak dapat dinilai','Pilih jika informasi untuk menilai kurang, T menyentuh kedua batas, atau bukti belum memenuhi aturan tiga kelas. Sebutkan informasi yang kurang atau bukti yang bertentangan. Pilihan ini dicatat terpisah dari Netral.'],
 ['Cara memakai delta dan CVD','Delta = beli agresif dikurangi jual agresif. CVD menjumlahkan delta, jadi keduanya menunjukkan arus yang sama. Jika arus dan harga berlawanan, cek apakah harga benar-benar kembali dari batas sesuai aturan di atas. CVD dihitung sejak pukul 00.00 UTC, termasuk transaksi sebelum awal grafik. Skala CVD mengikuti rentang tiap kartu.'],
 ['Sumber data','Arsip Binance BTCUSDT Spot aggTrades. Latihan memakai 12 Oktober dan kartu anotasi berasal dari 20–29 Oktober 2026 UTC. Candle 1 menit dihitung langsung dari transaksi agregat.'],
 ['Batas tafsir','Akumulasi dan distribusi adalah label pola harga dan arus transaksi pada kartu. Label tidak menyatakan posisi, inventori, atau niat pelaku tertentu. Pakai definisi pada halaman ini secara konsisten di semua kartu.']
];
guideRows.forEach(([title,body],i)=>{
 const row=4+i; cell(guide,'A'+row+':B'+row,title,62,pale,true);
 cell(guide,'C'+row+':I'+row,body,i===2?82:62,'#F7FAFC');
});

async function darkChart(sample){
const b=sample.minute;
const w=1500, h=850, left=33, right=1365, end=1444;
const step=(right-left)/75, x=i=>left+(i+.5)*step;
const start=left+60*step;
const low=Math.min(...b.map(m=>m.low)), high=Math.max(...b.map(m=>m.high));
const vMax=Math.max(...b.map(m=>m.volume)), dMax=Math.max(...b.map(m=>Math.abs(m.delta)));
const cMin=Math.min(...b.map(m=>m.cvd)), cMax=Math.max(...b.map(m=>m.cvd));
const map=(v,min,max,top,bot)=>bot-(v-min)/(max-min)*(bot-top);
const price=v=>map(v,low-20,high+20,85,492);
const vol=v=>map(v,0,vMax,520,594);
const delta=v=>map(v,-dMax,dMax,612,698);
const cvd=v=>map(v,cMin,cMax,719,801);
const fmt=(n,d=0)=>n.toLocaleString('id-ID',{maximumFractionDigits:d,minimumFractionDigits:d});
const svg=['<svg xmlns="http://www.w3.org/2000/svg" width="'+w+'" height="'+h+'">'];
function rect(x,y,w,h,fill,stroke='none'){svg.push('<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+fill+'" stroke="'+stroke+'"/>');}
function line(x1,y1,x2,y2,stroke,dash=''){svg.push('<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="'+stroke+'" stroke-dasharray="'+dash+'"/>');}
function text(x,y,s,fill='#bac1c8',size=15,anchor='start'){svg.push('<text x="'+x+'" y="'+y+'" fill="'+fill+'" font-family="Arial" font-size="'+size+'" text-anchor="'+anchor+'">'+s+'</text>');}
rect(0,0,w,h,'#171819');
rect(start,70,end-start,735,'#1c2223');
text(left,33,'BTCUSDT Spot · 1 menit · Binance','#f3f4f5',21);
text(left,57,sample.id+' · '+sample.time.split(' · ')[0]+' UTC');
text(start+10,91,'TARGET '+sample.time.split(' · ')[1],'#a5d2c7',15);
line(start,72,start,804,'#608d84','4 4');
const scaleStep=(high-low)>480?100:(high-low)>220?50:25;
for(let n=Math.ceil(low/scaleStep)*scaleStep;n<=high+20;n+=scaleStep) if(Math.abs(price(n)-price(b.at(-1).close))>18) text(1480,price(n)+5,fmt(n),'#bac1c8',15,'end');
for(const [y,s] of [[507,'Volume agresif (BTC) · biru beli / jingga jual'],[608,'Delta (BTC)'],[714,'CVD (BTC) · sejak 00.00 UTC']]){
 line(left,y-16,end,y-16,'#363a3e');
 text(left,y,s);
}
text(1480,525,fmt(vMax,1),'#bac1c8',14,'end');
text(1480,delta(0)+5,'0','#bac1c8',14,'end');
text(1480,delta(dMax)+10,fmt(dMax,1),'#bac1c8',14,'end');
text(1480,delta(-dMax),fmt(-dMax,1),'#bac1c8',14,'end');
text(1480,cvd(cMax)+5,fmt(cMax,1),'#bac1c8',14,'end');
text(1480,cvd(cMin),fmt(cMin,1),'#bac1c8',14,'end');
line(left,delta(0),end,delta(0),'#41474b');
for(let i=0;i<b.length;i++){
 const m=b[i], xx=x(i), a=price(m.open), z=price(m.close), up=m.close>=m.open;
 const stroke=up?'#f2f3f3':'#adb1b5';
 line(xx,price(m.high),xx,price(m.low),stroke);
 rect(xx-3.5,Math.min(a,z),7,Math.max(1,Math.abs(a-z)),up?'#f2f3f3':'#171819',stroke);
 const sell=(m.volume-m.delta)/2;
 rect(xx-3.5,vol(sell),7,vol(0)-vol(sell),'#c27d53');
 rect(xx-3.5,vol(m.volume),7,vol(sell)-vol(m.volume),'#699bbd');
 rect(xx-3.5,Math.min(delta(0),delta(m.delta)),7,Math.abs(delta(m.delta)-delta(0)),m.delta>=0?'#72ac9d':'#c68680');
 if(i>0) line(x(i-1),cvd(b[i-1].cvd),xx,cvd(m.cvd),'#b7acd9');
}
const last=b.at(-1).close, lastY=price(last);
line(left,lastY,end,lastY,'#a3a7aa','2 5');
rect(1412,lastY-11,76,22,'#edf0f1');
text(1450,lastY+5,fmt(last,2),'#202225',14,'middle');
const startTime=sample.time.split(' · ')[1].slice(0,5).split(':').map(Number);
for(const i of [0,15,30,45,60,75]){
 const t=startTime[0]*60+startTime[1]-60+i;
 const clock=String(Math.floor(t/60)).padStart(2,'0')+':'+String(t%60).padStart(2,'0');
 text(left+i*step,830,clock+(i===75?' UTC':''),'#bac1c8',18,i===0?'start':'middle');
}
svg.push('</svg>');
return 'data:image/png;base64,'+(await sharp(Buffer.from(svg.join(''))).resize({width:1150}).png({palette:true,colours:64}).toBuffer()).toString('base64');


}

const examples=JSON.parse(await fs.readFile(path.join(hasil,'fitur_kandidat_latihan.json'),'utf8'));
const full=JSON.parse(await fs.readFile(path.join(hasil,'fitur_60_jendela_antara.json'),'utf8'));
const cases=[...examples,...full];
const notes={
 R01:['Akumulasi','Target ditutup di atas batas atas konteks dan delta total positif. Kenaikan harga dan arus beli agresif memenuhi kondisi yang sama.'],
 R02:['Distribusi','Target ditutup di bawah batas bawah konteks dan delta total negatif. Harga dan arus jual agresif memenuhi kondisi penembusan ke bawah.'],
 R03:['Netral','Target tetap di dalam rentang konteks. Harga tutup berada dalam rentang lima menit pertama target. Kenaikan pada konteks dan delta target positif tidak mengubah aturan ini.'],
 R04:['Akumulasi','Target menyentuh batas bawah dan ditutup kembali di dalam rentang, di atas harga buka. Delta total negatif. Menurut pedoman contoh, respons ini memenuhi kondisi indikasi penyerapan tekanan jual.']
};
const practice=sheet('Latihan','Latihan dengan pembahasan','Baca grafik, pilih label dalam hati, lalu lihat penjelasan di bawah grafik.');
const fmt=(n,d=2)=>n.toLocaleString('id-ID',{minimumFractionDigits:d,maximumFractionDigits:d});
async function card(sheet,id,row){
 const sample=cases.find(c=>c.id===id);
 const m=sample.minute, context=m.slice(0,60), opening=m.slice(60,65);
 const low=xs=>Math.min(...xs.map(x=>x.low)), high=xs=>Math.max(...xs.map(x=>x.high));
 const [o,h,l,c,v,d]=sample.bars[4];
 cell(sheet,'A'+row+':I'+row,id+' · Target '+sample.time,31,navy,true,14);
 sheet.getRange('A'+(row+1)+':I'+(row+20)).format.rowHeightPx=29;
 sheet.images.add({dataUrl:await darkChart(sample),anchor:{from:{row,col:0},extent:{widthPx:1014,heightPx:575}}});
 cell(sheet,'A'+(row+21)+':I'+(row+21),'Rentang konteks '+fmt(low(context))+'–'+fmt(high(context))+' USDT   ·   Rentang 5 menit pertama target '+fmt(low(opening))+'–'+fmt(high(opening))+' USDT',25,pale);
 cell(sheet,'A'+(row+22)+':I'+(row+22),'Target · Buka '+fmt(o)+' · Tinggi '+fmt(h)+' · Rendah '+fmt(l)+' · Tutup '+fmt(c)+' USDT   |   Volume '+fmt(v)+' BTC · Delta '+(d>0?'+':'')+fmt(d)+' BTC',25,pale);
 if(notes[id]){
  cell(sheet,'A'+(row+23)+':B'+(row+23),notes[id][0],50,teal,true,13);
  cell(sheet,'C'+(row+23)+':I'+(row+23),notes[id][1],50,'#F7FAFC');
 } else {
  const r=row+23;
  cell(sheet,'A'+r+':B'+r,'Pilihan',24,pale,true);
  cell(sheet,'C'+r+':G'+r,'Alasan singkat · level/candle dan respons harga',24,pale,true);
  cell(sheet,'H'+r+':I'+r,'Status isian',24,pale,true);
  const a=r+1;
  cell(sheet,'A'+a+':B'+a,'',49,yellow,true,13).dataValidation={rule:{type:'list',values:labels}};
  cell(sheet,'C'+a+':G'+a,'',49,'#FFF7DE').format.borders={left:{style:'thin',color:'#D5B65F'}};
  cell(sheet,'H'+a+':I'+a,'',49,teal,true);
  const input='A'+a, why='C'+a;
  sheet.getRange('H'+a).formulas=[['=IF('+input+'="","Pilih jawaban",IF(OR('+labels.map(l=>input+'="'+l+'"').join(',')+'),IF(LEN(TRIM('+why+'))=0,"Isi alasan","Lengkap"),"Periksa pilihan"))']];
 }
 sheet.getRange('A'+(row+25)).format.rowHeightPx=14;
}


for(const [i,id] of ['R01','R02','R03','R04'].entries()) await card(practice,id,4+26*i);
const groups=[];
const main=full.filter(c=>c.id.startsWith('U'));
const test=sheet('Anotasi','Anotasi · 30 kartu','U01–U30 · Nilai area target. Pilihan dan alasan ada di bawah tiap grafik.');
groups.push([test,main]);
for(const [s,cases] of groups){
 for(const [i,sample] of cases.entries()) await card(s,sample.id,4+26*i);
 const a=s.getRange('A28'), c=s.getRange('C28'), h=s.getRange('H28');
 for(const [answer,note,status] of [['','','Pilih jawaban'],['Netral','','Isi alasan'],['Netral','Harga bertahan di rentang','Lengkap'],['Tidak dapat dinilai',' ','Isi alasan'],['Tidak dapat dinilai','Bukti arah bertentangan','Lengkap'],['Salah','','Periksa pilihan']]){
  a.values=[[answer]]; c.values=[[note]];
  if(h.values[0][0]!==status) throw Error('Pemeriksaan status: '+s.name+' '+status);
 }
 a.values=[['']]; c.values=[['']];
 s.getRange('A3:I3').merge();
 const total=s.getRange('A3');
 total.formulas=[['=COUNTIF(H28:H'+(28+26*(cases.length-1))+',"Lengkap")&" / '+cases.length+' kartu lengkap"']];
 total.format.font.bold=true;
 total.format.rowHeightPx=25;
}
for(const [code,name] of [['A04','Jordan'],['A05','Gambit'],['A07','Se7en']]){
 cell(guide,'A3:I3','Praktisi '+name+' · '+code,32,teal,true,13);
 book.recalculate();
 const file=await SpreadsheetFile.exportXlsx(book);
 await file.save(path.join(instrumen,'kosong_'+code+'.xlsx'));
}
for(const [s,r,name] of [[guide,'A1:I13','anotasi_mulai'],[practice,'A1:I29','anotasi_latihan'],[test,'A1:I29','anotasi_kartu'],[test,'A758:I783','anotasi_kartu_akhir']]){
 const img=await book.render({sheetName:s.name,range:r,scale:1,format:'png'});
 await fs.writeFile(path.join(instrumen,name+'.png'),new Uint8Array(await img.arrayBuffer()));
}
