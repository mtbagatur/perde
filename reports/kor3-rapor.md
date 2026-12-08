# Perde kör set 3: donuk-v3 (03.12.2026)

**Sonuç olduğu gibi yazıldı. Koşudan sonra kod değiştirilmedi.**

- **Kod:** `donuk-v3` (603abe1). `git archive` ile temiz kopyaya çıkarıldı, **tek kez** koşuldu.
- **Set:** `data/kor-test-3.jsonl`: 180 metin, 9 kanal × 20, 661 varlık. sha256 `9fe0d5fd…4835e` (`data/kor-test-3.sha256`). Brief: `data/kor-test-3-brief.md`.
- **Ham çıktı:** `reports/kor3-ham-cikti.txt`, `sonuc/perde-donuk-v3-kor3.json`. Bağımsız betik (`reports/denetim/bagimsiz_olcum.py`) tür tablosunu birebir tuttu.
- **Sentetik:** 43 TCKN'nin sağlaması 0/43 geçerli. IBAN mod-97 geçerli, KART Luhn geçerli. Bunlar üreticinin kendi kontrolüne göre; Perde'nin de bu değerleri yakalaması ayrıca uyuşuyor. Gerçek kişi ya da kurum yok.

## Körlük kanıtı
- **Üretici:** Ayrı ve taze bir oturumda çalışan bir dil modeli. Kodu yazan oturumun bağlamını devralmadı. Tek girdisi brief'ti: tür listesi ve biçim şartnamesi. Brief'te Perde'nin test cümleleri ya da kalıpları yoktu.
- **Erişim:** Üreticiye boş bir dizin verildi. Dizin dışını okuması, MCP ve web kullanması yasaktı.
- **Transkript denetimi:** Çağrı özeti `reports/kor3/uretici-arac-cagrilari.txt` dosyasında; tam transkript yayımlanmadı (README, "This repository"). 27 araç çağrısı var: 18 Bash, 6 Write, 2 durdurma (kendi takılan arka plan komutu), 1 teslim. Bash ve Write çağrılarının hepsi `cd <üretim dizini>` ile başlıyor ya da o dizine yazıyor. Komutlarda ev dizini, proje ve not dizinleri ve başka bir `/tmp` yolu taraması 0 sonuç verdi. Read, Grep, MCP (not arama aracı dahil) ve web çağrısı **yok**.
- **Dürüst sınır:** Bu teknik bir yalıtım değil (bwrap değil), davranış kaydıyla kanıt. Üreticinin bağlamına genel talimat ve not dosyaları otomatik yüklenmiş olabilir. Bunlarda Perde için yalnız tek satırlık bir yol notu var; kod ya da kural yok.

## Sonuç
Toplam sızıntı **%9,7** (varlık), %9,7 (karakter), **%9,2** (değer sızıntısı). Yanlış alarm 8/637 (%1,3). Fazla maske %1,0.

| Tür | Varlık | Tam | Kısmi | Kaçan | Yakalama | Değer sızan | Yanlış alarm |
|---|---:|---:|---:|---:|---:|---:|---:|
| ADRES | 67 | 41 | 22 | 4 | %61,2 | 26 | 3 |
| TEL | 53 | 42 | 0 | 11 | %79,2 | 10 | 0 |
| TCKN | 43 | 38 | 0 | 5 | %88,4 | 5 | 0 |
| SAYAC | 48 | 44 | 1 | 3 | %91,7 | 3 | 1 |
| AD | 163 | 151 | 5 | 7 | %92,6 | 12 | 4 |
| KART | 35 | 33 | 0 | 2 | %94,3 | 2 | 0 |
| SOZLESME | 46 | 44 | 0 | 2 | %95,7 | 1 | 0 |
| TESISAT | 53 | 51 | 1 | 1 | %96,2 | 2 | 0 |
| VKN, IBAN, EPOSTA, PLAKA | 38 / 37 / 40 / 38 | tümü | 0 | 0 | %100 | 0 | 0 |

**Tür doğruluğu:** SOZLESME yakalandı ama 46'nın yalnız 21'inde türü doğru. TESISAT 73 tahmin aldı: numaralar maskeleniyor ama türler birbirine karışıyor. Bu maskeleme için sorun değil; tür raporlamak için sorun.

## Kaçanların deseni (koşudan sonra okundu, düzeltilmedi)
- **Noktalı gruplama:** TCKN `232.791.687.12` biçiminde, TEL `0559.707.78.03` biçiminde. Kaçan TEL ve TCKN'lerin çoğu bu. Set 1 ve 2'de bu biçim yoktu.
- **Sesli çağrı dökümü:** `0553 6588 405` gibi alışılmadık gruplama, sözcükle söylenen numara ("sıfır beş dört…"), gruplu kart ve TCKN.
- **Tireli üretici önekli sayaç:** `KRL-5168301573`, `BYL-47861723`, `LDG-361018989`. Boşluklu önek kuralı tireliyi kapsamıyor.
- **Adres:** 22 kısmi, yani adres kuyruğu yarım kalıyor. En zayıf tür bu.

## Set 1-2-3 karşılaştırması
| Ölçüm | Set | Kör mü | Sızıntı (varlık) | Değer sızıntısı | Yanlış alarm | TESISAT / SOZLESME / SAYAC | ADRES | TEL |
|---|---|---|---:|---:|---:|---|---:|---:|
| donuk-v1 | 1 (120 metin) | evet | %15,8 | yok | %4,2 | %100 / %60 / %100 | %100 | %100 |
| donuk-v2 | 2 (150) | evet | %12,6 | yok | %1,5 | %64,7 / %71,8 / %73,1 | %79,2 | %88,5 |
| donuk-v3 | 1 | **hayır** | %0 | %0 | %0 | %100 / %100 / %100 | %100 | %100 |
| donuk-v3 | 2 | **hayır** | %4,8 | %1,8 | %1,4 | %80,9 / %79,5 / %90,4 | %94,8 | %100 |
| **donuk-v3** | **3 (180)** | **evet** | **%9,7** | **%9,2** | **%1,3** | **%96,2 / %95,7 / %91,7** | **%61,2** | **%79,2** |

**Okuma:**
- Enerji numaralarındaki düzeltme gerçekten genelledi: kör sette %65–73'ten %92–96'ya çıktı.
- Açık sette görülen %4,8 kör sette %9,7 oldu. Fark, her yeni iskeletin yeni biçim getirmesinden: noktalı gruplama, sesli döküm, tireli önek.
- Kör sızıntı üç sette %15,8 → %12,6 → %9,7 diye düşüyor. Ama hiçbir kör sette %5'in altına inmedi.

## Satılabilir mi?
**Hayır, bugünkü hâliyle değil.** Ölçüt "enerji numaraları ≥%95" idi. SAYAC %91,7, yani eşiğin altında. Ayrıca her 10 kişisel veriden yaklaşık 1'inin değeri açıkta kalıyor (%9,2). TEL ve ADRES zayıf.

Bu hâliyle "müşteri verisi AI'a gitmeden maskelenir" sözü verilemez. Verilebilecek dürüst söz şu: "insan gözden geçirmesiyle birlikte ön maskeleme". Ya da kapsam dar tutulur: IBAN, EPOSTA, PLAKA, VKN'de %100; enerji numaralarında ≥%91.

## Sıradaki (öneri, yapılmadı)
1. Noktalı ve tireli gruplama, sözcükle söylenen rakam ve adres kuyruğunu düzelt. Set 3 bu düzeltmeden sonra kör sayılmaz; 4. kör set gerekir.
2. kvkk-pii ve TR NER modeliyle set 3'ü yan yana koş.
