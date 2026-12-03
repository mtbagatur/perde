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


# --------------------------------------------------------------------------- donuk-v3 (kör set 2 açıldıktan sonra; set 2 artık kör değil)
# Örnek cümleler set 2'den kopyalanmadı; aynı hata sınıfını yeni değerlerle sınar.

@pytest.mark.parametrize("metin, deger", [
    # zararsız bağlam kelimesi numaraya bitişik değilse numara yine maskelenir (kapalı taraf)
    ("Ahmet Bey'e ait kayıtlı 7302158846 için mühür kontrolü", "7302158846"),
    ("şikâyeti okuduk, 5208813377'nin borcu yokmuş", "5208813377"),
    ("müracaat alındı; dün 61022458 numaralı kullanım yerinde kesinti", "61022458"),
    ("Talebiniz için 2918374650 abonesinin geçmişine baktık", "2918374650"),
    ("düzenlenen tutanakta 772049183356 numaralı kullanım yeri", "772049183356"),
    ("başvuru sahibinin ve 4810273395 numarasının eşleştiği görüldü", "4810273395"),
    ("dosyada 38210457762 beyanı var", "38210457762"),
])
def test_uzak_zararsiz_baglam_numarayi_acmaz(metin, deger):
    assert any(m == deger for _, m in bul(metin))


@pytest.mark.parametrize("metin, deger", [
    ("başvuru no 2026113390 ile kaydedildi", "2026113390"),
    ("müracaatı 2026107741 için dönüş yapılacak", "2026107741"),
    ("2026120075 numaralı faturayı itiraz ediyor", "2026120075"),
    ("Ece Tan adına gelen 2026130458 numaralı dilekçede", "2026130458"),
    ("iş emri 2026127763, 09:40", "2026127763"),
])
def test_bitisik_zararsiz_baglam_maskelenmez(metin, deger):
    assert all(deger not in m for _, m in bul(metin))


@pytest.mark.parametrize("metin, beklenen", [
    ("adına kayıtlı KHR-61028457 sayaç değişecek", ("SAYAC", "KHR-61028457")),
    ("noktadaki BYL 40917263 seri etiketi okunuyor", ("SAYAC", "BYL 40917263")),
    ("sayaç TRK 55120873 ekranı sönük", ("SAYAC", "TRK 55120873")),
    ("kontrol edilen ZPA-30918275 mühürlü", ("SAYAC", "ZPA-30918275")),
])
def test_harf_onekli_sayac(metin, beklenen):
    assert beklenen in bul(metin)


@pytest.mark.parametrize("metin, deger", [
    ("KORKMAZ, Ayşe Gül telefonla ulaştı", "KORKMAZ, Ayşe Gül"),
    ("Kayıt sahibi: YAVUZ, Hatice", "YAVUZ, Hatice"),
    ("Erdem Uslu ve Fırat Karaca birlikte geldi", "Fırat Karaca"),
    ("Kocatürk’ten gelen bildirim", "Kocatürk"),
    ("Yazıcı'lara ait dükkân", "Yazıcı"),
    ("Mustafa Kemal Ay'ın kaydı", "Mustafa Kemal Ay"),
    ("Ali Rıza Öz geldi", "Ali Rıza Öz"),
    ("şirvan ekinci yazmış, elektrik yok", "şirvan ekinci"),
])
def test_ad_varyantlari(metin, deger):
    assert any(deger in m for t, m in bul(metin) if t == "AD")


@pytest.mark.parametrize("metin", [
    "Fırat Elektrik bölge müdürlüğü",
    "Fırat nehri taştı",
    "Kaya düştü, yol kapandı",
])
def test_ad_yanlis_alarm_yok(metin):
    assert not [m for t, m in bul(metin) if t == "AD"]


@pytest.mark.parametrize("metin, deger", [
    ("adres Kavaklı Mahallesi Ihlamur Sokak 12, Osmangazi/Bursa olarak", "Kavaklı Mahallesi Ihlamur Sokak 12, Osmangazi/Bursa"),
    ("Yeni Mah. Gazi Cd. 41/3, Merkez/Sivas için", "Yeni Mah. Gazi Cd. 41/3, Merkez/Sivas"),
    ("Sivas Merkez Kızılırmak Mh. 214 Sk. 7/B önünde", "Sivas Merkez Kızılırmak Mh. 214 Sk. 7/B"),
    ("Akçay Mah. 4. Çıkmaz No 3, Edremit", "Akçay Mah. 4. Çıkmaz No 3"),  # ilçe listesi yok: dürüst sınır
    ("Organize Sanayi Sitesi 3. Blok No:22, Kayseri", "Organize Sanayi Sitesi 3. Blok No:22, Kayseri"),
    ("Lale Sitesi D Blok 12 girişinde", "Lale Sitesi D Blok 12"),
])
def test_adres_kuyrugu(metin, deger):
    assert any(deger in m for t, m in bul(metin) if t == "ADRES")


@pytest.mark.parametrize("metin, deger", [
    ("irtibat (0322) 457-18-09 numarası", "(0322) 457-18-09"),
    ("santral (0216) 331 04 77 dahili 312 üzerinden", "(0216) 331 04 77 dahili 312"),
])
def test_telefon_parantez_ve_dahili(metin, deger):
    assert ("TEL", deger) in bul(metin)


@pytest.mark.parametrize("metin, deger", [
    # set 1'deki TCKN'ler sağlaması geçersiz yapılınca çıktı (03.12): gruplu 11 hane yalnız sağlamayla yakalanıyordu
    ("liste: nehir aksoy; 7314 205 6618; kesinti", "7314 205 6618"),
    ("2604 81 177 39 numarasıyla kayıtlı kişi", "2604 81 177 39"),
])
def test_saglamasi_bozuk_gruplu_onbir_hane(metin, deger):
    assert any(m == deger for _, m in bul(metin))


# --------------------------------------------------------------------------- donuk-v4
# Örnekler yeni yazıldı; kör set 3'ten kopya değil. Kural değil biçimden bağımsız katman sınanır.

@pytest.mark.parametrize("metin, beklenen", [
    ("numarası 0542.318.66.19 olarak geçti", "0542.318.66.19"),
    ("TC 318.405.229.71 olarak verdi", "318.405.229.71"),
    ("müşteri: 0505 7712 384 temsilci: tamam", "0505 7712 384"),
    ("müşteri: 27 488 913 06 5 temsilci: teşekkürler", "27 488 913 06 5"),
    ("sabit hat 322 417 90 63 ile ulaşılır", "322 417 90 63"),
    ("ikinci kart 5170 4412 9933 018 numaralı", "5170 4412 9933 018"),
    ("sayaç 4471-0029-18 değişti", "4471-0029-18"),
])
def test_v4_bicimden_bagimsiz_rakam_zinciri(metin, beklenen):
    assert any(m == beklenen for _, m in bul(metin))


def test_v4_sozle_soylenen_numara():
    m = "temsilci: numaranızı alayım müşteri: sıfır beş üç iki dört dört yedi bir sekiz iki altı tamam"
    assert ("TEL", "sıfır beş üç iki dört dört yedi bir sekiz iki altı") in bul(m)
    m = "müşteri: abone numaram yedi dört bir sekiz elli üç iki dokuz"
    assert any("yedi dört bir sekiz elli üç iki dokuz" == x for _, x in bul(m))
    assert bul("ben yetmiş yaşındayım bir iki gün sonra ararım") == []


@pytest.mark.parametrize("metin, beklenen", [
    ("Sökülen MKS-7710293384 depoya gitti", ("SAYAC", "MKS-7710293384")),
    ("takılan TRV 55120934 mühürlendi", ("SAYAC", "TRV 55120934")),
])
def test_v4_onekli_seri_no(metin, beklenen):
    assert beklenen in bul(metin)


@pytest.mark.parametrize("metin", [
    "Toplam 14.882,50 TL, tüketim 3.412 kWh, 01.10.2025-31.10.2025 dönemi, saat 08.30-17.30 arası.",
    "2025/3318 E. sayılı icra dosyası, 6100 sayılı HMK madde 119 uyarınca işlem yapıldı.",
    "İş emri 7741029934 kapatıldı, trafo TR-2291 pano P-14 direk 118 kontrol edildi.",
    "Kart 545616******7712 ve TC 123******45 maskeli göründü; 444 1 212 aranabilir.",
    "EPDK kararı 12345 sayılı, KDV %20, 1.234.567 kWh yıllık tüketim, 1.250.000,00 TL alacak.",
    "dosya 2024-8812 ile birleşti, kayıt 2025 4471 E. olarak açıldı",
    "Saha ekibi Güneş Enerjisi panelini 12 adet olarak raporladı.",
])
def test_v4_zararsiz_sayilar_acik_kalir(metin):
    assert bul(metin) == []


@pytest.mark.parametrize("metin, beklenen", [
    ("Yer: Bağlarbaşı Köyü Çeşme Mevkii Ardanuç/Artvin, bekçi bilgi verdi.",
     "Bağlarbaşı Köyü Çeşme Mevkii Ardanuç/Artvin"),
    ("Adres: Kemeraltı Çarşısı Bakırcılar Hanı Kat:2 No:14 Konak/İzmir. Ödeme yapıldı.",
     "Kemeraltı Çarşısı Bakırcılar Hanı Kat:2 No:14 Konak/İzmir"),
    ("işyeri ikitelli organize sanayi bölgesi dördüncü cadde numara 7 başakşehir istanbul dedi",
     "ikitelli organize sanayi bölgesi dördüncü cadde numara 7 başakşehir istanbul"),
    ("Teslim: Atatürk Bulv. 118/4 Çankaya/Ankara, imza alındı.", "Atatürk Bulv. 118/4 Çankaya/Ankara"),
    ("Konum Sarıgöl Mezrası Kulp/Diyarbakır; sayaç 4 adet.", "Sarıgöl Mezrası Kulp/Diyarbakır"),
    ("İşyeri Akçay Sanayi Sit. C Blok No:3 Bolu Merkez, kapalı.", "Akçay Sanayi Sit. C Blok No:3 Bolu Merkez"),
    ("ofis Levent Mah. Gonca Sk. Kule Plaza Kat 9 Beşiktaş/İstanbul adresinde",
     "Levent Mah. Gonca Sk. Kule Plaza Kat 9 Beşiktaş/İstanbul"),
])
def test_v4_yapisal_adres(metin, beklenen):
    assert ("ADRES", beklenen) in bul(metin)


@pytest.mark.parametrize("metin, beklenen", [
    ("Müşteri Halit Dere aradı", "Halit Dere"),
    ("bekçi Selahattin Ok bilgi verdi", "Selahattin Ok"),
    ("borçlu YAZICI, Melek. Ref eklendi", "YAZICI, Melek"),
    ("Borçlu DOĞRUER, Hümeyra icra dosyası", "DOĞRUER, Hümeyra"),
    ("yönetici Cansel Tokgöz kapıyı açtı", "Cansel Tokgöz"),
])
def test_v4_ad_yapisi(metin, beklenen):
    assert ("AD", beklenen) in bul(metin)


# --------------------------------------------------------------------------- donuk-v5
# Örnekler kör set 4 kaçak sınıflarından türetildi, değerler ve cümleler yeni.

def _acik_rakam(metin):
    """Maskelenmemiş rakam var mı."""
    ortu = [False] * len(metin)
    for b in tani(metin):
        for i in range(b.bas, b.son):
            ortu[i] = True
    return "".join(c for c, o in zip(metin, ortu) if not o and c.isdigit())


@pytest.mark.parametrize("metin", [
    "Kayıt: 7316604281\nMühür: sağlam",
    "KAYIT NO 58120934 / sayaç yerinde",
    "Referans: 6602917735 ile eşleşti",
    "takip: 902211874 numaralı abone",
    "Kayıt: ELM201988304417\nEndeks: okunmadı",
])
def test_v5_belirsiz_kayit_kelimesi_maskeler(metin):
    # 'emin değilsen maskele': kayıt/referans/takip numaranın kişisel olmadığını kanıtlamaz
    assert _acik_rakam(metin.split("\n")[0]) == ""


@pytest.mark.parametrize("metin", [
    "başvuru no 2026004417 alındı",
    "fatura no: 8817726401 ödendi",
    "iş emri 5561002938 kapandı",
    "Modem seri: HX4-6620-118374 değişti",
])
def test_v5_guclu_zararsiz_baglam_acik(metin):
    assert bul(metin) == []


@pytest.mark.parametrize("metin, rakam", [
    ("numaram sıfır beş yüz kırk iki altı yüz on üç yirmi sekiz kırk dört", "05426132844"),
    ("telefon sıfır beş üç iki dokuz yüz altmış bir otuz yedi elli", "05329613750"),
    ("sıfır beş yüz altmış üç yüz yirmi dört sıfır sekiz on bir diye okudu", "05603240811"),
    ("beş yüz otuz iki dört yüz kırk beş yetmiş bir doksan", "5324457190"),
])
def test_v5_bilesik_sozlu_sayi(metin, rakam):
    from perde.rakam import zincirler
    assert any(z.rakamlar == rakam for z in zincirler(metin))
    sozluk = {"sifir", "bir", "iki", "uc", "dort", "bes", "alti", "yedi", "sekiz", "dokuz", "on", "yirmi",
              "otuz", "kirk", "elli", "altmis", "yetmis", "seksen", "doksan", "yuz"}
    ortu = [False] * len(metin)
    for b in tani(metin):
        for i in range(b.bas, b.son):
            ortu[i] = True
    acik = "".join(c if not o else " " for c, o in zip(metin, ortu))
    assert not [w for w in sade(acik).split() if w in sozluk]


@pytest.mark.parametrize("metin", [
    "Abone TC: 612, 830, 447, 59 olarak kayıtlı",
    "kimliğini 48 120, 993 15, 72 diye verdi",
    "TCKN 503, 117, 284, 96",
])
def test_v5_virgullu_grup(metin):
    assert _acik_rakam(metin) == ""


def test_v5_virgullu_liste_tutar_acik():
    assert bul("Endeksler 120, 340, 560 kWh olarak girildi.") == []


@pytest.mark.parametrize("metin, beklenen", [
    ("arabası 16 bt 4471 kapının önünde", "16 bt 4471"),
    ("plakası 06 kzr 93 olan araç", "06 kzr 93"),
    ("kamyonet 35 mf 2208 yolda kaldı", "35 mf 2208"),
])
def test_v5_kucuk_harf_plaka(metin, beklenen):
    assert ("PLAKA", beklenen) in bul(metin)


@pytest.mark.parametrize("metin", [
    "15 ve 20 numaralı direkler",
    "saat 08:45 RT-22 hattı",
])
def test_v5_plaka_degil(metin):
    assert not [b for b in tani(metin) if b.tur == "PLAKA"]


@pytest.mark.parametrize("metin, beklenen", [
    ("Adres: Yıldırım Mah. Çınar Sk. No:8 Nilüfer/Bursa 16120. Teşekkürler",
     "Yıldırım Mah. Çınar Sk. No:8 Nilüfer/Bursa 16120"),
    ("Adres: Gazi Mah. 12. Sk. No:3 Kırşehir Merkez / Kırşehir. Kontrol edildi.",
     "Gazi Mah. 12. Sk. No:3 Kırşehir Merkez / Kırşehir"),
    ("Yer: Tepecik Mah. Lale Sk. No:4 D:2 Selçuklu Konya 42250, sayaç dışarıda",
     "Tepecik Mah. Lale Sk. No:4 D:2 Selçuklu Konya 42250"),
    ("Dükkan: Bakırcılar Çarşısı Kuyumcu Sk. No:7 Dükkan 3, Merkez / Tokat",
     "Bakırcılar Çarşısı Kuyumcu Sk. No:7 Dükkan 3, Merkez / Tokat"),
    ("Konum: Kaşıkçı Yaylası, Çayırbaşı Mezrası, İkizdere / Rize",
     "Kaşıkçı Yaylası, Çayırbaşı Mezrası, İkizdere / Rize"),
])
def test_v5_adres_kuyrugu(metin, beklenen):
    assert ("ADRES", beklenen) in bul(metin)


@pytest.mark.parametrize("metin", [
    "Sayaç seri: ABB8812739046 okundu",
    "YENİ ZPA6604193821 TAKILDI",
    "[Arayan] LGZ4 9 1 7 7 0 2 3 5 yazıyor",
    "[Arayan] seri numaram ELMyedi iki dört sıfır dokuz bir bir sekiz",
])
def test_v5_bitisik_onek(metin):
    acik = "".join(c for c in sade(metin) if c.isalpha())
    ortu = [False] * len(metin)
    for b in tani(metin):
        for i in range(b.bas, b.son):
            ortu[i] = True
    # önek de maskeli olmalı
    for onek in ("ABB", "ZPA", "LGZ", "ELM"):
        i = metin.find(onek)
        if i >= 0:
            assert all(ortu[i:i + 3]), metin
    assert _acik_rakam(metin) == ""


@pytest.mark.parametrize("metin", [
    "ELEKTRİK SAYACI DEĞİŞİM FORMU\nTarih: 02.11.2026",
    "MAİL ADRESİ DE YANLIŞ GİRİLMİŞ",
    "TL 1.880 BAĞLANTI PAYI KART İLE ÖDENDİ",
    "Alan: Abone Adı\nDeğer: bilinmiyor",
    "SAYAÇ OKUMA / DEĞİŞİM\nOkuyucu: belirtilmedi",
    "Sayın İlgili,\n\nTalebiniz alınmıştır.",
    "Sayın Müdürüm, rapor ektedir.",
    "Sayın Genel Müdür, bilgilerinize sunarız.",
    "Sayın Mahkemeye sunulmuştur.",
    "6098 sayılı Türk Borçlar Kanunu'nun 100. maddesi",
    "İzmir 2. Asliye Hukuk Mahkemesi'nin kararı",
    "Elektrik Piyasası Yönetmeliği'nin 27. maddesi",
    "Tüketici Hakem Heyeti'nin kararı",
    "Haklısın, Excel'de sütun kaymış.",
    "ABONE İMZA YOK. SONUÇ: TAMAMLANDI",
    "Kurumsal abone Akdeniz Tekstil A.Ş. başvurdu",
    "kısa hat 0850 455 0 210 üzerinden ulaşılabilir",
])
def test_v5_yanlis_alarm_yok(metin):
    assert [b for b in tani(metin) if b.tur in ("AD", "TEL")] == []


@pytest.mark.parametrize("metin, beklenen", [
    ("Sayın Nurhan Kalkan, başvurunuz alındı", "Nurhan Kalkan"),
    ("ABONE: ŞÜKRÜ DEMİRTAŞ", "ŞÜKRÜ DEMİRTAŞ"),
    ("Okuyucu: Berfin Tunç", "Berfin Tunç"),
    ("Teknisyen: Rojhat Kılıç", "Rojhat Kılıç"),
])
def test_v5_ad_hala_yakalanir(metin, beklenen):
    assert ("AD", beklenen) in bul(metin)


def _acik_sozlu(metin):
    """Maskelenmemiş sözlü rakam kelimeleri."""
    sozluk = {"sifir", "bir", "iki", "uc", "dort", "bes", "alti", "yedi", "sekiz", "dokuz", "on", "yirmi",
              "otuz", "kirk", "elli", "altmis", "yetmis", "seksen", "doksan", "yuz"}
    ortu = [False] * len(metin)
    for b in tani(metin):
        for i in range(b.bas, b.son):
            ortu[i] = True
    acik = "".join(c if not o else " " for c, o in zip(metin, ortu))
    return [w for w in sade(acik).replace(",", " ").replace(".", " ").split() if w in sozluk]


@pytest.mark.parametrize("metin", [
    "numaram sıfır beş otuz iki ee dört yüz elli yedi şey on iki kırk",
    "sıfır beş kırk dört... yedi yüz otuz bir, ıı, altmış sekiz doksan iki diye söyledi",
])
def test_v5_dolgu_sozcuklu_sozlu_numara(metin):
    assert _acik_sozlu(metin) == []


def test_v5_sozlu_tutar_acik():
    assert bul("fatura iki yüz elli lira geldi üç yüz kırk kilovat yazıyor") == []


def test_v5_ilce_il_kuyrugu_durak_sozcuk_olsa_da():
    metin = "Adres: Mevlana Mah. Gül Sk. No:5 D:11 Meram Konya 42090 dedi"
    assert ("ADRES", "Mevlana Mah. Gül Sk. No:5 D:11 Meram Konya 42090") in bul(metin)


def test_v5_cumle_basi_cekirdek_onceki_cumleyi_almaz():
    metin = "Montaj için Doç. Dr. Selin Aktaş görevlendirilmiştir. Kampüs trafosu hazır."
    assert ("AD", "Selin Aktaş") in bul(metin)
    assert not [b for b in tani(metin) if b.tur == "ADRES"]
