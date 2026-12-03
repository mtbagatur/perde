from pathlib import Path

import pytest

from perde.olcum import ayikla, olc, yukle
from perde.tanima import tani

GELISTIRME = Path(__file__).parent.parent / "data" / "gelistirme.jsonl"


def test_ayikla():
    duz, v = ayikla("Abone <AD>Ali Kaya</AD>, tel <TEL>0532 123 45 67</TEL>.")
    assert duz == "Abone Ali Kaya, tel 0532 123 45 67."
    assert [(duz[b:s], t) for b, s, t in v] == [("Ali Kaya", "AD"), ("0532 123 45 67", "TEL")]


@pytest.mark.parametrize("bozuk", ["<AD>Ali", "Ali</AD>", "<AD>Ali</TEL>", "<AD><TEL>1</TEL></AD>"])
def test_ayikla_bozuk_etiketi_reddeder(bozuk):
    with pytest.raises(ValueError):
        ayikla(bozuk)


def _kayit(etiketli):
    duz, v = ayikla(etiketli)
    return [{"id": "x", "duz": duz, "varliklar": v}]


def test_olc_tam_kismi_kacan_ve_yanlis_alarm():
    k = _kayit("<AD>Ali Kaya</AD> <TEL>0532 123 45 67</TEL> <TCKN>10000000146</TCKN> saat 14:30")
    duz = k[0]["duz"]
    tahmin = {"x": [
        (0, 8, "AD"),                                        # tam, tür doğru
        (9, 13, "TEL"),                                      # kısmi
        (duz.index("14:30"), duz.index("14:30") + 5, "TEL"),  # yanlış alarm
    ]}
    s = olc(k, tahmin)
    assert s["varlik_sayisi"] == 3 and s["tam_yakalama"] == 1
    assert s["turler"]["TEL"]["kismi"] == 1 and s["turler"]["TCKN"]["kacan"] == 1
    assert s["sizinti_orani"] == pytest.approx(2 / 3)
    assert s["yanlis_alarm"] == 1 and s["turler"]["TEL"]["yanlis_alarm"] == 1
    assert 0 < s["karakter_sizintisi"] < 1
    assert s["fazla_maske_orani"] == pytest.approx(5 / 9)  # "saat14:30" içinden "14:30"


def test_olc_yanlis_turle_maskeleme_sizinti_degil_ama_tur_yanlis():
    s = olc(_kayit("<VKN>1234567890</VKN>"), {"x": [(0, 10, "TESISAT")]})
    assert s["sizinti_orani"] == 0 and s["turler"]["VKN"]["tur_dogru"] == 0


def test_olc_hic_tahmin_yoksa_her_sey_sizar():
    s = olc(_kayit("<AD>Ali</AD>"), {})
    assert s["sizinti_orani"] == 1 and s["karakter_sizintisi"] == 1


def test_gelistirme_setinde_gerileme_yok():
    kayitlar = yukle(GELISTIRME)
    s = olc(kayitlar, {k["id"]: [(b.bas, b.son, b.tur) for b in tani(k["duz"])] for k in kayitlar})
    assert s["sizinti_orani"] <= 0.02
    assert s["yanlis_alarm"] <= 1


def test_deger_sizintisi_etiket_gurultusunu_saymaz():
    from perde.olcum import deger_sizdi
    d = "0216 331 04 77 dahili 12"
    acik = [i >= 14 for i in range(len(d))]  # yalnız "dahili 12" açık
    assert deger_sizdi(d, acik, "TEL")  # dahili no rakamı açık: sızdı
    d2 = "No: 4001234567"
    assert not deger_sizdi(d2, [i < 4 for i in range(len(d2))], "TESISAT")  # yalnız "No: " açık
    d3 = "Kaya'dan"
    assert not deger_sizdi(d3, [i >= 4 for i in range(len(d3))], "AD")  # yalnız ek açık
    d4 = "Ali Kaya"
    assert deger_sizdi(d4, [i >= 4 for i in range(len(d4))], "AD")  # soyad açık
    assert not deger_sizdi(d4, [i == 4 for i in range(len(d4))], "AD")  # tek harf açık


def test_olc_deger_sizintisi_alani():
    k = _kayit("tel <TEL>0532 123 45 67</TEL>")
    duz = k[0]["duz"]
    s = olc(k, {"x": [(duz.index("0532"), len(duz) - 2, "TEL")]})
    assert s["deger_sizintisi"] == 1.0 and s["turler"]["TEL"]["deger_sizan"] == 1
