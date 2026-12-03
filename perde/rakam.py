"""Biçimden bağımsız rakam zinciri katmanı (donuk-v4).

Kök neden (kör set 1-3): tanıyıcılar değerin yazım biçimini (3-3-2-2 telefon, 4-4-4-4 kart, bitişik
11 hane) tek tek sayıyordu; her yeni sette yeni bir biçim (noktalı gruplama, 4-4-3, sözle söylenen
rakam) çıktı ve biçime uymayan değer hiçbir kurala takılmadan açıkta kaldı.

Bu katman tersini yapar: ayraçlarla (boşluk, nokta, tire, parantez) bağlı ya da sözle söylenmiş
rakamları biçimine bakmadan tek zincir sayar. Toplam ≥7 rakamlı zincir, açıkça zararsız değilse
(tarih, saat, tutar, birim, "fatura no" gibi zararsız bağlam, kurumsal kısa hat) maskelenir. Tür
yalnız raporlama içindir; maskeleme kararı türe bağlı değildir.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .metin import sade

ESIK = 7

_GRUP = r"(?:\(\+?\d+\)|\+?\d+)"  # parantez yalnız dengeli: "0(559)", "(0532)"
_ZINCIR = re.compile(rf"(?<![\w,]){_GRUP}(?:[ .\-]?{_GRUP})*")

# zararsız sayısal kalıplar: zincir aranmadan önce körleştirilir (bir rakam zincirinin içinde değillerse)
_ZARARSIZ = [
    re.compile(r"(?<!\d\.)(?<!\d)\d{1,2}[./-]\d{1,2}[./-]\d{4}(?!\d)"),  # tarih
    re.compile(r"(?<!\d\.)(?<!\d)\d{1,2}[./-]\d{1,2}[./-]\d{2}(?![.\-]?\d)"),
    re.compile(r"(?<![\d][.\-])(?<!\d)\d{4}[./-]\d{1,2}[./-]\d{1,2}(?![.\-]?\d)"),
    re.compile(r"(?<![\d][.\- ])(?<!\d)\d{1,2}:\d{2}(?::\d{2})?(?!\d)"),  # saat
    re.compile(r"(?<!\d)\d{1,3}(?:\.\d{3})+,\d{1,2}(?!\d)"),  # 12.345.678,90
    re.compile(r"(?<!\d)\d+,\d+(?!\d)"),  # ondalık
    re.compile(r"(?<!\d)\d{1,2}[.:]\d{2}\s*-\s*\d{1,2}[.:]\d{2}(?!\d)"),  # 09.00-13.00
]

_BIRIM = re.compile(
    r"\s*(?:kwh|kw\b|mwh|kva|kvar|tl\b|try\b|₺|lira|kurus|volt|amper|gun\b|ay\b|yil\b|adet|metre|%"
    r"|taksit|saat\b|dakika|dk\b|kilovat\w*)"
)

_SOZ_RAKAM = {
    "sifir": "0", "bir": "1", "iki": "2", "uc": "3", "dort": "4",
    "bes": "5", "alti": "6", "yedi": "7", "sekiz": "8", "dokuz": "9",
}
_SOZ_ONLUK = {
    "on": "1", "yirmi": "2", "otuz": "3", "kirk": "4", "elli": "5",
    "altmis": "6", "yetmis": "7", "seksen": "8", "doksan": "9",
}
_SOZ_KELIME = re.compile(
    r"\b(?:" + "|".join(sorted({*_SOZ_RAKAM, *_SOZ_ONLUK, "yuz"}, key=len, reverse=True)) + r"|\d+)\b"
)
# donuk-v5: üretici önekine bitişik rakam ("MKS7 7 8…", "MKSbir sekiz…"): önek zincir aranırken boşluk sayılır
_BITISIK_ONEK = re.compile(
    r"(?<![^\W\d_])[A-ZÇĞİÖŞÜ]{2,4}(?=\d|(?:sıfır|bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz)\b)")
# donuk-v5: virgülle gruplanmış numara ("757, 193, 629, 03")
_VIRGULLU = re.compile(r"(?<![\d,.])\d{2,4}(?:(?:,[ ]?|[ ])\d{2,4}){2,6}(?![\d]|,\d)")


@dataclass(frozen=True)
class Zincir:
    bas: int
    son: int
    rakamlar: str
    sozlu: bool = False


def _korlestir(s: str) -> str:
    """Zararsız kalıpları aynı uzunlukta 'x' ile ört (dizinler korunur)."""
    for kalip in _ZARARSIZ:
        s = kalip.sub(lambda e: "x" * len(e.group()), s)
    return s


def zincirler(metin: str) -> list[Zincir]:
    """Metindeki ≥ESIK rakamlı zincirler (yazılı ve sözlü)."""
    s = sade(metin)
    for e in _BITISIK_ONEK.finditer(metin):
        s = s[:e.start()] + " " * (e.end() - e.start()) + s[e.end():]
    k = _korlestir(s)
    sonuc: list[Zincir] = []
    for e in _ZINCIR.finditer(k):
        bas, son = e.start(), e.end()
        parca = k[bas:son]
        # baştaki/sondaki eşleşmeyen parantez ve ayraç dışarıda
        while parca and parca[-1] in " .-(" or (parca.endswith(")") and parca.count("(") < parca.count(")")):
            parca, son = parca[:-1], son - 1
        while parca and parca[0] in " .-)" or (parca.startswith("(") and parca.count("(") > parca.count(")")):
            parca, bas = parca[1:], bas + 1
        rakam = "".join(c for c in parca if c.isdigit())
        if len(rakam) < ESIK:
            continue
        # ardından birim ya da ondalık gelirse son grup ölçü/tutardır: yalnız onu bırak
        while re.match(r",\d", k[son:son + 2]) or _BIRIM.match(s, son):
            kes = max(parca.rfind(" "), parca.rfind("."), parca.rfind("-"))
            if kes <= 0:
                parca = ""
                break
            parca, son = parca[:kes], bas + kes
        rakam = "".join(c for c in parca if c.isdigit())
        if len(rakam) < ESIK:
            continue
        gruplar = re.findall(r"\d+", parca)
        if len(gruplar) == 2 and re.fullmatch(r"(?:19|20)\d\d", gruplar[0]):
            continue  # "2024-8812", "2024 1532 E.": yıl önekli dosya/kayıt numarası
        if len(rakam) == 7 and rakam.startswith("444"):
            continue  # kurumsal kısa hat (444 x xxx)
        if _kurumsal_850(rakam):
            continue
        sonuc.append(Zincir(bas, son, rakam))
    for e in _VIRGULLU.finditer(k):
        if "," not in e.group() or any(z.bas <= e.start() < z.son for z in sonuc):
            continue
        rakam = "".join(c for c in e.group() if c.isdigit())
        gruplar = re.findall(r"\d+", e.group())
        if not 9 <= len(rakam) <= 14 or _BIRIM.match(s, e.end()):
            continue
        if all(re.fullmatch(r"(?:19|20)\d\d", g) for g in gruplar):
            continue  # yıl listesi
        sonuc.append(Zincir(e.start(), e.end(), rakam))
    sonuc.extend(_sozlu(s))
    return sonuc


def _kurumsal_850(rakam: str) -> bool:
    """0850 hatları yalnız kurumlara verilir; kişisel değildir."""
    return any(rakam.startswith(o) and len(rakam) == n for o, n in (("0850", 11), ("850", 10), ("90850", 12)))


def _sozlu(s: str) -> list[Zincir]:
    """'sıfır beş dört iki …' gibi sözle söylenen numaralar (konuşma dökümü).

    donuk-v5: bileşik sayılar ("beş yüz elli dört" = 554, "on dokuz" = 19). Birlik, ardından "yüz"
    geliyorsa yüzler basamağıdır ve önceki gruba bağlanmaz ("beş yüz kırk beş yüz yirmi" = 540 520).
    """
    sonuc = []
    kelimeler = list(_SOZ_KELIME.finditer(s))
    w_ = [e.group() for e in kelimeler]

    def bagli(a: int, b: int) -> bool:  # a ve b kelimeleri arasında yalnız ayraç var
        return b < len(kelimeler) and bool(
            re.fullmatch(r"[\s,\-]{1,3}", s[kelimeler[a].end():kelimeler[b].start()]))

    def yuz_once(j: int) -> bool:  # j. kelime bir birlik ve ardından "yüz" geliyor
        return j + 1 < len(w_) and w_[j] in _SOZ_RAKAM and w_[j + 1] == "yuz" and bagli(j, j + 1)

    def birlik_al(j: int) -> bool:
        return j < len(w_) and bagli(j - 1, j) and w_[j] in _SOZ_RAKAM and w_[j] != "sifir" and not yuz_once(j)

    kosular: list[tuple[int, int, str, int]] = []  # (baş, son, rakamlar, sözlü kelime adedi)
    i = 0
    while i < len(kelimeler):
        j = i
        rakam = ""
        sozlu_adet = 0
        while j < len(kelimeler):
            if j > i and not bagli(j - 1, j):
                break
            w = w_[j]
            if w.isdigit():
                rakam += w
                j += 1
                continue
            bas_j = j
            if w == "yuz" or yuz_once(j):
                yuzler = "1" if w == "yuz" else _SOZ_RAKAM[w]
                j += 1 if w == "yuz" else 2
                onlar = birler = "0"
                if j < len(w_) and bagli(j - 1, j) and w_[j] in _SOZ_ONLUK:
                    onlar = _SOZ_ONLUK[w_[j]]
                    j += 1
                if birlik_al(j):
                    birler = _SOZ_RAKAM[w_[j]]
                    j += 1
                rakam += yuzler + onlar + birler
            elif w in _SOZ_RAKAM:
                rakam += _SOZ_RAKAM[w]
                j += 1
            else:  # onluk: ardından birlik gelirse birleşir ("elli üç" = 53)
                j += 1
                if birlik_al(j):
                    rakam += _SOZ_ONLUK[w] + _SOZ_RAKAM[w_[j]]
                    j += 1
                else:
                    rakam += _SOZ_ONLUK[w] + "0"
            sozlu_adet += j - bas_j
        kosular.append((kelimeler[i].start(), kelimeler[j - 1].end(), rakam, sozlu_adet))
        i = j
    # dolgu sözcüğü ya da duraksamayla bölünen numara ("sıfır beş otuz iki ee dört yüz…"): yakın koşular
    # birleşir. Araya birim ("lira", "gün") ya da "bin" giriyorsa bunlar ayrı tutarlardır, birleşmez.
    birlesik: list[tuple[int, int, str, int]] = []
    for k in kosular:
        if birlesik:
            o = birlesik[-1]
            ara = s[o[1]:k[0]]
            if (o[3] > 0 and k[3] > 0 and len(ara) <= 16 and len(ara.split()) <= 2
                    and not re.search(r"\bbin\b|[!?;:]", ara) and not _BIRIM.match(s, o[1])):
                birlesik[-1] = (o[0], k[1], o[2] + k[2], o[3] + k[3])
                continue
        birlesik.append(k)
    for bas, son, rakam, adet in birlesik:
        if adet >= 4 and len(rakam) >= ESIK:
            sonuc.append(Zincir(bas, son, rakam, True))
    return sonuc


def zincir_turu(rakam: str, baglam: str | None) -> str:
    """Yalnız raporlama için tür tahmini; maskeleme kararını etkilemez."""
    if baglam in ("TESISAT", "SOZLESME", "SAYAC", "TCKN", "VKN", "TEL"):
        return baglam
    n = len(rakam)
    if (n == 10 and rakam[0] == "5") or (n == 11 and rakam[:2] == "05") \
            or (n == 12 and rakam[:3] == "905") or (n == 13 and rakam[:5] == "00905"):
        return "TEL"
    if (n == 11 and rakam[0] == "0") or (n == 12 and rakam[:2] == "90") or (n == 13 and rakam[:4] == "0090"):
        return "TEL"
    if n == 10 and rakam[0] in "234":
        return "TEL"
    if n == 11:
        return "TCKN"
    if 15 <= n <= 19:
        return "KART"
    return "TESISAT"
