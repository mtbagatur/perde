# Perde kör set 5: donuk-v5 (03.12.2026, SON TUR)

**Sonuç olduğu gibi yazıldı. Koşudan sonra kod değiştirilmedi. Ölçüt koşudan önce yazılıydı (`reports/kor5-olcut.md`, commit 964b2c4) ve değişmedi.**

## Hüküm
**Dört ölçütün dördü de tutmadı. Perde bu hâliyle "tek başına geçit" olarak satılmaz. Altıncı tur yok.**

| # | Ölçüt (önceden yazılı) | Ölçülen | Eşiğin izin verdiği | Sonuç |
|---|---|---|---|---|
| 1a | TESISAT ≥ %95 | %100 (57/57) | en az 55/57 | tuttu |
| 1b | SOZLESME ≥ %95 | **%92,5** (49/53) | en az 51/53 | **tutmadı** |
| 1c | SAYAC ≥ %95 | %100 (42/42) | en az 40/42 | tuttu |
| 2 | Değer sızıntısı ≤ %3 | **%3,3** (25/767) | en çok 23 | **tutmadı** |
| 3 | Sözlü TEL kaçağı = 0 | **2** (16 sözlü telefonda) | 0 | **tutmadı** |
| 4 | Yanlış alarm ≤ %3 | **%4,5** (36/796) | en çok 23 | **tutmadı** |

Ölçüt 1 üç enerji türünün ayrı ayrı tutmasını istiyordu. SOZLESME tutmadığı için ölçüt 1 de tutmadı.

## Koşu
- **Kod:** `donuk-v5` (64e396d, 209 test; koşudan sonra yeniden çalıştırıldı, 209 geçti). `git archive` ile temiz kopyaya çıkarıldı ve **tek kez** koşuldu (03.12.2026 22:11). Betik `reports/kor5/kos.sh`. İkinci koşu denemesini reddetti ("ZATEN KOŞULDU").
- **Set:** `data/kor-test-5.jsonl`: 200 metin, 10 kanal × 20 metin, 767 varlık. sha256 `eba97c19…3d6569` (`data/kor-test-5.sha256`). Betik koşudan hemen önce `sha256sum -c` ile doğruladı. Set koşuya kadar açılmadı.
- **Ham çıktı:** `reports/kor5-ham-cikti.txt` ve `sonuc/perde-donuk-v5-kor5.json`. Bağımsız betik (`reports/kor5/bagimsiz-olcum.txt`) tür tablosunu, sızıntıyı ve yanlış alarmı birebir verdi. Değer sızıntısını o betik ölçmüyor; 25 varlık kaçak listesinden tek tek okunarak doğrulandı.
- **Sentetik veri (koşudan sonra bağımsız kontrol):** Rakamla yazılı 34 TCKN'nin 0'ı sağlamayı tutuyor. 35 IBAN'ın 35'i mod-97 geçerli. 38 kartın 38'i Luhn geçerli. Sözle yazılmış 5 değer (2 TCKN, 1 IBAN, 2 kart) geri çözülmedi; onlar için elde yalnız üretici beyanı var. Aynı iskeletli metin 0, tekrar eden değer 0.

## Körlük kanıtı
- **Üretici:** Ayrı ve taze bir oturumda çalışan bir dil modeli. Çalıştığı yer boş bir dizindi. Üretim 03.12 21:14-21:26.
- **Araç çağrıları:** Ayrıntı `reports/kor5/uretici-arac-cagrilari.txt` dosyasında. 19 Bash ve 1 teslim var. Read, Grep, MCP ya da web çağrısı **yok**. Sayım set açılmadan yapıldı. Komut metinleri koşudan sonra okundu.
  - Komutlardaki bütün dosya yolları üretim dizininin içinde. Dışarıdan yalnız `/dev/null` var. Ağ komutu yok.
  - `cd` ile başlamayan tek çağrı ilk çağrı: `mkdir -p <üretim dizini>/w && cd <üretim dizini> && cat > w/gen.py`. Üretim betiğini yazıyor.
  - Engellenen çağrı yok. Hata dönen 5 çağrı üreticinin kendi betik hataları.
- **Üreticinin bağlamına brief dışında ne girdi:** Üretici, ana oturumun dört genel talimat ve not dosyasını da aldı. Bunlarda Perde tek satırda geçiyor: projenin adı, yolu ve "kör set kod donmadan açılmaz" notu. Kural, kod, test cümlesi ya da kaçak deseni yok.
- **Brief farkı:** Üreticiye giden metin depodaki `data/kor-test-5-brief.md` ile birebir aynı değil. Üç fark var. Başa çalışma dizini talimatı eklendi. İlk cümledeki "dizin dışını okuma" kısmı o girişe taşındı. (f) kanalındaki sözlü rakam örnekleri ("sıfır beş yüz…", "beş yüz otuz iki", ikişer ikişer) üreticiye **gitmedi**. Giden metnin aynısı `reports/kor5/ureticiye-giden-istem.txt` dosyasında.
- **Kodu yazan oturum:** O oturumun araç kayıtları da okundu (34 çağrı). Set dosyasına dokunan komutlar yalnız `cp`, `sha256sum` ve `wc -l`. Koşudan önce hiçbir araç çıktısında set 5 kimliği ya da etiketli metin yok. Üreticinin teslim mesajında yalnız sayılar var.
- **Sıra:** ölçüt 21:13 → üretim 21:14-21:26 → kod dondurma 22:07 → koşu 22:11.
- **Dürüst sınır:** Bu kanıt bwrap gibi teknik bir yalıtım değil, davranış kaydına dayanıyor. Set, kod dondurulmadan 41 dakika önce diskteydi. Brief'i kodu yazan taraf yazdı; ölçüt 3 ölçülebilsin diye en az 15 sözlü telefon istedi. Bu bir yanlılık kaynağı.

## Sonuç
Toplam sızıntı **%3,9** (varlık, 30/767), %2,8 (karakter), **%3,3** (değer sızıntısı, 25/767). Yanlış alarm 36/796 (**%4,5**). Fazla maske %2,2.

| Tür | Varlık | Tam | Kısmi | Kaçan | Yakalama | Değer sızan | Yanlış alarm |
|---|---:|---:|---:|---:|---:|---:|---:|
| ADRES | 74 | 64 | 9 | 1 | %86,5 | 10 | 2 |
| SOZLESME | 53 | 49 | 2 | 2 | %92,5 | 4 | 0 |
| IBAN | 36 | 34 | 2 | 0 | %94,4 | 0 | 0 |
| PLAKA | 36 | 34 | 0 | 2 | %94,4 | 2 | 0 |
| AD | 242 | 232 | 6 | 4 | %95,9 | 9 | 16 |
| TEL | 78 | 76 | 2 | 0 | %97,4 | 0 | 0 |
| TESISAT | 57 | 57 | 0 | 0 | %100 | 0 | 12 |
| SAYAC | 42 | 42 | 0 | 0 | %100 | 0 | 4 |
| KART | 40 | 40 | 0 | 0 | %100 | 0 | 2 |
| TCKN, VKN, EPOSTA | 36 / 37 / 36 | tümü | 0 | 0 | %100 | 0 | 0 |

**Tür doğruluğu:** SOZLESME'nin 49 yakalamasından yalnız 18'inde tür doğru. TESISAT 57 varlığa karşı 118 tahmin aldı. Numaralar maskeleniyor ama enerji türleri birbirine karışıyor (set 3 ve 4'teki durumun aynısı).

## Kaçanların ve yanlış alarmların deseni (koşudan sonra okundu, düzeltilmedi)

### Ölçüt 1: SOZLESME, 4 kaçak, iki desen
- **Eğik çizgili yazım (2, kısmi):** `3726/6517215003` ve `6886/727588617`. Çizgiden sonraki uzun grup maskelendi, baştaki 4 hane açıkta kaldı. İkincisinin önünde açıkça `SÖZLEŞME:` yazıyor.
- **"Zararsız numara" istisnası (2, tam açık):** `Dava konusu işlem: 48029799 abone numaralı tesisata…` ve `açık talep: 658325229654 adres değişikliği`. `işlem` ve `talep` kelimeleri numarayı işlem ya da başvuru numarası saydırıyor (`tanima.py:83-85`). Set 4'teki `Kayıt:` kaçağıyla aynı kök neden. v5 listeden dört kelimeyi çıkardı; listede kalan kelimeler aynı hatayı başka kelimeyle üretti.
- TESISAT ve SAYAC'ta kaçak yok (set 4'te %90,2 ve %88,5 idi). `Kayıt:` istisnasını kaldırmak kör sette de işe yaradı.

### Ölçüt 2: değer sızıntısı, 25 varlık (ADRES 10, AD 9, SOZLESME 4, PLAKA 2)
- **ADRES (10):**
  - Kurum ya da yer tarifiyle başlayan ya da bölünen adres (5): `Camii Yanı Karacabey Bursa`, `Uludağ Üniversitesi`, `Mühendislik Fakültesi Yanı Teknokent B Blok Mamak Ankara`, `Kuzeyova Bölge Müdürlüğü, 3. Kat Evrak Servisi` açıkta. Bir adresin ortasında `Mavi Site A2 Blok No:3` açıkta.
  - Sözle söylenen kapı numarası (ASR, 2): `…numara on dört kat üç daire altı sarıyer istanbul`. "Numara"dan sonrası açıkta.
  - Kuyruk (2): ilçe `Yıldırım`; `İstanbul 34134`.
  - Anahtar kelimesiz adres (1, tam açık): `Yenimahalle Bağlar Diyarbakır`.
- **AD (9; onuncu kaçak yalnız `M.` baş harfi):**
  - Soyadı sıradan kelime ya da yer adı (3): `Karasu`, `Maraş`, tabloda büyük harfle `SU`.
  - Küçük harfli ASR (2): `sevda tunalı` (soyad açık), `gönül tuzcu` (tam açık).
  - Sözlükte olmayan ya da sıradan kelime olan ad (4): `Orkun` (ad açık, soyad maskeli), listede virgülden sonra `Çağrı Uysal`, selamlamada tek ad `Gül` ve `Mine`.
- **PLAKA (2, tam açık):** `06  PZ 772` ve `12  BZ 161`. İl kodundan sonra çift boşluk var; kalıp en çok bir boşluk kabul ediyor.
- **IBAN (2 kısmi, değer sızıntısı değil):** Sözle söylenen ve tireli IBAN'da baştaki `tr` / `TR` açıkta. Rakamların tamamı maskeli.

### Ölçüt 3: sözlü TEL
- 16 sözlü telefonun 14'ü tam maskelendi. Tam açıkta kalan yok.
- İki kısmi (K5-106, K5-112): ikisinde de açıkta kalan yalnız baştaki **"artı"** sözcüğü (`artı ████…`). Rakam sözcüklerinin tamamı maskeli.
- Önceden yazılı tanım kısmiyi kaçak sayıyor. Bu yüzden sonuç 2 ve ölçüt tutmadı.
- Set 4'te aynı tanımla 6 sözlü telefonun 5'i tam açıktaydı.
- Hüküm bu ölçüte bağlı değil: diğer üç ölçüt de tutmadı.

### Ölçüt 4: yanlış alarm, 36 tahmin
- **18'i kişisel olmayan numara ve kod** (TESISAT 12, SAYAC 4, KART 2): arıza kayıt ve referans numarası 4, fatura ve e-fatura numarası 5, tahsilat numarası 3, başvuru ve web referans numarası 2, form numarası 1, makbuz seri aralığı 1, IP adresi 1, tarih aralığı 1 (`07.2025-09.2025`).
  - Bu, v5'teki "emin değilsen maskele" kararının bedeli. TESISAT yanlış alarmı set 4'te 1'di, burada 12.
  - Gizlilik için zararsız. Kullanım için maliyetli: müşterinin söylemesi istenen arıza kayıt numarası da maskeleniyor.
- **16'sı AD:** şirket adı `Kuzeyova` 4; yer ve köken sözcüğü 4 (`Karacabey'e`, `Eskişehirliyim`, `Kürt'üm`, `Kürtçe`); kurum ve marka adı 3 (`Şikayetvar`, `Yüklenici Güneş Elektromekanik`, `Çınar Büfe`); hitap 2 (`Sayın Bayi`, `KVKK İrtibat Kişisi`); ASR dolgusu 1 (`saniye bakıyorum`); etiketlenmemiş gerçek ad 2 (ikinci kez söylenen `nermin akdağ`, `(NURDAN)`).
  - Son ikisi etiket gürültüsü: Perde doğru maskeledi. Bunlar düşülse de oran 34/796 = %4,3; eşik yine tutmuyor.
- **2'si ADRES:** şirket yerleşkesi `Kuzeyova Kampüsü`; "Abone no" içindeki `no` sözcüğü (hata).
- Set 4'e göre AD yanlış alarmı 35'ten 16'ya, TEL yanlış alarmı 7'den 0'a, toplam %7,3'ten %4,5'e indi. Eşik %3.

## Set 1-5 karşılaştırması
| Ölçüm | Set | Kör mü | Sızıntı (varlık) | Değer sızıntısı | Yanlış alarm | TESISAT / SOZLESME / SAYAC | ADRES | TEL |
|---|---|---|---:|---:|---:|---|---:|---:|
| donuk-v1 | 1 (120 metin) | evet | %15,8 | yok | %4,2 | %100 / %60 / %100 | %100 | %100 |
| donuk-v2 | 2 (150) | evet | %12,6 | yok | %1,5 | %64,7 / %71,8 / %73,1 | %79,2 | %88,5 |
| donuk-v3 | 3 (180) | evet | %9,7 | %9,2 | %1,3 | %96,2 / %95,7 / %91,7 | %61,2 | %79,2 |
| donuk-v4 | 4 (200) | evet | %6,7 | %4,3 | %7,3 | %90,2 / %95,3 / %88,5 | %73,2 | %91,1 |
| donuk-v5 | 2 | **hayır** | %4,2 | %1,3 | %1,7 | %82,4 / %79,5 / %90,4 \* | %99,0 | %100 |
| donuk-v5 | 3 | **hayır** | %0,8 | %0,6 | %1,1 | %100 / %100 / %91,7 | %98,5 | %100 |
| donuk-v5 | 4 | **hayır** | %1,4 | %1,3 | %2,3 | %100 / %100 / %100 | %94,4 | %100 |
| **donuk-v5** | **5 (200)** | **evet** | **%3,9** | **%3,3** | **%4,5** | **%100 / %92,5 / %100** | **%86,5** | **%97,4** |

\* Set 2'nin etiketleri bağlam kelimesini de kapsıyor ("tesisat no 7812045631"). Açıkta kalan o kelime; bu üç türde değer sızıntısı 0. Açık set satırları kanıt değil; ham sonuçları `sonuc/perde-donuk-v5-kor{2,3,4}-ACIK.json`.

**Okuma:**
- Kör sızıntı beş turda düzenli düştü: %15,8 → %12,6 → %9,7 → %6,7 → %3,9. Değer sızıntısı %9,2 → %4,3 → %3,3.
- Açık ile kör arasındaki fark daraldı ama kapanmadı. v5 açık set 4'te %1,4, kör set 5'te %3,9 verdi: 2,5 puan. Önceki üç turda fark yaklaşık 5 puandı.
- Set 4'ün kaçak desenleri kör sette de kapandı: `Kayıt:` istisnası (TESISAT ve SAYAC %100), bileşik sözlü sayı (tam açıkta kalan sözlü telefon yok), virgüllü grup (TCKN %100).
- Yeni üretici yine yeni kalıp getirdi: eğik çizgili sözleşme numarası, `işlem:` ve `talep:` önekleri, çift boşluklu plaka, "artı" ile başlayan sözlü telefon, sözle söylenen kapı numarası. Beş turun beşinde de aynı şey oldu: kural tabanlı tanıyıcı gördüğü kalıbı kapatıyor, görmediğini kaçırıyor.
- İki ölçüt birbirine karşı çalışıyor. "Emin değilsen maskele" enerji kaçaklarını kapattı, ama kişisel olmayan 18 numarayı da maskeledi.

## Karar kuralı ve seçenekler
Önceden yazılı kural: "Biri bile tutmazsa Perde 'tek başına geçit' olarak SATILMAZ. Alternatifler: insan kontrollü yardımcı (ön maske + gözden geçirme) ya da dur. Altıncı tur yok."

Eşiklere uzaklık (ölçüt değişmiyor, yalnız mesafe bilgisi): SOZLESME 2 varlık, değer sızıntısı 2 varlık, yanlış alarm 13 tahmin, sözlü TEL 2 kısmi.

1. **İnsan kontrollü yardımcı.** Rakamların desteklediği söz bu: kör sette 767 varlığın 737'si tam maskelendi (%96,1). Gözden geçirene 30 kaçak (25'inde değer açıkta) ve 36 fazla maske kalıyor. Sınırı: kaçaklar işaretli değil, gözden geçiren her metni yine okumak zorunda. Araç maskeleme emeğini azaltır, okuma emeğini kaldırmaz.
2. **Dur.** Geriye yeniden kullanılabilir bir ölçüm düzeni kalıyor: önceden yazılı ölçüt, kod dondurma, üreticinin körlük denetimi, tek koşu ve etiketli beş set.

Not: değer sızıntısının 25 varlığından 19'u AD ve ADRES. Bunlar sözlük ve kuralın sınırı. Kapatmak yeni bir yaklaşım (NER) demek; bu altıncı tur değil, ayrı bir karar.

## Sınırlar
- Veri sentetik; ayrı bir oturumda çalışan bir dil modeli üretti. Gerçek müşteri metni yok.
- Örnek küçük: AD dışında tür başına 36-78 varlık. %100 görülen bir türde bile gerçek kaçak oranının %95 güvenle üst sınırı yaklaşık 3/n: 36 varlıkta %8, 57 varlıkta %5.
- Körlük davranış kaydına dayanıyor, teknik yalıtıma değil. Brief'i kodu yazan taraf yazdı.
- Etiket gürültüsü var ama hükmü değiştirmiyor: yanlış alarmda 2 etiketsiz gerçek ad, adreslerde 1 kurum adresi.
- Setler 1-4 kanıt sayılmaz; hepsi görüldü ve düzeltmede kullanıldı. Set 5 de bu koşudan sonra kör değil.
