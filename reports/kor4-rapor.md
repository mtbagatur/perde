# Perde kör set 4: donuk-v4 (03.12.2026)

**Sonuç olduğu gibi yazıldı. Koşudan sonra kod değiştirilmedi.**

- **Kod:** `donuk-v4` (5b4a364, 152 test). `git archive` ile temiz kopyaya çıkarıldı ve **tek kez** koşuldu.
- **Set:** `data/kor-test-4.jsonl`: 200 metin, 10 kanal, 703 varlık. sha256 `4d6cc942…ccef91` (`data/kor-test-4.sha256`). Koşudan önce yeniden hesaplandı, aynı çıktı. Brief: `data/kor-test-4-brief.md`.
- **Ham çıktı:** `reports/kor4-ham-cikti.txt` ve `sonuc/perde-donuk-v4-kor4.json`. Bağımsız betiğin çıktısı `reports/kor4/bagimsiz-olcum.txt` dosyasında; tür tablosu ve toplamlar birebir tuttu.
- **Sentetik veri:** Üreticinin kendi kontrolüne göre TCKN sağlaması %0 geçerli, IBAN 35/35 mod-97 geçerli, KART 36/36 Luhn geçerli. Gerçek kişi ya da kurum yok.

## Körlük kanıtı
- **Üretici:** Ayrı ve taze bir oturumda çalışan bir dil modeli. Tek girdisi brief'ti. Çalıştığı yer boş bir dizindi.
- **Transkript denetimi:** Ayrıntı `reports/kor4/uretici-arac-cagrilari.txt` dosyasında. Denetim set açılmadan yapıldı. Toplam 25 çağrı var: 24 Bash ve 1 teslim. Bash çağrılarının 24'ü de `cd <üretim dizini>` ile başlıyor. Komutlarda ev dizini, proje ve not dizinleri, MCP, web, curl ve URL taraması yapıldı. Tek eşleşme `../kor4-yedek`: kendi dizinini kardeş dizine kopyalama denemesi. Bu deneme izin sistemince **engellendi** (tek hatalı çağrı). Read, Grep, MCP ya da web çağrısı **yok**.
- **Dürüst sınır:** Bu kanıt bwrap gibi teknik bir yalıtım değil, davranış kaydına dayanıyor. Kör set 3'teki sınır burada da geçerli.

## Sonuç
Toplam sızıntı **%6,7** (varlık), %6,3 (karakter), **%4,3** (değer sızıntısı). Yanlış alarm 53/728 (**%7,3**). Fazla maske %2,6.

| Tür | Varlık | Tam | Kısmi | Kaçan | Yakalama | Değer sızan | Yanlış alarm |
|---|---:|---:|---:|---:|---:|---:|---:|
| ADRES | 71 | 52 | 18 | 1 | %73,2 | 11 | 4 |
| SAYAC | 52 | 46 | 4 | 2 | %88,5 | 3 | 4 |
| TESISAT | 41 | 37 | 0 | 4 | %90,2 | 4 | 1 |
| TEL | 56 | 51 | 0 | 5 | %91,1 | 0* | 7 |
| PLAKA | 37 | 35 | 0 | 2 | %94,6 | 2 | 2 |
| TCKN | 59 | 56 | 0 | 3 | %94,9 | 3 | 0 |
| SOZLESME | 43 | 41 | 0 | 2 | %95,3 | 2 | 0 |
| AD | 197 | 191 | 2 | 4 | %97,0 | 5 | 35 |
| VKN, IBAN, EPOSTA, KART | 38 / 35 / 38 / 36 | tümü | 0 | 0 | %100 | 0 | 0 |

\* Kaçan 5 TEL'in hepsi sözle söylenmiş numara ("sıfır beş yüz elli dört…"). Değer sızıntısı metriği sayısal türde açıkta kalan rakama baktığı için bunları saymıyor. Ama numara metinde açıkça okunuyor, yani **gerçek sızıntı**.

**Tür doğruluğu:** SOZLESME'nin 41 yakalamasından yalnız 14'ünde tür doğru. TESISAT 65 tahmin aldı. Numaralar maskeleniyor ama enerji türleri birbirine karışıyor (set 3'teki durumun aynısı).

## Kaçanların deseni (koşudan sonra okundu, düzeltilmedi)
- **Enerji numaralarının 8 kaçağının 8'i de aynı nedenden:** numaranın önünde `Kayıt:` etiketi var (`Kayıt: 3046110882`, `Kayıt: EMH202493098511`). `tanima.py:78` `kayit\w*` kelimesini YOK bağlamı sayıyor. Amaç, başvuru ya da dosya numarasını açık bırakmaktı. Bu kural, biçimden bağımsız rakam zincirinin varsayılan maskesini eziyor. 4 TESISAT, 2 SOZLESME ve 2 SAYAC kaçağı bu tek kuraldan.
- **SAYAC kısmi (4):** `LUN██████████`, `MKS██████████`. Rakamlar maskeli, açıkta yalnız üretici öneki var. Sözlü rakamlı sayaçta (`MKSbir sekiz…`) da aynı durum.
- **TEL (5):** Bileşik sözlü sayılar ("yüz elli dört", "doksan") yakalanmıyor. Basit rakam rakam okuma destekleniyor.
- **TCKN (3):** Virgülle gruplanmış numara (`757, 193, 629, 03`).
- **PLAKA (2):** Küçük harfli ve sözle okunan plaka (`34 ar 986`).
- **ADRES:** 18 kısmi kaçak var. Bunların çoğu kuyrukta: posta kodu (`06540`), daire ve dükkan no, ilçe, "Merkez / İl". Bir kısmı başta: yayla, mezra, kampüs ya da hastane adı. Set 3'teki %61'den %73'e çıktı, ama yine en zayıf tür.
- **Yanlış alarm %1,3'ten %7,3'e çıktı.** 35'i AD. Büyük harfli form ve hukuk kelimelerine ad deniyor: `FORMU`, `TUTANAĞI`, `Kanunu`, `Mahkemesi`, `Müdür`, `İlgili`. Bunların ~5'i etiketsiz gerçek ad ya da adres gibi görünüyor, yani etiket gürültüsü (`Muhammet Ali Karataş`, `kemal`). 0850/0212 kurum numaraları da TEL diye maskeleniyor. Gizlilik için zararsız, okunabilirlik için maliyet.

## Set 1-2-3-4 karşılaştırması
| Ölçüm | Set | Kör mü | Sızıntı (varlık) | Değer sızıntısı | Yanlış alarm | TESISAT / SOZLESME / SAYAC | ADRES | TEL |
|---|---|---|---:|---:|---:|---|---:|---:|
| donuk-v1 | 1 (120 metin) | evet | %15,8 | yok | %4,2 | %100 / %60 / %100 | %100 | %100 |
| donuk-v2 | 2 (150) | evet | %12,6 | yok | %1,5 | %64,7 / %71,8 / %73,1 | %79,2 | %88,5 |
| donuk-v3 | 3 (180) | evet | %9,7 | %9,2 | %1,3 | %96,2 / %95,7 / %91,7 | %61,2 | %79,2 |
| donuk-v4 | 2 | **hayır** | %4,3 | %1,4 | — | — | — | — |
| donuk-v4 | 3 | **hayır** | %1,1 | %0,9 | %1,2 | — | — | — |
| **donuk-v4** | **4 (200)** | **evet** | **%6,7** | **%4,3** | **%7,3** | **%90,2 / %95,3 / %88,5** | **%73,2** | **%91,1** |

**Okuma:**
- Kör sızıntı dört turda düzenli düştü: %15,8 → %12,6 → %9,7 → %6,7. Değer sızıntısı %9,2'den %4,3'e indi. İlk kez %5'in altına inen kör ölçü değer sızıntısı.
- Biçimden bağımsız rakam zinciri genelledi. Noktalı, tireli ve boşluklu gruplama artık kaçak listesinde yok. TEL %79'dan %91'e, ADRES %61'den %73'e çıktı.
- Enerji numaraları ise geriledi (%96/%96/%92 → %90/%95/%88). Bunun nedeni yeni bir biçim değil, Perde'nin kendi "kayıt = kişisel değil" istisnası. Kör set bunu tek seferde gösterdi.
- Açık set 3'te %1,1 çıkan sızıntı, kör sette %6,7. Açık ve kör arasındaki ~5 puanlık fark üç turdur aynı.

## Satılabilir mi?
**Hayır, bugünkü hâliyle değil.** Ölçüt "enerji numaraları ≥%95" idi. TESISAT %90,2 ve SAYAC %88,5, ikisi de eşiğin altında. Sözle söylenmiş telefon tam açıkta kalıyor. Yanlış alarm %7,3'e çıktı.

Rakamlar müşteriye bugün yalnız şu sözü vermeye yetiyor: **"insan gözden geçirmesiyle birlikte ön maskeleme"**. Tek başına çalışan bir geçit sözü verilemez. Dar kapsamda verilebilecek söz: VKN, IBAN, EPOSTA ve KART'ta kör sette %100.

## Bir tur daha anlamlı mı?
**Evet, ama yalnız bir tur ve kapsamı önceden yazılı olarak.** Gerekçe:
1. Eşiği deviren tek bir politika kararı. Enerji kaçaklarının 8'i de `Kayıt:` istisnasından. "Emin değilsen maskele" ilkesi YOK istisnalarına da uygulanmalı. Bu yapılırsa enerji numaralarının ≥%95'e çıkması *beklenir*. Bu bir **hipotez**, ölçüm değil: set 4 artık kör değil, kanıt yalnız 5. kör setten gelir.
2. Kalan kaçaklar tanımlı ve dar: bileşik sözlü sayı, virgüllü grup, küçük harfli plaka, adres kuyruğu (posta kodu, daire, ilçe). Yeni bir yaklaşım gerekmiyor.
3. Karşı gerekçe: Her tur bir kör set ve ~1 oturum tutuyor. Her turda yeni üretici yeni bir kalıp getiriyor ve açık-kör farkı ~5 puan kalıyor. 5. turda da %5'in altına inilemezse kural tabanlı yaklaşımın tavanı burası demektir. O zaman konumlandırma "insan gözden geçirmeli ön maske" olarak sabitlenir ya da NER/kvkk-pii eklenir.
4. Önerilen ölçüt (5. tur, önceden): enerji numaraları ≥%95, değer sızıntısı ≤%3, sözlü TEL kaçağı 0, yanlış alarm ≤%3. Biri tutmazsa Perde "tek başına geçit" olarak satılmaz.
