# Yapay yazım hataları Türkçe kullanıcı yorumlarına ne kadar aktarılıyor?

Bu çalışma üç sınıflı duygu analizinde bir artırma stratejisinin yararını, sözcüğün hangi bölümünün değiştiğini ve tahminden önce yapılan düzeltmenin etkisini ölçer. BERTurk birincil encoder, Türkçe ELECTRA tekrarlama modeli, karakter dizilerine dayalı doğrusal SVM ise farklı bir temsil kullanan ek karşılaştırmadır.

## Bir bakışta deneyler

| Kod | Uygulama | Asıl karşılaştırma |
|---|---|---|
| A | FSMTSAD eğitim satırlarını ek bozulma olmadan kullan. | Her modelin başlangıç performansı |
| B | Seçilen satırların her birinde aynı olasılıkla dört işlemden birini uygula. | B ile A, rastgele artırmanın katkısı |
| C | Hata türünü ayrı bir derlemden tahmin edilen olasılıklara göre seç. | C ile B, gerçek kullanıma yaklaşan sıklıkların ek yararı |
| D | A modeline vermeden önce eğitim sözlüğüne göre tek adaylı düzeltme yap. | D ile A, yeniden eğitim olmadan müdahale |
| E | Eğitim artırmasında Türkçe harfi ASCII’ye dönüştürme olasılığını sıfırla. Kalan üç türü C’deki göreli ağırlıklarla dağıt. | E ile A ve C, bilerek eklenmeyen hata türüne aktarım |
| F | Ayrı bir veri dosyasından seçilen 300 kullanıcı yorumunu hem bulunduğu haliyle hem de sınırlı düzeltmelerle değerlendir. | A, B, C, D, E ve ek yöntemler için ortak dış pilot |

F bir değerlendirme kümesidir. D, aşağıda tanımlanan guard ve G, A modelinin çıkarım stratejileridir. Bu nedenle iki encoder × üç tohum × dört farklı eğitim kolu toplam **24 ince ayar** gerektirir. LLM pilotu, eski bölmeyle yapılan ince ayarlar ve bu protokol ayrı sonuç gruplarıdır.

**Öncelikli ölçüm** BERTurk için F’nin ham metinlerinde C eksi B macro-F1 farkıdır. Ayrıca ham farktan aynı çiftlerin düzeltilmiş sürümlerindeki C eksi B farkı çıkarılır. Bu ikinci fark, başlangıç puanındaki avantajın ötesinde yazım bozulmasına özgü bir iyileşme olup olmadığını gösterir. Özgün doğrulama metinlerinde C ile A karşılaştırması olası maliyeti gösterir. Burada kabul edilmiş bir eşdeğerlik eşiği yoktur.

## Veri, örnekleme ve sızıntı

- FSMTSAD grouped-v2 sürümünde eğitim bölümünde 12.494, doğrulamada 1.561 ve son testte 1.561 kaynak satır var. Özgün, sözcüklerin yazımına ek bir müdahale yapılmadığını belirtir. Doğal yazım hataları zaten bulunabilir.
- Eski pilotlar yeni bölmeye taşınmadı. Yeni ağırlıklar `data/checkpoints` altındaki temel modellerden yükleniyor. En iyi epoch yalnızca özgün doğrulama macro-F1 değerine göre seçiliyor.
- Bu çalışma doğrulama ve dış pilot sonuçlarını hesaplar. Hazırlık sırasında son testin metinleri yalnızca çakışma taraması için okunur. Son testte tahmin, hiperparametre araması veya hata incelemesi yapılmaz.
- Geliştirme kaynağı yerel `combined_sentiment.csv`, dış kaynak yerel `TRSAv1_fixed.csv`. Bunlar diğer projenin `datasets/Modified/sentence_sentiment` dizinindeki sürümlerdir. Ham dosyaların SHA-256 özetleri hazırlık manifestindedir. Bu sürümlerde daha önce ön işleme yapılmış olabilir. Dış örnekler bu projede yapay yazım hatası eklenmemiş yorumlardır.
- 25-240 karakterlik metinlerden bağlantı, kullanıcı etiketi, hashtag ve uzun rakam dizisi içerenler elenir. Kimlik bilgilerini bütünüyle anonimleştirme garantisi yoktur. Metinler ve formlar yerel tutulur. Bu dosyaları herkese açık depoya yüklemeyin.
- Kaynaklar arasında normalize tam eşleşmenin yanı sıra karakter üçlüleri ve dörtlülerinde 0,50, sözcük kümelerinde 0,70 Jaccard eşikleri kullanıldı. Bir dış çiftin her iki sürümü de karşılaştırıldı. Yakın ailelerden tek örnek tutuldu. Dış veri ve geliştirme arasında da bu denetim yapıldı. Kullanıcı veya tüm türetme kimlikleri bulunmadığından kişi bazında ayrıklık kanıtlanamaz.
- Dış çiftler hazırlanırken kaynak etiketleri yalnızca sınıf kotasında kullanılır. Model çıktıları örnek seçimine girmez. Doğrulama, son test ve dış pilotun ayrılmış metinleri, eğitim girdileriyle normalize tam eşleşme açısından tekrar taranır.

## Eşit sayıda harf değişikliği

B, C ve E için seçilen satır ve harf konumu sabittir. Her konumda dört işlem de uygulanabilir. İlk harf ve son iki harf korunur. Seçim olasılığı 0,5'tir. Ortak konumu olmayan veya herhangi bir kolda ayrılmış metinle çakışan satır bütün kollarda özgün kalır. Her seçili metinde yalnızca bir harf işlemi yapılır. Satır sayısı ve eğitim adımı değişmez.

| Eğitim tohumu | B, C ve E’de aynı konumda düzenlenen satır | Değişmeyen satır |
|---:|---:|---:|
| 42 | 5.672 | 6.822 |
| 43 | 5.822 | 6.672 |
| 44 | 5.728 | 6.766 |

C için önce yalnız FSMTSAD eğitim metinlerinden bir sözcük sıklık sözlüğü çıkarılır. Ayrı geliştirme derleminde, sözlükte bulunmayan sözcüklerin en az beş kez görülmüş tek bir düzeltme adayı varsa işlem türü tahmin edilir. Biçimbilimsel korumadan önce 549 cümlede 697 aday vardı. Korumadan sonra 291 ASCII, 37 silme, 19 ekleme ve 39 tekrar olmak üzere 386 aday kaldı. Her sayıya bir eklenerek örnekleme olasılığı hesaplanır.

Bu tahmin yalnız **tür sıklığını** kullanır. Klavyedeki komşu tuşlar ve gerçek konum dağılımı öğrenilmiyor. Otomatik adaylar elle doğrulanmış hata günlüğü sayılmaz. E, artırmada ASCII işlemini dışarıda bırakır. Özgün derlemde veya ön eğitimde ASCII yazımının hiç görülmediği iddia edilemez.

### İki tamamlayıcı değerlendirme

Mevcut 4 tür × 3 düzey korunuyor. Her hücrede tüm örnekler `grid`, yalnızca gerçekten değişenler `changed` altında raporlanır. Bu deneyde ASCII seçilmiş sözcüğün tamamına uygulanabilir. Aynı yüzde, aynı sayıda metnin değiştiği anlamına gelmez.

`matched` panelinde 1.462 kaynak metin ve 830 grup var. Her kaynakta aynı iç karakter bir kez ASCII'ye çevrilir, silinir, önüne farklı bir harf eklenir veya tekrarlanır. Dört skor aynı girdilere dayanır. Bu tasarım Türkçe karakter içeren sözcükleri seçtiği için tüm sözcükleri temsil etmez.

## Türkçeye özgü biçimbilim deneyi

NlpToolkit FsmMorphologicalAnalyzer, kaynak sözcüklerin olası çözümlemelerini çıkarır. Tüm adayların yüzeydeki kök sınırında ve varsa açık olumsuzluk ekinin sınırında uzlaşması gerekir. Kök en az üç, geriye kalan ek bölümü en az iki harf olmalıdır. Yüzeyde kökün açıkça eşleşmediği yumuşama, daralma ve belirsiz çözümlemeler dışarıda kalır.

Örneğin `gel-me-di` sözcüğü için aynı türden tek müdahale yapılır.

| Bölge | Olası yazım | İşlem |
|---|---|---|
| Özgün | gelmedi | Yok |
| Kök | geelmedi | Kökün içinde bir harf tekrarı |
| Olumsuzluk | gelmmedi | -me içindeki bir harf tekrarı |
| Diğer ek | gelmeddi | -di içindeki bir harf tekrarı |

Olumsuzluk silinmez. Bir sözcükte ilk kök harfi dışında rastgele uygun konum seçilir. Eklerde son harf de seçilebilir. Tekrarın bölgesinin belirsizleşmemesi için aynı komşu harfli konumlar dışarıda tutulur. Bir cümlede birden fazla aday varsa açık olumsuzluk içeren aday önceliklidir. Bu seçim cümle dağılımını etkileyebilir.

- `morph/root` ve `morph/suffix` aynı 1.387 metni ve 803 grubu karşılaştırır.
- `negated/root`, `negated/negation` ve `negated/suffix` tam olarak aynı 105 metne ve 74 gruba dayanır. Olumsuzluk etkisi yalnız bu üçlü içinde yorumlanmalı.
- `beğenmedim` için çözümleyici hem `beğen` hem `beğenme` kökü döndürdüğü için otomatik analiz bu sözcüğü kullanmaz. Geçerli analizler arasında uzlaşma dilbilimci onayı anlamına gelmez. Sonuçlar yalnızca güvenle ayrıştırılabilen örneklerle sınırlıdır.

## Yeni aday yöntem ve bileşen karşılaştırması

D, sık görülen tek adayla koşulsuz düzeltme yapar. Bu işlem geçerli bir Türkçe sözcüğü yanlışlıkla başka bir sözcüğe dönüştürebilir. Örneğin geliştirme verisinde `sıkılıyorum` için `sıkılmıyorum` önerisi oluştu. Bu yüzden iki ek kol var.

1. **guard** geçerli biçimbilimsel çözümü olan özgün sözcüğü korur. Düzeltme adayı tanınmıyorsa veya olumsuzluk için belirlenen sözcük ve ek kalıplarıyla çakışıyorsa düzeltmeyi de reddeder. Aksi halde A, düzeltilmiş cümleyi sınıflandırır.
2. **G** korumadan geçen cümleyi ve özgün girdiyi aynı encoder ile puanlar. Düzeltme token sayısını azaltmadıysa yalnızca özgün tahmin kalır. Azalma d pozitifse düzeltilmiş logit vektörünün ağırlığı min(0,75, d / (1 + d)) olur. Kalan ağırlık özgün cümleye aittir. Son kararı birleşik vektörün en yüksek skoru belirler.

D ile guard karşılaştırması dilbilimsel korumayı, guard ile G karşılaştırması token ve skor birleştirme adımını inceler. G, deneysel bir çıkarım yöntemidir. Özgünlük ve performans üstünlüğü henüz kanıtlanmadı. Daha az token her durumda daha doğru anlam demek değildir. Bu kural ek bir model eğitimi gerektirmez, fakat bazı metinler için iki çıkarım gerektirir.

## Doğal yazım pilotu ve insan denetimi

F için kaynaktaki olumsuz, nötr ve olumlu sınıflardan 100'er örnek seçildi. Belirli yazım biçimlerini arayan sabit liste, D düzelticisinden ayrıdır. Bu listeyle üretilen ikinci sürüm yalnızca aday düzeltmedir. 300 çiftin 282'sinde tek fark Türkçe karakterlerin geri getirilmesidir. F tüm gerçek kullanıcı hatalarının sıklığını temsil etmez. Dengeli örneklem de kaynak dağılımını değiştirmiştir.

F için ayrı A ve B değerlendirme formları oluşturuldu. Bu harfler kişileri gösterir, eğitim kollarıyla ilgili değildir. Bir değerlendirici kendi HTML dosyasını yerelde açar. Sürüm, sınıf, çift ve model bilgileri gizlidir. Her form 300'er örneklik iki oturum içerir. Aynı çiftin iki sürümü farklı oturumlardadır. Ara verirken yedek indirilebilir. Aynı form bu JSON dosyasını tekrar yükleyebilir.

22 Aralık 2026’da yazar (A) ve bağımsız ikinci değerlendiricinin (B) verdiği 1.200 karar doğrulandı. Belirsiz dördüncü kategori sayıldığında 600 sürümde ham uyum %82 ve ağırlıksız Cohen κ 0,711 oldu. İki kişinin her iki sürümde de aynı kesin etiketi verdiği 234 çift yeniden puanlandı. 56 çiftte görüş ayrılığı, 10 çiftte belirsizlik vardı. İki kişinin de aynı duygu değişiminde uzlaştığı çift yoktu. Kaynak etiketli 300 çift ana dış pilotta kaldı. [Yöntem, dağılım ve ikincil analiz](dis_denetim.md) ile [iki sayfalık ek rapor](../output/pdf/dis_denetim_sonuclari.pdf) ayrı tutuldu.

## Ölçümler ve tekrarlanabilirlik

Her satırda macro-F1, doğruluk, sınıf F1, eşleştirilmiş özgün puan, puan kaybı, değişen karar ve yönleri hesaplanır. Zarar oranının paydası özgünde doğru, düzelme oranının paydası özgünde yanlış örneklerdir. Bir yanlıştan başka yanlışa geçiş ayrıca sayılır. Her sistemin bütün kararları ve kaynak kimlikleri yerel JSONL olarak kaydedilir.

Karşılaştırmalar ortak tohumlarda aynı grupların 10.000 kez yeniden örneklenmesine dayanır. Her çekilişte macro-F1 yeniden hesaplanır ve tohum çiftlerindeki farkların ortalaması alınır. Yüzdelik %95 aralıklar örnekleme belirsizliğini gösterir. Tohumlar arası standart sapma ayrı CSV alanıdır. Çoklu karşılaştırmalar keşifseldir. Özellikle az sayıda olumsuzluk grubunda geniş aralıklar beklenebilir.

BERTurk ve ELECTRA için üç epoch, öğrenme hızı 0,00002, mikro parti 4, gradyan biriktirme 4, etkin parti 16, en fazla 256 token, FP32, 42/43/44 tohumları kullanılır. Karakter SVM, yalnızca özgün eğitimde en az dört belgede görülen 3-5 karakter dizilerinden TF-IDF üretir. Bire karşı diğer sınıflar için L2 düzenlemeli karesel menteşe kaybını 24 tam veri adımında optimize eder. A ve D, bu deterministik modelde tohumlar arasında aynıdır. Karakter SVM için G hesaplanmaz.

## Yerel çalıştırma

Aşağıdaki komutlar proje kökünde PowerShell içindir. Hazır veri dosyaları varsa hazırlığı tekrarlamak gerekmez. `requirements-transfer.txt` biçimbilim aracını da listeler. Bu bilgisayarda çözümleyicinin mevcut kopyası salt okunur olarak diğer projeden kullanıldı.

```powershell
$Python = ".\.venv-research\Scripts\python.exe"
$Source = "..\TurkishSentimentComparison\datasets\Modified\sentence_sentiment"
& $Python -B -X utf8 -m scripts.prepare_transfer --dev "$Source\combined_sentiment.csv" --external "$Source\TRSAv1_fixed.csv" --morph-packages "..\TurkishSentimentComparison\.venv\Lib\site-packages"
& $Python -X utf8 -m scripts.external_review --out outputs/dis-denetim-bos-v1
& $Python -X utf8 -m scripts.char_transfer
& $Python -X utf8 -u -m scripts.run_transfer --gpu 0
```

Devam eden GPU kuyruğunun ikinci kopyasını açmayın. Kesinti olursa son komut tamamlanmış modelleri korur, yarım eğitimi mevcut epoch checkpoint’inden sürdürür ve eksik değerlendirmeleri üretir. CPU kullanmak için CUDA görünürlüğü kapalı bir ortamda `--gpu 0` kaldırılabilir. Farklı ayarlarla devam etmek için yeni çıktı dizini seçilmelidir.

```powershell
Get-Content -Encoding UTF8 results/six_v1/status.json
& $Python -X utf8 -m scripts.audit_transfer
& $Python -X utf8 -m scripts.summarize_transfer
& $Python -X utf8 -m scripts.audit_transfer --complete
& $Python -X utf8 -m scripts.transfer_report
& $Python -X utf8 -m unittest discover -s tests
```

Bütün eğitimlerden sonra `scripts.audit_transfer --complete`, 60 skor dosyasının eksiksizliğini, ortak kaynak sırasını, ağırlık ve tahmin özetlerini, eğitim konumlarını ve ayrılmış veri çakışmalarını denetler. Çalışma tamamlanmadan olağan kontrol için `--complete` eklenmez.

Boş form üretimi yalnızca yeni bir değerlendirme için gerekir. Tamamlanmış formlar ve yanıtlar `outputs/dis-denetim-v1` altında korunur. Mevcut denetimi yeniden hesaplamak için aşağıdaki iki komut yeterlidir. Tarihli PDF yalnızca bu çalışmanın doğrulanmış iki dosyası ve tamamlanmış model özetleriyle üretilir.

```powershell
& $Python -X utf8 -m scripts.external_review --answers outputs/dis-denetim-v1/duygu_A_600.json outputs/dis-denetim-v1/duygu_B_600.json
& $Python -X utf8 -m scripts.review_report
```

Yalnızca bir kişi değerlendirecekse A formunu bir kez doldurmak yeterli. `scripts.external_review --single duygu_A_600.json` komutuyla tek kişi sonuçları ayrı bir `single` klasörüne yazılır. Bu modda kişiler arası uyum ve kappa hesaplanmaz. B daha sonra gelirse iki form birlikte `--answers` ile işlenir. İki kişilik sonuçlar `double` altında tutulur.

Yerel çıktıların yeri

| Dizin | İçerik |
|---|---|
| `data/transfer_v2/` | Veri manifesti, deney kolları, dış çiftler, uyumlu konumlar ve biçimbilim çözümleme sınırları |
| `results/six_v1/summary/` | Model başına güncellenen Markdown raporları, koşul tabloları ve eşleştirilmiş farklar |
| `results/six_v1/scores/` | Tohum ve yöntem başına tahminler, ölçümler ve üstveri |
| `results/six_v1/logs/` | Eğitim ve değerlendirme günlükleri |
| `outputs/dis-denetim-v1/` | HTML formları, A ve B yanıtları ile `double/` altında uyum, karar ve puan tabloları |

Bu tasarım, [literatür taramasında](literatur_taramasi.md) önerilen doğal yazıma aktarım sorusunun uygulanabilir ilk sürümüdür. Dış pilot geliştirmede incelendiği için daha sonra değiştirilen yöntemlerin doğrulayıcı değerlendirmesi yeni ve bağımsız bir örneklem gerektirir.
