"""Sözlükler: ad, soyad, il, durak kelimeler. Hepsi sadeleştirilmiş (küçük harf, ASCII) biçimde."""

from .metin import sade


def _k(s: str) -> frozenset[str]:
    return frozenset(sade(w) for w in s.split())


ADLAR = _k("""
ahmet mehmet mustafa ali hüseyin hasan ibrahim ismail osman yusuf murat ömer ramazan halil
süleyman abdullah mahmut recep salih fatih kadir emre hakan adem kemal yaşar bekir musa metin
serkan orhan burak gökhan furkan mert emin enes yunus kerem can cem cemal cengiz cihan çağlar
çetin davut doğan durmuş ekrem emrah engin ercan erdem erdal erdoğan eren ergin erhan erkan
erol ersin ertuğrul eyüp fahri faruk ferhat fikret fuat gürkan hamza harun haydar hayri hikmet
ilhan ilker ilyas irfan isa kaan kamil kenan koray kürşat levent mesut mevlüt muhammed muhammet
muharrem muhsin necati necip nedim nihat niyazi nuri oğuz oğuzhan okan oktay onur orçun özcan
özkan rıza rıdvan sabri sadık sami samet sedat sefa selahattin selim semih serdar serhat sinan
soner şaban şahin şakir şükrü taha tahir tamer taner tarık tayfun tolga tuncay turan turgut
uğur ufuk ümit ünal veli volkan yakup yavuz yiğit yılmaz yüksel zafer zeki ziya bayram bülent
celal cevdet coşkun cumali dursun ensar erdinç fehmi ferit fevzi gökay güven hüsnü kazım mehdi
mücahit münir nail nazım necmettin nurettin rafet rasim remzi resul sait satılmış seyfettin
şevket şeref tevfik vedat yasin zekeriya ayhan aykut aytaç batuhan berkay bora buğra doğukan
efe egemen emirhan görkem kutay oğulcan onurcan tunahan umutcan yağız alper alparslan anıl
arda atakan baran berat berk bilal bünyamin cüneyt emir ensar halit hüsamettin kağan mete
fatma ayşe emine hatice zeynep elif meryem şerife sultan zehra hanife merve havva zeliha esra
fadime özlem hacer yasemin hülya cemile sevim gülsüm leyla dilek büşra aysel songül kübra
halime esma aynur ayten tuğba rabia sevgi kadriye gülşen şükran arzu filiz nurcan sibel
gülay derya döndü hava pınar nuray serpil tülay ebru aslı burcu gamze ceren selin seda sema
canan nesrin nermin nurten neslihan nihal nilüfer nur nuran perihan reyhan saadet sabriye
saniye selma semra serap sevda sevil sevgül şule şeyma tuba türkan ümmühan vildan yeter
yıldız zübeyde gül gülcan güler gülizar gülten hanım hilal hüsniye ilknur kader kezban lale
melek meliha meltem mine müzeyyen nazlı necla nezahat özge öznur rukiye safiye sevinç şenay
bahar başak betül birgül damla didem duygu ece ecem eda ezgi feride ferda figen funda gizem
gönül hande ipek irem kevser melike melis nagihan necibe pelin rukiye sinem şebnem tuğçe
yeşim zerrin azra beyza buse cansu dilara ebrar ela eylül hümeyra ilayda nisa rümeysa sena
sude şevval zümra ayşegül ayşenur fatmanur elifnur zeynepnur gülşah hatun asiye bedriye
deniz umut barış savaş özgür güneş toprak yağmur ekin evren ülkü ilkay olcay songül aydın
abdulkadir abdülkadir abdurrahman abdulkerim abdülkerim abdulaziz abdulhamit abdulsamet
abdulbaki abdullatif muhittin şehmus rojda berfin azad welat dilan zilan hevin rojin mazlum
mahsum şirvan şivan siraç nevzat hamit hamdi cuma fırat dicle rojhat reber berzan heval ciwan diyar
bawer hejar agit şiyar kawa serhado rizgar dılşad mirza hüseyni seyithan abdulselam abdulmecit
abdulvahap abdulgani abdurrezzak ahmed mohammed mohamed muhammad omar umar yousef yusuf khaled
halid hamid hassan hussein karim mahmoud mustafa nabil rami samir tarek walid ziad
emirhan eymen miraç kerem yusuf alparslan aybars ayberk berkant çağan doruk efe erkut eray
ilkay kaan kutlu mirza ozan selçuk sercan taylan tuğrul utku volkan yusuf yunus emre
şiyar diyar memduh sıddık seyithan bedirhan mehmetali ferzende hasip nezir şeyhmus medeni
süleyman selman sabahattin sebahattin şemsettin şerafettin zeynel zülküf zülfü nevzat
necdet nejat nusret orhun osmancan ozan özgün polat rahmi raşit refik reşat reşit ruhi
sacit saffet safa sefer selami sezai sezgin şenol tacettin talat talha tarkan teoman timur
tuncer tunç turgay tufan uğurcan vahit vahap vecdi yahya yalçın yaşar yekta zihni
abdülaziz adil adnan agah akif alaattin alican alpay arif asım atilla avni aziz bahadır
bahattin bahri behçet bedri berkan birol burhan caner celil cumhur çağatay dilaver
dinçer ejder elvan emrullah ercüment ergün erşan esat ethem eşref fazıl ferdi feyzullah
gazi gökmen güngör habib hacı halim haluk hanifi hayati hıdır hilmi hulusi hüsamettin
idris ihsan imdat iskender izzet kasım kutlu lütfi lütfü mahir mahsun mansur mazhar
melih memet mithat muammer muzaffer mümtaz naci nadir nafiz naim namık nazmi neşet nizamettin
nurullah oktay
duru ada defne asya elvin ecrin eymen miraç aras çınar poyraz rüzgar atlas alp alperen
ömür ayaz kuzey güney doruk tuna bartu berke kıvanç tolunay ege mira lina nehir masal
ilkim ilke ezel zehra miray almila yaren beren ceylin nil su naz irmak ırmak simge sıla
ayla aylin aysun ayça aynur bahriye belgin bengü berna beste bilge binnaz birsen cahide
cennet çiğdem demet dudu elçin emel fatoş fehime feray fidan gonca gülden gülhan gülsen
gülseren gülsün güzide hamide hatun hayriye hediye huriye hürü ilkay inci jale kamile
keziban lütfiye makbule mediha mehtap melahat menekşe mukaddes muazzez müge mürüvvet
müzeyyen naciye nadide nalan naime naz nazan nazife nebahat necmiye nergis nevin nigar
nilay nilgün nimet nuriye nurhan nursel olcay oya özden pakize peri raziye remziye
sabiha sakine sebahat seher selda selvi sevcan sevtap seval sıdıka suna suzan şadiye
şahika şaziye şengül şerife şermin tenzile tülin ülker ümran vahide yadigar yonca
zahide zekiye zeynep ziynet züleyha zümrüt berivan gülistan rojbin evin newroz zozan
nurgül nurgul delal jiyan rojen ronahi dilşa beritan zelal nupelda bese xezal ruken hêvî hevi
layla leila fatima fatma aisha aişe amina mariam maryam nour noor salma yasmin zainab zeynep
asel asya azra defne elif eslem hiranur zehra nisanur ecrin almina belinay ebrar meryem
gülbahar gülnaz gülhan nurşen serpil songül şükriye ümmügülsüm zeliha hatun naciye
""")

# Aynı zamanda sıradan kelime olan adlar: tek başına geçerse ad sayılmaz.
BELIRSIZ_ADLAR = _k("""
deniz umut barış savaş özgür güneş toprak yağmur ekin evren ülkü güven can hava sultan yeter
kader gül nur yıldız hanım melek bahar başak damla duygu ipek gönül lale mine sevgi dilek
arzu derya pınar aydın onur doğan şahin yılmaz kaya ufuk zafer bayram ramazan recep şaban
musa isa eylül hilal sevda sevinç ela sena güler yüksel ünal coşkun durmuş satılmış kamil
sadık sami veli efe mert emin kadir ali nilüfer çağrı gazi hacı kasım kutlu inci naz peri
seher selvi fidan gonca hediye menekşe yonca zümrüt evin newroz dudu elvan adil aziz bilge
safa sefer polat tunç ozan timur nergis nadir mahir
duru ada asya aras çınar poyraz rüzgar atlas alp ömür ayaz kuzey güney doruk tuna ege
nehir masal ilke ezel nil su ırmak irmak simge sıla
fırat dicle cuma
""")

SOYADLAR = _k("""
yılmaz kaya demir şahin çelik yıldız yıldırım öztürk aydın özdemir arslan doğan kılıç aslan
çetin kara koç kurt özkan şimşek polat özcan korkmaz çakır erdoğan yavuz can acar şen aktaş
güler yalçın güneş bozkurt bulut keskin ünal turan gül özer işık kaplan avcı sarı tekin taş
köse yüksel ateş aksoy coşkun kurtuluş karaca uysal türk altun uçar karakaya gündüz bayram
güven duman erdem uzun ay akın aydoğan çiftçi demirci tunç bal balcı başaran bilgin bozdağ
candan ceylan çınar dağ demirel demirtaş dinç durmaz ekinci er eren ergün erkan ersoy ertürk
genç gök gökçe güçlü gümüş günay güngör gür karabulut karadağ karademir karakuş karataş
kaçar keleş kocabaş kocaman kurnaz mutlu oral orhan önal özbek özgür özkaya öztekin pekdemir
sarıkaya savaş sezer soylu sönmez şeker tan tanrıverdi taşkın temiz toprak topal tuna tuncer
türkmen uslu uyar uzunoğlu varol yaman yazıcı yiğit yurt zengin akbulut akgül akkaya akman
albayrak altıntaş arıkan atalay ateşoğlu aygün babacan baysal bektaş bingöl bozkır çakmak
çalışkan çoban dalkılıç dursun elmas eroğlu gedik gökmen hazar ince kalkan karagöz kocatürk
metin oğuz okur öner özyurt sağlam selvi sevim soysal şanlı tatlı topçu ulusoy yalın yıldıran
zorlu akar altın altınok bağcı baran başar bayrak biçer boz bozan çağlar çevik dede deniz
doğru ekici emre gezer gündoğdu gürbüz ilhan kahraman karaman kart kılınç kocabay memiş
mercan nazlı odabaşı özel özen sevinç şener tok tosun uğur ulutaş vural yalçınkaya yaşar
dicle öz ekinci aras baran tekin şahin karaca kocatürk aksoy koç tunç yazıcı ay
""")

SOYAD_EKLERI = ("oglu", "gil", "soy", "turk", "kaya", "demir", "tas", "dag", "kan", "er", "han")

ILLER = _k("""
adana adıyaman afyonkarahisar afyon ağrı amasya ankara antalya artvin aydın balıkesir bilecik
bingöl bitlis bolu burdur bursa çanakkale çankırı çorum denizli diyarbakır edirne elazığ
erzincan erzurum eskişehir gaziantep giresun gümüşhane hakkari hatay ısparta mersin içel
istanbul izmir kars kastamonu kayseri kırklareli kırşehir kocaeli konya kütahya malatya
manisa kahramanmaraş maraş mardin muğla muş nevşehir niğde ordu rize sakarya samsun siirt
sinop sivas tekirdağ tokat trabzon tunceli şanlıurfa urfa uşak van yozgat zonguldak aksaray
bayburt karaman kırıkkale batman şırnak bartın ardahan ığdır yalova karabük kilis osmaniye
düzce antep izmit
""")

# Ad uzatmasını ve adres geri taramasını durduran kelimeler.
DURAKLAR = _k("""
bey hanım hanim beyin hanımın abone abonesi abonemiz müşteri müşterimiz sayın isimli adlı
adına ve ile veya için ama fakat ancak tesisat tesisatı sözleşme sayaç sayacı fatura faturası
elektrik enerji kesinti arıza ihbar şikayet talep başvuru çağrı kayıt bilgi no nolu numara
numarası numaralı tc tckn vkn iban tel telefon cep gsm eposta mail adres adresi adresim
adresinde adresine adresli adresindeki ikamet oturan oturuyorum bulunan olan yer yerde
tarafından aradı arandı bildirdi iletti istedi geldi gitti yapıldı edildi edilmiştir
yapılmıştır tarih tarihli tarihinde saat gün ay yıl bugün dün yarın merhaba selam iyi günler
teşekkürler rica lütfen acil saha ekip ekibi trafo fider hat direk pano kaçak tutanak tespit
ödeme borç tutar tl kwh daire kat blok mahalle mahallesi mah cadde caddesi cad sokak sokağı
sok bulvar bulvarı apt apartmanı site sitesi köy köyü ilçe ilçesi il ili merkez bölge
kimlik vergi dairesi plaka plakalı araç kart kartı kredi banka hesap hesabı şube iade
bu şu o bir ben biz siz onlar benim bizim adım ismim kendisi kişi şahıs yetkili vekil eşi
oğlu kızı babası annesi kardeşi sahibi kiracı malik ev işyeri dükkan bina konut ticarethane
dedaş bedaş ayedaş tedaş edaş epdk cimer kvkk whatsapp sms müdürlüğü müdürü şefi şefliği
operatör temsilci teknisyen usta mühendis avukat av dr doç prof not konu ek ref
ocak şubat mart nisan mayıs haziran temmuz ağustos eylül ekim kasım aralık pazartesi salı
çarşamba perşembe cuma cumartesi pazar dönem dönemi tüketim endeks okuma kesme açma
şirket şirketi firma firması ltd şti aş anonim limited holding enerji dağıtım perakende
ticaret sanayi inşaat tekstil market gıda belediye belediyesi üniversitesi hastanesi okulu
camii bankası bank müdürlük vd amca teyze abi abla dayı hoca değil yok var evet hayır
hizmetleri hizmeti temsilcisi ilişkileri memnuniyeti numarası bilgileri kaydı durumu
konum lokasyon teslim borçlu alacaklı
dicle toroslar başkent boğaziçi uludağ sakarya meram akdeniz gediz aras fırat çoruh vangölü
""")

ADRES_DURAKLARI = DURAKLAR - _k("merkez bey hanım gün ay yıl il ilçe köy")


# donuk-v4: ad sözlüğü genişletmesi (kör set 3 kaçakları adların sözlükte olmamasından; liste bölgesel
# ve kuşak çeşitliliğiyle genişletildi). Sıradan kelime de olanlar BELIRSIZ_ADLAR'a eklendi.
ADLAR = ADLAR | _k("""
abdi abidin abuzer adalet afet afife ahu akin alev alime alize altan amine arife arslan asaf
asuman atif atiye ayfer aygul aygun aysima aysu aytekin aytul azime bayezid bedia bedrettin
behiye behzat belma benan berrin besime beyhan bihter bilgehan bircan burcin cafer cagla
canberk cansel cavit cebrail cemalettin cemil cemre cevahir ceyda ceylan cihangir cuneyd
demirhan derin dervis dilber dilovan dundar durdane ebu ebubekir edibe edip eflin elanur elmas
ender enis ergul ertan esen eser esila esin eyyup fadil fahrettin fazilet ferhan fethi fevziye
fikriye firdevs gaffar gani gaye gazal gulbin gulcihan guldane guldeniz gulfem gulnur gultekin
gulumser gunay guray gursel habibe hadi hafize hakki halis hamdullah hamiyet hanefi harika
hasbi hasret hayrettin hazal hezal hicran hilmiye hira ikbal ilkiz isik isil ismet izzettin
kadem kadri kamuran karani kemalettin kerime kiymet kubilay kudret latife lokman macit mahinur
mahmure mehdiye mehmetcan melda menderes meral merdan mestan meva mevlude mihriban mikail
mizgin mualla muhterem mukadder mursel muslum mustafakemal nazmiye nebi nedime nefise nese
nesibe nesim nevriye nezaket nezihe nihan nurdan nurhayat oguzcan oyku pembe peyami rahime
rasime reside rifat roza rustu ruveyda saim salim samiye sefik sefika sehriban semiha semsi
serdal serra sertac seyfi seyhan seyit seyyit sezen sirin sirri sozdar sumeyye tahire tahsin
talip tayyar tayyip tezcan ulfet ummet unzile ural vehbi vesile veysel vicdan vural yeliz
yildiray zahit zekai zeyno zubeyir zuhal zuhre zulal
""")
BELIRSIZ_ADLAR = BELIRSIZ_ADLAR | _k("""
isik elmas nese adalet harika pembe esen derin kudret hasret gaye nehir afet arslan ceylan altan
vicdan fazilet nezaket ummet kiymet ikbal sirin hadi eser ural menderes demet seyhan cemre
""")
