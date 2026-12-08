# Perde kör set 2 — donuk-v2 (03.12.2026)

**Kör mü:** Evet. Set, Perde kodunu ve kurallarını görmeyen ayrı bir dil modeli (5 parça × 30 satır, boş dizinler) tarafından üretildi. Kod `donuk-v2` (3aefa2a) olarak değiştirilmeden bir kez koşuldu; sonrasında kural düzeltilmedi. Setin içeriğini okuyup kural ayarlayan olmadı.
**Set:** `data/kor-test-2.jsonl`, 150 metin, 983 varlık, sha256 `data/kor-test-2.sha256`. Ham çıktı: `reports/kor2-ham-cikti.txt`, `sonuc/perde-donuk-v2-kor2.json`.
**Sentetik:** TCKN'lerin hiçbiri checksum'dan geçmez (0/117), gerçek kişiye denk gelmez.

## Sonuç
Toplam sızıntı **%12,6** (varlık), **%7,3** (karakter). Yanlış alarm 14/947 tahmin (%1,5). Fazla maske %0,8.

| Tür | Varlık | Sızıntı (kısmi+kaçan) | Yakalama | Yanlış alarm |
|---|---:|---:|---:|---:|
| TESISAT | 68 | 24 | %64,7 | 5 |
| SOZLESME | 39 | 11 | %71,8 | 0 |
| SAYAC | 52 | 14 | %73,1 | 0 |
| ADRES | 96 | 20 | %79,2 | 0 |
| AD | 155 | 27 | %82,6 | 3 |
| TEL | 87 | 10 | %88,5 | 2 |
| PLAKA | 38 | 3 | %92,1 | 2 |
| TCKN | 117 | 9 | %92,3 | 0 |
| VKN | 114 | 6 | %94,7 | 2 |
| IBAN, EPOSTA, KART | 90 / 42 / 85 | 0 | %100 | 0 |

## Yorum (düzeltme yapılmadı)
- Kör set 1'deki %0'lık "düzeltme sonrası" sonuç genellemedi: gerçek kör sızıntı %12,6. Zayıf noktalar enerji dağıtım numaraları (tesisat, sözleşme, sayaç; bağlam kelimesiz geçenler dahil) ve ad/adres çekimleri.
- Tesisat: yalnız 36/68 tür doğru, 117 tahmin; numara türleri birbirine karışıyor, tür etiketi güvenilmez.
- TCKN: 108 tam yakalandı ama yalnız 69'u TCKN olarak etiketlendi (checksum'sız değerler başka türe düşüyor; maskelenmesi yeterli, etiketi değil).
- Set notu: bir satırda (K2-101) üretici `</TEL>` kapatmayı unutmuştu; yalnız bu kapatma eklendi, içerik aynı (ölçümden önce).
- Bu setle kural düzeltilirse o sonuç "kör değil" sayılır. Kod değişmedi.
