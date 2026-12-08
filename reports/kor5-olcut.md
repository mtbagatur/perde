# Kör set 5 — önceden yazılı ölçüt (SON TUR)

Yazıldığı an: 03.12.2026 gece, donuk-v5 kodu yazılmadan ve set 5 üretilmeden önce.
Onay: 03.12 gece ("ölçütü önceden yazılı son tur EVET").

## Ölçütler (hepsi set 5 üzerinde, donuk-v5 değişmeden TEK koşu)
1. Enerji numaraları, her biri AYRI AYRI: TESISAT ≥ %95, SOZLESME ≥ %95, SAYAC ≥ %95 yakalama.
2. Değer sızıntısı ≤ %3 (perde/olcum.py "değer sızıntısı" metriği).
3. Sözlü TEL kaçağı = 0 (sözle/yazıyla söylenen telefon numaralarından açıkta kalan hiç yok).
4. Yanlış alarm ≤ %3.

## Karar kuralı
- Dördü de tutarsa: Perde "tek başına geçit" olarak sunulabilir.
- Biri bile tutmazsa: Perde "tek başına geçit" olarak SATILMAZ. Alternatifler: insan kontrollü yardımcı (ön maske + gözden geçirme) ya da dur.
- Altıncı tur yok.
- Koşudan sonra kod değiştirilmez; sonuç olduğu gibi reports/kor5-rapor.md'ye yazılır.
- Setler 1-4 kanıt sayılmaz (hepsi görülmüş/düzeltmede kullanılmış).

## Ek: ölçüm tanımları (03.12.2026 gece; donuk-v5 dondurulduktan sonra, set 5 AÇILMADAN ve koşudan önce)
Ölçütler değişmedi; yalnız nasıl hesaplanacakları sabitlendi.
- **Enerji numaraları:** `perde/olcum.py` tablosundaki "Yakalama" (tam yakalama / varlık). Kısmi yakalama kaçak sayılır. Eşik ham oranla karşılaştırılır (≥ 0,95).
- **Değer sızıntısı, yanlış alarm:** aynı çıktının toplam satırındaki oranlar (≤ 0,03).
- **Sözlü TEL kaçağı:** değerinde en az 3 sözlü rakam kelimesi geçen TEL varlıklarından tam yakalanmayanların (kısmi dahil) sayısı. Hesap: `reports/kor5/sozlu_tel.py` (girdi: koşunun JSON çıktısı ve set). Eşik: 0.
- **Koşu:** `bash reports/kor5/kos.sh` (`git archive donuk-v5`, sha256 denetimi, ikinci koşuyu reddeder).
- Set 5 kimliği: `data/kor-test-5.sha256`. Açık setlerde donuk-v5 (kanıt DEĞİL): set 2 %4,2 / değer %1,3 / YA %1,7; set 3 %0,8 / %0,6 / %1,1; set 4 %1,4 / %1,3 / %2,3.
