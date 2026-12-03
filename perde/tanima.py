"""Türkçe kişisel veri tanıyıcıları. Girdi düz metin, çıktı çakışmasız Bulgu listesi.

Tasarım ilkesi: kapalı tarafa düş. Türünden emin olunmayan uzun numara da maskelenir;
yalnız açıkça zararsız bağlam (başvuru no, çağrı no, tarih, tutar) dışarıda bırakılır.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from . import adres as _adres
from . import dogrulama as d
from . import rakam as _rakam_k
from .metin import sade
from .sozluk import (
    ADLAR,
    ADRES_DURAKLARI,
    BELIRSIZ_ADLAR,
    DURAKLAR,
    ILLER,
    SOYAD_EKLERI,
    SOYADLAR,
)

TURLER = (
    "AD", "TCKN", "VKN", "IBAN", "TEL", "EPOSTA", "ADRES",
    "TESISAT", "SOZLESME", "SAYAC", "PLAKA", "KART",
)


@dataclass(frozen=True)
class Bulgu:
    bas: int
    son: int
    tur: str
    metin: str
    oncelik: int = 5  # küçük olan çakışmada kazanır


# --------------------------------------------------------------------------- biçimli türler

_EPOSTA = re.compile(r"[\w.+\-\u0300-\u036f]+@[\w\-\u0300-\u036f]+(?:\.[\w\-\u0300-\u036f]+)+")
_IBAN = re.compile(r"(?<![A-Za-z0-9])TR(?:[ ]?\d){20,30}(?!\d)", re.I)  # doğrusu 24; hatalı uzunluk da maskelenir
_KART = re.compile(r"(?<!\d)\d{4}([ -]?)\d{4}\1\d{4}\1\d{4}(?!\d)")
_TEL_ON = r"(?:\+\s?90|0090|90|0)"
_TEL = re.compile(
    rf"(?<![\w+(])(?:\(?{_TEL_ON}[ -]?\(?[2-58]\d{{2}}\)?|\(?5\d{{2}}\)?)"
    r"[ -]?\d{3}[ -]?\d{2}[ -]?\d{2}(?!\d)"
)
_DAHILI = re.compile(r"\s*(?:dahili|dah\.|ext\.?)\s*:?\s*\d{1,5}\b")
_TARIH = re.compile(
    r"(?<!\d)(?:\d{1,2}[./-]\d{1,2}[./-]\d{2,4}|\d{4}[./-]\d{1,2}[./-]\d{1,2}|\d{1,2}[:.]\d{2}(?::\d{2})?)(?!\d)"
)
_ONBIR = re.compile(r"(?<![\w+])[1-9]\d{2}(?:[ ]?\d){8}(?!\d)")
_ON = re.compile(r"(?<![\w+])\d{3}(?:[ ]?\d){7}(?!\d)")
_PLAKA = re.compile(
    r"(?<![\w-])(0[1-9]|[1-7]\d|8[01])([ -]?)([A-Za-z]{1,3})([ -]?)(\d{2,5})(?![\w-])"
)

_TCKN_BAGLAM = re.compile(r"(?:t\.?\s?c\.?(?:\s*kimlik)?|tckn|kimlik)\s*(?:no|numara\w*|nosu)?\s*[:.]?\s*\w{0,8}\s*$")
_VKN_BAGLAM = re.compile(r"(?:vkn|vergi\s*(?:kimlik\s*)?(?:no|numara\w*)|v\.?\s?no|vergi)\s*[:.]?\s*\w{0,8}\s*$")
_PLAKA_BAGLAM = re.compile(r"plaka|arac|tasit|otomobil|kamyon")
_PLAKA_HARF_DEGIL = frozenset(
    "tl kw kv nolu no tm km ad tr ve ile de da ya ki mi mu cm mm kg gr lt dk sn sa ay yil gun adet m mt kwh"
    " kva saat nci inci uncu ncu".split())

# --------------------------------------------------------------------------- şebeke numaraları

_KIMLIK = re.compile(r"(?<![\w])(?:[A-Za-z]{1,4}-?)?\d{6,14}(?![\w])")
_GRUPLU = re.compile(r"\d{2,5}(?:[ -]\d{2,5}){1,4}")

_ANAHTAR = [
    ("SOZLESME", r"sozlesme\s*hesa\w*|sozlesme|\bsh\s*no|hesap\s*no\w*|hesap\s*numara\w*"),
    ("SAYAC", r"sayac\w*|seri\s*no\w*|seri\s*numara\w*"),
    ("TESISAT", r"tesisat\w*|abone\s*no\w*|abone\s*numara\w*|abonelik\s*no\w*|tekil\s*kod\w*"
                r"|kullanim\s*yer\w*|tuketim\s*nokta\w*"),
    ("TCKN", r"\bt\.?\s?c\.?\s*(?:kimlik)?\s*(?:no|numara)\w*|tckn|kimlik\s*no\w*"),
    ("VKN", r"vkn|vergi\s*(?:kimlik\s*)?(?:no|numara)\w*"),
    ("TEL", r"telefon\w*|\btel\b|\bcep\b|gsm|numaradan|numarali\s+hat"),
    # donuk-v5: kayit/takip/referans/id çıkarıldı ('emin değilsen maskele'): bu kelimeler numaranın
    # kişisel olmadığını kanıtlamaz (kör set 4: "Kayıt: <tesisat no>" 8 enerji kaçağı)
    ("YOK", r"modem\w*(?:\s*seri\w*(?:\s*no\w*)?)?|muhur\w*|basvuru\w*|cagri\w*|talep\w*|sikayet\w*|dosya\w*"
            r"|protokol\w*|tutanak\w*|fatura\w*|muracaat\w*|dilekce\w*|is\s*emri\w*|ariza\w*"
            r"|ihbar\w*|bildirim\w*|siparis\w*|islem\w*|dekont\w*|makbuz\w*|evrak\w*|karar\w*"
            r"|trafo\w*|fider\w*|direk\w*|hat\s*no\w*|madde\w*|sayili|personel\w*|sicil\w*"),
]
_ANAHTAR_RE = re.compile("|".join(f"(?P<{t}>{p})" for t, p in _ANAHTAR))
_SONRA = re.compile(
    r"\s*(?P<bag>no'?lu|numarali|seri\s*no'?lu|kodlu)?\s*(?P<k>" + "|".join(p for _, p in _ANAHTAR) + ")"
)
_NOLU = re.compile(r"\s*(?:no'?lu|numarali)\b")
_ONEK_DEGIL = {"tr", "tl", "no", "tc", "dm", "kw", "kv", "kwh", "mwh", "iban", "vkn", "tckn", "tel", "gsm", "ref", "id", "sn", "nolu"}
_BIRIM = re.compile(r"\s*(?:kwh|kw\b|mwh|tl\b|₺|lira|kurus|volt|amper|kva|gun\b|ay\b|yil\b|adet|metre|%)")


def _anahtar_turu(eslesme: re.Match) -> str:
    return next(t for t, _ in _ANAHTAR if eslesme.group(t))


def _baglam_turu(s: str, bas: int, son: int) -> str | None:
    """Numaranın türünü en yakın anahtar kelimeden çıkar: önce bağlaçlı sağ bağlam, sonra sol.

    Zararsız ("YOK") kelime yalnız numaraya bitişikse ("başvuru no 2026…", "müracaatı 2026…") ya da
    bağlaçla sağda ise ("… numaralı fatura") geçerlidir; uzaktaki ya da bulunma ekli zararsız kelime
    ("kayıtlı …", "dosyada …"; -lı ve bulunma ekli) numarayı açmaz (kapalı tarafa düş).
    """
    sag = _SONRA.match(s, son)
    sag_tur = None
    if sag:
        e = _ANAHTAR_RE.fullmatch(sag.group("k"))
        sag_tur = _anahtar_turu(e) if e else None
    if sag_tur and sag.group("bag"):
        return sag_tur  # "4001234567 nolu tesisat": bağlaçlı sağ bağlam en güçlüsü
    pencere = s[max(0, bas - 45):bas]
    for e in reversed(list(_ANAHTAR_RE.finditer(pencere))):
        ara = pencere[e.end():]
        ara = re.sub(r"^\s*(?:no|nu|num|nosu|kodu|numara\w*)\b\.?", "", ara)  # "Tesisat no. 400…"
        # arada başka bir numara ya da cümle sonu varsa bağ kopar
        if re.search(r"\d{4,}|\w[^\w]*[.!?;](?:\s|$)", ara):
            break
        tur = _anahtar_turu(e)
        if tur == "YOK":
            kelime = re.match(r"\w*", pencere[e.start():]).group()
            if re.fullmatch(r"[\s:#.,-]*(?:[a-z]{1,4}\d?-?)?", ara) and not re.search(r"(?:da|de|ta|te|dan|den|tan|ten|li|lu)$", kelime):
                return "YOK"
            continue
        return tur
    return None if sag_tur == "YOK" else sag_tur


def _rakam(s: str) -> str:
    return "".join(c for c in s if c.isdigit())


# --------------------------------------------------------------------------- adres

_ADRES_CEKIRDEK = re.compile(
    r"\b(?:mahallesi|mahalle|mah|mh|caddesi|cadde|cad|cd|sokagi|sokak|sok|sk|bulvari|bulvar|blv"
    r"|koyu|kooperatifi|sitesi|apartmani|apt|ap|yolu|meydani|kume\s*evleri|toki|osb|sanayi\s*sitesi|cikmaz\w*)\b\.?"
)
_ADRES_EK = re.compile(
    r"\b(?:no|numara|kapi\s*no|bina\s*no|daire|d|kat|k|blok|bl|ic\s*kapi)\s*[:.]?\s*\d+[a-z]?(?:\s*/\s*\d+[a-z]?)?\b"
    r"|\b[a-z]\d?\s*blok\b|\b\d{1,3}\.?\s*blok\b|\b\d{5}\b"
)
# çekirdek/ek parçadan hemen sonra gelen çıplak kapı no: "Sokak 12", "Cd. 41/3", "Sk. 7/B", "D Blok 12"
_KAPI = re.compile(
    r" ?\d{1,4}(?:\s?/\s?(?:\d{1,3}[a-z]?|[a-z])|[a-z])?(?![\w/])"
)
_SOZCUK = re.compile(r"[^\W_]+(?:'[^\W\d_]+)?\.?")


def _adresler(metin: str, s: str) -> list[Bulgu]:
    parcalar: list[tuple[int, int, bool]] = []
    for e in _ADRES_CEKIRDEK.finditer(s):
        bas = _geri_tara(metin, s, e.start())
        if bas < e.start():  # anahtar kelimenin önünde ad olmalı ("Cumhuriyet Mah.")
            parcalar.append((bas, e.end(), True))
    if not parcalar:
        return []
    for e in _ADRES_EK.finditer(s):
        parcalar.append((e.start(), e.end(), False))
    for _, son, _ in list(parcalar):
        k = _KAPI.match(s, son)
        if k and not _BIRIM.match(s, k.end()):
            parcalar.append((son, k.end(), False))
    parcalar.sort()

    kumeler: list[list] = []
    for bas, son, cekirdek in parcalar:
        if kumeler and bas - kumeler[-1][1] <= 3 or (
            kumeler and re.fullmatch(r"[\s,./:-]*", s[kumeler[-1][1]:max(bas, kumeler[-1][1])])
        ):
            kumeler[-1][1] = max(kumeler[-1][1], son)
            kumeler[-1][2] = kumeler[-1][2] or cekirdek
            kumeler[-1][3] += 1
        else:
            kumeler.append([bas, son, cekirdek, 1])

    bulgular = []
    for bas, son, cekirdek, parca_sayisi in kumeler:
        if not cekirdek:
            continue
        ham_son = son
        son = _il_ile_uzat(s, son)
        if parca_sayisi == 1 and son == ham_son and not metin[bas:bas + 1].isupper() and not metin[bas].isdigit():
            continue  # "mesajında sokak lambaları": küçük harfli, tek parçalı, ilsiz
        while son > bas and metin[son - 1] in " ,/-:":
            son -= 1
        bulgular.append(Bulgu(bas, son, "ADRES", metin[bas:son], 4))
    return bulgular


def _geri_tara(metin: str, s: str, konum: int) -> int:
    """Adres anahtar kelimesinin önündeki adı (en çok 3 sözcük) kapsayacak başlangıcı bul."""
    bas = konum
    sol = list(_SOZCUK.finditer(s, max(0, konum - 60), konum))
    buyuk_mod = None
    for adet, e in enumerate(reversed(sol)):
        if adet >= 5:
            break
        ara = s[e.end():bas]
        if ara.strip(" ") not in ("", "."):
            break
        sozcuk = e.group().rstrip(".")
        if (e.group().endswith(".") and len(sozcuk) > 4 and not sozcuk[0].isdigit()
                and sozcuk not in _adres.KISALTMA):
            break  # donuk-v5: cümle sonu ("…görevlendirilmiştir. Kampüs…"); önceki cümle adres adı değildir
        ozgun = metin[e.start():e.start() + len(sozcuk)]
        if sozcuk in ADRES_DURAKLARI and not ozgun[:1].isupper():
            break
        if sozcuk in ADRES_DURAKLARI and adet > 0:
            break
        sayi = sozcuk[0].isdigit()
        buyuk = ozgun[:1].isupper()
        if buyuk_mod is None:
            buyuk_mod = buyuk or sayi
        elif buyuk_mod and not (buyuk or sayi):
            break
        elif not buyuk_mod and adet >= 2:
            break
        bas = e.start()
    return bas


def _il_ile_uzat(s: str, son: int) -> int:
    """Adresin sonuna 'ilçe/il' ya da ', il' ekini kat."""
    konum = son
    for adim in range(3):
        e = re.compile(r"[\s,/-]*([^\W\d_]+)").match(s, konum)
        if not e or e.start(1) - son > 45:
            break
        sozcuk = e.group(1)
        if sozcuk in ILLER:
            return e.end()
        if sozcuk in DURAKLAR - {"merkez"} or "." in s[konum:e.start(1)]:
            break
        konum = e.end()
    return son


# --------------------------------------------------------------------------- ad

_AD_ONCU = re.compile(
    r"(?<![^\W\d_])(?:sayin|sn\.?|abone(?:miz)?|musteri(?:miz)?|adina|adi\s*soyadi|ad\s*soyad|isim|ismi|yetkilisi?|vekili"
    r"|kiraci|malik|mal\s*sahibi|hak\s*sahibi|ben|adim|ismim|esi|oglu|kizi|babasi|annesi|kardesi"
    r"|teknisyen|personel|gorevli|temsilci|operator|ilgili\s*kisi|irtibat|av\.|dr\.)\s*[:\-]?\s*$"
)
_AD_ARTCI = re.compile(r"\s+(?:bey|hanim|beyefendi|hanimefendi|amca|teyze|abi|abla|dayi|hoca|usta)\b")
_AD_SOZCUK = re.compile(r"[^\W\d_]+")
_AD_SAG = re.compile(r"(?:'\w+)?\s+(?:adina|isimli|adli|adindaki|isimindeki)\b")
_YER_EKI = re.compile(r"\s+(?:ilcesi|ilcesinde|mahallesi|koyu|beldesi|merkez)\b")
# donuk-v5: ad olamayacak unvan, kurum, mevzuat, form alanı ve teknik sözcükler (kör set 4 yanlış alarmları)
_AD_DEGIL = re.compile(
    r"mudur\w*|ilgili\w*|yetkili\w*|mahkeme\w*|baskan\w*|heyet\w*|kanun\w*|yonetmeli[kg]\w*|kurul\w*|kurum\w*"
    r"|genel|teknik|hizmet\w*|form\w*|tutana[kg]\w*|imza\w*|sonuc\w*|deger\w*|adi|soyadi|unvan\w*|tale[pb]\w*"
    r"|okuyucu\w*|excel|word|sirket\w*|bakanli[kg]\w*|universite\w*|fakulte\w*|belediye\w*|teblig\w*"
    r"|mevzuat\w*|muhur\w*|sayac\w*|endeks\w*|kablo\w*|pano\w*|trafo\w*|fatura\w*|odeme\w*|tutar\w*"
    r"|kesinti\w*|ariza\w*|bulgu\w*|aciklama\w*|durum\w*|tarih\w*|islem\w*"
)
_IYELIK = re.compile(r"(?:yi|yu|ini|unu|sini|sunu)$")
_SIRKET_EKI = re.compile(r"\s+(?:A\.\s?Ş\.?|A\.S\.|AŞ\b|Ltd\b|LTD\b|Şti\b|ŞTİ\b)")


def _adlar(metin: str, s: str) -> list[Bulgu]:
    sozcukler = list(_AD_SOZCUK.finditer(metin))
    bulgular: list[Bulgu] = []
    i = 0
    while i < len(sozcukler):
        e = sozcukler[i]
        sz = s[e.start():e.end()]
        ozgun = e.group()
        buyuk = ozgun[:1].isupper()
        serbest = (sz not in DURAKLAR and sz not in ILLER and len(sz) > 1 and not _AD_DEGIL.fullmatch(sz)
                   and not re.match(r" ?:", metin[e.end():e.end() + 2]))  # "Okuyucu:", "Değer:" alan etiketidir
        ad_mi = sz in ADLAR and len(sz) > 1
        onculu = bool(_AD_ONCU.search(s[max(0, e.start() - 25):e.start()]))
        aday = ad_mi or (onculu and buyuk and serbest)
        if not aday and buyuk and serbest:
            # sözlükte olmayan ad: unvanla ("Rojda Hanım") ya da bilinen soyadla ("Rojda Kaya") gelir
            sonraki = sozcukler[i + 1] if i + 1 < len(sozcukler) else None
            bitisik = sonraki is not None and metin[e.end():sonraki.start()] == " "
            if _AD_ARTCI.match(s, e.end()):
                aday = True
            elif (bitisik and sonraki.group()[:1].isupper() and s[sonraki.start():sonraki.end()] in SOYADLAR
                  and not (ozgun.isupper() and len(sz) > 3 and _IYELIK.search(sz))):  # "KATILIM PAYI KART"
                aday = True
        if not aday and serbest and i + 1 < len(sozcukler):
            # ayraçlarla çevrili, tek başına duran "bilinmeyen-ad soyad" çifti: "...; duru aydın; ..."
            sonraki = sozcukler[i + 1]
            sol = metin[:e.start()].rstrip(" ")
            sag = metin[sonraki.end():].lstrip(" ")
            if (metin[e.end():sonraki.start()] == " " and s[sonraki.start():sonraki.end()] in SOYADLAR
                    and (not sol or sol[-1] in ";,:|/(\n\t") and (not sag or sag[0] in ";,|/)\n\t")
                    and not _FIIL_EKI.search(sz) and len(sz) > 2
                    and ozgun.islower() == sonraki.group().islower()):  # aynı yazım düzeni
                aday = True
        if not aday:
            i += 1
            continue

        j = i + 1
        tahmine_izin = not (sz in BELIRSIZ_ADLAR and not buyuk)
        while j < len(sozcukler) and j - i < 4:
            onceki, simdiki = sozcukler[j - 1], sozcukler[j]
            if metin[onceki.end():simdiki.start()] not in (" ", "  ", "-"):
                break
            ad_onde = s[onceki.start():onceki.end()] in ADLAR - BELIRSIZ_ADLAR
            karar = _uzar(s, simdiki, ozgun, tahmine_izin, ad_onde)
            if not karar:
                break
            j += 1
            if karar == "tahmin":
                break  # sözlük dışı küçük harfli soyad: en çok bir sözcük
            if s[simdiki.start():simdiki.end()] in SOYADLAR and s[simdiki.start():simdiki.end()] not in ADLAR:
                tahmine_izin = False
        son = sozcukler[j - 1].end()
        unvan = _AD_ARTCI.match(s, son)
        sag_baglam = bool(unvan) or bool(_AD_SAG.match(s, son))
        if _YER_EKI.match(s, son):
            i += 1
            continue
        if _SIRKET_EKI.match(metin, son):
            i = j  # "Akdeniz Tekstil A.Ş.": şirket adı, kişi değil
            continue
        if j - i == 1 and ad_mi and not (onculu or sag_baglam) and sz in BELIRSIZ_ADLAR:
            i += 1  # tek başına ve sıradan kelime olabilen ad ("güneş", "deniz") alınmaz
            continue
        if unvan:
            son = unvan.end()  # "Elif Hanım" bütün olarak maskelenir
        bas = e.start()
        soyad_once = _SOYAD_VIRGUL.search(metin, 0, bas)
        if soyad_once and _soyad_olabilir(s[soyad_once.start(1):soyad_once.end(1)]):
            bas = soyad_once.start(1)  # "KORKMAZ, Ayşe Gül": büyük harfli soyad + virgül + ad
            bulgular = [x for x in bulgular if x.son <= bas]
        bulgular.append(Bulgu(bas, son, "AD", metin[bas:son], 6))
        i = j
    bulgular = _sola_uzat(metin, s, bulgular)
    for e in _KAYIT.finditer(metin):
        soyad, ad = s[e.start(1):e.end(1)], s[e.start(2):e.end(2)]
        if (soyad not in ILLER and soyad not in DURAKLAR and ad not in DURAKLAR and ad not in ILLER
                and not any(x.bas <= e.start() < x.son or e.start() <= x.bas < e.end() for x in bulgular)):
            bulgular.append(Bulgu(e.start(), e.end(), "AD", e.group(), 6))  # "KURT, Şehriban"
    for e in _KESMELI.finditer(metin):
        sz = s[e.start(1):e.end(1)]
        if (len(sz) >= 4 and sz not in _KESME_DEGIL and not _AD_DEGIL.fullmatch(sz) and _soyad_olabilir(sz)
                and not e.group(1).isupper() and not any(x.bas <= e.start() < x.son for x in bulgular)):
            bulgular.append(Bulgu(e.start(1), e.end(1), "AD", e.group(1), 6))  # "Kocatürk’ten"
    return sorted(bulgular, key=lambda x: x.bas)


_KAYIT = re.compile(
    r"(?<![^\W\d_])([A-ZÇĞİÖŞÜ]{2,}(?: [A-ZÇĞİÖŞÜ]{2,})?), ([A-ZÇĞİÖŞÜ][a-zçğıöşü]+(?: [A-ZÇĞİÖŞÜ][a-zçğıöşü]+)?)(?![^\W\d_])"
)


def _sola_uzat(metin: str, s: str, bulgular: list[Bulgu]) -> list[Bulgu]:
    """Sözlükte olmayan ilk ad: bulunan adın hemen solundaki büyük harfli sözcük de addır ("Çağla Sezgin")."""
    sonuc = []
    for x in bulgular:
        bas = x.bas
        for _ in range(2):
            e = re.search(r"(?<![^\W\d_])([A-ZÇĞİÖŞÜ][a-zçğıöşü]{2,}) $", metin[max(0, bas - 30):bas])
            if not e:
                break
            sz = sade(e.group(1))
            if _AD_DEGIL.fullmatch(sz) or sz in DURAKLAR or sz in ILLER or sz in _SOYAD_DEGIL or sz in _adres.CEKIRDEK or _FIIL_EKI.search(sz) and sz not in ADLAR:
                break
            onceki = metin[:bas - len(e.group())].rstrip(" ")
            if not onceki or onceki[-1] in ".!?:\n":
                break  # cümle başındaki büyük harf kanıt değildir
            bas -= len(e.group())
        sonuc.append(x if bas == x.bas else Bulgu(bas, x.son, "AD", metin[bas:x.son], x.oncelik))
    return sonuc


_SOYAD_VIRGUL = re.compile(r"(?<![^\W\d_])([^\W\d_a-zçğıöşü]{2,}), $")
_KESMELI = re.compile(r"(?<![^\W\d_])([A-ZÇĞİÖŞÜ][a-zçğıöşü]+)['’][a-zçğıöşü]+")
_KESME_DEGIL = {"turk", "turkiye", "avrupa", "allah", "google", "microsoft", "whatsapp", "instagram"}


def _soyad_olabilir(sz: str) -> bool:
    return sz in SOYADLAR or (sz not in DURAKLAR and sz not in ILLER)


_FIIL_EKI = re.compile(
    r"(?:di|du|ti|tu|mis|mus|yor|cek|cak|mak|mek|ip|up|rek|rak|ince|unca|sin|sun"
    r"|nin|nun|in|un|den|dan|ten|tan|de|da|te|ta|ye|ya|yi|yu|ini|unu|sini|sunu)$"
)


_SOYAD_DEGIL = frozenset(
    "bey hanim hanimefendi beyefendi mah mh cd cad sk sok no tel tc vkn iban abone musteri sayin ve ile"
    " ltd sti as tic san a s".split())


def _uzar(s: str, e: re.Match, ilk_ozgun: str, tahmine_izin: bool = True, ad_onde: bool = False) -> bool | str:
    sz = s[e.start():e.end()]
    ozgun = e.group()
    if len(sz) > 4 and re.search(r"(?:si|su)$", sz) and sz not in SOYADLAR and sz not in ADLAR:
        return False  # iyelik ekli ad öbeği: "Güneş Enerjisi", "Cumhuriyet Bayramı" değil, kurum/olay
    # donuk-v4 yapısal kural: bilinen adın hemen ardındaki büyük harfli sözcük soyaddır; sıradan
    # kelime ("Dere", "Ak", "Ön", "Aşık") olsa da. Sözlükte olmayan soyad açıkta kalmasın.
    if (ad_onde and ozgun[:1].isupper() and sz not in _SOYAD_DEGIL and sz not in ILLER
            and not (sz in DURAKLAR and sz not in SOYADLAR)
            and not (_ADRES_CEKIRDEK.match(s, e.end() + 1) or _ADRES_CEKIRDEK.match(s, e.end()))
            and not _adres.CEKIRDEK.issuperset({sz})):
        return True
    if sz in DURAKLAR and sz not in SOYADLAR:
        return False
    # ardından adres anahtarı geliyorsa bu sözcük sokak/mahalle adıdır
    if _ADRES_CEKIRDEK.match(s, e.end() + 1) or _ADRES_CEKIRDEK.match(s, e.end()):
        return False
    if sz in ADLAR or sz in SOYADLAR:
        return True
    if sz in ILLER or len(sz) < 3:
        return False
    if ozgun[:1].isupper():
        return True
    if ilk_ozgun.islower() and tahmine_izin:
        # küçük harfle yazılmış metin: soyad sözlükte yoksa, fiil/hal eki taşımayan sözcük soyad sayılır
        if sz.endswith(SOYAD_EKLERI) and len(sz) > 4:
            return "tahmin"
        if len(sz) > 3 and not _FIIL_EKI.search(sz):
            return "tahmin"
    return False


# --------------------------------------------------------------------------- ana akış


def _aday_bulgular(metin: str) -> list[Bulgu]:
    s = sade(metin)
    b: list[Bulgu] = []

    def ekle(bas: int, son: int, tur: str, oncelik: int) -> None:
        b.append(Bulgu(bas, son, tur, metin[bas:son], oncelik))

    yasak = [(e.start(), e.end()) for e in _TARIH.finditer(metin)]

    def tarih_ici(bas: int, son: int) -> bool:
        return any(yb <= bas and son <= ys for yb, ys in yasak)

    for e in _EPOSTA.finditer(metin):
        ekle(e.start(), e.end(), "EPOSTA", 0)
    for e in _IBAN.finditer(metin):
        ekle(e.start(), e.end(), "IBAN", 0)
    for e in _KART.finditer(metin):
        ekle(e.start(), e.end(), "KART", 1 if d.luhn_gecerli(e.group()) else 3)

    for e in _ONBIR.finditer(metin):
        if d.tckn_gecerli(e.group()):
            ekle(e.start(), e.end(), "TCKN", 1)
        elif _TCKN_BAGLAM.search(s[max(0, e.start() - 30):e.start()]):
            ekle(e.start(), e.end(), "TCKN", 2)

    for e in _TEL.finditer(metin):
        if tarih_ici(e.start(), e.end()):
            continue
        ham = _rakam(e.group())
        if _rakam_k._kurumsal_850(ham):
            continue  # 0850: kurumsal hat, kişisel değil
        on_ekli = len(ham) > 10 or not e.group()[0].isdigit()
        ayracli = bool(re.search(r"[ ()-]", e.group()))
        baglam = _baglam_turu(s, e.start(), e.end())
        if baglam in ("TESISAT", "SOZLESME", "SAYAC", "VKN", "YOK") and not on_ekli:
            continue
        if not (on_ekli or ayracli) and baglam != "TEL" and d.vkn_gecerli(ham):
            continue  # bitişik 10 hane, 5 ile başlıyor ve VKN hanesi tutuyor: aşağıda VKN olur
        dah = _DAHILI.match(s, e.end())
        ekle(e.start(), dah.end() if dah else e.end(), "TEL", 2)

    for e in _ON.finditer(metin):
        ham = _rakam(e.group())
        baglam = _baglam_turu(s, e.start(), e.end())
        if _VKN_BAGLAM.search(s[max(0, e.start() - 30):e.start()]) or baglam == "VKN":
            ekle(e.start(), e.end(), "VKN", 2)
        elif (baglam is None and d.vkn_gecerli(ham) and " " not in e.group()
              and not _NOLU.match(s, e.end())):  # "X nolu yer" VKN değil, şebeke numarasıdır
            ekle(e.start(), e.end(), "VKN", 3)

    for e in _PLAKA.finditer(metin):
        harf, rakam = e.group(3), e.group(5)
        if len(harf) + len(rakam) > 6 or len(harf) + len(rakam) < 4:
            continue
        if any(c in "qwxQWX" for c in harf):
            continue
        if re.search(r"\d[:.]$", metin[:e.start()]):
            continue  # "08:45 RT-22": saatin dakikası, il kodu değil
        yakin = s[max(0, e.start() - 40):e.end() + 25]
        if sade(harf) in _PLAKA_HARF_DEGIL or _BIRIM.match(s, e.end()):
            if _PLAKA_BAGLAM.search(yakin) and sade(harf) not in {"ve", "ile", "de", "da"}:
                ekle(e.start(), e.end(), "PLAKA", 2)
        elif harf.isupper():
            ekle(e.start(), e.end(), "PLAKA", 2)
        elif _PLAKA_BAGLAM.search(yakin) or (e.group(2) == " " and e.group(4) == " "):
            ekle(e.start(), e.end(), "PLAKA", 2)  # donuk-v5: küçük harfli "34 ar 986" (emin değilsen maskele)

    # şebeke numaraları: bağlam kelimesiyle ya da bağlamsız uzun numara
    adaylar = [(e.start(), e.end()) for e in _KIMLIK.finditer(metin)]
    for e in _GRUPLU.finditer(metin):
        if 7 <= len(_rakam(e.group())) <= 14:
            adaylar.append((e.start(), e.end()))
    for bas, son in adaylar:
        if tarih_ici(bas, son):
            continue
        parca = metin[bas:son]
        ham = _rakam(parca)
        harfli = parca[0].isalpha()
        if not harfli and _rakam_k._kurumsal_850(ham):
            continue
        gruplu = not harfli and len(ham) != len(parca)
        baglam = _baglam_turu(s, bas, son)
        if baglam == "YOK" or _BIRIM.match(s, son):
            continue
        onek = re.search(r"(?<![^\W_])([A-Z]{2,4})[ -]$", metin[max(0, bas - 6):bas]) if not harfli else None
        if onek and (sade(onek.group(1)) in _ONEK_DEGIL or baglam not in (None, "SAYAC")):
            onek = None
        if baglam in ("TESISAT", "SOZLESME", "SAYAC"):
            ekle(bas - len(onek.group()) if onek else bas, son, baglam, 2)
        elif onek and not gruplu and len(ham) >= 6:
            ekle(bas - len(onek.group()), son, "SAYAC", 4)  # "BYL 40917263": harf önekli seri no
        elif gruplu and baglam is None and len(ham) == 11 and ham[0] != "0":
            ekle(bas, son, "TCKN", 5)  # sağlaması tutmayan gruplu 11 hane: yazım hatalı TCKN olabilir
        elif gruplu or baglam in ("TEL", "TCKN", "VKN"):
            continue  # gruplu numara yalnız bağlamla alınır; diğer türler yukarıda işlendi
        elif harfli:
            onek = sade(parca.rstrip("0123456789- "))
            if len(ham) >= 7 and onek not in {"tr", "no", "tl", "nolu", "tel", "tc", "fider", "trafo"}:
                ekle(bas, son, "SAYAC", 4)
        elif 8 <= len(ham) <= 12:
            ekle(bas, son, "TESISAT", 5)  # bağlamsız uzun numara: kapalı tarafa düş

    b.extend(_adres_birlesik(metin, s))
    b.extend(_adlar(metin, s))
    return b


def _adres_birlesik(metin: str, s: str) -> list[Bulgu]:
    """Eski anahtar-kümesi tanıyıcı ile yapısal ayrıştırıcının birleşimi (kapalı tarafa düş)."""
    araliklar = [(x.bas, x.son) for x in _adresler(metin, s)] + _adres.adresler(metin, s, _geri_tara)
    araliklar.sort()
    birlesik: list[list[int]] = []
    for bas, son in araliklar:
        if birlesik and bas <= birlesik[-1][1]:
            birlesik[-1][1] = max(birlesik[-1][1], son)
        else:
            birlesik.append([bas, son])
    # donuk-v5: iki adres parçası arasında yalnız büyük harfli sözcük/sayı varsa ("…Kampüsü, Yurt Binası C,
    # Yenimahalle / Ankara") tek adrestir; alan etiketi (":") ya da küçük harfli sözcük köprüyü keser
    kopru: list[list[int]] = []
    for a in birlesik:
        if kopru:
            g = metin[kopru[-1][1]:a[0]]
            ara_sozcuk = re.findall(r"[^\W_]+", g)
            if (len(g) <= 45 and not re.search(r"[:;!?]", g) and ara_sozcuk
                    and all(w[0].isupper() or w[0].isdigit() for w in ara_sozcuk)):
                kopru[-1][1] = a[1]
                continue
        kopru.append(a)
    for a in kopru:  # il adından sonra gelen posta kodu adresin parçasıdır
        pk = re.match(r"[ ,\-]{0,3}\d{5}(?!\d)", metin[a[1]:a[1] + 9])
        son_sozcuk = re.search(r"([^\W\d_]+)\W*$", s[a[0]:a[1]])
        if pk and son_sozcuk and (son_sozcuk.group(1) in ILLER or son_sozcuk.group(1) == "merkez"):
            a[1] += pk.end()
    return [Bulgu(bas, son, "ADRES", metin[bas:son], 4) for bas, son in kopru]


_SAYISAL = {"TCKN", "VKN", "IBAN", "TEL", "TESISAT", "SOZLESME", "SAYAC", "KART", "PLAKA"}
_ONEK = re.compile(r"(?<![^\W_])([A-ZÇĞİÖŞÜ]{2,4})([ -]?)$")


def _zincirle(metin: str, secilen: list[Bulgu]) -> list[Bulgu]:
    """Biçimden bağımsız rakam zinciri katmanı: tanınmamış ya da yarım tanınmış ≥7 rakamlı zinciri
    maskele (kapalı tarafa düş). Zararsız bağlamlı ("fatura no …") zincir açık kalır."""
    s = sade(metin)
    for z in _rakam_k.zincirler(metin):
        ortak = [k for k in secilen if not (k.son <= z.bas or k.bas >= z.son)]
        if any(k.bas <= z.bas and z.son <= k.son for k in ortak):
            continue  # zaten tamamen maskeli
        if any(k.tur not in _SAYISAL for k in ortak):
            continue  # ad/adres/e-posta ile çakışıyor: dokunma
        baglam = _baglam_turu(s, z.bas, z.son)
        if baglam == "YOK" and not ortak:
            continue
        bas = min([z.bas] + [k.bas for k in ortak])
        son = max([z.son] + [k.son for k in ortak])
        tur = ortak[0].tur if ortak else _rakam_k.zincir_turu(z.rakamlar, baglam)
        onek = _ONEK.search(metin[max(0, bas - 6):bas])
        if onek and sade(onek.group(1)) not in _ONEK_DEGIL and (not z.sozlu or not onek.group(2)):
            bas -= len(onek.group())  # "BYL-47861723": üretici önekli seri no
            if not ortak and baglam is None:
                tur = "SAYAC"
        secilen = [k for k in secilen if k not in ortak and (k.son <= bas or k.bas >= son)]
        secilen.append(Bulgu(bas, son, tur, metin[bas:son], 3))
    return secilen


def tani(metin: str) -> list[Bulgu]:
    """Metindeki kişisel verileri bul. Çakışmada öncelik, sonra uzunluk kazanır."""
    adaylar = sorted(_aday_bulgular(metin), key=lambda x: (x.oncelik, -(x.son - x.bas), x.bas))
    secilen: list[Bulgu] = []
    for a in adaylar:
        if a.son <= a.bas:
            continue
        if all(a.son <= k.bas or a.bas >= k.son for k in secilen):
            secilen.append(a)
        elif a.tur in ("AD", "ADRES"):
            # donuk-v5 (kapalı tarafa düş): çakışmada kaybeden ad/adres adayının açıkta kalan parçası da
            # maskelenir ("Elif [Yücel …]": adres "Yücel"i aldıysa "Elif" açıkta kalmasın)
            parcalar = [(a.bas, a.son)]
            for k in secilen:
                parcalar = [(b, s_) for pb, ps in parcalar
                            for b, s_ in ((pb, min(ps, k.bas)), (max(pb, k.son), ps)) if s_ > b]
            for pb, ps in parcalar:
                while pb < ps and not metin[pb].isalnum():
                    pb += 1
                while ps > pb and not metin[ps - 1].isalnum():
                    ps -= 1
                if re.search(r"[^\W\d_]{2}", metin[pb:ps]):
                    secilen.append(Bulgu(pb, ps, a.tur, metin[pb:ps], a.oncelik))
    secilen = _zincirle(metin, secilen)
    return sorted(secilen, key=lambda x: x.bas)
