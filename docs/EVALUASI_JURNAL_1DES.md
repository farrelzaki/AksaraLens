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

## Belum diukur

Butuh Farrel dan ponsel:

- **E4:** waktu di ponsel.
- **Gambar 3 dan 4:** screenshot, dengan foto dari C-pengembangan.
