# Uji offline "pemeriksa hasil" (pasca-jurnal; aplikasi tidak diubah). Dua lapis di atas penilai TERIMA/RAGU/TOLAK:
#   A. tulisan bermakna: skor model bahasa huruf L5 (log-peluang rata-rata per huruf, urutan tampak) -> bacaan acak ditandai
#   B. pemeriksa kata: kamus kata Jawa (Latin -> aksara) + segmentasi + skor CTC paksa; gaya "fallback" makalah Manchu
#      (arXiv 2611.23900): versi kamus hanya diusulkan bila skor CTC-nya tidak jauh di bawah bacaan greedy.
# Riset dan hasil: docs/RISET_PEMERIKSA_HASIL.md. Set C-uji TIDAK dipakai.
#
# Pakai (dari akar repo):
#   1) simpan log-peluang pembaca per potongan (sekali, ±10 mnt CPU):
#      PEMBACA=docs/random/aksaralens_pembaca_b2r2.onnx python -X utf8 scripts/uji_pemeriksa.py simpan \
#          --wiki docs/random/wiki_val --v4c docs/random/v4c_val --keluar <cache.pkl>
#   2) python -X utf8 scripts/uji_pemeriksa.py nilai --cache <cache.pkl>
import argparse, json, math, os, pickle, re, sys
from collections import Counter

AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(AKAR, 'scripts'))
LM = os.path.join(AKAR, 'docs/random/lm')


def simpan(a):
    import numpy as np
    import uji_baris as ub
    import rujukan_scanner as ruj
    import pipeline_cerdas as cerdas

    def lp_dari(crop):
        lg = ruj.crnn.run(None, {'gambar': ruj.ke_input(crop)[None, None]})[0][0]
        return lg - np.log(np.exp(lg - lg.max(-1, keepdims=True)).sum(-1, keepdims=True)) - lg.max(-1, keepdims=True)

    out = []
    for set_, nama, g, t in ub.sampel(a):
        if g is None or min(g.shape) < 8:
            continue
        teks, f = ub.baca(g)
        crop = g
        if cerdas.nilai_status(teks, f['yakin'], 'foto') != 'TERIMA':
            t2, f2 = ub.baca(255 - g)
            if f2['yakin'] > f['yakin']:
                teks, f, crop = t2, f2, 255 - g
        out.append(dict(set=set_, nama=nama, teks=teks, label=t, yakin=f['yakin'],
                        status=cerdas.nilai_status(teks, f['yakin'], 'foto'), lp=lp_dari(crop).astype(np.float16)))
    pickle.dump(out, open(a.keluar, 'wb'))
    print(len(out), 'potongan ->', a.keluar)


# ---------------- kamus ----------------
def _varian_e(kata, pepet_saja):
    """'e' polos: di Wikipedia jv = pepet (taling ditulis é/è); di nama OSM (ejaan Indonesia) bisa keduanya."""
    if pepet_saja or 'e' not in kata:
        return [kata.replace('e', 'ê')]
    out = ['']
    for ch in kata:
        out = [o + c for o in out for c in (('ê', 'é') if ch == 'e' else (ch,))]
        if len(out) > 8:
            return [kata.replace('e', 'ê')]
    return out


def bangun_kamus(sumber=('wiki', 'osm', 'konten')):
    """-> Counter {kata aksara (urutan logis): frekuensi}. Hanya korpus yang sudah dipakai L5 (lisensi tercatat)."""
    from latin_ke_jawa import kata_ke_jawa
    latin = Counter()
    if 'wiki' in sumber:
        for k in re.findall(r'[a-zéèê]+', open(os.path.join(LM, 'wiki_jv.txt'), encoding='utf8').read().lower()):
            latin[(k, True)] += 1
    if 'osm' in sumber:
        osm = json.load(open(os.path.join(LM, 'osm.json'), encoding='utf8'))['elements']
        for nm in {e['tags']['name'] for e in osm if 'name' in e.get('tags', {})}:
            for k in re.findall(r'[a-zéèê]+', nm.lower()):
                latin[(k, False)] += 1
    if 'konten' in sumber:
        materi = json.load(open(os.path.join(AKAR, 'src/content/materi-huruf.json'), encoding='utf8'))
        kata = [c['kata'] for v in materi.values() for c in v.get('contoh', [])]
        kata += ('jalan kantor kelurahan kecamatan pemerintah kota pasar hotel toko bank museum sekolah sugêng rawuh '
                 'kabupatén provinsi désa dusun kampung masjid gréja pura kraton').split()
        for k in re.findall(r'[a-zéèê]+', ' '.join(kata).lower()):
            latin[(k, k in ('sugêng',))] += 3
    kamus = Counter()
    for (k, pepet), n in latin.items():
        if len(k) < 2 or re.search(r'[fvzqx]', k):
            continue
        for v in _varian_e(k, pepet):
            try:
                j = kata_ke_jawa(v)
            except (ValueError, KeyError):
                continue
            j = j[0] if isinstance(j, tuple) else j
            if j:
                kamus[j] += n
    return kamus


class Kamus:
    """Segmentasi kata (aksara ditulis bersambung) dengan unigram + pencarian kata mirip (hapus-1, gaya SymSpell)."""

    def __init__(self, frek, oov=4.0, edit=3.0):
        self.f = frek
        tot = sum(frek.values()) + len(frek)
        self.c = {w: -math.log((n + 1) / tot) for w, n in frek.items()}
        self.maks = max(map(len, frek))
        self.oov, self.edit = oov, edit
        self.hapus = {}
        for w in frek:
            for d in self._hapus1(w):
                self.hapus.setdefault(d, set()).add(w)

    @staticmethod
    def _hapus1(w):
        return {w[:i] + w[i + 1:] for i in range(len(w))} | {w}

    def mirip(self, s):
        """kata kamus dengan jarak edit <= 1 dari s -> [(kata, jarak)]"""
        cal = set()
        for d in self._hapus1(s):
            cal |= self.hapus.get(d, set())
        from model_bahasa import jarak
        return [(w, jarak(w, s)) for w in cal if jarak(w, s) <= 1]

    def segmen(self, s, perbaiki=False):
        """DP: -> (biaya, [(potongan, kata_kamus|None)]). OOV dibayar per karakter; bila perbaiki, potongan boleh
        diganti kata kamus berjarak 1 dengan biaya tambahan self.edit."""
        n = len(s)
        best = [(0.0, None)] + [(math.inf, None)] * n
        for j in range(1, n + 1):
            for i in range(max(0, j - self.maks - 1), j):
                if best[i][0] == math.inf:
                    continue
                p = s[i:j]
                pilihan = [(self.oov * len(p) if j - i == 1 else math.inf, None)]
                if p in self.c:
                    pilihan.append((self.c[p], p))
                elif perbaiki and len(p) >= 3:
                    for w, d in self.mirip(p):
                        pilihan.append((self.c[w] + self.edit * d, w))
                for biaya, w in pilihan:
                    if best[i][0] + biaya < best[j][0]:
                        best[j] = (best[i][0] + biaya, (i, p, w))
        out, j = [], n
        while j > 0:
            i, p, w = best[j][1]
            out.append((p, w))
            j = i
        return best[n][0], out[::-1]


def cakupan(seg):
    """bagian karakter yang jatuh di kata kamus (panjang >= 2)"""
    n = sum(len(p) for p, _ in seg)
    return sum(len(p) for p, w in seg if w is not None and len(w) >= 2) / max(n, 1)


# ---------------- CTC ----------------
def skor_ctc(lp, idx):
    """log P(label | x) dengan algoritma maju CTC. lp [T][C] (0 = blank), idx daftar indeks kelas."""
    import numpy as np
    lp = lp.astype(np.float64)
    T = lp.shape[0]
    L = [0]
    for i in idx:
        L += [i, 0]
    S = len(L)
    if not idx:
        return float(lp[:, 0].sum())
    L = np.array(L)
    boleh = np.zeros(S, bool)  # loncat 2 diperbolehkan bila bukan blank dan beda dari s-2
    boleh[2:] = (L[2:] != 0) & (L[2:] != L[:-2])
    a = np.full(S, -np.inf)
    a[0], a[1] = lp[0, L[0]], lp[0, L[1]]
    for t in range(1, T):
        b = a.copy()
        b[1:] = np.logaddexp(b[1:], a[:-1])
        b[2:] = np.where(boleh[2:], np.logaddexp(b[2:], a[:-2]), b[2:])
        a = b + lp[t, L]
    return float(np.logaddexp(a[-1], a[-2]))


def nilai(a):
    import numpy as np
    from model_bahasa import dapat, konteks, ke_tampak, jarak
    data = pickle.load(open(a.cache, 'rb'))
    model = json.load(open(os.path.join(AKAR, 'src/ml/model2/model_bahasa.json'), encoding='utf8'))
    cs = json.load(open(os.path.join(AKAR, 'src/ml/model2/scanner_charset.json'), encoding='utf8'))['charset']
    c2i = {c: i for i, c in enumerate(cs) if i}

    def lm(teks):
        t = ke_tampak(teks)
        if not t:
            return -99.0
        return sum(dapat(model, konteks(model, t[:i]), ch) for i, ch in enumerate(t)) / len(t)

    kamus = Kamus(bangun_kamus())
    print(f'kamus {len(kamus.f)} kata')
    hasil = []
    for d in data:
        teks = d['teks']
        r = dict(set=d['set'], nama=d['nama'], teks=teks, label=d['label'], status=d['status'], lm=lm(teks))
        bagian = re.split('([꧈꧉])', teks)
        segs = [kamus.segmen(b)[1] for b in bagian if b and b not in '꧈꧉']
        r['cakup'] = cakupan([x for sg in segs for x in sg])
        usul = ''.join(b if (not b or b in '꧈꧉') else ''.join(w if w is not None else p for p, w in kamus.segmen(b, True)[1])
                       for b in bagian)
        r['usul'] = None
        if usul != teks and all(c in c2i for c in ke_tampak(usul)):
            sg = skor_ctc(d['lp'], [c2i[c] for c in ke_tampak(teks)])
            su = skor_ctc(d['lp'], [c2i[c] for c in ke_tampak(usul)])
            r['usul'], r['selisih'] = usul, sg - su
        hasil.append(r)
    pickle.dump(hasil, open(a.cache.replace('.pkl', '_nilai.pkl'), 'wb'))
    lapor(hasil, jarak)


def lapor(h, jarak):
    pos = [r for r in h if r['label'] is not None]
    neg = [r for r in h if r['label'] is None]

    def auc(a, b):
        return sum((x > y) + 0.5 * (x == y) for x in a for y in b) / max(len(a) * len(b), 1)

    print('\n== Lapis A: skor model bahasa per huruf ==')
    lolos = [r for r in neg if r['status'] != 'TOLAK']
    print(f'negatif lolos penilai: {len(lolos)}/{len(neg)}')
    for nm, ps in [('wiki', [r for r in pos if r['set'] == 'wiki']), ('v4c', [r for r in pos if r['set'] == 'v4c']),
                   ('nusa', [r for r in pos if r['set'] == 'nusa'])]:
        print(f'  AUC {nm} vs negatif lolos: {auc([r["lm"] for r in ps], [r["lm"] for r in lolos]):.3f}')
    pl = sorted(r['lm'] for r in pos if r['status'] != 'TOLAK')
    for q in (0.01, 0.02, 0.05):
        t = pl[int(q * len(pl))]
        print(f'  ambang {t:.2f} (positif lolos penilai yang ikut ditandai {q:.0%}): negatif lolos tertangkap '
              f'{sum(r["lm"] < t for r in lolos)}/{len(lolos)}')

    print('\n== Lapis B: kamus ==')
    for nm in ('wiki', 'v4c', 'nusa'):
        ps = [r for r in pos if r['set'] == nm and r['status'] == 'TERIMA']
        benar = [r for r in ps if r['teks'] == r['label']]
        salah = [r for r in ps if r['teks'] != r['label']]
        print(f'[{nm}] TERIMA {len(ps)}: benar {len(benar)}, salah {len(salah)}; '
              f'cakupan kamus rata-rata benar {sum(r["cakup"] for r in benar) / max(len(benar), 1):.2f} '
              f'salah {sum(r["cakup"] for r in salah) / max(len(salah), 1):.2f}; '
              f'AUC cakupan benar>salah {auc([r["cakup"] for r in benar], [r["cakup"] for r in salah]):.3f}')
        for tau in (2.0, 4.0, 8.0, math.inf):
            u = lambda r: r['usul'] is not None and r['selisih'] <= tau
            tandai_s = sum(u(r) for r in salah)
            koreksi = sum(u(r) and r['usul'] == r['label'] for r in salah)
            lebih_dekat = sum(u(r) and jarak(r['usul'], r['label']) < jarak(r['teks'], r['label']) for r in salah)
            rusak = sum(u(r) for r in benar)
            print(f'   tau {tau:>4}: salah ditandai {tandai_s}/{len(salah)}, usulan = label {koreksi}, usulan lebih dekat '
                  f'{lebih_dekat}; benar ikut ditandai {rusak}/{len(benar)}')


def foto(a):
    """Set C-pengembangan lewat pipeline bangku_v3 (PEMBACA, ESKALASI=terima, BAHASA=1): simpan baris + log-peluang."""
    import csv
    import numpy as np
    import bangku_v3 as bk
    import pipeline_cerdas as cerdas
    import rujukan_scanner as ruj
    from uji_set_c import muat_abu
    LP = {}
    asli = cerdas.baca_potongan

    def rekam(crop):
        teks, yakin = asli(crop)
        lg = ruj.crnn.run(None, {'gambar': ruj.ke_input(crop)[None, None]})[0][0]
        lp = lg - lg.max(-1, keepdims=True)
        lp = lp - np.log(np.exp(lp).sum(-1, keepdims=True))
        if teks not in LP or yakin > LP[teks][0]:
            LP[teks] = (yakin, lp.astype(np.float16))
        return teks, yakin

    cerdas.baca_potongan = rekam
    META = json.load(open(os.path.join(AKAR, 'scripts/set_c_meta.json'), encoding='utf-8'))
    LABEL = {r['id']: r for r in csv.DictReader(open(os.path.join(AKAR, 'docs/random/set_c/label_set_c.csv'), encoding='utf-8'))}
    out = []
    for i, m in META.items():
        if m['split'] != 'pengembangan':
            continue  # C-uji dikunci (sudah dibuka sekali untuk jurnal)
        gray, _ = muat_abu(m)
        hasil = cerdas.baca_foto(gray)
        balik = {v: k for k, v in bk._KOREKSI.items() if v}
        baris = []
        for b in hasil:
            g = b['teks'] if b['teks'] in LP else balik.get(b['teks'], b['teks'])
            baris.append(dict(teks=b['teks'], greedy=g, status=b['status'], yakin=b['yakin'], lp=LP.get(g, (0, None))[1]))
        T = LABEL[i]['teks_unicode'].replace(' ', '') if m['jenis'] != 'negatif' else None
        out.append(dict(id=i, jenis=m['jenis'], label=T, baris=baris))
        print(i, m['jenis'], [(x['teks'][:12], x['status'][0]) for x in baris][:5])
    pickle.dump(out, open(a.keluar, 'wb'))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('perintah', choices=['simpan', 'nilai', 'foto'])
    ap.add_argument('--wiki')
    ap.add_argument('--v4c')
    ap.add_argument('--latin', type=int, default=200)
    ap.add_argument('--keluar')
    ap.add_argument('--cache')
    a = ap.parse_args()
    if a.perintah == 'simpan':
        simpan(a)
    elif a.perintah == 'foto':
        foto(a)
    else:
        nilai(a)
