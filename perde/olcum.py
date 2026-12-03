"""Etiketli set üzerinde ölçüm: tür bazında yakalama, yanlış alarm, toplam sızıntı.

Set biçimi (jsonl): {"id", "kanal", "text"}; text içinde <AD>..</AD> gibi satır içi etiketler.

Tanımlar
- tam yakalama : varlığın boşluk dışı bütün karakterleri herhangi bir türde maskelendi.
- kısmi        : bir kısmı maskelendi, bir kısmı açıkta kaldı. Sızıntı sayılır.
- kaçan        : hiç maskelenmedi. Sızıntı sayılır.
- tür doğru    : tam yakalandı ve en çok örten tahmin aynı türde.
- yanlış alarm : hiçbir etiketli varlığa değmeyen tahmin.
- sızıntı oranı: (kısmi + kaçan) / toplam varlık. Karakter sızıntısı ayrıca verilir.
- değer sızıntısı: etiket gürültüsünden bağımsız ikinci ölçü. Sayısal türde açıkta en az bir rakam;
                 metin türünde (AD, ADRES, EPOSTA) kesme işaretinden sonraki ek hariç açıkta ≥2 harflik
                 ardışık parça. Etiketin kapsadığı bağlam kelimesi ("dahili", "No:") tek başına sızıntı sayılmaz.
- fazla maske  : etiketsiz (kişisel olmayan) karakterlerin maskelenen payı. Sınır taşmasını da sayar.

Kullanım:
  python -m perde.olcum data/set.jsonl                 # Perde'yi ölç
  python -m perde.olcum data/set.jsonl --duz d.jsonl   # etiketsiz metinleri yaz (başka araçlar için)
  python -m perde.olcum data/set.jsonl --tahmin t.jsonl  # başka aracın tahminlerini ölç
     tahmin satırı: {"id": "...", "bulgular": [[bas, son, "TUR"], ...]} (dizinler etiketsiz metne göre)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

from .tanima import TURLER, tani

_METIN_TURLERI = {"AD", "ADRES", "EPOSTA"}


def deger_sizdi(deger: str, acik: list[bool], tur: str) -> bool:
    """acik[i]: deger[i] maskesiz mi. Bkz. modül başı 'değer sızıntısı'."""
    if tur not in _METIN_TURLERI:
        return any(a and c.isdigit() for c, a in zip(deger, acik))
    kesme = next((i for i, c in enumerate(deger) if c in "'’"), len(deger))
    seri = 0
    for i, (c, a) in enumerate(zip(deger, acik)):
        if i >= kesme:
            break
        seri = seri + 1 if a and c.isalpha() else 0
        if seri >= 2:
            return True
    return False


_ETIKET = re.compile(r"<(/?)(" + "|".join(TURLER) + r")>")


def ayikla(etiketli: str) -> tuple[str, list[tuple[int, int, str]]]:
    """Etiketli metni düz metne ve (bas, son, tur) listesine çevir."""
    duz: list[str] = []
    varliklar: list[tuple[int, int, str]] = []
    konum = uzunluk = 0
    acik: tuple[str, int] | None = None
    for e in _ETIKET.finditer(etiketli):
        parca = etiketli[konum:e.start()]
        duz.append(parca)
        uzunluk += len(parca)
        konum = e.end()
        kapanis, tur = e.group(1) == "/", e.group(2)
        if not kapanis:
            if acik:
                raise ValueError(f"iç içe etiket: {tur} / {acik[0]}")
            acik = (tur, uzunluk)
        else:
            if not acik or acik[0] != tur:
                raise ValueError(f"eşleşmeyen kapanış: {tur}")
            varliklar.append((acik[1], uzunluk, tur))
            acik = None
    if acik:
        raise ValueError(f"kapanmamış etiket: {acik[0]}")
    duz.append(etiketli[konum:])
    return "".join(duz), varliklar


def yukle(yol: str | Path) -> list[dict]:
    satirlar = []
    for satir in Path(yol).read_text(encoding="utf-8").splitlines():
        if satir.strip():
            k = json.loads(satir)
            k["duz"], k["varliklar"] = ayikla(k["text"])
            satirlar.append(k)
    return satirlar


def olc(kayitlar: list[dict], tahminler: dict[str, list[tuple[int, int, str]]]) -> dict:
    tur_say = {t: defaultdict(int) for t in TURLER}
    alarm = defaultdict(int)
    tahmin_say = defaultdict(int)
    kar_toplam = kar_acik = 0
    temiz_toplam = temiz_maskeli = 0
    kacanlar = []
    deger_sizan = 0

    for k in kayitlar:
        duz, tah = k["duz"], tahminler.get(k["id"], [])
        ortu: list[str | None] = [None] * len(duz)
        for bas, son, tur in tah:
            for i in range(max(0, bas), min(len(duz), son)):
                ortu[i] = tur
        dokunulan = [False] * len(tah)
        etiketli = [False] * len(duz)
        for bas, son, _ in k["varliklar"]:
            for i in range(bas, son):
                etiketli[i] = True
        for i, c in enumerate(duz):
            if not etiketli[i] and not c.isspace():
                temiz_toplam += 1
                temiz_maskeli += ortu[i] is not None

        for bas, son, tur in k["varliklar"]:
            dolu = [i for i in range(bas, son) if not duz[i].isspace()]
            ortulu = [i for i in dolu if ortu[i] is not None]
            kar_toplam += len(dolu)
            kar_acik += len(dolu) - len(ortulu)
            for n, (tb, ts, _) in enumerate(tah):
                if tb < son and ts > bas:
                    dokunulan[n] = True
            s = tur_say[tur]
            s["toplam"] += 1
            if deger_sizdi(duz[bas:son], [ortu[i] is None for i in range(bas, son)], tur):
                s["deger_sizan"] += 1
                deger_sizan += 1
            if len(ortulu) == len(dolu):
                s["tam"] += 1
                turler = [ortu[i] for i in ortulu]
                if max(set(turler), key=turler.count) == tur:
                    s["tur_dogru"] += 1
            else:
                s["kismi" if ortulu else "kacan"] += 1
                kacanlar.append({
                    "id": k["id"], "tur": tur, "durum": "kismi" if ortulu else "kacan",
                    "deger": duz[bas:son],
                    "acikta": "".join(duz[i] if ortu[i] is None else "█" for i in range(bas, son)),
                })

        for n, (tb, ts, tt) in enumerate(tah):
            tahmin_say[tt] += 1
            if not dokunulan[n]:
                alarm[tt] += 1

    toplam = sum(s["toplam"] for s in tur_say.values())
    tam = sum(s["tam"] for s in tur_say.values())
    tahmin_toplam = sum(tahmin_say.values())
    alarm_toplam = sum(alarm.values())
    return {
        "metin_sayisi": len(kayitlar),
        "varlik_sayisi": toplam,
        "tam_yakalama": tam,
        "sizinti_orani": (toplam - tam) / toplam if toplam else 0.0,
        "deger_sizintisi": deger_sizan / toplam if toplam else 0.0,
        "karakter_sizintisi": kar_acik / kar_toplam if kar_toplam else 0.0,
        "fazla_maske_orani": temiz_maskeli / temiz_toplam if temiz_toplam else 0.0,
        "tahmin_sayisi": tahmin_toplam,
        "yanlis_alarm": alarm_toplam,
        "yanlis_alarm_orani": alarm_toplam / tahmin_toplam if tahmin_toplam else 0.0,
        "turler": {
            t: {
                "toplam": s["toplam"], "tam": s["tam"], "kismi": s["kismi"], "kacan": s["kacan"],
                "tur_dogru": s["tur_dogru"], "deger_sizan": s["deger_sizan"],
                "yakalama": s["tam"] / s["toplam"] if s["toplam"] else None,
                "tahmin": tahmin_say[t], "yanlis_alarm": alarm[t],
            }
            for t, s in tur_say.items()
        },
        "kacanlar": kacanlar,
    }


def tablo(sonuc: dict) -> str:
    satirlar = [
        "| Tür | Varlık | Tam | Kısmi | Kaçan | Yakalama | Değer sızan | Tür doğru | Tahmin | Yanlış alarm |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for t, s in sonuc["turler"].items():
        if not s["toplam"] and not s["tahmin"]:
            continue
        oran = f"%{100 * s['yakalama']:.1f}" if s["yakalama"] is not None else "-"
        satirlar.append(
            f"| {t} | {s['toplam']} | {s['tam']} | {s['kismi']} | {s['kacan']} | {oran} "
            f"| {s['deger_sizan']} | {s['tur_dogru']} | {s['tahmin']} | {s['yanlis_alarm']} |"
        )
    satirlar.append(
        f"\nToplam: {sonuc['varlik_sayisi']} varlık, {sonuc['tam_yakalama']} tam yakalama. "
        f"Sızıntı oranı %{100 * sonuc['sizinti_orani']:.1f} (varlık), "
        f"%{100 * sonuc['karakter_sizintisi']:.1f} (karakter), "
        f"%{100 * sonuc['deger_sizintisi']:.1f} (değer). "
        f"Yanlış alarm {sonuc['yanlis_alarm']}/{sonuc['tahmin_sayisi']} tahmin "
        f"(%{100 * sonuc['yanlis_alarm_orani']:.1f}). "
        f"Fazla maske: kişisel olmayan karakterlerin %{100 * sonuc['fazla_maske_orani']:.1f}'i."
    )
    return "\n".join(satirlar)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("set")
    p.add_argument("--duz", help="etiketsiz metinleri bu dosyaya yaz ve çık")
    p.add_argument("--tahmin", help="Perde yerine bu tahmin dosyasını ölç")
    p.add_argument("--json", help="tam sonucu bu dosyaya yaz")
    a = p.parse_args(argv)

    kayitlar = yukle(a.set)
    if a.duz:
        with open(a.duz, "w", encoding="utf-8") as f:
            for k in kayitlar:
                f.write(json.dumps({"id": k["id"], "text": k["duz"]}, ensure_ascii=False) + "\n")
        return 0
    if a.tahmin:
        tahminler = {}
        for satir in Path(a.tahmin).read_text(encoding="utf-8").splitlines():
            if satir.strip():
                t = json.loads(satir)
                tahminler[t["id"]] = [tuple(b) for b in t["bulgular"]]
    else:
        tahminler = {k["id"]: [(b.bas, b.son, b.tur) for b in tani(k["duz"])] for k in kayitlar}

    sonuc = olc(kayitlar, tahminler)
    print(tablo(sonuc))
    if a.json:
        Path(a.json).write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
