import pytest

from perde import tani
from perde.metin import sade


def bul(metin):
    return [(b.tur, b.metin) for b in tani(metin)]


def test_sade_uzunlugu_korur():
    for s in ["İSTANBUL Iğdır şŞçÇ", "Ayşe GÜLŞEN'in", ""]:
        assert len(sade(s)) == len(s)
    assert sade("İIıŞĞ") == "iiisg"


@pytest.mark.parametrize("metin, beklenen", [
    ("TC 10000000146 ile başvurdu", ("TCKN", "10000000146")),
    ("kimlik 100 000 001 46", ("TCKN", "100 000 001 46")),
    ("iade TR330006100519786457841326 hesabına", ("IBAN", "TR330006100519786457841326")),
    ("iban: tr33 0006 1005 1978 6457 8413 26", ("IBAN", "tr33 0006 1005 1978 6457 8413 26")),
    ("kart 4111 1111 1111 1111 reddedildi", ("KART", "4111 1111 1111 1111")),
    ("beni 0532 123 45 67 den arayın", ("TEL", "0532 123 45 67")),
    ("+90 505 123 45 67", ("TEL", "+90 505 123 45 67")),
    ("0555-123-45-67", ("TEL", "0555-123-45-67")),
    ("tel 05321234567", ("TEL", "05321234567")),
    ("sabit hat 0224 123 45 67", ("TEL", "0224 123 45 67")),
    ("yazın: ayse.k@ornek.com.tr", ("EPOSTA", "ayse.k@ornek.com.tr")),
    ("VKN 1234567890 olan firma", ("VKN", "1234567890")),
    ("araç 16 ABC 123 plakalı", ("PLAKA", "16 ABC 123")),
    ("plaka 21 dk 045", ("PLAKA", "21 dk 045")),
])
def test_bicimli_turler(metin, beklenen):
    assert beklenen in bul(metin)


@pytest.mark.parametrize("metin, beklenen", [
    ("tesisat no 4001234567 kesik", ("TESISAT", "4001234567")),
    ("Tesisat No: 4001 234 567", ("TESISAT", "4001 234 567")),
    ("4001234567 nolu yerde elektrik yok", ("TESISAT", "4001234567")),
    ("Kaçak tutanağı: 58737856 numaralı tesisatta müdahale", ("TESISAT", "58737856")),
    ("sözleşme hesap no 1000234567", ("SOZLESME", "1000234567")),
    ("1000234567 numaralı sözleşme hesabım", ("SOZLESME", "1000234567")),
    ("sayaç seri no AEL12345678", ("SAYAC", "AEL12345678")),
    ("Sayaç Seri No: LUN 20123456", ("SAYAC", "LUN 20123456")),
    ("sayacım 20123456 yanlış okundu", ("SAYAC", "20123456")),
    ("yeni sayaç MSY-20123456 takıldı", ("SAYAC", "MSY-20123456")),
])
def test_sebeke_numaralari(metin, beklenen):
    assert beklenen in bul(metin)


def test_baglamsiz_uzun_numara_kapali_tarafa_duser():
    assert bul("4912345678 icin ekip gelsin") == [("TESISAT", "4912345678")]


@pytest.mark.parametrize("metin", [
    "Başvuru no 2026118845 için bilgi",
    "çağrı no 77120045 kapatıldı",
    "fatura no 202611004512, dönem 2026/11",
    "Kasım faturası 1.872,45 TL, tüketim 412 kWh, son ödeme 05.12.2026",
    "tüketim 12345678 kWh olamaz",
    "Kesinti 30.11.2026 09:00-13:00 arası, 2026-11-30 kaydı",
    "34 nolu trafoda arıza, 120 abone etkilendi, 18:00",
    "TR-34 fideri, DM-12 direği, 34.5 kV hat, F-07",
    "6446 sayılı kanunun 12. maddesi",
    "16 Bursa, Nilüfer ilçesi",
    "Güneş enerjisi santrali başvurusu",
    "Deniz kenarındaki trafoda yağmur sonrası arıza",
    "444 0 186 çağrı merkezi, 186 arandı",
])
def test_yanlis_alarm_vermez(metin):
    assert bul(metin) == []


@pytest.mark.parametrize("metin, beklenen", [
    ("Abone Ahmet Yılmaz aradı", "Ahmet Yılmaz"),
    ("zeynep kara arayip sikayet etti", "zeynep kara"),
    ("ben ali riza korkmaz borcumu sordum", "ali riza korkmaz"),
    ("Abone GÜLŞEN YILDIRIM, adres yok", "GÜLŞEN YILDIRIM"),
    ("Elif Hanım aradı", "Elif Hanım"),
    ("Güneş Hanım ile görüşüldü", "Güneş Hanım"),
    ("Sn. Abdulkadir Öztoprak'ın aboneliği", "Abdulkadir Öztoprak"),
    ("Hatice Doğan'ın eşi geldi", "Hatice Doğan"),
    ("mustafa adına kayıtlı", "mustafa"),
    ("müşteri Rojhat Kaya itiraz etti", "Rojhat Kaya"),
    ("ahmet tanrikulu aradi", "ahmet tanrikulu"),
])
def test_adlar(metin, beklenen):
    assert ("AD", beklenen) in bul(metin)


def test_kucuk_harfli_adin_ardindaki_fiil_ada_katilmaz():
    assert ("AD", "mehmet") in bul("mehmet aradi, evde yokmus")


@pytest.mark.parametrize("metin, beklenen", [
    ("adres Cumhuriyet Mah. Atatürk Cad. No:12 D:5 Nilüfer/Bursa olarak kayıtlı",
     "Cumhuriyet Mah. Atatürk Cad. No:12 D:5 Nilüfer/Bursa"),
    ("bağlar mah 12. sk no:4 kat:2 bağlar/diyarbakır trafo arızası",
     "bağlar mah 12. sk no:4 kat:2 bağlar/diyarbakır"),
    ("Saha: Kazım Karabekir Cd. No: 45/3 Yenişehir Mersin adresinde",
     "Kazım Karabekir Cd. No: 45/3 Yenişehir Mersin"),
    ("adres: 75. yıl mh. 3015 sk. no:12/A kat 3 d.7 sur diyarbakır",
     "75. yıl mh. 3015 sk. no:12/A kat 3 d.7 sur diyarbakır"),
    ("Şehitlik Mah. 5. Cad. No:21 adresinde kaçak", "Şehitlik Mah. 5. Cad. No:21"),
])
def test_adresler(metin, beklenen):
    assert ("ADRES", beklenen) in bul(metin)


def test_adresteki_kisi_adi_ayri_ad_sayilmaz():
    b = bul("Mehmet Akif Sok. No:3 Daire:8 Odunpazarı/Eskişehir")
    assert [t for t, _ in b] == ["ADRES"]


def test_bulgular_cakismaz_ve_sirali():
    metin = ("Abone Ahmet Yılmaz, TC 10000000146, tel 0532 123 45 67, "
             "Yeni Mah. Gül Sok. No:3 Bursa, tesisat 4001234567, IBAN TR330006100519786457841326")
    b = tani(metin)
    assert {x.tur for x in b} == {"AD", "TCKN", "TEL", "ADRES", "TESISAT", "IBAN"}
    for x, y in zip(b, b[1:]):
        assert x.son <= y.bas
    for x in b:
        assert metin[x.bas:x.son] == x.metin


# --- kör set 1'den öğrenilenler (donuk-v1 sonrası; bkz. SONUC.md) ---

def test_iban_hatali_uzunlukta_da_maskelenir():
    assert bul("iade TR51437636807274101185641503 hesabına") == [("IBAN", "TR51437636807274101185641503")]
    assert bul("TR71 9410 4165 3482 1000 9255 4658")[0][0] == "IBAN"


def test_eposta_birlesen_noktali_harf():
    assert bul("yaz: i̇dil.karaca@ornek.test") == [("EPOSTA", "i̇dil.karaca@ornek.test")]
    assert bul("alp.güneş@ornek.test") == [("EPOSTA", "alp.güneş@ornek.test")]


def test_baglam_cumle_sinirini_asmaz():
    assert bul("TR-34 fider kontrol edilecek. 6651990445; kayıt tamam") == [("TESISAT", "6651990445")]
    assert bul("yönetmelik madde 24/3 not edildi. 95123480") == [("TESISAT", "95123480")]
    assert ("TESISAT", "4001234567") in bul("Tesisat no. 4001234567")


def test_genel_sokak_kelimesi_adres_degil():
    assert bul("Müşteri mesajında sokak lambalarının sönük olduğu bildirildi") == []
    assert bul("mahalle muhtarı aradı") == []


def test_listede_tek_basina_ad_soyad():
    assert ("AD", "selvi aydın") in bul("kayıt güncellendi. selvi aydın; 10000000146")
