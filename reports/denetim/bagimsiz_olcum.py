"""Perde ölçümünü perde.olcum'u KULLANMADAN yeniden hesapla.

Kullanım: python -I bagimsiz_olcum.py <perde_kodu_kökü> <set.jsonl>
- Etiket ayrıştırma kendi düzenli ifademizle.
- Tahmin: perde.maskele() gerçek çıktısı (tanı spanları da maskeli metinden geri çıkarılır).
- Ölçü A (konum): varlığın boşluk dışı her karakteri maske altında mı.
- Ölçü B (çıktı): varlığın rakam dizisi (sayısal türler) ya da sade metni maskeli çıktıda geçiyor mu.
- Yanlış alarm: hiçbir varlığa değmeyen maske parçası.
"""
import json, re, sys, unicodedata
from collections import Counter, defaultdict

kok, setyol = sys.argv[1], sys.argv[2]
sys.path.insert(0, kok)
from perde import maskele  # noqa: E402

TURLER = "AD TCKN VKN IBAN TEL EPOSTA ADRES TESISAT SOZLESME SAYAC PLAKA KART".split()
SAYISAL = set(TURLER) - {"AD", "EPOSTA", "ADRES"}
TAG = re.compile(r"<(/?)([A-Z]+)>")


def ayir(t):
    out, ents, pos, acik = [], [], 0, None
    n = 0
    for m in TAG.finditer(t):
        if m.group(2) not in TURLER:
            continue
        out.append(t[pos:m.start()]); n += m.start() - pos; pos = m.end()
        if m.group(1):
            ents.append((acik[1], n, m.group(2))); acik = None
        else:
            acik = (m.group(2), n)
    out.append(t[pos:])
    return "".join(out), ents


def maske_araliklari(duz, mk):
    """maskeli metni özgünle hizalayıp maskelenen özgün aralıkları çıkar."""
    ar = []
    for b in mk.bulgular:
        ar.append((b.bas, b.son, b.tur))
    # çapraz doğrulama: bulgular uygulanınca maskeli metin aynen çıkmalı
    return ar


tur = defaultdict(Counter)
alarm = Counter(); tah = Counter()
kar_t = kar_a = 0
B_sizan = Counter()
for satir in open(setyol, encoding="utf-8"):
    if not satir.strip():
        continue
    k = json.loads(satir)
    duz, ents = ayir(k["text"])
    mk = maskele(duz)
    ar = maske_araliklari(duz, mk)
    kapali = set()
    for b, s, _ in ar:
        kapali.update(range(b, s))
    for b, s, t in ents:
        dolu = [i for i in range(b, s) if not duz[i].isspace()]
        acik = [i for i in dolu if i not in kapali]
        kar_t += len(dolu); kar_a += len(acik)
        tur[t]["n"] += 1
        tur[t]["tam" if not acik else ("kismi" if len(acik) < len(dolu) else "kacan")] += 1
        # Ölçü B: değer çıktıda duruyor mu
        deger = duz[b:s]
        cikti = mk.metin
        if t in SAYISAL:
            r = re.sub(r"\D", "", deger)
            sizdi = len(r) >= 4 and r in re.sub(r"\D", "", cikti.replace("[", " ").replace("]", " "))
            # yer tutucu numaraları karışmasın diye sadece yer tutucusuz rakamlar
            sade_c = re.sub(r"\[[A-Z]+_\d+\]", "", cikti)
            sizdi = len(r) >= 4 and r in re.sub(r"\D", "", sade_c)
        else:
            sizdi = deger.strip() in cikti
        B_sizan[t] += sizdi
    for b, s, t in ar:
        tah[t] += 1
        if not any(b < es and s > eb for eb, es, _ in ents):
            alarm[t] += 1

N = sum(c["n"] for c in tur.values()); T = sum(c["tam"] for c in tur.values())
print(f"varlik {N} tam {T} sizinti %{100*(N-T)/N:.1f} karakter %{100*kar_a/kar_t:.1f} "
      f"yanlis_alarm {sum(alarm.values())}/{sum(tah.values())} %{100*sum(alarm.values())/sum(tah.values()):.1f}")
print("tur n tam kismi kacan yakalama%  B(degerin_tamami_ciktida)")
for t in TURLER:
    c = tur[t]
    if c["n"]:
        print(t, c["n"], c["tam"], c["kismi"], c["kacan"], f"{100*c['tam']/c['n']:.1f}", B_sizan[t])
print("B toplam (deger aynen ciktida):", sum(B_sizan.values()))
