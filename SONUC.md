# Perde: sonuç (ara durum, 30.11.2026)

> **Güncel durum (03.12.2026 gece, son tur):** Kör set 5'te `donuk-v5`, önceden yazılı dört ölçütün dördünü de tutturamadı:
> sızıntı %3,9; değer sızıntısı %3,3 (eşik %3); yanlış alarm %4,5 (eşik %3); SOZLESME %92,5 (eşik %95; TESISAT ve SAYAC %100);
> sözlü telefon kaçağı 2 (eşik 0). Perde "tek başına geçit" olarak satılmaz; altıncı tur yok.
> **Karar (03.12.2026):** Konum "ilk süzgeç": Perde, ikinci bir katman ya da insan gözden geçirmesiyle birlikte kullanılır.
> Kural geliştirme park edildi. Model tabanlı katman ayrı bir iş; başlanmadı.
> Güncel metin: `README.md` ve `KONUM.md`; sonraki adım notu: `reports/c-notu.md`.
> Rapor: `reports/kor5-rapor.md`; ölçüt: `reports/kor5-olcut.md`; kör set 4: `reports/kor4-rapor.md`.
> Aşağısı 30.11-03.12 tarihçesidir ve o günkü dille durur ("geçit", "satılabilir mi" gibi sözler bugünkü konum değildir).
> Beş setin beşi de artık kör değil.

## Ne
Türkçe metinde 12 tür kişisel veriyi bulan ve modele gitmeden önce maskeleyen, yanıtı geri açan
bağımlılıksız bir Python paketi. Enerji dağıtım diline özgü tesisat, sözleşme hesabı ve sayaç
numaralarını da tanır. Kritik veri (TCKN, IBAN, kart) varsa istemi yerel modele yönlendirir.

## Neden
Regüle sektörlerde bulut LLM kullanmanın önündeki ilk soru "kişisel veri dışarı çıkıyor mu?".
Piyasadaki Türkçe maskeleyicilerin bağımsız ölçümü yok; satıcı beyanı var. Burada beyan değil,
kod dondurulduktan sonra açılan bir set üzerinde ölçüm var.

## Ölçülen sonuç: kör set 1 (kod `donuk-v1` = a16e412'de donduruldu, set sonra açıldı)
120 metin, 480 etiketli varlık (her tür 40). Ham sonuç: `sonuc/perde-donuk-v1.json`.

| Tür | Varlık | Tam yakalama | Kısmi | Kaçan | Yanlış alarm |
|---|---:|---:|---:|---:|---:|
| TCKN, TEL, ADRES, TESISAT, SAYAC, PLAKA, KART, VKN | 40'ar | %100 | 0 | 0 | ADRES 19, diğerleri 0 |
| AD | 40 | %75 (30) | 0 | 10 | 0 |
| EPOSTA | 40 | %75 (30) | 10 | 0 | 0 |
| SOZLESME | 40 | %60 (24) | 0 | 16 | 0 |
| IBAN | 40 | **%0** | 21 | 19 | 0 |

- **Toplam sızıntı: %15,8** (76/480 varlık; karakter bazında %13,8).
- Yanlış alarm: 19/454 tahmin (%4,2), hepsi tek cümle ("mesajında sokak lambalarının").
- Fazla maske: kişisel olmayan karakterlerin %2,1'i.
- Tür ayrımı zayıf: VKN'lerin 16/40'ı, sayaçların 20/40'ı, sözleşmelerin 0/24'ü doğru türle
  etiketlendi; kalanı maskelendi ama "TESISAT" diye.

Kaçanların nedeni (hepsi sette doğrulandı):
1. IBAN: setteki 40 IBAN 28 karakter (TR + 26 rakam; gerçek TR IBAN 26 karakter). Tanıyıcı tam
   24 rakam istiyordu, hiçbirini IBAN saymadı. Hatalı yazılmış IBAN'ı kaçırmak gerçek bir açık.
2. SOZLESME: önceki cümledeki "fider/madde" kelimesi, cümle bittiği hâlde numarayı "zararsız" saydırdı.
3. AD: sözlükte olmayan, küçük harfle yazılmış tek bir ad ("duru …") 10 metinde tekrar ediyor.
4. EPOSTA: "i̇" (i + birleşen nokta) ile başlayan tek adresin ilk harfi açıkta kaldı, 10 tekrar.

## Düzeltme sonrası (`donuk-v2` = 3aefa2a) — KÖR DEĞİL
Aynı sette sızıntı %0, yanlış alarm 0/480 (`sonuc/perde-donuk-v2-kor1-ACIK.json`). Bu rakam
başarı kanıtı sayılmaz: hatalar bu sete bakılarak düzeltildi. Geçerli ölçüm için açılmamış
ikinci bir set gerekir (aşağıda).

## 03.12: set 1 TCKN değişimi ve `donuk-v3`
- Set 1 ve geliştirme setindeki checksum-geçerli TCKN'ler (gerçek kişiye denk gelebilirdi) sağlaması bozuk
  değerlerle değiştirildi. Yeni set 1'de v1 sızıntısı %20,0 (eski %15,8), v2 %4,2 (eski %0): gruplu ve
  bağlamsız TCKN yalnız sağlamayla yakalanıyordu. Ayrıntı: reports/denetim-2026-12-03.md §3.
- `donuk-v3`: set 2 açıldıktan sonra yapılan düzeltmeler. **Set 1 ve set 2 artık kör değil.**
  Set 2'de sızıntı v2 %12,6 → v3 %4,8 (varlık); yeni ikinci ölçü "değer sızıntısı" v2 %8,1 → v3 %1,8.
  Geçerli ölçüm yalnız set 3'tür (reports/kor3-rapor.md).

## Sınırlar
- Veri sentetik; ayrı bir oturumda çalışan bir dil modeli üretti. Gerçek müşteri metni yok.
- Kör set 1 zayıf: 120 metin yalnız 15 cümle iskeletinden oluşuyor; 4 farklı ad, 4 adres, 4 e-posta,
  1 plaka var. Varlıklar cümle içinde değil, sona liste olarak eklenmiş; bazı metinlerde
  doldurulmamış "{AD}", "{TESISAT}" kalmış; VKN'lerin 24/40'ı kontrol hanesini tutmuyor.
  Yani bu set ad/adres tanımayı ve bağlamla tür ayrımını neredeyse hiç sınamıyor.
- Ad ve adres sözlük + kuralla bulunuyor; sözlük dışı, küçük harfli ve bağlamsız adlar kaçar.
- Açık kaynak karşılaştırma (Presidio TR, hushmark, tr-pii-detect) henüz YAPILMADI.
- İkinci kör set henüz yok: üretici modele verilen görev dosya üretmeden bitti
  (brief: `data/kor-test-2-brief.md`). Brief'i Perde'yi yazan yazdı; bu da bir yanlılık kaynağı.
- Geçidin model tarafı sahte modelle test edildi; gerçek LLM çağrısı yapılmadı.

Testler: 84 geçti (`pytest`). Yeniden üretim: README'deki "Reproduce" bölümü.
