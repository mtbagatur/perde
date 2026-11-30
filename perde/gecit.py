"""Maskele → model → aç. Hibrit: kritik veri varsa istem yerel modele, yoksa maskeli olarak dış modele gider."""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass, field

from .metin import sade
from .tanima import TURLER, Bulgu, tani

KRITIK_TURLER = frozenset({"TCKN", "IBAN", "KART"})
_YER_TUTUCU = re.compile(r"\[\s*(" + "|".join(TURLER) + r")[_ ]?(\d+)\s*\]", re.I)
_SAYISAL = {"TCKN", "VKN", "IBAN", "TEL", "KART", "TESISAT", "SOZLESME", "SAYAC", "PLAKA"}


def _anahtar(b: Bulgu) -> str:
    if b.tur in _SAYISAL:
        return "".join(c for c in sade(b.metin) if c.isalnum())
    return " ".join(sade(b.metin).split())


@dataclass
class Maskeli:
    metin: str
    sozluk: dict[str, str] = field(default_factory=dict)  # "[AD_1]" -> özgün değer
    bulgular: list[Bulgu] = field(default_factory=list)


def maskele(metin: str, onceki: Maskeli | None = None) -> Maskeli:
    """Kişisel verileri [TUR_n] yer tutucularıyla değiştir. Aynı değer aynı yer tutucuyu alır."""
    sozluk = dict(onceki.sozluk) if onceki else {}
    ters = {(k.strip("[]").rsplit("_", 1)[0], _deger_anahtari(k, v)): k for k, v in sozluk.items()}
    sayac: dict[str, int] = {}
    for k in sozluk:
        tur, n = k.strip("[]").rsplit("_", 1)
        sayac[tur] = max(sayac.get(tur, 0), int(n))

    bulgular = tani(metin)
    parcalar, konum = [], 0
    for b in bulgular:
        kimlik = (b.tur, _anahtar(b))
        if kimlik not in ters:
            sayac[b.tur] = sayac.get(b.tur, 0) + 1
            ters[kimlik] = f"[{b.tur}_{sayac[b.tur]}]"
            sozluk[ters[kimlik]] = b.metin
        parcalar += [metin[konum:b.bas], ters[kimlik]]
        konum = b.son
    parcalar.append(metin[konum:])
    return Maskeli("".join(parcalar), sozluk, bulgular)


def _deger_anahtari(yer_tutucu: str, deger: str) -> str:
    tur = yer_tutucu.strip("[]").rsplit("_", 1)[0]
    return _anahtar(Bulgu(0, len(deger), tur, deger))


def ac(metin: str, sozluk: dict[str, str]) -> str:
    """Yer tutucuları özgün değerlerle geri koy. Model biçimi bozsa da ([ad 1], [ AD_1 ]) tanır."""

    def geri(e: re.Match) -> str:
        return sozluk.get(f"[{e.group(1).upper()}_{int(e.group(2))}]", e.group(0))

    return _YER_TUTUCU.sub(geri, metin)


@dataclass
class Yanit:
    metin: str            # kullanıcıya dönen, açılmış yanıt
    rota: str             # "dis" | "yerel"
    giden_istem: str      # modele gerçekten giden metin
    ham_yanit: str        # modelden gelen, açılmamış yanıt
    bulgu_sayisi: int
    turler: dict[str, int]


class Gecit:
    """Model çağrılarının önüne konan geçit.

    dis_model:   maskeli istemi alan çağrılabilir (bulut LLM).
    yerel_model: verilirse, kritik tür (TCKN/IBAN/KART) içeren istemler maskesiz buraya gider.
    """

    def __init__(
        self,
        dis_model: Callable[[str], str],
        yerel_model: Callable[[str], str] | None = None,
        kritik_turler: frozenset[str] = KRITIK_TURLER,
    ) -> None:
        self.dis_model = dis_model
        self.yerel_model = yerel_model
        self.kritik_turler = kritik_turler

    def sor(self, istem: str) -> Yanit:
        m = maskele(istem)
        turler: dict[str, int] = {}
        for b in m.bulgular:
            turler[b.tur] = turler.get(b.tur, 0) + 1

        if self.yerel_model is not None and self.kritik_turler & turler.keys():
            ham = self.yerel_model(istem)
            return Yanit(ham, "yerel", istem, ham, len(m.bulgular), turler)

        # çıkış denetimi: maskeli metinde tanıyıcının hâlâ bulduğu bir şey kalmışsa bir tur daha
        for _ in range(2):
            ikinci = maskele(m.metin, m)
            if not ikinci.bulgular:
                break
            m = Maskeli(ikinci.metin, ikinci.sozluk, m.bulgular + ikinci.bulgular)
        ham = self.dis_model(m.metin)
        return Yanit(ac(ham, m.sozluk), "dis", m.metin, ham, len(m.bulgular), turler)
