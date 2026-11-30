from perde import Gecit, ac, maskele

METIN = ("Abone Ahmet Yılmaz (tel 0532 123 45 67) 4001234567 nolu tesisat için aradı. "
         "Ahmet Yılmaz geri aranacak: 0532 123 45 67")


def test_maskele_ve_ac_gidis_donus():
    m = maskele(METIN)
    assert "Ahmet" not in m.metin and "0532" not in m.metin and "4001234567" not in m.metin
    assert ac(m.metin, m.sozluk) == METIN


def test_ayni_deger_ayni_yer_tutucu():
    m = maskele(METIN)
    assert m.metin.count("[AD_1]") == 2 and m.metin.count("[TEL_1]") == 2
    assert "[AD_2]" not in m.metin


def test_ayni_numaranin_farkli_yazimi_ayni_yer_tutucu():
    m = maskele("tel 0532 123 45 67, tekrar: 0532-123-45-67")
    assert m.metin == "tel [TEL_1], tekrar: [TEL_1]"


def test_ac_bozuk_bicimi_tolere_eder():
    sozluk = {"[AD_1]": "Ayşe Kara", "[TEL_1]": "0532 123 45 67"}
    assert ac("Sayın [ad_1], sizi [ TEL 1 ] numarasından arayacağız. [AD_9]", sozluk) == (
        "Sayın Ayşe Kara, sizi 0532 123 45 67 numarasından arayacağız. [AD_9]"
    )


def test_gecit_dis_modele_yalniz_maskeli_metin_gider():
    giden = []

    def model(istem):
        giden.append(istem)
        return "Sayın [AD_1], [TESISAT_1] için kayıt açıldı."

    y = Gecit(model).sor(METIN)
    assert y.rota == "dis"
    assert all(g not in giden[0] for g in ("Ahmet", "Yılmaz", "0532", "4001234567"))
    assert y.metin == "Sayın Ahmet Yılmaz, 4001234567 için kayıt açıldı."
    assert y.turler == {"AD": 2, "TEL": 2, "TESISAT": 1}


def test_kritik_veri_yerel_modele_gider():
    dis, yerel = [], []
    g = Gecit(lambda i: dis.append(i) or "dis", lambda i: yerel.append(i) or "yerel")
    y = g.sor("TC 10000000146 için borç sorgula")
    assert (y.rota, y.metin) == ("yerel", "yerel")
    assert dis == [] and "10000000146" in yerel[0]

    y = g.sor("tesisat no 4001234567 için borç sorgula")
    assert y.rota == "dis" and "4001234567" not in dis[0]


def test_yerel_model_yoksa_kritik_veri_maskelenip_disa_gider():
    giden = []
    y = Gecit(lambda i: giden.append(i) or "tamam").sor("TC 10000000146 borç")
    assert y.rota == "dis" and "10000000146" not in giden[0]


def test_kisisel_veri_yoksa_metin_degismez():
    giden = []
    metin = "Planlı kesinti 30.11.2026 09:00-13:00 arası, 120 abone etkilenecek."
    Gecit(lambda i: giden.append(i) or "ok").sor(metin)
    assert giden == [metin]
