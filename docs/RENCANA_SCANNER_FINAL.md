# Rencana Scanner Final (v4)

> Dokumen serah-terima. Bisa dijalankan oleh Claude Code, Codex, Cursor, Gemini/Antigravity, atau manusia tanpa membaca
> percakapan sebelumnya. Ditulis 5 Nov 2026 setelah v3 (PR #23) dirilis ke `develop`.
> Melanjutkan `docs/RENCANA_SCANNER_CERDAS.md` bagian 11, langkah 4 sampai 6. Bila dua dokumen bertentangan, dokumen ini yang terbaru;
> tetap tanyakan Farrel bila ragu.

## 0. Untuk agen yang melanjutkan

1. Jalankan Protokol Agen di `KOLABORASI.md` bagian 0. Pemilik scanner: **Farrel** (wilayah `src/ml/`, `src/aksara/`, `src/features/scanner/`, `public/models/`).
2. Baca `CLAUDE.md` (aturan yang tidak boleh dilanggar), lalu dokumen ini, lalu `docs/RENCANA_SCANNER_CERDAS.md` bagian 11 bila butuh latar.
3. Kerja di cabang `feature/scanner-v4` dari `develop`. **`develop` = produksi Vercel**: merge berarti rilis. Merge hanya bila gerbang di bagian 7 lulus.
4. Kerjakan langkah berurutan dari bagian 5. Setiap langkah berdiri sendiri dan boleh dirilis sendiri bila lebih baik dari produksi.
5. Catat hasil setiap langkah di bagian 9 dokumen ini (tabel status) dan di `docs/EVALUASI.md`. Jangan mengarang angka.

### Protokol pembaruan (wajib untuk semua AI, apa pun mereknya)

Dokumen ini adalah **satu-satunya sumber kebenaran** untuk scanner. Tujuannya: Claude, Codex, Cursor, Gemini, atau manusia yang menggantikan
yang lain bisa langsung paham keadaan terakhir tanpa membaca percakapan. Karena itu:

| Kapan | Apa yang diperbarui | Di mana |
| --- | --- | --- |
| Awal sesi | Baca bagian 9 (papan) dan 11-12 (log); mulai dari "BERIKUTNYA" di log sesi terakhir | dokumen ini |
| Mulai sebuah langkah | Ubah status papan ke `[~]`, isi pemilik | bagian 9 |
| Ada angka ukuran baru | Tambah baris di tabel hasil dan di `docs/EVALUASI.md`, lengkap dengan perintah dan set uji | bagian 9 dan `docs/EVALUASI.md` |
| Farrel memutuskan sesuatu, atau ada temuan penting | Tambah satu baris di log keputusan (alasan + sumber) | bagian 11 |
| Rencana berubah | Ubah bagian 5 dan catat alasannya di bagian 11; jangan menghapus riwayat | bagian 5 dan 11 |
| Sebelum berhenti (selesai, kehabisan token, atau ganti AI) | Tambah entri log sesi: apa yang dikerjakan, apa yang belum terverifikasi, **perintah pertama untuk sesi berikutnya** | bagian 12 |
| Setelah merge ke `develop` | Satu baris di `KOLABORASI.md` bagian 8 (Log Farrel) dan ringkasan di `PROJECT_STATE.md` (pribadi) | keduanya |

Aturan format: log **append-only**, terbaru di bawah, satu baris per entri, tanggal ISO. Tulis angka dengan satuan dan set ujinya.
Tulis juga apa yang gagal (hasil negatif sama berharganya). Jangan menulis kunci API, kata sandi, atau jalur foto pengguna.
Pembaruan dokumen ikut dalam commit yang sama dengan perubahan kodenya.

## 1. Batasan yang sudah diputuskan Farrel

| Batasan | Arti praktis |
| --- | --- |
| Tenggat **Jumat 6 Nov 2026** untuk versi yang "bagus"; batas akhir Plan C tetap 5 Des 2026 | Urutan langkah disusun dari dampak terbesar per jam kerja |
| **Wajib buatan sendiri:** pengolahan citra, visi komputer, pembuatan/pelatihan model, pemrosesan data sebelum pelatihan | Semua langkah di bawah memakai kode dan model kita sendiri; bantuan luar hanya alat bantu data |
| **Tidak memakai penagihan Gemini** (5 Nov 2026) | Tidak ada API berbayar. Rencana ini tidak bergantung pada Gemini sama sekali |
| Bantuan luar boleh, tapi **bukan pembaca di aplikasi** dan **foto pengguna tidak keluar perangkat** | Model terbuka (mis. PP-OCRv5 Latin) boleh dipakai **di komputer kita** untuk membantu melabeli data latih |
| Tidak ada rahasia di repo; kunci Gemini yang pernah ditempel di chat harus di-*rotate* Farrel | Jangan menulis kunci apa pun ke berkas |
| Foto Set C, Commons, NusaAksara tidak di-commit | Semua data di `docs/random/` (gitignored) |

## 2. Keadaan sekarang (v3 di produksi)

Pipeline (`src/ml/model2/scan.ts`): grayscale → polaritas/deskew → **detektor PP-OCRv5 mobile** (640 px) → **klasifikator aksara** (CNN 79 ribu parameter, buang kotak bukan-Jawa) → gabung baris → **pembaca CRNN v2** (tinggi 64, CTC) → penilai TERIMA/RAGU/TOLAK.

| Ukuran (C-pengembangan, 15 foto) | Produksi lama | **v3 (sekarang)** |
| --- | --- | --- |
| Akurasi suku kata foto utuh | 11,2% | **32,6%** |
| Baris sampah pada keluaran | 55,6% | **10,0%** |
| Foto tanpa aksara ditolak | 12/13 | 12/13 |
| Recall baris Jawa | 3/11 | 6/11 |
| NusaAksara pemisahan (recall / presisi) | 82,8% / 86,9% | **91,5% / 96,6%** |
| Waktu di ponsel 8 inti | — | 10–11 dtk (det 2,2; baca 3,6 untuk 8 bacaan; ±3 dtk belum terurai) |

**Penghambat utama sekarang adalah pembaca, bukan detektor.** Buktinya:
- Detektor menemukan 10 dari 11 baris; empat hilang di tahap membaca atau menilai.
- Pada potongan tepat buatan tangan, pembaca v2 hanya benar sekitar separuh (8/14 dengan CER ≤ 0,33).
- Kesalahan terbanyak: **huruf cetak tebal** (hanacaraka papan), **font hias/relief**, tulisan terang di latar gelap, dan jarak huruf lebar.
- Pembaca v3 sintetis (percobaan 2 Nov) mencapai 93% di sintetis tetapi hanya 30% di potongan nyata, jadi **sintetis saja tidak cukup**.

**Yang tidak ada:** potongan foto nyata **bertranskripsi**. Kita punya 161 potongan Jawa dari 131 foto Commons (`docs/random/foto_nyata/`), tetapi labelnya hanya "Jawa/bukan", bukan teksnya. Itu yang harus dibuat tanpa Gemini.

## 3. Ide inti

Tiga tuas, semuanya buatan sendiri:

1. **Pengolahan citra saat membaca (tanpa latih ulang, paling cepat).** Banyak salah baca disebabkan ketebalan goresan dan kontras, bukan bentuk huruf. Normalisasi ketebalan goresan, ditambah beberapa varian potongan yang dipilih lewat keyakinan CTC, bisa menaikkan akurasi tanpa Colab.
2. **Mesin data: transkripsi tanpa API.**
   - Papan jalan di Yogyakarta dan Surakarta hampir selalu **dwibahasa**: tulisan Latin "JL. MALIOBORO" dan aksara Jawanya berisi kata yang sama.
   - Jadi Latin dibaca oleh model OCR Latin terbuka di laptop (atau diketik manusia, karena Latin mudah). Teks itu lalu diubah ke aksara oleh **transliterator Latin→Jawa buatan kita**, dan hasilnya **diverifikasi oleh pembaca kita sendiri** lewat skor CTC paksa.
   - Sisanya dilabeli lewat alat koreksi cepat: prediksi model sudah terisi, manusia tinggal membetulkan.
3. **Fine-tune pembaca CRNN v2** (arsitektur sama, jadi kode web tidak berubah) dengan campuran:
   - NusaAksara;
   - sintetis v4 yang lebih mirip papan (latar foto nyata, banyak font, goresan tebal);
   - potongan nyata hasil mesin data.

Ditambah **dekoder bahasa** (kamus nama tempat dan kata Jawa) untuk membetulkan salah baca kecil, dan pemangkasan waktu.

### Peta kebutuhan mata kuliah

| Kebutuhan | Komponen di rencana ini |
| --- | --- |
| Pengolahan citra | Normalisasi goresan (transformasi jarak, erosi/dilasi), CLAHE, binarisasi Sauvola, inpainting latar, deskew per baris, polaritas Otsu |
| Visi komputer | Detektor teks, klasifikator aksara, pembaca CRNN, pemasangan kotak Latin–Jawa secara geometris |
| Machine/deep learning | Fine-tune CRNN (CTC), *self-training*, dekoder beam + model bahasa karakter |
| Pemrosesan data | Mesin label (transliterasi, verifikasi CTC paksa, penyaringan), sintetis v4, pembagian data per foto agar tidak bocor, augmentasi |

## 4. Alat yang dipakai

| Alat | Untuk | Catatan |
| --- | --- | --- |
| Python lokal (`python -X utf8`, bukan `python3`) + onnxruntime, OpenCV, numpy | Bangku uji, mesin data, eksperimen pengolahan citra | Sudah terpasang dan terbukti jalan |
| Google Colab GPU gratis (Farrel menjalankan) | Fine-tune pembaca | Bila kuota habis: **Kaggle Notebooks** (GPU gratis sekitar 30 jam per minggu) |
| Notebook `docs/random/AksaraLens_Model2_v3.ipynb`, dibangun oleh `scripts/buat_notebook_v3.py` + `scripts/adegan_v3.py` | Generator sintetis dan sel latih | Dipakai ulang; v4 menambah sel, bukan menulis ulang |
| `latin_PP-OCRv5_mobile_rec` (ONNX, Apache-2.0, Hugging Face) | Membaca tulisan **Latin** papan untuk mesin data, hanya di laptop | Pembantu label, bukan pembaca aplikasi |
| Plugin Claude **huggingface-skills** (opsional) | Skill `huggingface-vision-trainer` dan `huggingface-datasets` untuk sel latih dan pengunduhan model | Pasang lewat katalog plugin claude.ai; tidak wajib |
| Bangku uji: `scripts/uji_set_c.py`, `scripts/uji_nusa.py`, `scripts/pipeline_cerdas.py` | Mengukur setiap perubahan | Lihat bagian 7 untuk cara memakai |

## 5. Langkah kerja

Urutan berdasarkan dampak per jam. **Jalur Jumat** = L1 sampai L4. L5 sampai L7 boleh setelah Jumat.

### L1. Pengolahan citra saat membaca (agen, 2–4 jam, tanpa Colab)

**Tujuan:** pembaca v2 yang sama membaca lebih banyak potongan dengan benar.

**Kerjakan dulu di Python** (`scripts/pipeline_cerdas.py`, fungsi `baca_dua_arah`), ukur, baru salin ke TS:
1. **Normalisasi ketebalan goresan.** Hitung lebar goresan median dari transformasi jarak (`cv2.distanceTransform`) pada tinta hasil Otsu, dinyatakan relatif terhadap tinggi baris. Bandingkan dengan nilai yang sama pada baris NusaAksara (data latih v2), lalu erosi atau dilasi dengan kernel kecil sampai mendekati nilai itu. Ini sasaran langsung untuk huruf cetak tebal.
2. **Varian kontras:** potongan asli, CLAHE (`clipLimit` 2, ubin 8), dan binarisasi Sauvola yang dihaluskan ringan.
3. **Pilih lewat keyakinan.** Baca semua varian, ambil keluaran dengan keyakinan CTC rata-rata tertinggi. Varian hanya untuk potongan yang belum TERIMA pada bacaan pertama, supaya waktu tidak membengkak.
4. **Tepi dan tinggi:** coba tambahan tepi 10–20% tinggi dan tinggi tinta 70–85% dari 64 px seperti data latih.

**Ukur:** C-pengembangan, potongan tepat (14 potongan tangan), dan NusaAksara. Laporkan per varian dan gabungan.
**Lulus:** akurasi foto utuh C-pengembangan naik **≥ 5 poin** dari 32,6%, NusaAksara tidak turun > 1 poin, jumlah bacaan per foto naik ≤ 2×.
**Lalu:** salin ke `src/ml/model2/gambar.ts` (fungsi murni + test Vitest) dan `scan.ts`; cek paritas pada 8 foto uji.
**Bila gagal:** simpan hanya varian yang terbukti membantu; catat hasil negatif.

### L2. Mesin data: transkripsi potongan nyata (agen 3 jam + Farrel/tim 1–2 jam)

**Tujuan:** 300 atau lebih potongan nyata bertranskripsi, tanpa API berbayar.

1. **Transliterator Latin→Jawa** `scripts/latin_ke_jawa.py` (logika murni, wajib test):
   - aturan suku kata: nglegena, sandhangan swara, pangkon akhir kata, cecak/layar/wignyan, pasangan untuk gugus konsonan, `dh`/`th`/`ny`/`ng`;
   - keluaran berupa Unicode Jawa dalam charset `scanner_charset.json`.
   - Uji dengan pasangan dari konten belajar (`src/content/`) dan contoh nama jalan.
   - Catat bahwa ejaan papan kadang mengikuti ejaan lama, sehingga hasilnya draf.
2. **Pasangkan kotak Latin–Jawa** di foto Commons:
   - Detektor PP memberi semua kotak; klasifikator memisahkan Jawa dan bukan.
   - Kotak Latin terdekat di atas atau bawah dengan lebar sebanding menjadi pasangannya (aturan geometri, buatan sendiri).
   - Tulisan Latin dibaca dengan `latin_PP-OCRv5_mobile_rec` di laptop. Bila gagal, Farrel mengetik Latin-nya.
3. **Verifikasi CTC paksa:** untuk setiap usulan label, hitung `-log P(label | potongan)` dengan pembaca v2, dinormalisasi per karakter.
   - Terima otomatis bila skor ≤ ambang (dipilih dari 30 sampel yang dicek manusia).
   - Selebihnya masuk antrean koreksi.
4. **Alat koreksi** `scripts/alat_label.html`, halaman lokal yang dibuka langsung di browser tanpa server:
   - menampilkan potongan, usulan label dalam aksara dan Latin, serta tombol terima/ubah/buang;
   - pengguna mengetik **Latin**, dan transliterator versi JS mengubahnya ke aksara;
   - mengekspor `label_teks.json`.
   - Siapa pun di tim yang bisa membaca aksara Jawa boleh mengoreksi.
5. **Tambah foto bila kurang dari 300 potongan:** jalankan `scripts/unduh_foto_nyata.py` dengan kategori Commons lain (papan jalan Yogyakarta/Surakarta, gapura, prasasti modern, spanduk). Set C dan set uji baru tidak boleh ikut.
6. **Bagi per foto sumber:** 85% latih, 15% validasi nyata.

**Lulus:** ≥ 300 potongan berlabel teks, 30 sampel acak dicek manusia, galat label ≤ 10%.
**Bila kurang:** tetap lanjut ke L4 dengan yang ada (≥ 150). Data nyata sedikit tetap membantu fine-tune (lihat bagian 11 `RENCANA_SCANNER_CERDAS.md`, Bharat Scene Text).

### L3. Sintetis v4 yang mirip papan (agen 2–3 jam, dijalankan di Colab bersama L4)

Tambahkan ke `scripts/adegan_v3.py` (jangan menulis ulang):
- **Latar nyata:** potongan latar dari foto Commons yang tulisan Latinnya dihapus dengan `cv2.inpaint` (masker = kotak detektor). Aksara dirender di atasnya dengan warna dan polaritas yang diambil dari latar itu.
- **Ketebalan goresan:** dilasi/erosi acak setelah render, agar ada huruf sangat tebal dan sangat tipis.
- **Font:** semua font Jawa berlisensi jelas yang ada di notebook. Tambah font OFL lain hanya bila lisensinya tercatat. Render dengan Pillow + raqm (jalan di Colab Linux; di Windows rendering Jawa Pillow rusak).
- **Jarak huruf lebar, relief** (emboss dengan bayangan arah), **perspektif**, blur gerak, silau, kompresi JPEG.
- **Teks:** nama tempat dan kata dari kamus L5, bukan hanya suku acak.

**Lulus:** 48 sampel dilihat dan tampak seperti potongan nyata. Simpan lembar kontaknya.

### L4. Fine-tune pembaca v4 (Farrel menjalankan Colab, ±1–2 jam GPU per putaran)

- **Mulai dari bobot CRNN v2**, dengan arsitektur, charset dan tinggi 64 tetap sama, sehingga `src/ml/model2/ctc.ts` dan kode web tidak berubah.
- **Campuran per batch** (titik awal): NusaAksara 35%, sintetis v4 35%, potongan nyata L2 30% (di-*oversample* dengan augmentasi).
  - Potongan nyata ikut melewati pra-proses L1 yang sama, supaya latih dan pakai konsisten.
- **Jadwal:** lr kecil (1e-4 hingga 3e-4) dengan *warmup*. Lapisan konvolusi bawah dibekukan pada 20% awal langkah. *Early stopping* pada validasi nyata.
- **Ekspor:** ONNX dengan nama masukan/keluaran sama seperti v2. Cek keluaran ONNX identik dengan PyTorch. Ukuran ≤ 10 MB.
- **Self-training (putaran 2, opsional):**
  - model v4 membaca potongan nyata tak berlabel;
  - yang keyakinannya tinggi **dan** lolos validitas tata aksara masuk data latih;
  - maksimal 2 putaran.
- **Maksimal 3 putaran Colab.** Setiap putaran membidik dua golongan kesalahan terbesar dari analisis kesalahan.
- **Lulus:**
  - potongan nyata validasi ≥ 70% suku kata, dan lebih baik dari v2;
  - NusaAksara ≥ 88%;
  - foto utuh C-pengembangan ≥ 45%.

### L5. Dekoder bahasa (agen, 3–4 jam, setelah Jumat bila waktu habis)

- **Kamus:**
  - nama jalan, kampung, dan tempat Yogyakarta/Surakarta (daftar publik, mis. OpenStreetMap, ODbL; atribusi dicatat);
  - kata dari Wikipedia bahasa Jawa (CC BY-SA), ditransliterasi lewat `latin_ke_jawa.py`;
  - kata dari konten belajar.
- **Model bahasa karakter** n-gram (n = 4) atas urutan aksara, berupa JSON kecil ≤ 500 KB.
- **Beam search CTC** (lebar 8) dengan bobot model bahasa, di `src/ml/model2/ctc.ts`: fungsi murni + test, versi Python disamakan.
- **Lulus:** foto utuh naik ≥ 3 poin tanpa menambah kata karangan pada foto negatif, dan waktu tambahan ≤ 100 ms per baris.

### L6. Waktu scan (agen, 2 jam)

- Uraikan ±3 dtk yang belum terhitung (dekode gambar, mode area, salinan kanvas) lewat `?debug`.
- Batasi bacaan: maksimal 6 kotak teratas menurut skor klasifikator, lalu varian L1 hanya untuk 2 kotak paling ragu.
- Coba `?ep=webgpu` pada ponsel yang mendukung.
- **Sasaran realistis:** ≤ 6 dtk di ponsel. Target ≤ 3 dtk di PRD baru mungkin dengan pembaca lebih kecil; catat sebagai pekerjaan lanjutan, jangan dipaksakan.

### L7. Set uji baru dan rilis (Farrel + agen)

- Minimal 40 foto baru yang belum pernah dilihat: 10 dari kamera ponsel lewat aplikasi, sisanya Commons di luar data latih. Kunci jawaban dibuat sekali, diukur **sekali** per kandidat rilis.
- Unggah model ke `models/v2` (bucket Supabase). `models/v1` tetap ada sebagai jalan kembali (`VITE_MODEL_URL`).
- Uji di URL preview Vercel dari ponsel: kamera, galeri, Atur area, foto tanpa aksara, login Google.

## 6. Jadwal

| Kapan | Apa | Siapa |
| --- | --- | --- |
| Kamis 5 Nov malam | L1 Python + ukur; L2 langkah 1–3 | Agen |
| Jumat 6 Nov pagi | L2 koreksi label (alat koreksi) dan L3 | Farrel/tim + agen |
| Jumat siang | L4 putaran 1 di Colab; L1 masuk TS | Farrel + agen |
| Jumat sore | Gerbang bagian 7; rilis bila lulus | Agen, uji ponsel Farrel |
| Setelah Jumat | L4 putaran 2–3, L5, L6, L7 | Siapa pun dengan rencana ini |

Bila hanya L1 yang selesai pada Jumat, itu pun dirilis bila lulus gerbang. Produksi saat ini (v3) sudah menjadi Plan C yang layak.

## 7. Gerbang rilis dan cara mengukur

Perintah (dari root repo):

```bash
npm test
npm run typecheck
npm run build
python -X utf8 scripts/uji_set_c.py      # C-pengembangan; C-uji hanya di gerbang akhir
python -X utf8 scripts/uji_nusa.py       # penjaga regresi buku
```

- Skrip uji memakai `scripts/rujukan_scanner.py`. Untuk mencoba detektor/klasifikator/pembaca lain tanpa mengubah skrip, timpa fungsinya lewat pembungkus (pola `ruj.kotak_detektor = f`, lihat contoh di bagian 10).
- Setelah `npm run build`, kembalikan `public/assets_list.json` dan `public/uiux_list.json` (berkas hasil build) dengan `git checkout --` sebelum commit.

| Gerbang | Syarat merge ke `develop` |
| --- | --- |
| Lebih baik dari produksi | Akurasi foto utuh C-pengembangan > 32,6% dan baris sampah ≤ 10% |
| Penolakan | Foto tanpa aksara ditolak ≥ 12/13 |
| Penjaga buku | NusaAksara pemisahan dan presisi turun ≤ 1 poin dari 91,5% / 96,6% |
| Teknis | Test (kecuali `soal.test.ts` milik Emil yang sudah gagal sebelumnya), typecheck, build lulus; paritas Python–web pada 8 foto |
| Ponsel | Farrel mencoba preview: tidak macet, waktu tercatat |

Target akhir tetap dari `RENCANA_SCANNER_CERDAS.md` bagian 10. **Minimum rilis:** suku kata ≥ 60%, foto CER ≤ 0,2 ≥ 40%. Target Jumat yang realistis: **45–55%** suku kata foto utuh. Bila hanya font hias yang menghalangi, usulkan pengecualian berbukti ke Farrel.

## 8. Risiko dan jalan keluar

| Risiko | Jalan keluar |
| --- | --- |
| Pasangan Latin–Jawa sedikit (banyak foto hanya aksara) | Alat koreksi manusia dengan prediksi terisi; *self-training* L4 |
| Transliterator salah pada ejaan papan lama | Verifikasi CTC paksa menyaring, sampel dicek manusia, label meragukan dibuang |
| Fine-tune merusak buku (lupa) | NusaAksara 35% di setiap batch, gerbang penjaga |
| Kuota Colab habis | Kaggle Notebooks; atau pakai bobot terbaik yang ada |
| Varian L1 memperlambat | Hanya untuk potongan RAGU, batas jumlah kotak (L6) |
| Angka bergoyang karena sampel kecil (15 foto) | Laporkan jumlah foto; keputusan yang bergantung 1–2 foto ditunda sampai set uji L7 |
| Waktu ≤ 3 dtk tidak tercapai | Laporkan jujur, sasaran ≤ 6 dtk, pembaca kecil sebagai pekerjaan lanjutan |

**Plan C (sudah aktif di produksi):** v3 dengan cakupan jujur, yaitu cetak bersih dan papan jelas didukung, font hias belum. Ditambah bingkai terpandu (Atur area). Setiap langkah di atas hanya menambah.

**Tidak dipakai:** API berbayar, LLM yang menerima foto pengguna, scan live (non-goal PRD).

## 9. Papan progres

Legenda: `[ ]` belum · `[~]` dikerjakan · `[x]` selesai dan terverifikasi · `[!]` terblokir (tulis sebabnya di kolom catatan).

| ID | Langkah | Status | Pemilik | Hasil / bukti | Catatan |
| --- | --- | --- | --- | --- | --- |
| V3 | Detektor PP-OCRv5 + klasifikator aksara dirilis | `[x]` | Farrel + agen | PR #23, 5 Nov 2026. Suku kata foto utuh 11,2% → 32,6% | Lihat bagian 2 |
| L1a | Normalisasi ketebalan goresan (Python, ukur) | `[x]` | agen | **Tidak membantu**: 24,7% vs 22,5% di 640, dan 30,3% vs 33,7% bila bersama eskalasi (Cp, 12 foto) | Median goresan Nusa 3,6 px (p10-p90 2,8-4,6), foto nyata 3,2 px (p10-p90 2,1-6,4). `scripts/olah_goresan.py` |
| L1b | Varian kontras (CLAHE, Sauvola) + pilih lewat keyakinan | `[x]` | agen | **Tidak membantu**: CLAHE 31,5%, Sauvola 32,6% vs eskalasi saja 33,7%; Sauvola menurunkan penolakan negatif ke 10/13 | Tidak dipasang ke TS |
| L1c | Eskalasi resolusi detektor 640 -> 960 bila ada kotak Jawa tetapi belum ada baris TERIMA (`saring.ts`, `scan.ts`) | `[x]` | agen | Cp suku kata 22,5% -> **33,7%**, sampah 8,3%, negatif 12/13; test dan typecheck lulus | Dirilis: PR #26 digabung ke `develop` 5 Nov 2026 atas persetujuan Farrel. Waktu ponsel dengan eskalasi dan paritas browser vs Python belum diukur |
| L2a | Transliterator Latin→Jawa (`scripts/latin_ke_jawa.py`) + test | `[x]` | agen | 8 test lulus (`python -X utf8 -m unittest scripts/test_latin_ke_jawa.py`), termasuk 3 contoh demo aplikasi; keluaran hanya karakter charset | 'e' polos: pepet bila bukan suku akhir, taling bila akhir; huruf asing (f v z q x kh sy) dipetakan dan ditandai diragukan; tanpa spasi; cakra/pengkal tidak ada di charset (dipakai pangkon+konsonan) |
| L2b | Pasangan kotak Latin-Jawa + baca Latin offline | `[x]` | agen | `scripts/pasang_latin_jawa.py` pada 131 foto: 505 kotak Jawa, **113** berpasangan dengan Latin dan punya draf aksara (105 foto) | Butuh `docs/random/latin_rec/latin.onnx` + `latin.yml` (Hugging Face PaddlePaddle/latin_PP-OCRv5_mobile_rec_onnx) |
| L2c | Verifikasi CTC paksa + antrean koreksi | `[x]` | agen | Latin yakin ≥ 0,9 dan CTC ≤ 6: **43** draf; CTC ≤ 3: hanya **4** (LOKET, BAKPIA KUKUS, ASURANSI JASINDO, JL. ABU BAKAR ALI) | **Hasil negatif**: pembaca v2 terlalu lemah untuk memverifikasi (JL. MALIOBORO yang benar pun 5,2/karakter). CTC hanya dipakai untuk mengurutkan antrean, bukan menerima otomatis |
| L2d | Alat koreksi (`scripts/alat_label.html`) + koreksi manusia (≥ 150 potongan, target 300) | `[~]` | Farrel/tim | Putaran 1 selesai 7 Nov: 3 bagian, 502 potongan, 184 berlabel ok (bagian 1: hanya 80 potongan pertama dicek manusia, sisanya draf AI). Pemeriksa + cek bentuk visual oleh Claude: **17 terpercaya** (14 latih, 3 val, `docs/random/data_nyata_v4.zip`), 102 periksa, 65 buang. Hampir semua yang gagal adalah tulisan tangan/naskah (F006-F008, F122-F124, F133-F179, F195) dan potongan terpotong; papan cetak lolos | Masih di bawah target 150. Tiga koreksi menunggu Farrel: F024_00 dan F025_00 -> "pêmêrintah kota surakarta", F114_00 -> "pêmêrintah kalurahan banyuradén" |
| L3 | Sintetis v4 (latar nyata, goresan tebal, relief) + lembar kontak | `[x]` | agen | `scripts/sintetis_nyata.py`: 6000 sampel dari 736 baris Nusa asli (80 ditahan) di atas 805 tempelan latar foto nyata (teks dihapus `cv2.inpaint`). Lembar kontak dilihat: latar, polaritas, goresan beragam, ±10% terlalu sulit. **CER pembaca v2: baris buku bersih 0,069, sampel v4 0,450** (n=80), jadi sulit seperti foto nyata | Data di `docs/random/sintetis_v4*/` (gitignored); unggahan Colab `docs/random/sintetis_v4_jpg.zip` (174 MB, JPEG q95). Belum ada: potongan pendek (baris Nusa panjang ±40 aksara; foto nyata pendek), jadi di L4 dicampur dengan sintetis pendek `adegan_v3.py` di Colab **Dibuat ulang 6 Nov** (v4b): ternyata 3062/6000 sampel lama berlabel tidak lengkap (baris sumber memuat cakra, murda, pa cerek; hurufnya terlihat, labelnya hilang) dan baris dari halaman uji/val buku ikut dipakai. Kini hanya 288 baris bersih dari halaman latih notebook (pembagian sama persis: 394 baris, 80 halaman), + 400 sampel validasi dari 37 baris halaman val dengan latar dari foto terpisah, + bayangan dan blur gerak, + polaritas tercatat. CER v2: buku halaman val 0,049, v4 val 0,411. Unggahan: `docs/random/sintetis_v4b_jpg.zip` (171 MB) |
| L4a | Fine-tune pembaca v4, putaran 1 (Colab/Kaggle) | `[~]` | agen siapkan, Farrel menjalankan | Notebook siap: `scripts/buat_notebook_v4.py` -> `docs/random/AksaraLens_Model2_v4.ipynb` (40 sel, hanya pembaca; detektor tetap PP-OCRv5). Uji asap CPU lulus: 6000/6000 sampel lolos saringan halaman, 3 blok konvolusi bawah (92.896 parameter) tetap saat dibekukan, langkah latih jalan | Campuran per batch 32: buku 9, buku sintetis 2, v4 11, adegan 6, negatif 2, foto nyata 2 (tanpa foto: v4 13). Fase 1 5000 langkah lr 2e-4 (beku 20% awal), fase 2 2000 langkah lr 5e-5 didominasi buku. Bobot dipilih dari v4 val (+ foto val) + negatif, selama buku turun <= 1 poin. Foto nyata opsional: `scripts/ekspor_label_latih.py` -> `docs/random/data_nyata_v4.zip` (hanya tier terpercaya, dibagi per foto, polaritas dipilih lewat CTC paksa). Belum dijalankan di Colab **7 Nov: hasil putaran 1 TIDAK SAH** (data tercemar Set C, lihat log keputusan); ulang dengan `sintetis_v4c_jpg.zip` + `data_nyata_v4.zip` (20 label bersih) **7 Nov putaran 1 ulang (bersih, A100) selesai, TIDAK dirilis:** validasi v4 0,37 -> 0,57, buku 88,9% (syarat >= 88%), negatif 100%, foto val 0,72 (hanya 3 baris). Cp dengan klasifikator bersih, v2 -> v4c: foto CER<=.2 33,3% -> 25,0%, suku 37,1% -> 30,3%, Atur area 45,5% -> 27,3%, recall 63,6% sama, sampah 14,3% -> 16,7%, negatif 11/13 -> 12/13; Nusa 91,2% (L5 91,7%). Bobot di `docs/random/model2_v4c/` |
| L4b | Putaran 2-3 / self-training | `[ ]` | | | |
| B2 | Fine-tune pembaca pra-latih PP-OCRv5_server_rec (PaddleOCR dab3fe3) | `[~]` | agen (Colab lewat Chrome) | Config `scripts/b2_paddle.py` (kelas = blank + 31 karakter `scanner_charset.json`, urutan sama dengan v2; lebar dinamis MultiScaleDataSet maks 1600), notebook `scripts/buat_notebook_b2.py` -> `docs/random/AksaraLens_Model2_B2.ipynb` (44 sel). 12 epoch A100 (~4,4 mnt/epoch): val acc 0,34 -> 0,53, NED 0,82 -> 0,912. **Cp (klasifikator bersih, `ESKALASI=terima`), v2 -> B2:** foto CER<=.2 33,3% -> **41,7%**, suku 37,1% -> **41,6%**, recall 63,6% -> **72,7%**, sampah 14,3% -> **0%**, negatif 11/13 -> **13/13**; Atur area CER<=.2 45,5% -> 36,4% (suku 55,6%). Nusa 91,2% -> **92,0%** (L5 92,8%). Font hias 0/3 | ONNX 75 MB, masukan [1,3,48,W] BGR (x/255-0,5)/0,5, keluaran [1,W/8,32] peluang. Belum dipasang ke web; ambang `nilai_status` dikalibrasi untuk v2. Bangku: `PEMBACA=<onnx> python -X utf8 scripts/bangku_v3.py uji_set_c.py` **Int8 statis (QDQ, `scripts/b2_kuantisasi.py`): 18 MB, Cp foto CER<=.2 41,7%, suku 42,7%, Atur area 54,5%, recall 81,8%, sampah 7,7%, negatif 12/13, 1,7 dtk/foto laptop; Nusa 93,0% (L5 93,4%), 2,2 dtk/hal vs 37,1 fp32.** Sapuan ambang: ambang v2 tetap dipakai |
| L5 | Dekoder bahasa (kamus + n-gram + beam search) | `[x]` | agen | `scripts/model_bahasa.py` (Python) = `src/ml/model2/bahasa.ts` (TS), paritas 12 kasus identik; model 3-gram karakter 178 KB (`model_bahasa.json`) dari 7.337 nama tempat OSM DIY/Surakarta, 3.806 kalimat Wikipedia Jawa, 286 baris Nusa halaman latih. Beam 8, alfa 0,4, beta 1,2. Validasi: v4 val CER 0,471 -> 0,455; Nusa halaman val 0,051 -> 0,050. Cp foto utuh: CER<=0,2 tetap 33,3%, CER rata 0,61 -> 0,59, suku kata 33,7% -> 32,6% (C28: urutan baris salah, CER tetap 1,0); Atur area CER<=0,2 27,3% -> **45,5%**, CER 0,47 -> 0,43; negatif 12/13 tetap, sampah 8,3% tetap. Waktu JS 4 ms/baris (laptop), browser 2-10 ms/foto. Penjaga NusaAksara (baris uji): suku kata 91,2% -> 91,5% (23 baris dibetulkan), pemisahan baris tetap 92,1% / 97,2%. | **Gerbang L5 belum lulus penuh**: foto utuh tidak naik 3 poin (hanya Atur area). Farrel menyetujui merge 7 Nov (batasan dilonggarkan) |
| W1 | Data baris nyata dari Wikisource Jawa (buku cetak domain publik, transkripsi dikoreksi manusia) | `[x]` | agen | `scripts/wikisource_jawa.py`: arsip jvwikisource 1 Nov 2026 -> 5.139 halaman beraksara Jawa terkoreksi (72 buku); 39 buku cetak dipilih lewat lembar kontak (naskah tulisan tangan dan Serat Pararaton dikeluarkan); PDF asli dirender 2000 px; baris dicari detektor PP (1600 px), dibaca B2 int8, dicocokkan semi-global ke teks halaman (jarak <= 20%, 2 karakter ujung sama, tidak ada kecocokan kedua, tidak diawali tanda pengikut); saring tinggi per halaman. **Hasil: 15.847 baris dalam charset (3.199 halaman, 524 ribu karakter) + 30.083 baris cocok yang memuat karakter di luar charset**, vs NusaAksara 816 baris. Cek visual 2 x 20-24 sampel: sesudah saringan ±1/24 meragukan | Data di `docs/random/wikisource/` (gitignored, 1 GB potongan). Bias: hanya baris yang sudah terbaca B2 <= 20% salah yang terpanen; ulangi panen setelah model lebih kuat. Baris yang memuat 12 karakter berurutan sama dengan baris NusaAksara dibuang (644). Charset: lihat log keputusan |
| B2r2 | B2 putaran 2: tambah baris Wikisource (charset tetap 31) | `[x]` | agen siapkan, Farrel/agen menjalankan Colab | Notebook siap: `python -X utf8 scripts/buat_notebook_b2.py --ronde2` -> `docs/random/AksaraLens_Model2_B2r2.ipynb` (44 sel, hasil ke Drive `aksaralens/model2_b2r2/`). Data: `scripts/ekspor_wikisource_b2.py` -> `docs/random/wikisource_b2.zip` (263 MB; latih 9.620 baris dari 35 buku, maks 600/buku; **val 400 baris dari 4 buku yang ditahan utuh: 9, 10, 24, 25**; gambar tinggi <= 96, JPEG q95). Di notebook: 137 baris tak bolak-balik `to_visual`/`to_logical` dibuang, tiap baris Wikisource dipakai 1x dengan augmentasi dan 25% dibalik polaritas, val 'wiki' ikut `val.txt` dan diukur terpisah | Belum dijalankan di Colab. Butuh di Drive `aksaralens/`: `sintetis_v4c_jpg.zip`, `data_nyata_v4.zip`, `model2_v2/crnn_finetune.pt`, `wikisource_b2.zip`. Bias: hanya baris yang sudah terbaca B2 putaran 1 <= 20% salah yang terpanen; baris buku cetak bersih, bukan papan. Gerbang sama dengan B2 (Cp + Nusa, C-uji tidak dibuka) | **Hasil ronde 2 (17-18 Nov, A100, 12 epoch dilanjut dari checkpoint 8 setelah runtime putus; val acc 0,5405 pada val baru, tidak sebanding dengan 0,53 ronde 1):** ONNX fp32 72 MB -> int8 QDQ 18 MB (`b2_kuantisasi.py`; sha256 7520bfc0...). Bangku sama dengan B2 int8: **Cp** foto CER<=.2 41,7% -> **50,0%**, suku 42,7% -> **48,3%**, Atur area suku 60,3% -> **66,7%**, tetapi recall 81,8% -> 72,7%, sampah 7,7% -> **18,8%**, negatif 12/13 -> **11/13**; **Nusa** pembaca saja 93,0% -> **94,0%** (L5 93,4% -> 94,1%). Belum dipasang ke web: gerbang penolakan (sampah, negatif) lebih buruk, ambang status v2 perlu dikalibrasi ulang. Model ronde 2 di Drive `model2_b2r2/` dan laptop `docs/random/b2r2_fp32.onnx`
| B2r3 | B2 putaran 3 (opsi b): lanjut dari bobot r2, lr 5e-5 cosine 6 epoch (panduan PaddleOCR; r1/r2 3e-4) + 10% sintetis terarah da/dha, pepet/wulu, taling/taling-tarung, suku | `[~]` diukur 23 Nov, menunggu keputusan Farrel | agen siapkan, Farrel menjalankan Colab | `python -X utf8 scripts/buat_notebook_b2.py --ronde3` -> `docs/random/AksaraLens_Model2_B2r3.ipynb` (44 sel, hasil ke Drive `aksaralens/model2_b2r3/`). Butuh di Drive sama dengan r2 + `model2_b2r2/paddle/best_accuracy.pdparams`. Generator terarah dicek 2000 teks: 0 gagal bolak-balik urutan tampak/logis | Dipakai hanya bila menang aturan D2 terhadap r2 (batas bawah bootstrap r3-r2 di v4 val + Nusa uji > -1 poin dan salah-terima negatif tidak naik). Tidak selesai 24 Nov -> dibuang |
| L6 | Waktu scan (uraikan ±3 dtk, batas kotak, WebGPU) | `[ ]` | | | |
| L7 | Set uji baru ≥ 40 foto, ukur sekali, rilis `models/v2` | `[ ]` | Farrel + agen | | |

### Tabel hasil terukur

Satu baris per pengukuran. Set uji: **Cp** = C-pengembangan (15 foto), **N** = NusaAksara. Jangan menimpa baris lama.

| Tanggal | Susunan | Suku kata foto utuh (Cp) | Sampah | Negatif ditolak | NusaAksara (recall / presisi) | Waktu | Perintah / catatan |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-11-04 | Produksi lama (U-Net) | 11,2% | 55,6% | 12/13 | 82,8% / 86,9% | 0,7 dtk (laptop) | `scripts/uji_set_c.py` |
| 2026-11-04 | PP det tanpa saringan | 44,9% | 45,5% | 8/13 | 80,0% / 50,8% | 0,9 dtk | |
| 2026-11-04 | v3 pada detektor **960 px** | 32,6% | 10,0% | 12/13 | belum | 4,0 dtk laptop | `PANJANG=960 python -X utf8 scripts/bangku_v3.py uji_set_c.py` (mereproduksi angka 4 Nov persis) |
| 2026-11-05 | **v3 pada 640 px = yang sebenarnya di produksi** | **22,5%** | 0% | 13/13 | 92,1% / 97,2% | 2,0 dtk laptop; 10-11 dtk ponsel | `python -X utf8 scripts/bangku_v3.py uji_set_c.py`. Koreksi: angka 32,6% di atas diukur pada 960 px |
| 2026-11-05 | 640 + goresan (target 3,6) | 24,7% | 0% | 13/13 | | | `VARIAN=goresan TARGET_GORESAN=3.6` |
| 2026-11-05 | 640 + eskalasi 960 bila belum ada TERIMA (semua foto) | 33,7% | 8,3% | 12/13 | | 12 dtk laptop (diukur paralel, abaikan) | `ESKALASI=terima` |
| 2026-11-05 | 640 + eskalasi + goresan / CLAHE / Sauvola | 30,3% / 31,5% / 32,6% | 9,1% / 15,4% / 21,4% | 12/13, 11/13, 10/13 | | | `ESKALASI=terima VARIAN=...` |
| 2026-11-05 | **640 + eskalasi hanya bila ada kotak Jawa (`ESKALASI=ada`) = kandidat L1c** | **33,7%** | 8,3% | 12/13 | tidak berubah (jalur pemisahan baris tidak memakai eskalasi) | 4,8 dtk laptop | sama dengan di TS |
| 2026-11-07 | **B2 (PP-OCRv5 server fine-tune) + klasifikator bersih + eskalasi** | 41,6% | 0% | 13/13 | 92,0% (L5 92,8%) | 9,3 dtk laptop | `PEMBACA=.../aksaralens_pembaca_b2.onnx ESKALASI=terima AKSARALENS_MODEL=<v2 + klasifikator bersih> python -X utf8 scripts/bangku_v3.py uji_set_c.py`. Pembanding v2 di susunan sama: 37,1%, 14,3%, 11/13, 91,2% |
| 2026-11-07 | **B2 int8 QDQ (18 MB) + klasifikator bersih + eskalasi = kandidat integrasi** | 42,7% (Atur area 54,5%) | 7,7% | 12/13 | 93,0% (L5 93,4%) | 1,7 dtk laptop | `PEMBACA=.../b2_int8_qdq.onnx ESKALASI=terima`. Recall 81,8%. Int8 dinamis: Nusa 92,8%, 14,8 dtk/hal (tidak dipakai) |
| 2026-11-22 | **Web PR #48 (c21e112) dengan B2r2 int8 dari Supabase `models/v2`**, Chromium laptop Farrel (20 inti, WASM, COOP/COEP) | | | | | **rata 1,46 dtk, median 0,93, p90 2,91, maks 7,32 (N01)**, 25 foto Cp+negatif | Build lokal kode identik, alur UI asli (Galeri -> Baca foto -> `#scan-debug`), Playwright; jaringan memastikan `v2/aksaralens_pembaca_b2r2.onnx` 200. Lolos gerbang 8 dtk/foto laptop. Ponsel belum diukur |
| 2026-11-22 | Ponsel Farrel, preview PR #48 (B2r2, ep webgpu, 8 inti), 1 foto tabel | | | | | **total 5,1 dtk** (pra 0,55, deteksi 1,1, baca 2,6 untuk 7 potongan) | Lolos gerbang 8 dtk. Hasil "ragaraga" untuk ragu-ragu: ekor suku di luar bingkai dan di luar kotak detektor |
| 2026-11-22 | B2r2 + eskalasi, **tanpa / dengan `perluas_ekor`** (kotak diperpanjang ke ekor sandhangan) | 55,1% / 55,1% (Atur area 66,7% / 66,7%) | 20,0% / **13,3%** | 11/13 / 11/13 | 89,8% (L5 94,1%) / sama | | `EKOR=0/1 PEMBACA=docs/random/aksaralens_pembaca_b2r2.onnx ESKALASI=terima python -X utf8 scripts/bangku_v3.py uji_set_c.py` (dan `uji_nusa.py`). Recall baris 72,7% -> **81,8%**. Develop sudah memuat L-D (#49) |
| 2026-11-22 | Ponsel Farrel, preview PR #48 f7da5c9 (longgar + ekor + 3 frame), 1 foto tabel | | | | | **total 10,6 dtk** (pra 0,71, deteksi 0,60, baca 8,2 untuk 9 potongan) | Hasil "kurakura paruparu" benar. Di atas gerbang 8 dtk: baris RAGU karena terpotong memicu baca baris proyeksi (diperbaiki PR #54; bingkai uji 3 -> 2 potongan). Bacaan per potongan juga lebih lambat dari uji pertama (0,9 vs 0,38 dtk), sebabnya belum diketahui (mungkin ponsel panas). Perlu diukur ulang |
| 2026-11-23 | **B2r3 int8** (lanjut dari r2, lr 5e-5, 6 epoch, +10% sintetis terarah) vs B2r2, ambang sekarang 0,85 | 49,4% vs 48,3% (CER<=0,2 6/12 vs 6/12; Atur area tepat 36,4% vs 27,3%) | 1/12 vs 1/13 | 12/13 vs 12/13 | L-B Nusa uji suku 95,0% vs 94,1% | 7,9 vs 7,8 dtk laptop (2 jalan paralel) | `PEMBACA=docs/random/aksaralens_pembaca_b2r3.onnx python -X utf8 scripts/bangku_v3.py uji_set_c.py`. Recall baris Jawa 7/11 vs 8/11. Dengan ambang TERIMA 0,88 (`AMBANG_FOTO=0.88,0.75 AMBANG_AREA=0.88,0.60`): CER<=0,2 turun ke 5/12, suku 48,3% |

## 10. Prompt siap tempel untuk AI lain

> Kamu melanjutkan scanner aksara Jawa AksaraLens. Repo: `C:\laragon\www\AksaraLens`, cabang `feature/scanner-v4` dari `develop`.
> Baca `CLAUDE.md`, `KOLABORASI.md` bagian 0 (aku Farrel), lalu `docs/RENCANA_SCANNER_FINAL.md`.
> Kerjakan langkah pertama di bagian 9 yang statusnya "Belum", ukur dengan perintah di bagian 7, isi tabel status dengan angka nyata,
> lalu buat PR ke `develop`. Merge hanya bila semua gerbang bagian 7 lulus. Jangan memakai API berbayar, jangan mengirim foto pengguna keluar
> perangkat, jangan commit data di `docs/random/`.

Contoh pembungkus untuk mencoba komponen baru di bangku uji tanpa mengubah skrip:

```python
import sys, runpy
sys.path.insert(0, 'scripts')
import rujukan_scanner as ruj, pipeline_cerdas as cerdas
asli = cerdas.baca_potongan
def baca_varian(c):
    # contoh L1: coba beberapa varian, ambil keyakinan tertinggi
    return max((asli(v) for v in [c, ...]), key=lambda r: r[1])
cerdas.baca_potongan = baca_varian
sys.argv = ['uji_set_c.py']
runpy.run_path('scripts/uji_set_c.py', run_name='__main__')
```

## 11. Log keputusan dan diskusi

Append-only. Format: `tanggal · siapa · keputusan atau temuan · alasan / sumber`

- 2026-10-29 · Farrel · scanner hanya membaca aksara Jawa, utuh dan berurutan, dan jujur saat ragu · tujuan produk (`docs/PRD.md`)
- 2026-11-02 · Farrel · perubahan arsitektur disetujui, model pihak lain boleh dipakai, target boleh turun sedikit bila terbukti perlu; foto tetap tidak keluar perangkat · v3 sintetis gagal gerbang (sintetis 93%, nyata 30%)
- 2026-11-04 · agen · detektor U-Net diganti PP-OCRv5 mobile (4,8 MB, Apache-2.0); klasifikator aksara 79 ribu parameter menyaring kotak · bangku uji: sampah 55,6% → 10%, NusaAksara 91,5%/96,6%
- 2026-11-04 · agen · resolusi detektor 640 px dipilih (sapuan resolusi bergoyang karena sampel kecil) · NusaAksara 92,1%/97,2% di 640
- 2026-11-04 · agen · kuantisasi int8 pembaca ditolak · ukuran 8,2 → 4,9 MB dan keluaran cocok, tetapi lebih lambat di CPU desktop
- 2026-11-05 · Farrel · **tenggat scanner Jumat 6 Nov 2026**, karena token mingguan hampir habis
- 2026-11-05 · Farrel · pengolahan citra, pembuatan model, dan pemrosesan data wajib buatan sendiri (kebutuhan mata kuliah); bantuan luar boleh sebagai pembantu data/citra, tidak harus membaca aksara
- 2026-11-05 · agen · uji Gemini tidak terukur: model 2.5 tidak tersedia untuk akun baru, kuota gratis habis (429); riset NusaAksara menunjukkan Gemini lama gagal di aksara Jawa · `scripts/uji_gemini.py`
- 2026-11-05 · Farrel · **tidak memakai penagihan Gemini**; rencana tidak boleh bergantung pada API berbayar · kunci Gemini yang sempat tertempel di chat harus di-rotate
- 2026-11-05 · Farrel · login Google dicek aman di preview v3, PR #23 digabung ke `develop` (rilis produksi)
- 2026-11-05 · agen · penghambat utama kini pembaca, bukan detektor (detektor menemukan 10 dari 11 baris; potongan tepat hanya 8/14 benar) · bagian 2
- 2026-11-05 · agen · label teks nyata dibuat lewat pasangan papan dwibahasa Latin-Jawa + transliterator buatan sendiri + verifikasi CTC paksa, bukan API · bagian 3
- 2026-11-05 · Farrel · PR #26 (eskalasi resolusi L1c) digabung ke `develop` tanpa menunggu ukuran waktu ponsel · risiko waktu +5-6 dtk di foto sulit diterima, akan diukur lewat `?debug`
- 2026-11-05 · agen · **mesin data otomatis tidak cukup**: dari 131 foto hanya 113 kotak Jawa yang punya pasangan Latin, 43 yang cukup meyakinkan, 4 yang lolos verifikasi ketat. Target 300 potongan berlabel butuh pelabelan manusia (alat L2d) dan sintetis L3 · papan dwibahasa ternyata minoritas; banyak foto hanya aksara atau Latin terpotong
- 2026-11-06 · Farrel · scraping foto stok (Shutterstock/Adobe) tidak dikerjakan agen (ketentuan layanan/hak cipta, dan foto tanpa transkripsi tidak menaikkan akurasi); pengumpulan tambahan hanya dari Wikimedia Commons (berlisensi CC)
- 2026-11-05 · agen · sintetis v4 memakai baris Nusa ASLI + latar foto nyata, bukan perenderan font · font Jawa Pillow tidak jalan di Windows (tanpa raqm), dan bentuk huruf buku nyata lebih tepercaya; sampel v4 membuat pembaca v2 salah 45% (buku bersih 7%), mendekati kesulitan foto nyata
- 2026-11-05 · Farrel · dokumen ini menjadi sumber kebenaran lintas AI dan harus diperbarui oleh AI mana pun yang bekerja · aturan di `AGENTS.md` bagian 13 dan `CLAUDE.md`

- 2026-11-05 · agen · **koreksi baseline**: produksi memakai detektor 640 px, dan di bangku uji itu 22,5% suku kata (bukan 32,6%; angka itu diukur pada 960 px). Bangku uji kini ada di repo: `scripts/bangku_v3.py` · mereproduksi 32,6% persis pada `PANJANG=960`
- 2026-11-05 · agen · pengolahan citra saat membaca (ketebalan goresan, CLAHE, Sauvola) **tidak membantu** pembaca v2 di Cp (12 foto); yang berhasil hanya menaikkan resolusi detektor ke 960 bila 640 belum menghasilkan baris TERIMA · penghambat ada di pembaca (data), konsisten dengan bagian 2. Sampel kecil: 1 foto = 8 poin
- 2026-11-06 · agen · **data sintetis v4 lama cacat** (hasil negatif): separuh label tidak lengkap dan halaman uji buku ikut terpakai, sehingga gerbang NusaAksara akan terlalu optimis. Dibuat ulang (v4b) hanya dari baris bersih di halaman latih notebook · `scripts/sintetis_nyata.py`, pemeriksaan pembagian cocok dengan keluaran notebook v2 (394 baris, latih 288, val 37, uji 69)
- 2026-11-06 · agen · L4a hanya melatih pembaca: detektor U-Net v3 tidak dipakai lagi di produksi (PP-OCRv5), jadi sel detektor dibuang dari notebook v4 · `scripts/buat_notebook_v4.py`
- 2026-11-06 · agen · L5: model bahasa **hanya membetulkan teks** baris yang sudah lolos penilai; status TERIMA/RAGU/TOLAK tetap dari bacaan greedy. Percobaan pertama (teks beam dipakai penuh) menaikkan recall tetapi meloloskan 4 foto tanpa aksara (negatif 12/13 -> 8/13, sampah 8% -> 41%), jadi dibatasi: koreksi berbeda paling banyak 25% karakter dan tetap sah di penilai area · `bahasa.ts` `pilihKoreksi`
- 2026-11-06 · agen · L5 memakai 3-gram, bukan 4-gram: hasil validasi setara (v4 val 0,455 vs 0,454) tetapi ukuran 178 KB vs 814 KB (batas 500 KB). Bobot dipilih pada v4 val + Nusa halaman val, bukan Set C, supaya Cp tidak ikut disetel. Catatan: kamus memuat nama jalan Yogyakarta, jadi papan Yogyakarta di Set C bisa lebih terbantu daripada papan kota lain · `scripts/model_bahasa.py`
- 2026-11-07 · Claude · Cek bentuk visual (gambar potongan berdampingan dengan aksara label, Noto Sans Javanese) dihitung sebagai bukti `visual` di `periksa_label.py`, ketat: hanya bila setiap huruf cocok. Tulisan tangan dan naskah tidak diloloskan karena bentuknya tidak bisa dipastikan dan di luar sasaran scanner (papan/cetakan). Catatan: bukti visual ini dari AI, bukan manusia · `data/label_nyata/hasil_diperiksa.json`
- 2026-11-07 · Farrel · **Batasan dilonggarkan.** Proyek mata kuliah, tidak di-deploy untuk pengguna nyata: keberhasilan deep learning didahulukan daripada target. Batas ukuran model (≤ 10 MB), waktu scan (≤ 3 dtk di HP), dan target rilis boleh dilonggarkan atau diubah asal sistem jalan dan pintar. Model pra-latih yang kuat membaca goresan (pembaca teks pra-latih lalu di-fine-tune ke aksara Jawa, Plan B2) disambut. Yang tetap: foto tidak keluar perangkat dan pembuatan model dikerjakan sendiri; tim tidak mengumpulkan foto atau label baru
- 2026-11-07 · Claude · **Kebocoran Set C ditemukan (hasil negatif).** `unduh_foto_nyata.py` membandingkan judul Commons mentah (spasi lawan garis bawah), sehingga **22 dari 28 foto Set C** ikut terunduh (4 Nov) dan dipakai untuk: klasifikator produksi, latar sintetis v4b, dan 15 foto sumber label (11 dari 31 label terpercaya). Akibatnya angka Set C sejak klasifikator dipasang sedikit terlalu optimis, dan v4 putaran 1 tidak sah untuk gerbang. Diperbaiki: `scripts/set_c.py` (normalisasi judul + pemeriksa, test), penjaga di crawler, generator, klasifikator, dan ekspor label; foto, latar, dan potongan yang bocor dikarantina (`docs/random/karantina_set_c/`, 25 potongan dihapus dari `data/label_nyata`). Ukur ulang dengan klasifikator bersih + pembaca v2 (Cp): foto CER<=0,2 33,3% (tetap), suku 37,1%, Atur area 45,5%, recall 63,6%, sampah **14,3%** (dulu 8,3%), negatif ditolak **11/13** (dulu 12/13); Nusa 91,2% / 91,5% dengan L5. Ini baseline jujur yang baru · `scripts/set_c.py`
- 2026-11-07 · Claude · v4c (data bersih) tidak dirilis: di Cp lebih buruk dari v2 pada foto utuh dan Atur area (selisih 1-2 foto dari 12, sampel kecil), hanya negatif yang membaik. Artinya kenaikan v4 putaran 1 kemungkinan besar dari kebocoran Set C, dan sintetis tempel-latar + 17 potongan nyata tidak cukup memindahkan pembaca CRNN kecil ke foto papan. Produksi tetap v2. Arah berikutnya Plan B2 (pembaca pra-latih PP-OCRv5 server) · `docs/random/model2_v4c/hasil_v4.json`
- 2026-11-07 · Claude · **B2 lebih baik dari v2 di Cp dan lolos penjaga Nusa** (lihat papan B2), tetapi belum dirilis: Atur area turun 1 foto, font hias tetap 0/3, sampel 12 foto, dan ambang status belum dikalibrasi untuk B2. Ekspor ONNX harus memakai paddle 3.1.1 (venv py3.12 terpisah) untuk `export_model.py` **dan** paddle2onnx 2.1.0; model inferensi hasil paddle-gpu 3.3.1 memberi "unsupported operators". paddle2onnx tidak punya wheel cp313 · `scripts/buat_notebook_b2.py` sel EKSPOR_ONNX
- 2026-11-07 · Claude · **B2 dikuantisasi int8 statis, ambang status v2 dipertahankan.** QDQ per-channel (kalibrasi 120 baris Nusa halaman latih) tidak menurunkan akurasi dan ~17x lebih cepat; dinamis hanya ~2,5x karena ConvInteger. Sapuan ambang foto di Cp: CER<=.2 tetap 41,7% di semua titik; ragu 0,70 menaikkan recall ke 90,9% tetapi sampah 18,8% dan negatif 11/13, ragu 0,80 sampah 0% dan negatif 13/13 tetapi recall 72,7%. Ambang area tidak berpengaruh. Jadi 0,85/0,75 (foto) dan 0,85/0,60 (area) tetap; integrasi web tidak perlu mengubah `saring.ts`
- 2026-11-08 · Claude · **Sumber data besar ditemukan: Wikisource bahasa Jawa.** Tidak ada dataset publik foto papan aksara Jawa (Kaggle hanya huruf tunggal tulisan tangan); yang ada adalah ribuan halaman buku cetak domain publik dengan transkripsi buatan manusia. Label baris diambil dari teks manusia, B2 hanya untuk menemukan posisi baris. Gambar kecil per halaman dari Wikimedia dibatasi keras (429), jadi PDF asli diunduh sekali per buku (1,5 GB) lalu dirender lokal · `scripts/wikisource_jawa.py`. **Keputusan terbuka untuk Farrel:** 65% baris yang cocok memuat karakter di luar charset 31 (terbanyak cakra ꦿ, dha mahaprana/murda ꦣ ꦯ ꦟ, pa cerek ꦉ, pengkal ꦾ, angka Jawa); memperluas charset mengubah model, L5, dan aplikasi
- 2026-11-18 · Claude · **Riset + rencana akhir sampai 28 Nov** di `docs/RISET_RENCANA_28NOV.md`. Temuan: selisih r1/r2 di Cp setara (selisih CER per foto −0,056, bootstrap 95% −0,165..+0,023; semua selisih 1 foto); di set besar r2 konsisten sedikit lebih baik (v4 val 69,1 -> 73,4%, Nusa uji 90,9 -> 93,0% baris); penolakan r2 turun karena 1 baris berkeyakinan 0,76 vs ambang 0,75. Literatur: keyakinan rata-rata peluang CTC lemah untuk menolak (AUC ≈ 0,5), margin top-2/verifikator terlatih jauh lebih baik. Usulan: jalur kirim dulu (B2 ke web), verifikator keyakinan di luar Set C, perbaikan urutan kotak (C28), C-uji dibuka sekali 24 Nov. Menunggu D1-D6 dari Farrel
- 2026-11-18 · Farrel · **Semua rekomendasi di `docs/RISET_RENCANA_28NOV.md` disetujui (D1-D6):** B2 dipasang ke web dengan sakelar kembali ke v2; aturan pilih r1/r2 dipakai apa adanya; charset tetap 31 sampai 28 Nov; C-uji dibuka sekali 24 Nov; B2r3 hanya bila L-A..L-D selesai 22 Nov; **tenggat akhir 28 Nov 2026**. Farrel juga meminta evaluasi keras sistem (logika + model) dan riset sistem serupa sebelum mulai
- 2026-11-18 · Claude · **Evaluasi keras sistem** `docs/EVALUASI_SISTEM_18NOV.md`: arsitektur sesuai pola industri (PaddleOCR, Rosetta, Meta multiplexed, IndicPhotoOCR); masalah ada di proses (B2 tak pernah di-merge, keputusan dari 12 foto), logika (keyakinan buta huruf hilang, kotak tumpang tak digabung + urutan y0 -> C28 terbukti, pipeline dokumen untuk foto adegan, beda syarat polaritas Python/web), model (charset 31 tanpa pengkal/cakra/murda, hiperparameter, model server untuk ponsel), data (foto nyata 17-20, panen Wikisource bias). Hasil negatif: margin potongan 5/15/25%, unclip 2,0, dan B2 membaca potongan mentah tidak meyakinkan (Cp selisih <= 1-2 foto; Nusa 94,0 vs 93,8%)
- 2026-11-18 · Claude · **L-A dipasang di cabang `feature/pembaca-b2-web`, PR #48 (jangan merge sebelum D2 22 Nov).** Commit B2 7 Nov di-cherry-pick ke develop terbaru; sakelar `?pembaca=v2`/`VITE_PEMBACA`; B2 gagal dimuat -> otomatis v2 (folder v1 tidak berisi B2); syarat polaritas terbalik web disamakan dengan Python (hanya TERIMA). Paritas Python–web (Playwright + vite dev, 25 foto Cp, PNG piksel identik): teks sama 19/25, metrik setara (CER<=0,2 5/12 vs 5/12; rata-rata CER 0,433 vs 0,462; negatif ditolak 8/10 vs 9/10). C13: kotak dan sudut identik tetapi bacaan beda 1 huruf -> dugaan kernel int8 WASM vs CPU. **Gerbang paritas >= 11/12 teks sama TIDAK lulus (9/12 positif)**; keputusan: gerbang berikutnya diukur langsung di pipeline web (skrip paritas Playwright) agar yang diukur = yang dikirim. Waktu Chromium headless 2 inti WASM: B2 2,5 dtk/foto (median 1,1; maks 15,6 N01, 30 potongan), v2 1,7; per potongan 258 vs 63 ms
- 2026-11-19 · Claude · **L-D, L-B, L-C selesai; aturan D2 memilih B2 putaran 2.** L-D (PR #49): pecahan sebaris tumpang digabung (batas 0,5 x lebar tersempit) + urutan baca per baris kiri ke kanan, TS + Python; bangku r1: hanya C28 berubah (CER 1,0 -> 0,12), Cp foto CER<=0,2 41,7 -> 50,0%, negatif tetap 12/13, Nusa pemisahan tetap. L-B (PR #50, `uji_baris.py` + `statistik_uji.py`): 1.469 potongan di luar Set C (wiki val 400, v4c val 400, Nusa uji 69; negatif aksara lain Nusa tertahan 400 + Latin sintetis 200). r1 -> r2 suku: wiki 91,6 -> 94,7%, v4c 72,0 -> 75,1%, Nusa 93,0 -> 94,1%; selisih aturan D2 (v4c+Nusa) **+2,8% [+1,9%, +3,7%]**; salah-terima negatif mode foto 6,0% -> 5,7% (mode area 27-28%, longgar by design). **Aturan D2 (a) dan (b) terpenuhi -> r2.** L-C: verifikator logistik tidak lebih baik begitu panjang baris dikeluarkan (jalan pintas: positif ±29 tanda, negatif 1-2); keyakinan sekarang AUC 0,97-0,98 di set ini, jadi klaim literatur "AUC ≈ 0,5" tidak berlaku untuk data kita -> verifikator TIDAK dipasang, ambang tetap. Pipeline web (Playwright, 25 foto Cp): r1 5/12 CER<=0,2 (rata-rata CER 0,433, negatif ditolak 10/13); r2 6/12 (0,368; 12/13); r2 + L-D 7/12 (0,295; 12/13) — searah, tetapi Cp tetap kecil

## 12. Log sesi (serah-terima antar AI)

Append-only. Satu entri per sesi kerja. Format: `tanggal · AI/pengguna · dikerjakan · belum terverifikasi · BERIKUTNYA: perintah pertama`

- 2026-11-05 · Claude + Farrel · merge v3 (PR #23); menulis rencana ini (PR #24); menambah protokol pembaruan dan papan progres · tidak ada kode scanner yang berubah sejak v3; waktu v3 di ponsel 10-11 dtk, belum ada ukuran baru · BERIKUTNYA: mulai L1a. Buat cabang dari `develop`, salin pola pembungkus di bagian 10, ukur ketebalan goresan baris NusaAksara dan potongan Cp lewat `cv2.distanceTransform`
- 2026-11-06 · Claude + Farrel · data pelabelan didorong ke repo publik atas permintaan Farrel agar teman-teman bisa mengerjakan: `data/label_nyata/` (505 potongan turunan foto Commons, lisensi CC BY-SA 3.0/4.0, CC BY 4.0, CC0, domain publik; atribusi `atribusi.csv`; foto utuh tidak disertakan). `alat_label.html` kini membagi kerja lewat `?bagian=N&dari=M` · belum ada label masuk · BERIKUTNYA: gabungkan semua `data/label_nyata/hasil/*.json` (status `ok`) menjadi satu label teks gabungan lalu ikut L4a
- 2026-11-06 · Claude + Farrel · **pemeriksa label** (`scripts/periksa_label.py`, `scripts/periksa_visual.html`, tes `test_periksa_label.py`) karena tim melabeli dengan AI lain (mis. Gemini) dan tidak ada yang bisa membaca aksara serta tidak ada dana untuk ahli. Bukti saling bebas: decoy (pembaca v2 lebih menyukai label ini daripada >= 95% label acak), papan (cocok teks Latin papan), sumber2 (dua pelabel/AI sepakat), visual (pencocokan BENTUK oleh manusia, tidak perlu bisa membaca). >= 2 bukti = terpercaya, 1 = periksa, 0 = buang. Kalibrasi: label yang kemungkinan benar (43 pasangan papan) lolos decoy 13/43 (30%), label diacak 4/43 (9%), jadi bukti decoy lemah (rasio ±3) dan sebagian besar label akan berakhir di "periksa" · hanya label terpercaya yang dipakai melatih
- 2026-11-06 · Claude · BERIKUTNYA (setelah label masuk): `python -X utf8 scripts/periksa_label.py data/label_nyata/hasil/*.json`; yang berstatus periksa dibagi lewat `periksa_visual.html?bagian=N&dari=M`; jalankan ulang dengan `--visual data/label_nyata/hasil/visual_*.json`; hanya `hasil_diperiksa.json` tier terpercaya masuk L4a
- 2026-11-06 · Claude · alat label dipermudah: tiap potongan kini punya usulan bacaan model (`scripts/tambah_bacaan_model.py`, aksara->Latin diuji bolak-balik), tombol "Pakai bacaan model", potongan paling mudah tampil dulu; pembagian bagian tidak berubah (tetap urutan lama). Bacaan model yakin tinggi bukan jaminan benar (contoh "ta" 0,998), pelabel tetap memeriksa. Commons hampir habis: pencarian kata kunci hanya menambah **63** jpg baru (kategori tambahan menghasilkan 8), jadi 500+ foto baru tidak mungkin dari Commons · BERIKUTNYA: gabungkan `data/label_nyata/hasil/*.json` setelah teman-teman selesai; 63 foto baru Commons belum diunduh (judul di `docs/random/foto_nyata2/kandidat.json`)
- 2026-11-05 · Claude · L3 selesai (`scripts/sintetis_nyata.py`, 6000 sampel, zip untuk Colab) · belum ada pelatihan; label sintetis berurutan LOGIS, konversi ke urutan tampak (`ke_visual` di `scripts/pasang_latin_jawa.py`) belum dihubungkan ke notebook; potongan pendek belum dibuat · BERIKUTNYA: L4a. Di `scripts/buat_notebook_v3.py` tambah sel: unduh/ekstrak `sintetis_v4_jpg.zip` dari Drive, dataset v4 (label diubah ke urutan tampak), campuran NusaAksara 35% / sintetis v4 35% / sintetis pendek `adegan_v3` 20% / nyata berlabel (`label_teks.json` bila ada) 10%, fine-tune dari bobot v2 (lr 1e-4..3e-4, konv bawah beku 20% awal), ekspor ONNX bernama masukan `gambar`, keluaran sama seperti v2. Farrel: unggah `docs/random/sintetis_v4_jpg.zip` ke Google Drive
- 2026-11-05 · Claude · L2b, L2c selesai dan L2d alatnya siap (`scripts/pasang_latin_jawa.py`, `scripts/alat_label.html`, `scripts/latin_ke_jawa.mjs`) · belum ada label manusia; kualitas draf hanya diperiksa lewat angka, bukan dilihat satu per satu · BERIKUTNYA: Farrel/tim mengisi label di alat L2d (sasaran ≥ 150, 15 menit pertama cukup untuk melihat mutu draf). Sementara itu agen mengerjakan L3 (sintetis v4 di `scripts/adegan_v3.py`: latar nyata via `cv2.inpaint` dari kotak PP, goresan tebal/tipis, relief) lalu menyusun sel latih v4 di `scripts/buat_notebook_v3.py`
- 2026-11-05 · Claude · L2a selesai (`scripts/latin_ke_jawa.py` + 8 test); L1c sudah di `develop` (PR #26) · tidak ada pengukuran ke ponsel · BERIKUTNYA: L2b. Tulis `scripts/pasang_latin_jawa.py`: untuk tiap foto di `docs/random/foto_nyata/foto`, ambil kotak PP (`bangku_v3.kotak_pp`), pisahkan Jawa/bukan dengan klasifikator, pasangkan kotak Latin terdekat di atas/bawah, baca Latin dengan `latin_PP-OCRv5_mobile_rec` (ada di folder ppdet scratchpad lama; unduh ulang dari Hugging Face PaddlePaddle/latin_PP-OCRv5_mobile_rec_onnx bila hilang), simpan usulan label lewat `ke_jawa`
- 2026-11-05 · Claude + Farrel · L1 selesai di bangku uji: bangku `scripts/bangku_v3.py`, `scripts/olah_goresan.py`; eskalasi resolusi dipasang di `scan.ts`/`saring.ts`/`detektorPP.ts` (cabang `feature/scanner-l1`, PR dibuka, belum merge) · belum terverifikasi: waktu di ponsel dengan eskalasi (foto sulit bisa +5-6 dtk) dan paritas browser vs Python · BERIKUTNYA: Farrel menguji preview PR L1 di ponsel (waktu foto sulit dan foto tanpa aksara). Bila waktu dapat diterima, merge. Lalu mulai L2a: tulis `scripts/latin_ke_jawa.py` dengan test
- 2026-11-06 · Claude + Farrel · bug alat label: tombol Kembali menghapus label sebelumnya sehingga yang tampil bacaan model, bukan isian teman (PR #33). Kini Kembali/Maju hanya berpindah, isian dan status tampil dan bisa diedit, Impor menggabung (tidak menimpa). Label yang sudah terhapus oleh versi lama harus diisi ulang · BERIKUTNYA: teman `git pull` lalu Ctrl+F5; setelah label masuk, `python -X utf8 scripts/periksa_label.py data/label_nyata/hasil/*.json`
- 2026-11-06 · Claude · L4a disiapkan tanpa menunggu label: v4b dibuat ulang (6000 latih + 400 val), notebook v4, ekspor label terpercaya + test. Belum terverifikasi: latihan Colab sungguhan dan hasilnya · BERIKUTNYA (Farrel): unggah `docs/random/sintetis_v4b_jpg.zip` (dan bila sudah ada label terpercaya, jalankan `python -X utf8 scripts/ekspor_label_latih.py` lalu unggah `docs/random/data_nyata_v4.zip`) ke Drive `aksaralens/`, buka `docs/random/AksaraLens_Model2_v4.ipynb` di Colab T4, Run all, kirim `aksaralens_scanner.onnx` + `hasil_v4.json`. BERIKUTNYA (agen setelah itu): ukur dengan `python -X utf8 scripts/bangku_v3.py uji_set_c.py` memakai onnx baru (gerbang bagian 7)
- 2026-11-06 · Claude · L5 dikerjakan di cabang `feature/scanner-l5-bahasa` (PR terbuka, belum digabung): korpus (mentah di `docs/random/lm`, gitignored), model 3-gram, beam search TS + Python, penjaga koreksi, test (`bahasa.test.ts`, `test_model_bahasa.py`), bangku `BAHASA=1`. Belum terverifikasi: waktu di ponsel; C-uji tidak dibuka. Temuan di luar cakupan: `src/content/soal.test.ts` gagal 1 test (wê) juga di `develop` bersih · BERIKUTNYA: Farrel memutuskan merge PR L5 (lihat gerbang di papan L5); bila ya, uji di preview Vercel dari ponsel dengan `?debug` (lihat `bahasaMs`). Lalu L6 atau hasil Colab L4a
- 2026-11-07 · Claude · Label putaran 1 diperiksa: 17 terpercaya diekspor ke `docs/random/data_nyata_v4.zip` (berkas label mentah di `docs/random/foto_nyata/`, gitignored). Yang belum: 102 label "periksa" (kebanyakan tulisan tangan, disarankan dibuang dari L4a), 3 koreksi di papan L2d · BERIKUTNYA: Farrel mengonfirmasi 3 koreksi (opsional), unggah `sintetis_v4b_jpg.zip` + `data_nyata_v4.zip` ke Drive `aksaralens/`, jalankan `AksaraLens_Model2_v4.ipynb` di T4, kirim balik `aksaralens_scanner.onnx` + `hasil_v4.json`
- 2026-11-07 · Claude · Label putaran 1 akhirnya 31 terpercaya (cek bentuk tim dihitung sebagai bukti, 3 koreksi Farrel). Farrel melonggarkan batasan (log keputusan). Tim tidak akan memotret atau melabel lagi · BERIKUTNYA: Farrel menjalankan `AksaraLens_Model2_v4.ipynb`; agen menyiapkan Plan B2 (pembaca pra-latih + sintetis nama tempat OSM skala besar) sambil menunggu
- 2026-11-07 · Claude · v4 putaran 1 diterima dari Farrel (Cp: foto 41,7%, sampah 0%, negatif 13/13, Nusa 90,8%) tetapi tidak sah karena kebocoran Set C. Data dibersihkan, sintetis dibuat ulang (`sintetis_v4c_jpg.zip`, 6000 + 400), label bersih 20, notebook v4 diperbarui, klasifikator bersih dilatih (belum dipasang ke produksi) · BERIKUTNYA: Farrel menjalankan ulang `AksaraLens_Model2_v4.ipynb` dengan `sintetis_v4c_jpg.zip` + `data_nyata_v4.zip` baru; agen mengukur dengan klasifikator bersih (`klasifikator_aksara.py latih`), lalu lanjut B2
- 2026-11-07 · Claude · v4c dijalankan agen lewat Chrome (Colab A100, ~10 menit latih; izin Drive diklik Farrel). Diukur di Cp + Nusa dengan klasifikator bersih: tidak lolos gerbang, produksi tetap v2. C-uji tidak dibuka · BERIKUTNYA: B2. Di `scratchpad/b2` (paddle 3.3.1 CPU + PaddleOCR dab3fe3 + bobot PP-OCRv5_server_rec): tulis config fine-tune (dict 31 karakter urutan tampak, max_text_length 50, [3,48,640]), ekspor daftar `path	label` (Nusa latih + sintetis v4c + 20 nyata), uji asap CPU beberapa langkah, lalu notebook Colab
- 2026-11-07 · Claude · B2 dijalankan agen lewat Chrome (Colab A100, izin Drive diklik Farrel), diekspor ke ONNX, diukur di Cp + Nusa: lebih baik dari v2 (foto 41,7%, sampah 0%, negatif 13/13, Nusa 92,0%). Belum dipasang ke web. C-uji tidak dibuka · BERIKUTNYA: kalibrasi ambang `nilai_status` untuk keyakinan B2 di Cp (`PEMBACA=... python -X utf8 scripts/bangku_v3.py uji_set_c.py --rinci`), lalu rencana integrasi web (`src/ml/model2/scan.ts`: masukan 3x48xW BGR, keluaran peluang; model 75 MB di Supabase `models/b2`) untuk disetujui Farrel
- 2026-11-07 · Claude · B2 int8 (18 MB, 1,7 dtk/foto laptop) lolos Cp + Nusa, ambang tetap. Belum di web · BERIKUTNYA: rencana integrasi web untuk disetujui Farrel: `src/ml/model2/scan.ts` memanggil pembaca B2 (masukan [1,3,48,W] BGR (x/255-0,5)/0,5 dari potongan abu-abu tinta gelap, lebar = 48*w/h kelipatan 8; keluaran peluang -> log untuk `ctc.ts`/L5), model `models/b2/aksaralens_pembaca_b2_int8.onnx` di Supabase (Farrel unggah), klasifikator bersih ikut; ukur waktu di HP lewat preview Vercel
- 2026-11-08 · Claude · Riset sumber data (Kaggle/HF/Transkribus/NusaAksara/Mapillary/TextFlux, lihat jawaban sesi), lalu panen Wikisource W1: 15.847 baris baru dalam charset. C-uji tidak dibuka; belum ada pelatihan · BERIKUTNYA: Farrel memutuskan charset (tetap 31 atau diperluas) dan token Mapillary; lalu notebook B2 putaran 2 (`scripts/buat_notebook_b2.py`: tambah `docs/random/wikisource/baris_saring.tsv`, val = halaman Wikisource tertahan + Nusa val), ukur di Cp + Nusa
- 2026-11-14 · Claude · B2 putaran 2 disiapkan tanpa menunggu keputusan charset (charset tetap 31, 15.847 baris dalam charset dipakai; 30.083 baris di luar charset tidak). `scripts/ekspor_wikisource_b2.py`, opsi `--ronde2` di `scripts/buat_notebook_b2.py`. Belum dijalankan di Colab; C-uji tidak dibuka · BERIKUTNYA: unggah `docs/random/wikisource_b2.zip` ke Drive `aksaralens/`, buka `docs/random/AksaraLens_Model2_B2r2.ipynb` di Colab A100, Run all (agen bisa menjalankan lewat Chrome seperti 7 Nov); lalu ukur `PEMBACA=<onnx> ESKALASI=terima python -X utf8 scripts/bangku_v3.py uji_set_c.py` di Cp + Nusa dan bandingkan dengan B2 int8 (foto 42,7%, Nusa 93,0%). Masih menunggu Farrel: keputusan charset, token Mapillary (lewat `.env`), PR #44
- 2026-11-18 · Claude · **B2 putaran 2 selesai dan diukur.** Colab terputus di epoch 8 saat panel ditutup; notebook dilanjutkan otomatis dari `latest` sampai 12/12 (best acc 0,5405). Int8 QDQ 18 MB. Perbandingan sama-bangku (`ESKALASI=terima`) dengan B2 ronde 1: akurasi naik (Cp foto CER<=.2 41,7 -> 50,0%; suku 42,7 -> 48,3%; Nusa 93,0 -> 94,0%, L5 94,1%), tetapi penolakan memburuk (sampah 1/13 -> 3/16 baris, negatif 12/13 -> 11/13, recall 9/11 -> 8/11). Dugaan: Wikisource menaikkan keyakinan pada gambar non-aksara sehingga ambang 0,85/0,75 terlalu longgar; belum diuji sapuan ambang. Keputusan integrasi (B2 ronde 1 vs ronde 2, charset) tetap di Farrel. Set C tidak dipakai menyetel.
- 2026-11-18 · Claude · Riset (makalah, GitHub PaddleOCR; Reddit/X tidak terjangkau alat) dan rencana `docs/RISET_RENCANA_28NOV.md`; uji rinci per foto r1 vs r2 di Cp. Model r2 int8 di laptop `docs/random/b2r2_int8_qdq.onnx`. Belum ada kode diubah · BERIKUTNYA: setelah Farrel menjawab D1-D6, mulai L-A (pembaca B2 di `src/ml/model2/scan.ts`, model nama baru di Supabase `models/v2`, test praproses, paritas 12 foto Cp)
- 2026-11-18 · Claude · Riset sistem serupa + audit kode develop 691e66f dan feature/pembaca-b2; uji audit margin/unclip/masukan mentah (skrip di scratchpad, repo tidak berubah). Belum ada kode produksi diubah · BERIKUTNYA: L-A di cabang baru dari `develop`: rebase `feature/pembaca-b2` (133d582), samakan syarat lintasan polaritas (`scan.ts` baris 149 vs `pipeline_cerdas.py` baris 171), sakelar kembali ke v2, ukur waktu B2 di browser laptop, paritas 12 foto Cp
- 2026-11-18 · Claude · L-A: cabang `feature/pembaca-b2-web` (2 commit), PR #48; skrip paritas di scratchpad (`paritas.cjs`, perlu `public/models/*.onnx` + `VITE_MODEL_URL=/models npx vite`). Preview Vercel terkunci login: menunggu Farrel login Vercel di panel browser untuk ukur waktu di laptop · BERIKUTNYA: ukur waktu preview laptop (gerbang 8 dtk/foto), pindahkan skrip paritas ke `scripts/` agar bisa dipakai L-B, lalu L-B
- 2026-11-19 · Claude · L-D PR #49, L-B/L-C PR #50, PR #48 kini memuat `aksaralens_pembaca_b2r2.onnx` lebih dulu (cadangan r1, lalu v2; diuji di Playwright tanpa berkas r2 -> jatuh ke r1). Data L-B diunduh dari Drive ke scratchpad (wikisource_b2.zip, sintetis_v4c_jpg.zip). Komputer tertaut hari ini bukan laptop Farrel, folder laptop tidak bisa dibuka · BERIKUTNYA: Farrel unggah `docs/random/b2r2_int8_qdq.onnx` ke Supabase `models/v2` dengan nama `aksaralens_pembaca_b2r2.onnx`; Farrel login Vercel untuk ukur waktu (gerbang 8 dtk/foto); negatif tingkat foto dari Commons (API sempat menolak karena batas laju)
- 2026-11-22 · Claude (sesi chat claude.ai) · Serah terima ke sesi Claude Code: dokumen rencana (`docs/RISET_RENCANA_28NOV.md`, `docs/EVALUASI_SISTEM_18NOV.md`, log ini) diajukan ke `develop` lewat PR docs. Di luar scanner: PPT kemajuan v6 (19 slide) sudah dikirim ke Farrel di chat, tidak disimpan di repo; isinya dicocokkan dengan kode develop 9974050 (navbar Belajar/Lensa Aksara/Profil, tahap Tulis = pencocokan pola + Model 1, koin dan toko Aksa). Status PR: #48 (L-A, pembaca B2r2 + cadangan r1 lalu v2), #49 (L-D), #50 (L-B/L-C) terbuka, belum di-merge, menunggu Farrel · belum terverifikasi: apakah `aksaralens_pembaca_b2r2.onnx` sudah ada di Supabase `models/v2`; waktu scan B2 di preview Vercel dan di ponsel · BERIKUTNYA: `curl -sI <URL Supabase>/storage/v1/object/public/models/v2/aksaralens_pembaca_b2r2.onnx` (URL dari `.env` lokal Farrel); bila 200, buka preview PR #48 dan ukur waktu per foto (gerbang 8 dtk/foto), lalu Farrel memutuskan merge #49, #50, #48. Jadwal tetap: C-uji dibuka sekali 24 Nov, code freeze 25 Nov, latihan demo dan jurnal 26-27 Nov, tenggat 28 Nov
- 2026-11-22 · Claude (Claude Code) · r2 di Supabase `models/v2` terverifikasi (HTTP 200, md5 sama dengan `docs/random/b2r2_int8_qdq.onnx`). Waktu PR #48 diukur pada build lokal kode identik (panel browser tidak bisa memuat foto lokal, Chrome tidak tersambung): 25 foto, rata 1,46 dtk, maks 7,32 dtk (N01) -> **gerbang laptop 8 dtk lolos** (tabel hasil). CI PR #48/#49/#50 hijau. C-uji tidak dibuka · belum terverifikasi: waktu di ponsel; preview Vercel itu sendiri (diukur build lokal) · BERIKUTNYA: Farrel membuka preview PR #48 di ponsel dengan `/scan?debug` (lihat `total ... ms`), lalu memutuskan merge #49, #50, #48 (dan menutup #44 yang tergantikan); setelah merge, `VITE_MODEL_URL` produksi di Vercel harus menunjuk `models/v2`
- 2026-11-22 · Claude (Claude Code) · Uji HP Farrel: 5,1 dtk/foto (lolos), tetapi "ragu-ragu" terbaca "ragaraga". Diagnosis: kotak detektor hanya menutup badan aksara, sehingga ekor suku (font berekor panjang) terpotong; bingkai kamera ikut memotong. Dikerjakan di cabang PR #48 (commit f7da5c9): `perluasEkor`/`perluas_ekor` (paritas 3 kasus uji), area kamera dilonggarkan 20% + baris terpotong jadi RAGU, 3 frame kamera dipakai yang tertajam, dan fitur **Perbaiki hasil** (usulan Farrel dari pembaca braille temannya): suku kata dikotakkan, pilihan dari alternatif model (`petaAlternatif`), variasi vokal, aksara mirip (`src/aksara/mirip.json`, dihitung dari bentuk glif dua font). PR #49 dan #50 di-merge atas persetujuan Farrel; #48 ditahan sampai perbaikan diuji di HP. C-uji tidak dibuka. Temuan di luar cakupan: `src/features/profil/dataProgres.test.ts` gagal juga di develop · belum terverifikasi: perbaikan di HP, waktu dengan 3 frame + area longgar · BERIKUTNYA: Farrel membuka preview PR #48 di HP (`/scan?debug`), memotret tabel yang sama (ragu-ragu di tepi bingkai), mencoba Perbaiki hasil; bila baik, merge #48 setelah `VITE_MODEL_URL` produksi di Vercel menunjuk `models/v2`, lalu tutup #44
- 2026-11-22 · Claude (Claude Code) · Farrel menyetujui; **PR #48 di-merge** ke develop (produksi), #44 ditutup. Produksi `aksara-lens.vercel.app` publik tanpa login Vercel (200 untuk /, /scan, /belajar), bundel memakai `models/v2`, pembaca B2r2 200. URL preview/cabang (`*-git-*-farrelzakis-projects.vercel.app`) terkunci SSO Vercel, jadi teman harus memakai URL produksi. Ditemukan: sebelum model siap (±30-40 dtk di browser uji), rana tampak siap tetapi tidak bereaksi; PR #54 membuat tombol sibuk + pesan "Menyiapkan scanner…" dan mengurangi bacaan proyeksi ganda. Uji contoh di produksi sebagai tamu: "bapaktandhak", 0,8 dtk · belum terverifikasi: waktu ponsel setelah #54 · BERIKUTNYA: Farrel/teman buka `https://aksara-lens.vercel.app/scan?debug` di ponsel, potret 3-5 kali, catat `total ... ms`; 24 Nov ukur C-uji sekali (`python -X utf8 scripts/uji_set_c.py --buka-uji`) dan Nusa untuk susunan final, tulis `docs/EVALUASI.md`
- 2026-11-23 · Claude (Claude Code) · PR #54 di-merge (Farrel). B2r3 dimulai (Farrel: malam 22 Nov dihitung Sen 23): opsi (b) karena gerbang waktu laptop lolos; dua perubahan sekaligus (lr + data terarah) dan inisialisasi dari r2, jadi selisih tidak bisa diatribusikan ke salah satunya · BERIKUTNYA: Farrel unggah `AksaraLens_Model2_B2r3.ipynb` ke Colab (A100), Run all, panel tetap terbuka; setelah selesai kirim `model2_b2r3/aksaralens_pembaca_b2.onnx` + `hasil_b2.json`; agen kuantisasi int8 (`scripts/b2_kuantisasi.py`), ukur L-B (`scripts/statistik_uji.py`) dan Cp vs r2
- 2026-11-23 · Claude (Claude Code) · **B2r3 selesai dan diukur.** Colab L4 ±20 mnt (sempat putus, dilanjutkan dari `latest` epoch 4); notebook memilih `latest` (val acc 0,5535 vs r2 0,5405). ONNX fp32 diunduh Farrel dari Drive (md5 beda dari r2), int8 `docs/random/aksaralens_pembaca_b2r3.onnx` 18 MB. **L-B** (`uji_baris.py`, wiki val 400 dari `wikisource_b2.zip`, v4c val 400 dari `sintetis_v4c_jpg.zip` folder val, Nusa uji 69, negatif 600; r2 mereproduksi angka 19 Nov persis): suku wiki 94,7 -> 95,0, v4c 75,1 -> 76,6, Nusa 94,1 -> 95,0; **aturan D2 (a) +1,3% [+0,6%, +2,1%] lolos**; (b) salah-terima negatif (status != TOLAK) foto 34 -> 35 /600 (+1, dalam derau; berpasangan 12 hanya-r2 vs 13 hanya-r3), area 167 -> 132; AUC 0,973 -> 0,979. **Temuan:** keyakinan r3 bergeser naik, negatif berstatus TERIMA penuh mode foto 7 -> 23 (area 19 -> 35) pada ambang 0,85. Ambang TERIMA 0,88 untuk r3 mengembalikan negatif TERIMA ke 7 (area 13) dan positif salah-tapi-TERIMA 31 -> 14, tetapi di Cp satu foto turun (CER<=0,2 6/12 -> 5/12). Cp ambang sekarang: setara (6/12 vs 6/12, suku 49,4 vs 48,3%, negatif 12/13 sama, recall baris 7/11 vs 8/11). Rekomendasi agen: tetap r2 (keuntungan hanya di set baris, tidak terlihat di foto nyata; mengganti model + ambang 2 hari sebelum code freeze menambah risiko). Keputusan pada Farrel · BERIKUTNYA: tunggu keputusan Farrel (r2 tetap / r3 ambang 0,85 / r3 ambang 0,88); bila r3: Farrel unggah `aksaralens_pembaca_b2r3.onnx` ke Supabase `models/v2`, agen PR ganti nama berkas (+ ambang) dengan gerbang test/typecheck/build; 24 Nov: `python -X utf8 scripts/uji_set_c.py --buka-uji` sekali untuk susunan final + tulis `docs/EVALUASI.md`
- 2026-11-29 · Claude (Claude Code) · **Angka jurnal diukur** (`docs/EVALUASI_JURNAL_1DES.md`, mentah di `docs/random/jurnal_1des/`). E0 final r2. Pembaca gen1 vs B2r2 di set baris: semua positif +21,6 [+20,0; +23,2]. Nusa 30 halaman gen2: 91,0/96,8 (bukan 92,7/97,2 dari 18 Nov; berubah setelah `e4d2ba5`/`f7da5c9`), suku L5 94,1%. **C-uji dibuka sekali** (langkah 5): gen2 foto CER<=0,2 9/13 (69,2%), suku 76,8%, Atur area 84,6%, sampah 2/13, negatif 11/12; gen1 0/13, suku 5,4%, sampah 65/91, negatif 2/12. Setelah ini tidak ada perubahan model atau ambang · belum terverifikasi: waktu di ponsel (E4), screenshot Gambar 3-4 · BERIKUTNYA: Farrel buka `https://aksara-lens.vercel.app/scan?debug` di ponsel, potret foto C-pengembangan 20 kali, catat `total ... ms`; ambil screenshot Gambar 3-4 dari foto C-pengembangan
- 2026-11-30 · Claude (Claude Code) · **E4 waktu ponsel diukur** dari 93 screenshot Farrel (Drive "Hasil Scan", memotret layar laptop, Chrome WebGPU): 87 scan sah, median 3,22 dtk, P90 5,27 dtk; tanpa C13 rata 3,61, 77/85 ≤ 5 dtk. C13 (tabel) 21–30 dtk. Font hias (C05, C06, C11) dilewati karena tak terbaca. Rincian di `docs/EVALUASI_JURNAL_1DES.md` · belum terverifikasi: tipe ponsel, penyebab waktu C28 naik (dugaan termal) · BERIKUTNYA: Farrel memilih screenshot Gambar 3-4 (usulan C07 `Screenshot_20261130-160948`, C01 `Screenshot_20261130-160308`) dan menyebut tipe ponselnya
- 2026-11-30 · Claude (Claude Code) · **Pemeriksa hasil diuji offline (pasca-jurnal, aplikasi tidak diubah)** · `docs/RISET_PEMERIKSA_HASIL.md`, `scripts/uji_pemeriksa.py`. Lapis A (skor L5 per huruf): set baris menangkap 15/34 negatif lolos pada 1% positif (ambang −4,54), 17/34 pada 2%; C-pengembangan tidak berubah (negatif 11/13, foto CER<=0,2 7/12), ambang −3,76 merusak C22. Lapis B (kamus 14.850 kata Wikipedia jv + OSM + konten, segmentasi, fallback CTC gaya Manchu): **hasil negatif**. Cakupan kamus tidak membedakan benar/salah (AUC wiki 0,575, Nusa 0,464), usulan = label ±0, reranking 20 kandidat beam merusak teks nyata (wiki +9/−29). Oracle: label hanya ada di 20 kandidat teratas pada sekitar 1/3 kesalahan, jadi sumber utama salah baca ada di gambar. Rekomendasi: B tidak dipasang; A opsional sebagai RAGU di −4,5, keputusan pada Farrel. C-uji tidak dipakai · BERIKUTNYA: Farrel memutuskan pasang lapis A (RAGU) atau tidak; bila ya, agen PR `saring.ts` + test + paritas `pipeline_cerdas.py`

## Rujukan

Rujukan riset ada di `docs/RENCANA_SCANNER_CERDAS.md` bagian 11 (NusaAksara, Bharat Scene Text, PSMC, SynthTIGER, PP-OCRv5). Tambahan:
- Sauvola & Pietikäinen (2000), binarisasi dokumen adaptif.
- Shi dkk. (2016), CRNN + CTC; beam search CTC dengan model bahasa (Graves 2006, Hannun dkk. 2014).
- Bharat Scene Text: fine-tune dengan data nyata menaikkan WRR PARSeq dari 0,47 (sintetis saja) ke 0,73, dasar L2 dan L4.
