# Perde C: model tabanlı katman (not, 04.12.2026)

**Başlanmadı.** Bu sayfa yalnız kapsamı ve ön koşulları yazar. Kurallar `donuk-v5`'te donuk kalır, konum
"ilk süzgeç" olarak kalır. Takvim ayrı planda.

## Kapsam
- Kuralların üstüne, ad ve adres için yerelde çalışan bir Türkçe varlık tanıma (NER) modeli eklenir.
- Kapsam dışı: yeni kural turu, bulut API'si, gerçek müşteri verisi.
- Açık soru: kural ile model çelişince hangisi geçerli? Birleşim yakalamayı da yanlış alarmı da artırır.
  Seçim ölçütten önce yazılır.

## Hangi kaçakları çözmesi beklenir (varsayım, ölçülmedi)
- **Beklenen:** kör set 5'teki 25 değer sızıntısının 19'u (AD 9, ADRES 10): sözlük dışı ya da sıradan
  kelime olan adlar, küçük harfli konuşma dökümü, kurumla bölünen ya da anahtar kelimesiz adresler.
  Bir de 16 AD yanlış alarmının 11'i: şirket, kurum ve marka adının, yer ve köken sözcüğünün kişi
  sanılması.
- **Model işi değil (kural ya da politika):** eğik çizgili sözleşme numarası, `işlem:` ve `talep:`
  istisnası, çift boşluklu plaka (6 değer sızıntısı); "artı" ve "TR" öneki; kişisel olmayan numaraların
  maskelenmesi (18 yanlış alarm).

## Ne gerekir
1. **Taban ölçüm.** Açık kaynak Türkçe kişisel veri modelleri (`reports/denetim-2026-12-03.md` §5) beş
   açık sette Perde ile yan yana ölçülür: `python -m perde.olcum set.jsonl --tahmin t.jsonl`. Bu adaylar
   henüz hiç koşulmadı.
2. **Yerel kurulum.** Model ortamı kurulu değil; bellek dar, model işlemcide çalışmalı.
3. **Yeni kör set.** Beş set de açık, artık geliştirme verisi. Altıncı set teknik olarak yalıtılmış bir
   üreticiyle alınır.
4. **Önceden yazılı ölçüt, tek koşu.** Taban çizgisi `donuk-v5`'in kör set 5 rakamları: sızıntı %3,9;
   değer sızıntısı %3,3; yanlış alarm %4,5; AD %95,9; ADRES %86,5.
5. **Lisans.** Model ve eğitim verisi ticari kullanıma izinli olmalı.
