# Riset: pemeriksa hasil baca scanner

> 30 Nov 2026, setelah angka jurnal dikunci. Aplikasi tidak diubah. Skrip: `scripts/uji_pemeriksa.py`.
> C-uji tidak dipakai; ukuran di C-pengembangan dan set baris L-B (`scripts/uji_baris.py`).

## 1. Pertanyaan

Farrel mengusulkan pemeriksaan hasil baca sebelum ditampilkan: apakah bacaan ini memang tulisan Jawa yang bermakna, bukan rangkaian huruf acak? Ada dua masalah yang berbeda:

- **A. Tulisan bermakna atau sampah?** Contohnya ꦫꦃꦫꦃꦫꦔꦁ… atau ꦗꦗꦩ dari gambar yang bukan aksara Jawa.
- **B. Kata yang benar atau salah baca?** Contohnya "pugingwuh" atau "adhimhayim", yang sebenarnya satu-dua huruf dari kata asli.

## 2. Temuan dari literatur

| Sumber | Inti |
| --- | --- |
| Manchu OCR, [arXiv 2611.23900](https://arxiv.org/pdf/2611.23900) | CRNN-CTC, bahasa sumber daya rendah. Dekode terbatas kamus dengan *fallback* ke greedy bila skor CTC versi kamus jauh lebih rendah: 85,5% vs greedy 79,8% vs kamus saja 82,4%. Kamus lebih besar (530 ribu kata) turun ke 81,5%. |
| Transliterasi aksara Jawa + kamus, [PMC7191592](https://pmc.ncbi.nlm.nih.gov/articles/PMC7191592/) | Aksara Jawa ditulis tanpa spasi, jadi harus disegmentasi dulu. Kamus Bausastra 49.801 kata, akurasi 81,64%. Ejaan lama berbeda dari kamus. |
| Google Lens Go, [Google Research](https://research.google/blog/giving-lens-new-reading-capabilities-in-google-go/); paten [US 6823084](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/6823084) | Nama diri dan nama tempat dikenali lewat Knowledge Graph atau gazetteer, agar tidak "dikoreksi". |
| Kazakh 2026 ([ACL](https://aclanthology.org/2026.cawl-1.8/)), ICDAR HIPE-OCRepair 2026 ([arXiv 2607.08143](https://arxiv.org/html/2607.08143)), [arXiv 2510.06743](https://arxiv.org/pdf/2510.06743) | LLM untuk koreksi OCR di bahasa sumber daya rendah sering mengarang dan mengoreksi berlebihan. Selain itu, aturan privasi melarang hasil scan keluar perangkat. |
| SelectiveNet ([arXiv 1901.09192](https://arxiv.org/pdf/1901.09192)), [arXiv 2603.19790](https://arxiv.org/pdf/2603.19790) | Menolak itu sah, asalkan cakupan dan risiko dilaporkan. |

## 3. Yang diuji

- **Lapis A:** skor model bahasa huruf L5 yang sudah ada di aplikasi (`model_bahasa.json`), yaitu log-peluang rata-rata per huruf dalam urutan tampak. Bacaan di bawah ambang ditandai.
- **Lapis B:**
  - Kamus 14.850 bentuk kata aksara dari korpus yang sudah dipakai L5: Wikipedia jv (CC BY-SA), nama OSM (ODbL), dan kata konten/papan. Ditulis ulang dari Latin lewat `latin_ke_jawa.py`.
  - Segmentasi unigram per potongan di antara pada.
  - Koreksi kata berjarak edit 1, lalu skor CTC paksa (algoritma maju) untuk aturan *fallback* gaya Manchu.
  - Juga diuji *reranking* 20 kandidat beam CTC dengan bobot model bahasa dan kamus.

Data: set baris L-B dengan pembaca r2 (wiki val 400, v4c val 400, Nusa uji 69, negatif 600), serta 25 foto C-pengembangan lewat pipeline gen2 (`ESKALASI=terima BAHASA=1`).

## 4. Hasil

### Lapis A: tulisan bermakna

| Set | Hasil |
| --- | --- |
| Set baris: AUC positif vs 34 negatif yang lolos penilai | wiki 0,926 · v4c 0,921 · Nusa 0,956 |
| Ambang −4,54 (1% positif ikut ditandai) | 15/34 negatif tertangkap |
| Ambang −4,06 (2%) | 17/34 |
| Ambang −3,76 (5%) | 20/34 |
| C-pengembangan, tanpa ambang | negatif ditolak 11/13 · foto CER ≤ 0,2: 7/12 · rata CER 0,333 |
| C-pengembangan, −4,54 | 11/13 · 7/12 · 0,348 (hanya memangkas baris pendek di C13) |
| C-pengembangan, −3,76 | 11/13 · 7/12 · 0,413 (C22 ikut terbuang) |

Dua negatif yang lolos di C-pengembangan (N01, N07) justru terlihat seperti bahasa Jawa yang wajar menurut model (−3,3 dan −2,7), jadi lapis A tidak menangkapnya.

### Lapis B: pemeriksa kata

- **Cakupan kamus pada bacaan yang benar rendah:** wiki 0,61, Nusa 0,60. Teks Wikisource dan Nusa adalah bahasa Jawa sastra lama, sedangkan kamus dari bahasa Jawa modern dan nama tempat.
- **Cakupan tidak membedakan bacaan benar dari salah:** AUC wiki 0,575, Nusa 0,464. v4c 0,760, tetapi teks v4c sintetis dan sebagian kosakatanya dari sumber yang sama dengan kamus, jadi bocor.
- **Usulan kamus + fallback** (bacaan TERIMA; "τ" = batas selisih skor CTC antara greedy dan versi kamus):

| Set | Salah baca | τ | Ditandai | Usulan = label | Benar ikut ditandai |
| --- | --- | --- | --- | --- | --- |
| wiki | 160 | ≤ 8 | 0 | 0 | 9/228 |
| v4c | 208 | ≤ 8 | 10 | 1 | 1/67 |
| Nusa | 35 | ≤ 8 | 1 | 0 | 0/32 |
| semua | | tanpa batas | hampir semua | ±0 | hampir semua bacaan benar ikut diubah |

- **Batas atas (oracle):** label hanya ada di 20 kandidat beam teratas pada 61/160 (wiki), 58/208 (v4c), dan 17/35 (Nusa). Selisih skor CTC median antara bacaan dan label sekitar 7–9 nat. Artinya, sekitar dua pertiga kesalahan berasal dari gambar, sehingga pemeriksa teks apa pun tidak bisa memperbaikinya.
- ***Reranking* 20 kandidat beam** (diperbaiki / dirusak):

| Bobot | wiki | v4c | Nusa |
| --- | --- | --- | --- |
| kamus 0,3 | +9 / −29 | +14 / −3 | +3 / −7 |
| LM 0,2 + kamus 0,3 | +8 / −26 | +19 / −4 | +4 / −7 |

Teks nyata (wiki, Nusa) selalu rugi; hanya v4c yang untung, dan itu karena bocor.

## 5. Kesimpulan

1. **Lapis B tidak dipasang.** Dengan kamus berlisensi yang tersedia, pemeriksa kata merusak lebih banyak daripada memperbaiki di teks nyata. Hasil ini sejalan dengan peringatan makalah Manchu dan PMC soal kamus yang tidak cocok domain. Supaya berguna, dibutuhkan kamus besar yang cocok dengan domain papan dan nama tempat, dan itu pun hanya bisa mengatasi sekitar sepertiga kesalahan.
2. **Lapis A hanya bermanfaat kecil.** Di set baris, setengah dari bacaan sampah yang lolos bisa tertangkap dengan biaya 1–2% bacaan benar. Di foto C-pengembangan tidak ada negatif yang bertambah tertolak, dan ambang yang lebih ketat merusak C22. Kalau dipasang, sebaiknya hanya sebagai **RAGU** (bukan TOLAK) di ambang −4,5. Keputusan ada pada Farrel.
3. **Sumber utama salah baca ada di gambar, bukan di bahasa.** Langkah dengan dampak terbesar tetap pembaca yang lebih baik (data nyata, augmentasi font hias), ditambah layar "Perbaiki hasil" yang sudah ada untuk koreksi manual.

## 6. Cara mengulang

```bash
PEMBACA=docs/random/aksaralens_pembaca_b2r2.onnx python -X utf8 scripts/uji_pemeriksa.py simpan --wiki docs/random/wiki_val --v4c docs/random/v4c_val --keluar lp_r2.pkl
python -X utf8 scripts/uji_pemeriksa.py nilai --cache lp_r2.pkl
PEMBACA=docs/random/aksaralens_pembaca_b2r2.onnx ESKALASI=terima BAHASA=1 python -X utf8 scripts/uji_pemeriksa.py foto --keluar cp_r2.pkl
```

Analisis oracle beam dan *reranking* dijalankan sebagai skrip sementara di luar repo. Angkanya dicatat di atas.
