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
    r"|taksit|saat\b|dakika|dk\b)"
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
    r"\b(?:" + "|".join(sorted({*_SOZ_RAKAM, *_SOZ_ONLUK}, key=len, reverse=True)) + r"|\d+)\b"
)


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
        sonuc.append(Zincir(bas, son, rakam))
    sonuc.extend(_sozlu(s))
    return sonuc


def _sozlu(s: str) -> list[Zincir]:
    """'sıfır beş dört iki …' gibi sözle söylenen numaralar (konuşma dökümü)."""
    sonuc = []
    kelimeler = list(_SOZ_KELIME.finditer(s))
    i = 0
    while i < len(kelimeler):
        j = i
        rakam = ""
        sozlu_adet = 0
        while j < len(kelimeler):
            if j > i and not re.fullmatch(r"[\s,\-]{1,3}", s[kelimeler[j - 1].end():kelimeler[j].start()]):
                break
            w = kelimeler[j].group()
            if w.isdigit():
                rakam += w
            elif w in _SOZ_RAKAM:
                rakam += _SOZ_RAKAM[w]
                sozlu_adet += 1
            else:  # onluk: ardından birlik gelirse birleşir ("elli üç" = 53)
                sonraki = kelimeler[j + 1].group() if j + 1 < len(kelimeler) else ""
                bitisik = j + 1 < len(kelimeler) and re.fullmatch(
                    r"\s{1,2}", s[kelimeler[j].end():kelimeler[j + 1].start()])
                if bitisik and sonraki in _SOZ_RAKAM and sonraki != "sifir":
                    rakam += _SOZ_ONLUK[w] + _SOZ_RAKAM[sonraki]
                    j += 1
                else:
                    rakam += _SOZ_ONLUK[w] + "0"
                sozlu_adet += 1
            j += 1
        if sozlu_adet >= 4 and len(rakam) >= ESIK:
            sonuc.append(Zincir(kelimeler[i].start(), kelimeler[j - 1].end(), rakam, True))
            i = j
        else:
            i += 1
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
