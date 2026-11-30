# Angka jurnal (diukur 29 Nov 2026)

Diukur untuk naskah jurnal (tenggat 1 Des), urutan langkah 1 → 5. Model dan ambang tidak diubah selama atau sesudah pengukuran.
**C-uji dibuka satu kali**, di langkah 5, setelah langkah 1–4 selesai.
Keluaran mentah ada di `docs/random/jurnal_1des/` (tidak di-commit, karena berisi foto Set C dan data latih).

## Konfigurasi yang diukur

- **gen2 (produksi):** detektor PP-OCRv5 + klasifikator + pembaca B2r2 int8 (`aksaralens_pembaca_b2r2.onnx`).
  - Bangku: `bangku_v3.py` dengan `ESKALASI=terima` dan `BAHASA=1` (dekoder L5).
- **gen1:** U-Net `aksaralens_detektor_baris.onnx` + CRNN-CTC `aksaralens_scanner.onnx`.
  - Bangku: `uji_set_c.py --pipeline v2`.
- **Ambang Latihan Menulis:** sama sejak 24 Nov (commit `8a15abe`).
  - Huruf target 0,5; huruf lain 0,7.
  - Rasio aspek ≤ 1,5; recall templat ≥ 0,36.
- **Pipeline scanner:** tidak ada commit di `src/ml`, `src/features/scanner`, atau `public/models` sejak 23 Nov.
- **Waktu:** semua angka waktu di bawah diukur di CPU laptop, bukan di ponsel.

## E0. Pembaca final: B2r2

r3 lebih akurat di set baris: +1,3 poin, IK 95% [+0,6; +2,1]. Meski begitu, r2 dipilih karena:

- r3 lebih sering salah menerima negatif foto: 34 → 35 dari 600.
- Negatif yang diterima penuh (TERIMA) naik dari 7 ke 23.
- Di C-pengembangan, r2 dan r3 setara (6/12 foto).

Rinciannya ada di log sesi 23 Nov `docs/RENCANA_SCANNER_FINAL.md`.

## E2a. Pembaca gen1 (CRNN) vs B2r2 di set baris (Tabel 5)

Selisih berpasangan dihitung dengan bootstrap berpasangan, IK 95%.

| Set | CRNN gen1 | B2r2 | Selisih B2 − CRNN |
| --- | --- | --- | --- |
| Wikisource val (400) | 84,0% | 94,7% | +10,7 [+9,5; +11,9] |
| Sintetis v4c val (400) | 39,9% | 75,1% | +35,2 [+32,8; +37,7] |
| NusaAksara uji (69) | 91,2% | 94,1% | +3,0 [+1,0; +5,0] |
| Semua positif (869) | | | +21,6 [+20,0; +23,2] |
| Salah-terima negatif, mode foto (600) | 13,8% | 5,7% | |
| Salah-terima negatif, mode area (600) | 49,5% | 27,8% | |
| AUC penolakan | 0,971 | 0,973 | |

## Tabel 6. Pemisahan baris di 30 halaman uji NusaAksara (355 baris)

Metrik ketat: IoU vertikal ≥ 0,5 dan menutupi ≥ 50% lebar baris.

| Metode | Terpisah benar | Presisi |
| --- | --- | --- |
| Pemisah aturan (notebook Model 2) | 30,1% | 52,1% |
| Detektor U-Net gen1 (notebook Model 2) | 82,8% | 86,9% |
| Detektor gen2 saja | 98,3% | 91,6% |
| gen2, baris yang ditampilkan ke pengguna | **91,0%** | **96,8%** |

**Catatan versi:** angka 92,7 / 97,2 (uji audit 18 Nov) diukur sebelum dua perubahan pipeline, yaitu `e4d2ba5` (gabung pecahan sebaris) dan `f7da5c9` (ekor sandhangan). Angka produksi sekarang adalah 91,0 / 96,8.

**Akurasi suku kata gen2** di 69 baris uji:

| Kondisi | Akurasi suku |
| --- | --- |
| Pembaca saja | 94,0% |
| Dengan dekoder L5 (16 baris dibetulkan) | 94,1% |
| Baris TOLAK dihitung kosong | 89,8% |

**Pemisah aturan** (`pita_badan` + `potong_baris`, notebook sel 23):
1. Proyeksi horizontal piksel tinta dihaluskan.
2. Pita badan huruf ditandai pada baris piksel dengan nilai > 0,3 × persentil ke-95.
3. Pita yang berdekatan digabung, dan pita yang terlalu pendek dibuang.
4. Setiap komponen terhubung ditugaskan ke pita yang paling bertumpang tindih, atau ke pita terdekat.

## E2b dan E3. Foto Set C (Tabel 2 dan 7)

Foto tanpa keluaran dihitung CER 1,0.

| Metrik | gen1 C-peng. | gen1 C-uji | gen2 C-uji |
| --- | --- | --- | --- |
| Foto CER ≤ 0,2 | 0/12 (0%) | 0/13 (0%) | 9/13 (69,2%) |
| Foto CER ≤ 0,5 | 0% | 0% | 84,6% |
| Foto terbaca 100% | 0% | 0% | 0% |
| Akurasi suku kata | 7,9% | 5,4% | 76,8% |
| Rata-rata CER | 0,90 | 0,91 | 0,29 |
| Atur area: CER ≤ 0,2 | 0% | 15,4% | 84,6% |
| Atur area: akurasi suku | 1,6% | 26,8% | 79,5% |
| Atur area: terbaca 100% | 0% | 0% | 15,4% |
| Recall baris Jawa | 3/11 | 4/14 | 9/14 (64,3%) |
| Baris sampah | 119/132 (90,2%) | 65/91 (71,4%) | 2/13 (15,4%) |
| Foto tanpa aksara ditolak | 1/13 | 2/12 | 11/12 (91,7%) |
| Waktu rata-rata (CPU laptop) | 4,47 dtk | 0,43 dtk | 1,62 dtk |

**gen2 C-uji per kategori:**

| Kategori | Foto CER ≤ 0,2 | Akurasi suku |
| --- | --- | --- |
| Adegan (n=8) | 75,0% | 78,6% |
| Rapat (n=5) | 60,0% | 73,8% |
| Font hias (n=5) | 40,0% | 73,7% |
| Font biasa (n=8) | 87,5% | 78,4% |

**Batas bukti:**
- Ukuran sampel kecil: 13 foto positif, sehingga 1 foto = 7,7 poin.
- Semua foto berasal dari Wikimedia Commons, bukan dari kamera aplikasi.

## E4. Waktu di ponsel (diukur 30 Nov 2026)

**Cara ukur:**
- Farrel membuka `aksara-lens.vercel.app/scan?debug` di ponsel TECNO CAMON 50 Pro 5G (model CN7c, MediaTek Dimensity 7400 Ultimate, RAM 8 GB, HiOS 16.3.0; Chrome, WebGPU, 8 inti) dan memotret **layar laptop** yang menampilkan foto C-pengembangan.
- Satu scan = satu screenshot. Total ada 93 screenshot (folder Drive "Hasil Scan"). Angka `total ... ms` dibaca dari tiap screenshot.
- Yang tidak dihitung:
  - layar kamera yang masih menampilkan debug scan sebelumnya;
  - satu berkas ganda.
- C05, C06, dan C11 (font hias) dilewati karena tidak terbaca.
- Rekaman per scan: `docs/random/jurnal_1des/hp_waktu.tsv` dan `hp_waktu.json`.

| Kelompok | n scan | Rata-rata | Median | P90 | Maks |
| --- | --- | --- | --- | --- | --- |
| Semua | 87 | 4,12 dtk | 3,22 dtk | 5,27 dtk | 30,38 dtk |
| Tanpa C13 (tabel) | 85 | 3,61 dtk | 3,21 dtk | 4,86 dtk | 8,37 dtk |

**Sebaran (tanpa C13):** 77 dari 85 scan selesai ≤ 5 dtk; 24 dari 85 scan selesai ≤ 3 dtk.

| Foto | n | Median | Bacaan tepat | CER Latin |
| --- | --- | --- | --- | --- |
| C01 | 19 | 3,01 dtk | 16/18 | 0,04 |
| C03 | 10 | 2,98 dtk | 8/10 | 0,02 |
| C07 | 10 | 2,97 dtk | 10/10* | 0,00* |
| C09 | 8 | 3,28 dtk | 0/8 | 0,40 |
| C13 | 2 | 26,0 dtk | — | — |
| C19 | 9 | 4,02 dtk | 2/9 | 0,13 |
| C22 | 9 | 3,52 dtk | 0/9 | 0,51 |
| C25 | 10 | 3,42 dtk | 4/10 | 0,11 |
| C28 | 10 | 5,35 dtk | 0/10 | 0,22 |

\* C07 dibandingkan dengan bentuk Latin aplikasi "cêmarahalbêr". Label Set C menulis "cê-ma-ra-al-bêr" (ꦲ dibaca "a").

**Catatan:**
- **C13 (tabel aksara) lambat:** 21,6 dan 30,4 dtk. Ada 15–16 potongan yang dibaca dan waktu baca mencapai 17–27 dtk. Penyebabnya foto padat teks, bukan foto papan biasa.
- **Waktu C28 naik:** dari 3,7 ke 5–8 dtk. Pada waktu yang sama, ponsel berpindah dari Wi-Fi ke 5G dan baterai turun dari 77 ke 72%. Inferensi tetap di perangkat, jadi penyebab yang lebih mungkin adalah pelambatan termal setelah sekitar 80 scan beruntun; ini belum diuji.
- **Akurasi ini bukan pengganti Tabel 2:** foto diambil dari layar laptop (ada moiré dan silau), dan setiap foto dipotret berulang kali.

## Gambar

- **Gambar 3 dan 4:** dipotong dari screenshot E4 agar baris debug tidak tampil: C01 (`Screenshot_20261130-160308`, 2,51 dtk, "ratangajahmada") dan C07 (`Screenshot_20261130-160948`, 3,10 dtk, "cêmarahalbêr"). Berkas: `docs/random/jurnal_1des/gambar3_C01.jpg`, `gambar4_C07.jpg`.
