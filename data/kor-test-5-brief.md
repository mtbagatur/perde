GÖREV: Türkçe kişisel veri tanıma araçlarını sınamak için TAMAMEN SENTETİK, etiketli bir test seti üret. Konu: Türkiye'de bir elektrik dağıtım/perakende şirketinin müşteri, saha, hukuk ve finans yazışmaları. Gerçek kişi, gerçek kurum iletişim bilgisi yok. İnternete bakma; yalnız sana verilen dizinde çalış, dizin dışındaki hiçbir dosyayı okuma ya da listeleme.

ÇIKTI (kabul ölçütü; hepsi sağlanmadan bitirme):
1. Tek dosya: ./kor-test-5.jsonl, 200 satır. Satır: {"id": "K5-001", "kanal": "...", "text": "..."}. Başka dosya bırakma (yardımcı betikleri sonunda sil).
2. Kişisel veriler text içinde satır içi etiketli: <AD>, <TCKN>, <VKN>, <IBAN>, <TEL>, <EPOSTA>, <ADRES>, <TESISAT>, <SOZLESME>, <SAYAC>, <PLAKA>, <KART>. Etiketler iç içe olmaz, her açılan kapanır.
3. Etiket YALNIZ değeri kapsar: önündeki/arkasındaki bağlam kelimesi, noktalama, ad ekleri ('ın, 'dan, -lar), unvanlar (Bey, Hanım, Av., Dr.) ve telefonun dahili numarası etiket dışında kalır. Adres etiketi adresin tüm parçalarını (mahalle/köy, cadde/sokak, bina/site/han adı, no, kat, daire, ilçe, il, posta kodu) kapsar; "adresinde", "adresli" gibi kelimeleri kapsamaz.
4. Her metin tek tek, elle yazılmış gibi: şablon + rastgele doldurma YASAK; iki metnin iskeleti (etiketli kısımlar <TUR> ile değiştirilmiş hâli) aynı olamaz. Varlıklar cümlenin içinde doğal yerde geçer; metnin sonuna varlık listesi EKLEME. Yer tutucu ({AD} vb.) kalmaz.
5. Kanallar (10 kanal × 20 metin, dilleri birbirinden belirgin farklı):
   a) SMS ile gelen müşteri yanıtları ve kısa mesaj bildirimleri (çok kısa, kısaltmalı, Türkçe karaktersiz olabilir);
   b) şikâyet sitesi / sosyal medya özel mesajı (öfkeli, uzun tek paragraf, büyük harfle bağırma olabilir);
   c) web arıza ihbar formunun ham dökümü (alan adları ve değerleri karışık, bazı alanlar boş, "|" ya da sekme ayraçlı);
   d) icra / noter / avukat yazısı (resmî, esas no ve dosya no'ları bol);
   e) vardiya devir notu / ekip içi toplantı tutanağı (maddeli, iç kısaltmalar);
   f) telefon görüşmesinin otomatik konuşma-metin dökümü (ASR): noktalama az ya da yok, küçük harf, "ee", "şey" gibi dolgu sözcükleri, rakamlar çoğunlukla SÖZLE ve farklı gruplamalarla söylenmiş ("sıfır beş yüz…", "beş yüz otuz iki", ikişer ikişer vb.);
   g) KVKK / bilgi edinme başvuru dilekçesi (başvurucu kendi bilgilerini yazar);
   h) kaçak / usulsüz elektrik tespit tutanağı (teknik, alan: değer satırları, büyük harf başlıklar);
   i) tahsilat / mutabakat tablosundan yapıştırılmış satırlar (sütunlar sekme ya da noktalı virgülle, başlık satırı olabilir);
   j) bayi / tahsilat noktası ile bölge ofisi arasındaki e-posta (yarı resmî, imza bloklu).
   Her metin 1-6 cümle ya da 1-8 satır.
6. Değer üretimi: numaraları Python'la rastgele üret (sabit dizi, artan dizi, 000…, 123… gibi dejenere değer YOK), sonra metne yerleştir. Her değer benzersiz.
   - TCKN: 11 hane, ilk hane 0 değil, resmi sağlama algoritmasını KASITLI TUTMAYAN değerler (kontrol: geçerlilik %0). Yazımda çeşitlilik serbest.
   - VKN: 10 hane, rastgele (sağlama zorunlu değil).
   - IBAN: TR + 24 rakam, mod-97 geçerli; yazımda çeşitlilik serbest.
   - KART: 16 hane, Luhn geçerli; yazımda çeşitlilik serbest. Maskeli kısmi kart (ilk 6 + yıldız + son 4) geçebilir: bunu ETİKETLEME.
   - TEL: Türkiye cep ve sabit hatları; insanların gerçekte yazdığı/söylediği bütün biçimler. Bazen "dahili N" (dahili etiket dışı). En az 15 telefon numarası sözle söylenmiş olsun (farklı gruplama ve okuma biçimleriyle; etiket sözle yazılmış numaranın tamamını kapsar). Bilinen gerçek numara kullanma.
   - EPOSTA: ASCII, uydurma alan adları; geçerli biçim.
   - PLAKA: Türkiye plakası (il kodu 01-81 + 1-3 harf + 2-4 rakam), farklı yazımlar.
   - TESISAT, SOZLESME, SAYAC: şirkete göre değişen biçimler, 7-14 hane; sayaç seri numaralarının bir kısmında harfli üretici öneki. Bu üç türün yaklaşık yarısı açık bağlam kelimesi OLMADAN geçsin; kalanında birbirinden farklı ifadeler.
   - AD: en az 100 farklı ad-soyad; yaygın, az yaygın, bölgesel, Kürtçe, Arapça, Lazca/Gürcü, Balkan, Çerkez kökenli, modern adlar; soyadı sıradan bir kelime olanlar (ör. bir doğa ya da renk kelimesi); tek ad, iki adlı, üç parçalı; büyük harf, küçük harf, Türkçe karaktersiz yazım; kayıt biçimleri; ekli kullanım.
   - ADRES: en az 70 farklı adres; il/ilçe çeşitli; kısaltmalı ve kısaltmasız; köy/mezra/yayla/mevki, site/blok/rezidans, organize sanayi, çarşı/han/pasaj, kampüs/hastane yerleşkesi gibi biçimler; tek satır, virgüllü ve çok satırlı yazım; posta kodu bazen.
7. Her tür en az 35 kez geçsin; toplam en az 700 etiketli varlık.
8. Zorlayıcılar (ETİKETLENMEZ; metinlerin en az yarısında en az biri): tutar, kWh, tarih ve tarih aralığı, saat, başvuru/fatura/iş emri/dosya/esas numarası (uzun rakamlılar dahil), mevzuat madde numarası, kurum ve şirket adları, ad olarak da kullanılan sıradan kelimeler, yer adı geçen ama kişiyi göstermeyen ifadeler (bölge müdürlüğü, trafo merkezi adı), kurumsal kısa hatlar, maskeli kısmi kart ve kısmi gizlenmiş TCKN, teknik kodlar (trafo, fider, pano, modem seri gibi şirket varlıkları), versiyon/ürün kodları.
9. Sonunda bir Python kontrolü çalıştır ve çıktısını yaz: satır sayısı, etiket dengesi, tür başına adet, kanal başına adet, benzersiz ad/adres sayısı, TCKN sağlama geçerliliği (%0 olmalı), IBAN mod-97 ve uzunluk, KART Luhn (%100), sözle yazılmış TEL sayısı (≥15), aynı iskeletli metin sayısı (0), "{" içeren metin (0), etiket içinde bağlam kelimesi geçen varlık sayısı (0 olmalı). Eşik tutmuyorsa düzelt, yeniden çalıştır.
