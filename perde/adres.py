"""Yapısal adres ayrıştırıcı (donuk-v4).

Kök neden (kör set 1-3): eski tanıyıcı adres anahtar kelimelerini (Mah., Sk., No:) tek tek bulup
aralarındaki boşluk ≤3 karakterse birleştiriyordu. Listede olmayan her parça (Han, Mezrası,
Mevkii, Plaza, Parsel, Kat 14, "Merkez", ilçe) kümeyi kesiyor, adresin kuyruğu açıkta kalıyordu.

Bu ayrıştırıcı adresi bir sözcük dizisi olarak okur: bir çekirdekten (mahalle, sokak, köy, han, OSB
…) ya da "İlçe/İl" çiftinden başlar; sağa doğru adres dilbilgisine uyan her sözcüğü (sayı, kapı no,
blok harfi, sıra sayısı, adres terimi, il, "merkez") alır. Büyük harfli bilinmeyen sözcükler
(cadde, han, cami adı) yalnız ardından 3 sözcük içinde yine güçlü bir adres parçası geliyorsa
alınır; adres bir cümle sonunda, küçük harfli sıradan sözcükte ya da başka bir ayraçta biter.
"""

from __future__ import annotations

import re

from .sozluk import ADLAR, ADRES_DURAKLARI, ILLER

CEKIRDEK = frozenset("""
mah mahallesi mahalle mh cad cd caddesi cadde sk sok sokak sokagi bulvari bulvar blv bulv
koyu mezrasi mezra mevkii mevki sitesi sit apartmani apt ap yolu meydani toki osb han hani
carsisi pasaji plaza plazasi evleri konutlari kooperatifi cikmazi cikmaz kume beldesi
yayla yaylasi yerleske yerleskesi kampus kampusu
""".split())
COKLU = [("organize", "sanayi", "bolgesi"), ("organize", "sanayi"), ("sanayi", "sitesi"),
         ("sanayi", "sit"), ("is", "merkezi"), ("is", "hani"), ("kume", "evleri"), ("kucuk", "sanayi")]
EK = frozenset("no numara kapi daire d kat k blok bl parsel ada pafta ic dis".split())
# donuk-v5: yalnız ardından sayı gelirse adres parçası ("Dükkan 4", "Ofis 12")
EK_SAYILI = frozenset("dukkan dukkani magaza ofis giris oda".split())
SIRA = frozenset("""birinci ikinci ucuncu dorduncu besinci altinci yedinci sekizinci dokuzuncu onuncu""".split())
KISALTMA = CEKIRDEK | EK | {"no", "sit", "bulv", "blv", "mh", "mah", "cd", "cad", "sk", "sok", "apt", "ap", "osb"}

_SOZCUK = re.compile(r"\d+(?:/\d+[a-z]?|/[a-z]\b|[a-z]\b)?|[^\W\d_]+")
_ARA = re.compile(r"[ \t]*(?:[,/:\-][ \t]*)?")


def _sozcukler(s: str):
    return list(_SOZCUK.finditer(s))


def _guclu(t: str) -> bool:
    return t in CEKIRDEK or t in EK or t[0].isdigit() or t in ILLER or t == "merkez" or t in SIRA


def adresler(metin: str, s: str, geri_tara) -> list[tuple[int, int]]:
    """(baş, son) aralıkları. s: sade(metin). geri_tara: çekirdeğin önündeki adı kapsayan başlangıç."""
    sz = _sozcukler(s)
    tok = [s[e.start():e.end()] for e in sz]
    aralik = []
    for i, t in enumerate(tok):
        coklu = next((c for c in COKLU if tuple(tok[i:i + len(c)]) == c), None)
        if coklu:
            bas = geri_tara(metin, s, sz[i].start())
            aralik.append((bas, _saga(metin, s, sz, tok, i + len(coklu) - 1)))
            continue
        if t in CEKIRDEK:
            if i > 0 and tuple(tok[i - 1:i + 1]) in COKLU:
                continue
            bas = geri_tara(metin, s, sz[i].start())
            if bas < sz[i].start():  # çekirdeğin önünde ad olmalı ("Cumhuriyet Mah.")
                son = _saga(metin, s, sz, tok, i)
                if _yeterli(metin, s, bas, son, sz[i].start()):
                    aralik.append((bas, son))
            continue
        # "Ovacık/Tunceli", "Denizli/Pamukkale": il ile eğik çizgili çift
        if i + 1 < len(tok) and s[sz[i].end():sz[i + 1].start()].strip(" ") == "/" and not t[0].isdigit():
            o1, o2 = metin[sz[i].start()], metin[sz[i + 1].start()]
            if (tok[i + 1] in ILLER or t in ILLER) and o1.isupper() and o2.isupper():
                aralik.append((sz[i].start(), _saga(metin, s, sz, tok, i + 1)))
    # birleştir
    aralik.sort()
    birlesik: list[list[int]] = []
    for bas, son in aralik:
        if birlesik and bas <= birlesik[-1][1] + 2 and re.fullmatch(r"[\s,/-]*", s[birlesik[-1][1]:max(bas, birlesik[-1][1])]):
            birlesik[-1][1] = max(birlesik[-1][1], son)
        else:
            birlesik.append([bas, son])
    sonuc = []
    for bas, son in birlesik:
        while son > bas and metin[son - 1] in " ,/-:.":
            son -= 1
        if son > bas:
            sonuc.append((bas, son))
    return sonuc


def _yeterli(metin: str, s: str, bas: int, son: int, cekirdek: int) -> bool:
    """Tek çekirdekli, küçük harfli, sayısız ve ilsiz parça adres sayılmaz ("sokak lambaları")."""
    if metin[bas:bas + 1].isupper() or metin[bas:bas + 1].isdigit():
        return True
    kuyruk = [s[e.start():e.end()] for e in _SOZCUK.finditer(s, cekirdek, son)][1:]
    return any(_guclu(t) for t in kuyruk)


def _saga(metin: str, s: str, sz, tok, i: int) -> int:
    """i. sözcükten (dahil) sağa doğru adresin sonunu bul."""
    son = sz[i].end()
    if s[son:son + 1] == "." and tok[i] in KISALTMA:
        son += 1
    j = i + 1
    il_goruldu = tok[i] in ILLER
    bekleyen = 0  # henüz kabul edilmemiş zayıf sözcük sayısı
    zayif_bas = None
    while j < len(tok):
        ara = s[sz[j - 1].end():sz[j].start()]
        ara_kisaltmasiz = ara[1:] if ara.startswith(".") and (tok[j - 1] in KISALTMA or tok[j - 1][0].isdigit()
                                                            or len(tok[j - 1]) == 1) else ara
        if not _ARA.fullmatch(ara_kisaltmasiz):
            break
        if ara.startswith(".") and ara_kisaltmasiz is ara:
            break  # cümle sonu
        t = tok[j]
        o = metin[sz[j].start():sz[j].end()]
        buyuk = o[:1].isupper()
        if il_goruldu:
            # ilden sonra: posta kodu, "merkez", yinelenen il ("Çorum Merkez / Çorum") ya da tek bir ilçe adı
            if re.fullmatch(r"\d{5}", t):
                son = sz[j].end()
                break
            if t == "merkez" or t in ILLER:
                son = sz[j].end()
                j += 1
                continue
            if (buyuk and t not in ADRES_DURAKLARI and t not in ADLAR and t not in CEKIRDEK
                    and (j + 1 >= len(tok) or not metin[sz[j + 1].start()].isupper()
                         or s[sz[j].end():sz[j + 1].start()].strip(" ") not in ("",))):
                son = sz[j].end()
                if (j + 1 < len(tok) and re.fullmatch(r"\d{5}", tok[j + 1])
                        and s[sz[j].end():sz[j + 1].start()].strip(" ,") == ""):
                    son = sz[j + 1].end()  # ilçeden sonra posta kodu
            break
        if (_guclu(t) or (len(t) == 1 and buyuk) or any(tuple(tok[j:j + len(c)]) == c for c in COKLU)
                or (t in EK_SAYILI and j + 1 < len(tok) and tok[j + 1][0].isdigit())):
            son = sz[j].end()
            if s[son:son + 1] == "." and (t in KISALTMA or t[0].isdigit()) and j + 1 < len(tok) \
                    and s[son + 1:sz[j + 1].start()].strip() == "":
                son += 1
            bekleyen = 0
            il_goruldu = t in ILLER
            j += 1
            continue
        # zayıf sözcük: büyük harfli ad parçası (ya da küçük harfli metinde çekirdekten önceki ad)
        if (buyuk and j + 1 < len(tok) and tok[j + 1] in ILLER
                and s[sz[j].end():sz[j + 1].start()].strip(" ") in ("", "/", ",")):
            son = sz[j].end()  # donuk-v5: il adından hemen önceki büyük harfli sözcük ilçedir ("Meram Konya")
            bekleyen = 0
            j += 1
            continue
        if t in ADRES_DURAKLARI and t not in ("merkez",):
            break
        if not buyuk and not (j + 1 < len(tok) and (tok[j + 1] in CEKIRDEK or (j + 2 < len(tok) and tok[j + 2] in CEKIRDEK))):
            break
        bekleyen += 1
        if bekleyen > 3:
            break
        j += 1
    return son
