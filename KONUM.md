# Perde: konum metni

Perde hakkında yazılan her metin (README, site, teklif, paylaşım) bu sayfadaki cümleyle uyumlu olur.
Rakamların kaynağı: `reports/kor5-rapor.md` ve `sonuc/perde-donuk-v5-kor5.json`.

## Konum (TR)

Perde, Türkçe metindeki kişisel veriyi kural ve sözlükle bulup maskeleyen bir ilk süzgeçtir. Kod
dondurulduktan sonra açılan son kör sette 767 kişisel verinin 737'sini tam maskeledi (%96,1); 30'unu
kaçırdı, bunların 25'inde değerin kendisi açıkta kaldı. Koşudan önce yazılı dört ölçütün dördü de
tutmadığı için tek başına geçit değildir: çıktısı, ikinci bir katmandan ya da insan gözden
geçirmesinden geçmeden dışarı çıkmamalıdır. Kaçaklar işaretli gelmez, gözden geçiren her metni yine
okur. Perde maskeleme emeğini azaltır, okuma emeğini kaldırmaz.

## Position (EN)

Perde is a first-pass filter for personal data in Turkish text, built on rules and dictionaries. On the
last blind set, opened only after the code was frozen, it fully masked 737 of 767 items (96.1%) and
leaked 30; in 25 of those the value itself stayed visible. None of the four criteria written before the
run held, so Perde is not a gate on its own: its output should not leave your boundary without a second
layer or a human review. Leaks are not flagged, so the reviewer still reads every text. Perde reduces
the masking work, not the reading.

## Tek cümle

- TR: "Perde ilk süzgeçtir; arkasında ikinci bir katman ya da insan gözden geçirmesi gerekir."
- EN: "Perde is a first filter; it needs a second layer or a human reviewer behind it."

## Kullanılmayacak sözler

| Söz | Neden |
|---|---|
| "tek başına geçit", "standalone gate", "LLM gateway" | Önceden yazılı dört ölçüt tutmadı; karar kuralı bu sözü yasaklıyor (`reports/kor5-olcut.md`). |
| "KVKK uyumlu", "GDPR compliant" | Uyum bir sürecin özelliğidir; maskeleme aracı tek başına uyum sağlamaz. |
| "%100 korur", "kişisel veri dışarı çıkmaz" | Görülmemiş metinde yaklaşık her 100 varlıktan 4'ü kaçtı. |
| "anonimleştirme" | Maskeleme geri açılabilir; bu takma adlandırmadır. |
| Set büyüklüğü ve "sentetik" sözü olmadan yüzde | %96,1 yalnız 767 varlıklı sentetik set için doğrudur. |
| "gerçek veride denendi" | Gerçek müşteri metni hiç kullanılmadı. |

## Kullanılabilecek sözler (rakamın desteklediği)

- "ilk süzgeç", "ön maskeleme ve gözden geçirme"
- "Son kör sette 767 varlığın 737'si tam maskelendi (%96,1; sentetik veri)."
- "Beş kör turda sızıntı %15,8'den %3,9'a indi; son turda önceden yazılı dört ölçüt yine tutmadı."
- "TCKN, VKN, e-posta, kart, tesisat ve sayaç numarasında son kör sette kaçak yok (tür başına 36-57
  varlık; küçük örnek, sıfır kaçak güvencesi değildir)."
- "Kendi gördüğü sette %1,4, görmediği sette %3,9."

## Kime, ne için

- **Uygun:** Metni dışarıya ya da bir modele göndermeden önce elle maskeleyen ekip. Perde ilk geçişi
  yapar, gözden geçiren kalan kaçakları ve fazla maskeleri düzeltir.
- **Uygun değil:** Maskelenmiş metni kimse okumadan dışarı gönderen otomatik hat.

## Sonraki adım

Ad ve adres kaçakları sözlük ve kuralın sınırı. Model tabanlı katman ayrı bir iş; başlanmadı
(`reports/c-notu.md`).
