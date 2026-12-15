from copy import deepcopy
from pathlib import Path
import hashlib,re,json
from decimal import Decimal
from collections import Counter,defaultdict
from docx import Document
from docx.shared import Cm,Pt
from docx.text.paragraph import Paragraph
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

src=next(Path('.').glob('*Revisi_22.docx'))
assert hashlib.sha256(src.read_bytes()).hexdigest()=='931a449fd2537565c4a43883c08660c39c6e84fcc41ca486c2d1c46dc4e9f209'
dst=src.with_name(src.name.replace('Revisi_22','Revisi_23'))
d=Document(src)
p,t=d.paragraphs,d.tables
assert p[111].text=='BAB 1 PENDAHULUAN' and p[339].text=='BAB 5 HASIL DAN PEMBAHASAN'
terms=r'(?<![\w-])(zero-shot|five-shot|few-shot|prompting|prompt|order flow|Auction Market Theory|Large Language Model|in-context learning|on-chain|off-chain|cumulative volume delta|adverse selection|cache|recall|macro-F1|macro average|checksum|workbook|deployment|maker|candle|aggTrades|chat completions|endpoint)(?![\w-])'
termrx=re.compile(terms,re.I)
def styled(q,s,italic=True):
 for r in list(q.runs):
  q._p.remove(r._r)
 ends=q._p.xpath('./w:bookmarkEnd')
 for i,x in enumerate(termrx.split(s) if italic else [s]):
  if not x: continue
  r=q.add_run(x)
  if italic and i%2:r.italic=True
  if ends:ends[0].addprevious(r._r)
 return q
def setp(i,s):
 return styled(p[i],s)
def new(before,template,s,keep=False):
 node=deepcopy(p[template]._p)
 for old in node.xpath('./w:bookmarkStart|./w:bookmarkEnd'):
  node.remove(old)
 p[before]._p.addprevious(node)
 q=styled(Paragraph(node,p[before]._parent),s)
 if keep:
  q.paragraph_format.keep_with_next=True
  q.paragraph_format.keep_together=True
 return q
def mov(i,before):
 p[before]._p.addprevious(p[i]._p)
def drop(i):
 p[i]._p.getparent().remove(p[i]._p)
def elem(tag,**atts):
 x=OxmlElement('w:'+tag)
 for k,v in atts.items():x.set(qn('xml:space') if k=='space' else qn('w:'+k),str(v))
 return x
def bookmark(q,name):
 start=elem('bookmarkStart',id=812,name=name)
 i=1 if q._p.pPr is not None else 0
 q._p.insert(i,start)
 q._p.append(elem('bookmarkEnd',id=812))
def front(i,s):
 p[i].runs[0].text=s
rx=re.compile(r'Tabel 4\.(\d+)\b|Gambar 4\.3\b')
def renum(m):
 if m[1] is None:return 'Gambar 4.4'
 return 'Tabel 3.1' if m[1]=='2' else f'Tabel 4.{max(1,int(m[1])-1)}'
for q in p:
 for n in q._p.xpath('.//w:t'):
  if n.text:n.text=rx.sub(renum,n.text)

setp(113,'Order flow menggambarkan arus transaksi melalui harga, kuantitas, dan sisi transaksi agresif. Selisih antara volume beli dan jual agresif menghasilkan delta volume. Penjumlahan delta dari waktu ke waktu membentuk cumulative volume delta (CVD). Kedua fitur membantu menjelaskan tekanan beli dan jual pada rangkaian harga.')
setp(114,'Studi mikrostruktur menunjukkan bahwa arus transaksi memiliki informasi tentang kualitas pasar dan pergerakan harga. Easley, López de Prado dan O’Hara (2012) menganalisis hubungan toksisitas order flow dan likuiditas pasar. Anastasopoulos et al. (2026) menunjukkan bahwa arus transaksi lintas mata uang dapat menjelaskan dan memprediksi imbal hasil aset kripto. Penelitian ini menggunakan fitur arus transaksi untuk tugas klasifikasi pola pada jendela historis Bitcoin.')
setp(115,'Penetapan pola akumulasi, distribusi, atau netral memerlukan pembacaan harga dan tekanan transaksi secara bersamaan. Aturan operasional dalam instrumen penelitian menetapkan aktivitas yang dinilai pada 15 menit target dengan mempertimbangkan 60 menit sebelumnya. Label mayoritas praktisi digunakan sebagai rujukan untuk menilai kesesuaian jawaban model.')
setp(116,'Model bahasa besar dapat mengikuti instruksi dan memanfaatkan contoh dalam prompt melalui in-context learning tanpa pembaruan bobot (Brown et al., 2020). Pada tugas ini, zero-shot menerima instruksi dan fitur transaksi target beserta konteksnya. Five-shot menerima bahan yang sama dengan tambahan lima contoh berlabel. Contoh memberi petunjuk tentang hubungan fitur dengan label dan menambah panjang masukan.')
setp(117,'Penelitian ini membandingkan akurasi kedua strategi pada model DeepSeek-V4-Flash, menguji perbedaan proporsi klasifikasi benar pada target yang sama, serta membandingkan konsumsi token dan estimasi biaya API. Pengukuran ini menunjukkan pertukaran antara ketepatan klasifikasi dan sumber daya pada konfigurasi yang diuji.')
drop(118)
setp(119,'Evaluasi eksploratif pada 24 November 2026 menggunakan satu paket anotasi berisi 30 kartu yang dinilai oleh tiga praktisi. Lima kartu menjadi demonstrasi dan 25 kartu lainnya menjadi target. Rancangan evaluasi independen menggunakan pemisahan periode pengembangan dan pengujian.')
setp(122,'Bagaimana akurasi DeepSeek-V4-Flash dalam mengklasifikasikan pola order flow akumulasi, distribusi, dan netral pada data historis Bitcoin dengan strategi zero-shot prompting terhadap label rujukan praktisi?')
setp(123,'Bagaimana akurasi DeepSeek-V4-Flash dalam mengklasifikasikan pola order flow pada data historis Bitcoin dengan strategi five-shot prompting yang menggunakan lima demonstrasi berlabel?')
setp(128,'Mengukur akurasi DeepSeek-V4-Flash dalam mengklasifikasikan pola order flow pada data historis Bitcoin dengan zero-shot prompting terhadap label rujukan praktisi.')
setp(129,'Mengukur akurasi DeepSeek-V4-Flash dalam mengklasifikasikan pola order flow pada data historis Bitcoin dengan five-shot prompting yang menggunakan lima demonstrasi berlabel.')
setp(134,'Bagi praktisi pasar aset kripto, hasil penelitian dapat menjadi bahan untuk menilai kesesuaian jawaban model dengan label praktisi pada data transaksi yang terstruktur.')
setp(135,'Bagi pengembang perangkat analisis data, hasil perbandingan dapat menjadi pertimbangan dalam memilih strategi prompt berdasarkan akurasi, konsumsi token, dan estimasi biaya API pada tugas serupa.')
setp(136,'Bagi penelitian berikutnya, prosedur penyiapan label rujukan dan evaluasi berpasangan dapat menjadi acuan untuk merancang pengujian klasifikasi data transaksi oleh model bahasa.')
setp(139,'Objek penelitian ialah pola akumulasi, distribusi, dan netral pada pasangan Bitcoin terhadap Tether (BTC/USDT) di pasar spot Binance.')
setp(140,'Data evaluasi eksploratif berasal dari arsip harian transaksi teragregasi aggTrades. Setiap kartu memuat target 15 menit dan konteks 60 menit pada resolusi satu menit.')
setp(141,'Tiga praktisi menilai 30 kartu dalam satu paket anotasi. Evaluasi eksploratif menggunakan lima demonstrasi dan 25 target dengan ID berbeda dari paket tersebut.')
setp(142,'Perbandingan menggunakan satu model, DeepSeek-V4-Flash versi 0731, melalui layanan DeepInfra dengan konfigurasi pemanggilan yang sama pada kedua strategi.')
setp(143,'Jumlah demonstrasi pada strategi berbasis contoh dibatasi pada lima. Evaluasi menggunakan label rujukan praktisi untuk menilai kecocokan setiap klasifikasi.')
setp(144,'Cakupan penelitian ialah evaluasi pengelompokan pola historis dan penggunaan API pada konfigurasi tersebut.')
setp(146,'Bab 1 Pendahuluan menguraikan masalah, tujuan, manfaat, dan batas penelitian. Bab 2 Landasan Kepustakaan membahas dasar fitur, klasifikasi dengan model bahasa, ukuran evaluasi, dan posisi penelitian. Bab 3 Metodologi Penelitian menjelaskan rancangan berpasangan, data, anotasi, prosedur, dan dasar pengukuran.')
setp(147,'Bab 4 Perancangan dan Implementasi menjelaskan proses dari penyiapan transaksi hingga pencatatan dan pemeriksaan hasil. Bab 5 Hasil dan Pembahasan menyajikan hasil evaluasi eksploratif dan menafsirkan bukti untuk setiap rumusan masalah. Bab 6 Penutup direncanakan memuat kesimpulan dan saran.')
setp(149,'Landasan kepustakaan mencakup fitur order flow, strategi pemberian instruksi dan contoh, serta ukuran yang digunakan untuk menilai hasil. Penelitian terdahulu menunjukkan bagaimana dasar tersebut digunakan pada tugas yang berkaitan dan membantu menetapkan posisi penelitian ini.')
setp(160,'Auction Market Theory memandang pasar sebagai proses lelang yang mempertemukan pembeli dan penjual (Dalton, Jones dan Dalton, 2013). Pada penelitian ini, akumulasi, distribusi, dan netral adalah label operasional dalam pedoman anotasi. Harga, delta, dan CVD menjadi informasi yang dipertimbangkan praktisi ketika menetapkan label untuk satu target.')
setp(161,'2.2 Order Flow pada Mikrostruktur dan Pasar Aset Kripto')
setp(162,'Easley, López de Prado dan O’Hara (2012) menggunakan arus transaksi untuk mengkaji toksisitas likuiditas dan risiko adverse selection. Pada aset kripto, Anastasopoulos et al. (2026) menggunakan order flow lintas mata uang untuk menjelaskan dan memprediksi imbal hasil. Pada penelitian ini, fitur transaksi digunakan untuk klasifikasi per jendela berdasarkan label rujukan praktisi. Sasaran pengukuran adalah kecocokan kelas pada data historis.')
setp(165,'Pada zero-shot prompting, model menerima instruksi tanpa contoh jawaban. Pada five-shot prompting, lima pasangan masukan dan jawaban ditambahkan sebelum target. Penelitian ini menggunakan kedua strategi untuk menguji satu model dengan target yang sama (Brown et al., 2020).')
setp(167,'2.4 Penerapan Model Bahasa pada Pasar Aset Kripto')
setp(168,'Li et al. (2024) memperkenalkan CryptoTrade, agen berbasis model bahasa yang menggabungkan informasi on-chain dan off-chain, termasuk berita, untuk menghasilkan keputusan perdagangan. Komponen reflektif menggunakan hasil keputusan terdahulu sebagai masukan. Kajian tersebut menunjukkan penerapan model bahasa pada aset kripto. Pada penelitian ini, keluaran yang dinilai adalah satu label pola aktivitas pada jendela transaksi, dengan akurasi diukur terhadap label praktisi.')
setp(169,'2.5 Penggunaan Token dan Estimasi Biaya API')
setp(170,'Penyedia API mencatat ukuran masukan dan keluaran dalam token. Biaya bergantung pada tarif token masukan di luar cache, tarif token masukan dari cache, dan tarif token keluaran. Bagian yang dibaca dari cache tercakup dalam total token masukan. DeepInfra menyediakan nilai estimasi pada respons API. Jumlah token menunjukkan ukuran masukan dan keluaran yang diproses, sedangkan estimasi biaya juga mencerminkan tarif dan penggunaan cache (DeepInfra, 2026a, 2026b, 2026c).')
setp(175,'Fleiss’ Kappa mengukur kesepakatan pada penilaian nominal oleh beberapa penilai dengan memperhitungkan kesepakatan yang diperkirakan dari proporsi penggunaan kategori. Persamaan 2.3 menunjukkan perhitungannya (Fleiss, 1971).')
setp(181,'Nilai 1 menunjukkan kesepakatan penuh. Nilai 0 menunjukkan kesepakatan teramati sama dengan yang diperkirakan dari proporsi kategori. Pada evaluasi eksploratif, koefisien dihitung dari tiga suara per kartu pada rekap pascakonfirmasi sehingga penafsirannya mengikuti tahap pengukuran tersebut (Fleiss, 1971).')
setp(183,'Tabel 2.1 menyintesis studi tentang informasi arus transaksi, penggunaan demonstrasi pada model bahasa, dan penerapan model bahasa pada aset kripto.')
setp(185,'Kajian arus transaksi mendukung pemilihan fitur harga dan volume. Brown et al. (2020) memberi dasar untuk membandingkan instruksi tanpa contoh dengan instruksi yang disertai demonstrasi. CryptoTrade memperlihatkan penerapan model bahasa pada aset kripto melalui sasaran pengambilan keputusan perdagangan (Li et al., 2024).')
setp(186,'Posisi penelitian ini adalah evaluasi empiris dua strategi prompt untuk klasifikasi pola order flow pada jendela transaksi BTC/USDT. Perbandingan dilakukan pada satu model dan target yang sama dengan label mayoritas praktisi sebagai rujukan. Akurasi, hasil berpasangan, penggunaan token, dan estimasi biaya API menjadi ukuran pembanding.')


setp(188,'Metodologi penelitian mencakup rancangan berpasangan, penyiapan data, penetapan label rujukan, penerapan strategi prompt, serta pengukuran hasil. Evaluasi eksploratif menggunakan satu paket anotasi. Bagian akhir bab ini menjelaskan rancangan evaluasi independen.')
setp(190,'Penelitian ini bersifat nonimplementatif dengan strategi eksperimen komparatif kuantitatif. Rancangan berpasangan digunakan karena setiap target dinilai oleh kedua strategi dan dibandingkan dengan label rujukan yang sama. Pasangan hasil per kartu digunakan untuk menghitung selisih klasifikasi benar dan melakukan uji eksak McNemar.')
setp(192,'Perlakuan yang dibandingkan ialah penambahan lima demonstrasi pada prompt. Kedua strategi memakai model, konfigurasi layanan, instruksi sistem, deret fitur target dan konteks, serta format jawaban yang diminta secara identik untuk setiap kartu. Ukuran hasil mencakup akurasi, metrik per kelas, jumlah token, dan estimasi biaya API.')
setp(194,'Objek penelitian adalah pola order flow pada data BTCUSDT Spot. Evaluasi eksploratif menggunakan arsip harian aggTrades Binance yang memuat waktu, harga, kuantitas, dan penanda apakah pembeli adalah maker. Nilai m = false menunjukkan beli agresif dan m = true menunjukkan jual agresif (Binance, 2026a; Binance, 2026b).')
setp(195,'Unit analisis adalah aktivitas pada target 15 menit. Setiap kartu menampilkan 75 candle satu menit, yang terdiri atas 60 candle konteks dan 15 candle target. Praktisi menggunakan grafik dan ringkasan, sedangkan model menerima deret fitur dari interval yang sama. Satu label diberikan untuk 15 menit target.')
setp(197,'Gambar 3.1 menunjukkan lima tahap penelitian. Studi literatur mendasari desain penelitian. Tahap pengumpulan dan penataan data menghasilkan fitur per menit. Anotasi menghasilkan label rujukan. Pengujian model menghasilkan sepasang respons per target, kemudian tahap evaluasi mengukur kinerja dan efisiensi kedua strategi.')
setp(201,'Studi literatur digunakan untuk menentukan fitur order flow, menyusun dasar perbandingan strategi prompt, dan memilih ukuran evaluasi. Sumber yang dirujuk mencakup studi mikrostruktur pasar, penelitian tentang in-context learning dan penerapannya pada aset kripto, serta literatur untuk evaluasi klasifikasi, kesepakatan penilai, dan perbandingan berpasangan. Rujukan teknis digunakan untuk memastikan definisi kolom arsip dan antarmuka layanan.')
setp(206,'Tiga praktisi menilai 30 kartu menggunakan salinan dari satu paket anotasi dengan petunjuk dan data kartu yang sama. Mereka memilih akumulasi, distribusi, netral, atau tidak dapat dinilai, lalu mengisi alasan pada lembar penilaian. Petunjuk dan empat kartu latihan tersedia di lembar terpisah dalam setiap salinan.')
setp(207,'Jawaban dikelompokkan menurut ID kartu. Setelah maksud jawaban dikonfirmasi dan sebagian jawaban diperiksa kembali oleh praktisi, kelas dengan sedikitnya dua suara ditetapkan sebagai label rujukan. Fleiss’ Kappa dihitung dari tiga suara per kartu dalam rekap pascakonfirmasi (Fleiss, 1971).')
setp(209,p[209].text)
setp(211,'3.3.5 Evaluasi Kinerja dan Efisiensi')
new(212,221,'Pemeriksa memasangkan respons dengan kartu dan strategi. Setiap label dibandingkan dengan rujukan praktisi untuk menghitung akurasi, ukuran per kelas, dan perbedaan proporsi yang benar. Informasi token dan estimasi biaya dikumpulkan dari respons yang sama. Dasar perhitungan dijelaskan pada Subbab 3.4.')
setp(221,'Penggunaan API diukur dari total token masukan, bagian token masukan dari cache, dan token keluaran. Estimasi biaya diperoleh dengan menjumlahkan nilai usage.estimated_cost pada 25 respons per strategi. Dokumentasi layanan menggunakan dolar Amerika Serikat (USD) untuk nilai tersebut (DeepInfra, 2026c). Nilai yang tercatat diperiksa silang dengan tarif standar publik model pada saat audit dan ditafsirkan sebagai estimasi layanan.')
setp(225,'Konfigurasi, fitur masukan, respons mentah, dan keluaran pemeriksa disimpan menurut run. Identitas kartu menghubungkan sumber fitur, demonstrasi, label rujukan, dan respons. Hasil eksploratif ditafsirkan berdasarkan label mayoritas pascakonfirmasi dan penggunaan demonstrasi serta target dari satu paket.')
new(226,223,'3.6 Rancangan Evaluasi Independen')
mov(212,226)
new(226,221,'Tabel 3.1 memperlihatkan perbedaan sumber data, pembentukan rujukan, dan pemisahan data antara evaluasi eksploratif yang telah dilaksanakan dan evaluasi independen yang direncanakan.',True)
mov(235,226)
p[226]._p.addprevious(t[2]._tbl)
drop(234)
mov(88,87)

setp(227,'Bab ini menjelaskan perancangan perangkat dan pelaksanaan evaluasi eksploratif 24 November 2026. Urutan pembahasan mengikuti aliran data dari arsip transaksi hingga hasil pemeriksaan label. Setiap tahap menunjukkan bagaimana masukan disiapkan, diolah, diperiksa, dan diteruskan ke tahap berikutnya.')
setp(228,'4.1 Perancangan Perangkat Eksperimen')
setp(229,'Perangkat eksperimen menghubungkan pengolahan arsip transaksi, penetapan label rujukan, penyusunan prompt, pemanggilan layanan, dan pemeriksaan respons. Gambar 4.1 menunjukkan bagian yang digunakan bersama oleh kedua strategi serta titik percabangan pada penyusunan prompt.')
setp(232,'Kedua cabang menggunakan satu pemanggil layanan dan satu pemeriksa hasil. Fitur target dan konteks sama untuk setiap pasangan. Cabang five-shot memasukkan lima demonstrasi sebelum target. Tabel 4.1 merangkum fungsi komponen dan keluaran yang dapat ditelusuri.')
front(87,'Tabel 4.1 Komponen perangkat eksperimen dan fungsinya')
setp(233,'Tabel 4.1 Komponen perangkat eksperimen dan fungsinya')
setp(237,'Penyiapan fitur mengubah transaksi menjadi deret per menit dan jendela kartu pada Subbab 4.3. Identitas kartu menghubungkan dua masukan yang berasal dari jendela tersebut. Praktisi membaca grafik dan ringkasan untuk menetapkan label pada Subbab 4.4. Model menerima deret numerik pada Subbab 4.5.')
setp(238,'Rekap jawaban menyediakan label untuk lima demonstrasi. Untuk 25 target, rekap menyimpan label yang digunakan pada tahap pemeriksaan. Cabang zero-shot menyatukan instruksi dan satu target. Cabang five-shot menyisipkan lima pasangan fitur dan label di antara keduanya (Brown et al., 2020).')
setp(240,'Kedua cabang dikirim ke layanan yang sama pada Subbab 4.5. Berkas respons dicatat menurut urutan pengiriman. Pada Subbab 4.6, pemeriksa membaca label, menyandingkannya dengan rujukan menurut ID, dan merekap penggunaan token. Rekap tersebut menjadi masukan analisis hasil pada Bab 5.')
new(242,247,'Pengolahan data dan penyusunan instrumen dilakukan dengan perangkat lokal. Inferensi dijalankan melalui API DeepInfra. Berkas di setiap tahap menyimpan informasi yang diperlukan untuk mengulang pengolahan atau memeriksa hasil.')
new(252,247,'Sumber aggTrades digunakan melalui dua jalur. Endpoint publik digunakan untuk menguji pengambilan dan kelengkapan transaksi. Arsip harian dipakai untuk menyiapkan kartu latihan dan evaluasi. Kedua jalur didokumentasikan sesuai fungsi masing-masing (Binance, 2026a; Binance, 2026b).')
setp(264,'Dalam interval 03.30.00 hingga sebelum 03.31.00 UTC terdapat 414 rekaman aggTrades. Harga pertama adalah 81.877,41 USDT per BTC dan harga terakhir 81.864,01 USDT per BTC. Kedua nilai itu menjadi harga buka dan tutup. Harga tertinggi 81.877,41 USDT per BTC dan harga terendah 81.864,00 USDT per BTC diperoleh dari seluruh rekaman pada interval tersebut.')
setp(265,'Volume beli agresif 1,04155 BTC dan volume jual agresif 2,16655 BTC dijumlahkan menjadi volume total 3,20810 BTC. Pengurangan 1,04155 dengan 2,16655 menghasilkan delta −1,12500 BTC. Penambahan delta ke CVD sebelum target sebesar 12,49257 BTC menghasilkan CVD 11,36757 BTC. Nilai ini membentuk baris fitur pertama target U02.')
setp(271,'Tabel 4.4 merangkum jejak U02 dari pemilihan transaksi hingga pembentukan jendela. Konteks dimulai pukul 02.30 UTC. Candle pukul 03.30 UTC menjadi baris pertama target, yaitu elemen berindeks 60 pada larik model. Batas akhir target pukul 03.45 UTC bersifat eksklusif.')
new(274,286,'Gambar 4.2 menunjukkan proses dari data kartu hingga rekap label. Satu rancangan instrumen digunakan pada tiga salinan workbook. Setiap salinan berisi petunjuk, kartu latihan, dan 30 kartu penilaian yang sama dengan ruang isian untuk satu praktisi.',True)
fig=new(274,230,'')
fig.paragraph_format.keep_with_next=True
fig.add_run().add_picture('tmp/skripsi_r23/instrumen.png',width=Cm(6.7))
caption=new(274,288,'Gambar 4.2 Alur penyusunan instrumen dan penetapan label rujukan')
bookmark(caption,'r23InstrumenAnotasi')
clone=deepcopy(p[107]._p)
p[107]._p.addprevious(clone)
q=Paragraph(clone,p[108]._parent)
q.runs[0].text=caption.text
setp(286,p[286].text.replace('Gambar 4.2','Gambar 4.3'))
front(107,p[107].runs[0].text.replace('Gambar 4.2','Gambar 4.3'))
setp(288,p[288].text.replace('Gambar 4.2','Gambar 4.3'))
q._p.xpath('.//w:instrText')[0].text='PAGEREF r23InstrumenAnotasi \\h'
setp(275,'Skrip penyusun workbook menerima fitur R01–R04 dari 12 Oktober dan U01–U30 dari 20–29 Oktober 2026. Empat kartu R pada tab Latihan menampilkan contoh pengisian dan pembacaan fitur. Tab Anotasi memuat 30 kartu dengan ID, waktu target, grafik, dan area jawaban. ID digunakan untuk menyandingkan jawaban ketiga praktisi.')
setp(283,'Skrip membentuk tiga tab sebagaimana diringkas pada Tabel 4.5. Tab Mulai memuat petunjuk dan definisi. Tab Latihan memuat grafik, label contoh dan alasan. Tab Anotasi menempatkan grafik, ringkasan, pilihan jawaban, dan kolom alasan secara berurutan pada setiap blok kartu.')
setp(289,'Sebelum ekspor, fungsi pemeriksaan isian dicoba dengan kondisi label dan alasan kosong, hanya alasan kosong, pilihan sah dengan alasan, serta pilihan di luar daftar. Setelah pengecekan, isian dikosongkan kembali. Pemeriksaan tiga salinan menunjukkan tiga tab yang sama, 34 gambar dengan nilai hash yang cocok, dan 30 sel pilihan berisi daftar label. Identitas praktisi tertera pada tab Mulai dan indikator awal menunjukkan 0 dari 30 kartu lengkap.')
setp(291,'Saat pengembalian workbook, peneliti memeriksa petunjuk, kartu latihan, ID U01–U30, dan grafik terhadap paket yang dibagikan. Untuk setiap ID, pilihan dan alasan dari ketiga praktisi ditulis bersama dalam rekap CSV. Penyandingan ini menjaga hubungan antara jendela yang dinilai dan pendapat setiap penilai.')
setp(295,'4.5 Penyusunan Prompt dan Pemanggilan Model')
setp(297,'Pada evaluasi 24 November, skrip memanggil antarmuka chat completions DeepInfra dengan ID deepseek-ai/DeepSeek-V4-Flash-0731. Parameter yang dikirim adalah temperature=0, reasoning_effort=none, dan max_tokens=64. Instruksi meminta objek JSON dengan satu kunci label. Payload yang disimpan menunjukkan bahwa bentuk jawaban diminta melalui instruksi sistem. Dokumentasi model mencantumkan presisi layanan FP8 (DeepInfra, 2026a).')
setp(303,'Tabel 4.7 menelusuri sumber dan fungsi setiap bagian instruksi sistem. Setelah kalimat tugas disusun, batas target dan cara membaca konteks diambil dari tab Mulai, disusul aturan kelas dan cara membaca delta serta CVD. Kalimat terakhir menetapkan objek jawaban. Susunan ini memisahkan instruksi dari demonstrasi dan target (Brown et al., 2020; Bray, 2017).')
p[303].paragraph_format.keep_with_next=True
setp(331,'Pemeriksa membaca prompt_tokens dan completion_tokens pada bagian usage. Token dari cache dibaca dari prompt_tokens_details.cached_tokens dan merupakan bagian dari token masukan. Angka diagregasikan untuk 25 respons per strategi. Nilai usage.estimated_cost disimpan per permintaan dan dijumlahkan dalam USD sesuai penggunaan yang dicontohkan DeepInfra (2026c).')
setp(338,'Pemeriksaan teknis mendokumentasikan fungsi yang dijalankan dan kesesuaian masukan, konfigurasi serta respons tersimpan. Keluaran tahap ini ialah pasangan label, ukuran pemakaian API, dan bukti pemeriksaan yang dapat ditelusuri ke permintaan asal. Bab 5 menggunakan pasangan hasil tersebut untuk menjawab pertanyaan penelitian.')


new(340,345,'Bab ini menyajikan hasil evaluasi sesuai urutan dari skenario dan kualitas rujukan hingga akurasi, perbandingan berpasangan, penggunaan token, dan estimasi biaya. Pembahasan menafsirkan hasil tersebut menurut empat rumusan masalah.')
setp(342,'Pada 24 November 2026, dua strategi diuji pada 25 kartu target yang sama dengan DeepSeek-V4-Flash versi 0731. Dari setiap kartu diperoleh dua respons. Kelima demonstrasi ditambahkan pada permintaan five-shot. Total 50 pemanggilan melalui DeepInfra menghasilkan status HTTP 200 dan identitas model sesuai permintaan.')
setp(343,'Demonstrasi dan target memiliki ID berbeda dari satu paket anotasi. Rekap pascakonfirmasi menyediakan label rujukan untuk evaluasi eksploratif. Urutan pemanggilan strategi diselang-seling berdasarkan urutan kartu.')
setp(344,'Contoh susunan prompt U02 pada Subbab 4.5.3–4.5.5 menunjukkan bagaimana deret target dan instruksi yang identik ditempatkan pada kedua strategi.')
setp(345,'Satu pasangan respons pada satu kartu menjadi unit perbandingan. Untuk setiap strategi, label yang terbaca diperiksa terhadap rujukan yang sama. Token dan estimasi layanan direkap untuk seluruh permintaan, termasuk klasifikasi yang tidak sesuai.')
setp(350,'Tabel 5.1 merangkum ketepatan terhadap label rujukan. Dari 25 target, zero-shot menghasilkan 15 klasifikasi benar dan satu abstensi. Five-shot menghasilkan 18 klasifikasi benar. Macro-F1 merangkum skor F1 dengan bobot yang sama untuk ketiga kelas.')
setp(353,'Tabel 5.2 menyajikan status benar atau salah pada kartu yang sama. Sebanyak 12 kartu dijawab benar oleh kedua strategi, sembilan kartu benar pada satu strategi, dan empat kartu salah pada keduanya.')
setp(356,'Tabel 5.3 menyajikan satu matriks untuk setiap strategi. Baris menyatakan kelas rujukan dan kolom menyatakan prediksi model. Sel pada pertemuan kelas rujukan dan prediksi yang sama menunjukkan klasifikasi benar. Kolom Abstensi memuat keluaran tidak dapat dinilai.')
setp(359,'Tabel 5.4 menempatkan metrik kedua strategi pada satu baris per kelas. Kolom Jumlah kartu menyatakan jumlah target rujukan pada kelas tersebut. Sebagai contoh, recall distribusi sebesar 0,125 pada zero-shot berasal dari satu klasifikasi benar pada delapan target distribusi.')
setp(362,'Gambar 5.1 membandingkan bagian target yang dikenali pada tiap kelas. Label di ujung batang menunjukkan pembilang dan penyebut recall. Kenaikan pada akumulasi dan distribusi terlihat bersama penurunan pada kelas netral.')
setp(365,'Tabel 5.5 menyajikan tiga kartu yang memperlihatkan abstensi, perubahan label antarkondisi, dan kesalahan yang muncul pada kedua strategi.')
new(367,349,'5.1.4 Hasil Uji Eksak McNemar')
new(367,353,'Pasangan tidak selaras pada Tabel 5.2 terdiri atas tiga kartu yang hanya benar pada zero-shot dan enam kartu yang hanya benar pada five-shot. Uji eksak dua sisi pada sembilan pasangan tersebut menghasilkan nilai-p nominal 0,508. Selisih akurasi teramati sebesar 12 poin persentase.')
setp(367,'5.1.5 Penggunaan Token dan Estimasi Biaya API')
setp(368,'Tabel 5.6 menyajikan penggunaan token dan estimasi biaya dari 25 respons per strategi. Total masukan terdiri atas token di luar cache dan dari cache. Estimasi biaya berasal dari penjumlahan nilai usage.estimated_cost pada masing-masing strategi (DeepInfra, 2026c).')
setp(369,'Tabel 5.6 Penggunaan token dan estimasi biaya API per strategi')
front(103,p[369].text)
new(371,368,'Sebagai pemeriksaan silang, jumlah token per respons dikalikan dengan tarif standar publik DeepInfra saat pemeriksaan, yaitu USD 0,06 per sejuta token masukan di luar cache, USD 0,015 untuk masukan dari cache, dan USD 0,18 untuk keluaran. Perhitungan tersebut cocok dengan estimasi yang tersimpan pada seluruh respons dalam batas pembulatan. Angka pada tabel merupakan estimasi layanan. Tarif yang diarsipkan pada tanggal pelaksanaan dan tagihan akhir belum tersedia (DeepInfra, 2026a, 2026c).')
setp(372,'5.2.1 Akurasi Klasifikasi Zero-Shot terhadap Label Rujukan')
setp(373,'Akurasi klasifikasi zero-shot terhadap label rujukan adalah 60%, yaitu 15 dari 25 target. Kelas netral memiliki recall tertinggi pada strategi ini, yakni enam dari tujuh kartu. Akumulasi dikenali pada delapan dari sepuluh kartu, sedangkan distribusi hanya dikenali pada satu dari delapan kartu.')
new(374,373,'Presisi distribusi sebesar 1,000 berasal dari satu prediksi distribusi dan prediksi itu sesuai rujukan. Matriks pada Tabel 5.3 menunjukkan bahwa enam dari tujuh kasus distribusi yang terlewat diberi label netral dan satu menghasilkan abstensi. Dengan demikian, nilai presisi yang tinggi pada kelas distribusi hanya mencerminkan satu prediksi dan perlu dibaca bersama recall yang rendah.')
mov(376,374)
setp(376,'Sebanyak 20 dari 25 respons zero-shot menyertakan pagar kode Markdown sehingga bentuk jawabannya berbeda dari objek JSON yang diminta. Pemeriksa melepaskan pembungkus tersebut sebelum membaca label. Pada U08, label netral yang terbaca tetap berbeda dari rujukan distribusi. Kasus ini menunjukkan bahwa kendala format dapat muncul bersamaan dengan kesalahan isi pada satu respons.')
new(374,372,'5.2.2 Akurasi Klasifikasi Five-Shot dengan Lima Demonstrasi')
setp(374,'Akurasi klasifikasi five-shot dengan lima demonstrasi adalah 72%, yaitu 18 dari 25 target. Seluruh sepuluh kartu akumulasi dikenali. Recall distribusi meningkat dari 1/8 menjadi 5/8, sedangkan recall netral turun dari 6/7 menjadi 3/7. Macro-F1 naik dari 0,545 menjadi 0,682.')
setp(375,'Perbaikan akurasi keseluruhan disertai perubahan pola kesalahan. Tiga kartu netral diprediksi sebagai akumulasi oleh five-shot. Salah satunya ialah U04, yang tepat dikenali oleh zero-shot. Pada U02, five-shot memberi label netral saat rujukannya distribusi, sedangkan zero-shot memberi abstensi. Pada U08, kedua strategi memberi label netral untuk target distribusi. Ketiga contoh memperlihatkan mengapa perubahan akurasi perlu dibaca bersama pola kesalahan per kelas.')
mov(382,377)
setp(382,'Brown et al. (2020) menunjukkan bahwa demonstrasi dalam masukan dapat memperjelas tugas dan pola jawaban tanpa mengubah bobot model. Pada penelitian ini, kelima demonstrasi memberi pasangan fitur dan label serta contoh struktur jawaban sekaligus. Kontribusi masing-masing unsur belum dapat dipisahkan dari rancangan perbandingan dua strategi ini.')
setp(377,'5.2.3 Perbedaan Proporsi Klasifikasi Benar Berdasarkan Uji Eksak McNemar')
setp(378,'Proporsi klasifikasi benar five-shot lebih tinggi 12 poin persentase pada sampel ini. Uji eksak McNemar menghasilkan nilai-p nominal 0,508 berdasarkan enam kartu yang hanya benar pada five-shot dan tiga kartu yang hanya benar pada zero-shot. Pada taraf 0,05, bukti yang tersedia belum cukup untuk menyatakan perbedaan proporsi yang signifikan. Nilai-p tersebut ditafsirkan dalam lingkup evaluasi eksploratif (McNemar, 1947).')
drop(381)
setp(383,'5.2.4 Efisiensi Token dan Estimasi Biaya API')
setp(384,'Zero-shot menggunakan 81.488 token masukan dan menghasilkan 289 token keluaran, sedangkan five-shot menggunakan 415.163 token masukan dan menghasilkan 232 token keluaran. Lima demonstrasi meningkatkan total token masukan menjadi sekitar 5,09 kali. Perubahan tersebut disertai tiga tambahan klasifikasi benar secara neto dan perubahan recall yang berbeda pada setiap kelas.')
setp(385,'Estimasi biaya API pada Tabel 5.6 adalah USD 0,00438834 untuk zero-shot dan USD 0,01062066 untuk five-shot. Estimasi five-shot sekitar 2,42 kali estimasi zero-shot. Selisih rasio biaya dan token masukan berkaitan dengan penggunaan cache yang lebih besar pada five-shot dan tarif lebih rendah untuk masukan dari cache. Pada skenario ini, kebutuhan masukan dan estimasi biaya yang lebih tinggi menyertai kenaikan akurasi keseluruhan serta penurunan recall kelas netral (DeepInfra, 2026a, 2026c).')
new(386,372,'5.2.5 Batas Interpretasi Hasil')
mov(379,386)
mov(380,386)
setp(379,'Fleiss’ Kappa 0,864 menggambarkan kesepakatan pada rekap pascakonfirmasi. Beberapa jawaban telah diperiksa kembali, sementara suara awal tidak tersimpan lengkap. U01 merupakan demonstrasi dengan label mayoritas akumulasi, walaupun pembacaan literal pedoman pada data yang tersimpan memenuhi aturan netral sebagaimana dijelaskan pada Subbab 4.4.4. Akurasi pada Bab 5 mengukur kecocokan terhadap label mayoritas yang digunakan.')
setp(380,'Pemeriksaan tambahan pada 21 target yang memperoleh suara bulat menghasilkan 12 klasifikasi benar pada zero-shot (57,1%) dan 16 pada five-shot (76,2%). Arah selisih pada subset itu sejalan dengan hasil 25 target. Kedua strategi diuji pada satu kumpulan target, dengan demonstrasi berasal dari paket anotasi yang sama. Bukti ini mendukung perbandingan pada skenario yang diuji. Evaluasi dengan periode pengembangan dan pengujian terpisah masih menjadi rancangan.')
new(395,394,'DeepInfra, 2026c. Pricing 101: token math & cost-per-completion explained. [online] Tersedia di: <https://deepinfra.com/blog/pricing-101-token-math-cost-per-completion> [Diakses 4 Desember 2026].')


run=next(Path('eksperimen/runs').glob('20261124T045415Z*'))
read=lambda x:json.loads((run/x).read_text(encoding='utf8'),parse_float=Decimal)
req=read('preflight.json')['requests']
assert len(req)==50
costs=defaultdict(Counter)
for i,q in enumerate(req,1):
 b=read(f'{i:02}_response.json')['body']
 u=b['usage']
 it,ca,ot=u['prompt_tokens'],u['prompt_tokens_details']['cached_tokens'],u['completion_tokens']
 rate=((it-ca)*Decimal('.06')+ca*Decimal('.015')+ot*Decimal('.18'))/10**6
 assert abs(rate-u['estimated_cost'])<=Decimal('1e-19')
 costs[q['strategy']].update({'input':it,'cache':ca,'output':ot,'cost':rate})
r=read('results_format_sensitivity.json')
pairs={(o['id'],o['strategy']):(o['reference'],o['label_normalized']) for o in r}
ids=sorted({x[0] for x in pairs})
assert len(ids)==25 and len(pairs)==50
assert Counter(tuple(pairs[i,s][0]==pairs[i,s][1] for s in ('zero','five')) for i in ids)=={(True,True):12,(True,False):3,(False,True):6,(False,False):4}
class_names=('Akumulasi','Distribusi','Netral')
mr={}
stats={}
for key in ('zero','five'):
 m=Counter(value for (_,s),value in pairs.items() if s==key)
 mr[key]=[[str(m[a.lower(),b.lower()]) for b in (*class_names,'Tidak dapat dinilai')] for a in class_names]
 for a in class_names:
  n=sum(v for (j,k),v in m.items() if j==a.lower())
  nout=sum(v for (j,k),v in m.items() if k==a.lower())
  tp=m[a.lower(),a.lower()]
  stats[(key,a)]=(n,tp/nout,tp/n,2*tp/(n+nout))
fr=lambda x:f'{x:.3f}'.replace('.',',')
comma=lambda x:f'{x:,}'.replace(',','.')
cost=lambda x:f'{x:.8f}'.replace('.',',')

def widths(table,vals):
 table.autofit=False
 table.alignment=1
 for col,w in zip(table.columns,vals):col.width=Cm(w)
 for row in table.rows:
  for c,w in zip(row.cells,vals):c.width=Cm(w)
def form(table,headrows=(0,),nums=(),solid=True):
 for i, row in enumerate(table.rows):
  trpr=row._tr.get_or_add_trPr()
  if trpr.find(qn('w:cantSplit')) is None:trpr.append(elem('cantSplit'))
  if i in headrows and i in (0,1) and trpr.find(qn('w:tblHeader')) is None:trpr.append(elem('tblHeader'))
  for j,cell in enumerate(row.cells):
   for q in cell.paragraphs:
    q.paragraph_format.space_before=Pt(2)
    q.paragraph_format.space_after=Pt(2)
    q.paragraph_format.line_spacing=1
    q.paragraph_format.keep_with_next=solid and i<len(table.rows)-1
    q.paragraph_format.keep_together=True
    q.alignment=1 if i in headrows else (2 if j in nums else 0)
    for rxn in q.runs:
     rxn.font.name='Calibri'
     rxn.font.size=Pt(11)
     rxn.bold=i in headrows
def rst(index,rows,sizes,headers=(0,),num=(),merges=()):
 old=t[index]
 tbl=d.add_table(rows=len(rows),cols=len(rows[0]))
 widths(tbl,sizes)
 tbl._tbl.tblPr.append(deepcopy(old._tbl.tblPr.find(qn('w:tblBorders')))) if old._tbl.tblPr.find(qn('w:tblBorders')) is not None else None
 if tbl._tbl.tblPr.find(qn('w:tblBorders')) is None:
  borders=elem('tblBorders')
  for side in ('top','left','bottom','right','insideH','insideV'):
   borders.append(elem(side,val='single',sz=4,color='686868'))
  tbl._tbl.tblPr.append(borders)
 for i,row in enumerate(rows):
  for j,cell in enumerate(row):
   styled(tbl.cell(i,j).paragraphs[0],str(cell))
 for a,b,c,e in merges:
  tbl.cell(a,b).merge(tbl.cell(c,e))
 form(tbl,headrows=headers,nums=num)
 old._tbl.addprevious(tbl._tbl)
 old._tbl.getparent().remove(old._tbl)
 return tbl

rst(0,[
 ('Penelitian','Objek atau data','Metode dan hasil yang relevan','Kaitan dengan penelitian ini'),
 ('Easley, López de Prado dan O’Hara (2012)','Transaksi di pasar berfrekuensi tinggi','Toksisitas order flow dikaji dalam hubungannya dengan risiko penyedia likuiditas.','Menjelaskan relevansi informasi arus transaksi pada mikrostruktur pasar.'),
 ('Anastasopoulos et al. (2026)','Arus transaksi dalam 11 mata uang utama','Arus transaksi lintas mata uang digunakan untuk menjelaskan dan memprediksi imbal hasil aset kripto.','Mendukung relevansi fitur transaksi pada pasar aset kripto.'),
 ('Brown et al. (2020)','Beragam tugas pemrosesan bahasa','Instruksi dan demonstrasi diberikan melalui masukan teks pada GPT-3.','Mendasari perbandingan prompt tanpa dan dengan contoh.'),
 ('Li et al. (2024)','Informasi on-chain dan off-chain aset kripto','CryptoTrade menggabungkan data pasar dan berita dengan refleksi atas keputusan perdagangan.','Menunjukkan penerapan model bahasa di domain aset kripto dengan tujuan yang berbeda.'),
 ],[3.0,3.2,4.0,3.8])
for i,vals in {
 1:[4,10],2:[3.0,5.5,5.5],3:[2.8,3.8,3.3,4.1],5:[3.0,3.8,3.6,3.6],
 6:[2.7,3.0,4.0,4.3],7:[2.4,6.0,5.6],8:[3.5,10.5],9:[3.4,4.5,6.1],
 13:[2.55,5.55,5.9],16:[4,5,5],17:[3.0,6.1,4.9],19:[4.0,5.0,5.0],22:[1.35,2.55,3,3,4.1]
 }.items():
 widths(t[i],vals)
 form(t[i],nums=(1,2) if i==19 else ())
styled(t[2].cell(0,1).paragraphs[0],'Evaluasi independen (rencana)')
styled(t[2].cell(5,1).paragraphs[0],'Ukuran sampel ditetapkan melalui analisis daya uji sebelum pengujian.')
styled(t[3].cell(3,0).paragraphs[0],'XLSX paket anotasi')
styled(t[19].cell(0,0).paragraphs[0],'Hasil zero-shot')
for i in (2,3,19):form(t[i],nums=(1,2) if i==19 else ())
rst(18,[
 ('Ukuran','Zero-shot','Five-shot'),
 ('Klasifikasi benar dari 25 target','15','18'),
 ('Akurasi','60%','72%'),
 ('Macro-F1',fr(sum(stats['zero',a][3] for a in class_names)/3),fr(sum(stats['five',a][3] for a in class_names)/3))
 ],[7.2,3.4,3.4],num=(1,2))
heads=('Kelas rujukan','Akumulasi','Distribusi','Netral','Abstensi')
matrix=[]
for key,name in [('zero','Zero-shot'),('five','Five-shot')]:
 matrix.extend([(name,'','','',''),heads,*[(name,*line) for name,line in zip(class_names,mr[key])]])
rst(20,matrix,[3.5,2.625,2.625,2.625,2.625],headers=(0,1,5,6),num=(1,2,3,4),merges=((0,0,0,4),(5,0,5,4)))
data=[
 ('Kelas rujukan','Jumlah\nkartu','Zero-shot','','','Five-shot','',''),
 ('','','Presisi','Recall','F1','Presisi','Recall','F1'),
]
for a in class_names:
 n,*z=stats['zero',a]
 data.append((a,n,*map(fr,z),*map(fr,stats['five',a][1:])))
rst(21,data,[2.55,1.85,1.6,1.6,1.6,1.6,1.6,1.6],headers=(0,1),num=tuple(range(1,8)),merges=((0,0,1,0),(0,1,1,1),(0,2,0,4),(0,5,0,7)))
rst(23,[
 ('Ukuran pemakaian API','Zero-shot','Five-shot'),
 ('Token masukan total',*(comma(costs[x]['input']) for x in ('zero','five'))),
 ('Token masukan di luar cache',*(comma(costs[x]['input']-costs[x]['cache']) for x in ('zero','five'))),
 ('Token masukan dari cache',*(comma(costs[x]['cache']) for x in ('zero','five'))),
 ('Token keluaran',*(comma(costs[x]['output']) for x in ('zero','five'))),
 ('Estimasi biaya dari respons (USD)',*(cost(costs[x]['cost']) for x in ('zero','five'))),
 ],[6.6,3.7,3.7],num=(1,2))

# Bakukan istilah asing yang sebelumnya muncul dalam satu run tanpa format.
for q in d.paragraphs:
 if q.style.name not in ('Normal','List Paragraph','Heading 2','Heading 3','Table Caption','Figure Caption'):continue
 if '\t' in q.text or q._p.xpath('.//m:oMath|.//w:instrText|.//w:drawing') or not q.text:continue
 rr=[rxn for rxn in q.runs if rxn.text]
 if rr and all(rxn.italic is None and not rxn.bold for rxn in rr): styled(q,q.text)
for q in d.paragraphs:
 if q.style.name in ('Table Caption','Figure Caption'):
  q.alignment=1
  q.paragraph_format.keep_together=True
  for run in q.runs:run.bold=True

assert [p[122].text,p[123].text,p[124].text,p[125].text]==[x.text for x in d.paragraphs if x.style.name=='List Paragraph' and x.text.endswith('?')]
assert len([table for table in d.tables if len(table.columns)==1])==6
d.save(dst)
print(dst.name)

