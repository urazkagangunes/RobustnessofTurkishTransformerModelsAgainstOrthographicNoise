# Türkçe duygu analizinde yazım hatalarına dayanıklılık

**İkinci aşama · 22 Aralık 2026 · Protokol v1**

Bu plan, yeni TRSAv1 örnekleminin ve FSMTSAD test bölümünün ilk model değerlendirmesinden önce hazırlandı. Ekip, FSMTSAD doğrulama ve eski 300 yorumluk dış pilot sonuçlarını gördü. [İlk tasarım](alti_deney.md) BERTurk C − B karşılaştırmasını öncelikli seçmişti. Ek modeller, denetimler, örneklem sayısı ve aşağıdaki çıkarım kuralları bu pilotlardan sonra belirlendi. Bu kayıt yereldir. Kamuya açık, zaman damgalı bir önkayıt yapılmadı.

[Kararların JSON kaydı](../protocol/phase2_v1.json) · [İstemler ve model sürümleri](../protocol/phase2_inference.json) · [Dosya özetleri](../protocol/phase2_lock.json) · [Etiketleme ve tekrar çalıştırma](ikinci_asama_calistirma.md)

## Araştırma soruları ve hipotezler

**RQ1. Does matching the distribution of augmentation types to observed spelling edits improve sentiment classification on previously unseen Turkish reviews?**  
**H1.** BERTurk trained with empirical augmentation will achieve higher macro-F1 than BERTurk trained with uniformly sampled edits on the raw external reviews. The paired two-sided test also allows detection of deterioration.

**RQ2. How does uniform augmentation affect robustness across controlled spelling errors and performance on the original inputs?**  
**H2.** Uniform augmentation will improve mean macro-F1 across the twelve perturbation conditions. Performance on the original inputs will be estimated separately without assuming equivalence.

**RQ3. How often do correction strategies recover the original word while preserving correct sentiment predictions across all variants?**  
**H3.** The morphological guard will reduce interventions on unperturbed sentences. Its effect on joint accuracy and its cost in missed corrections will be estimated separately.

**RQ4. How does prediction instability vary across roots, negation markers and other suffixes within the same word?**  
We compare paired flip rates and examine tokenization and morphological recognition as correlates. The negation analysis is restricted to items that support all three interventions.

**RQ5. How do fine-tuned encoders, a character-level classifier and prompted models compare on the same source groups and perturbations?**  
We estimate paired differences against a fixed BERTurk reference without prespecifying a model ranking.

### Araştırma gerekçesi

[Yazım hataları derlemesi](https://www.cambridge.org/core/journals/natural-language-processing/article/misspellings-in-natural-language-processing-a-survey-of-recent-literature/54D610B7FE645EA44E1E5D2D3FDC9535) ve [kullanıcı metinlerinde dayanıklılık çalışması](https://aclanthology.org/2021.wnut-1.38/) kontrollü bozulmalar ile doğal hataların ayrı ölçülmesini gerekçelendiriyor. [CheckList](https://aclanthology.org/2020.acl-main.442/) yaklaşımından hareketle aynı metnin birden çok sürümünde tutarlı doğruluğu inceliyoruz. Bu beş sürümde başarı, olası bütün yazım biçimleri için garanti sağlamaz.

Tasarımdaki katkı, eğitim örneklerini ve müdahale konumunu eşleştirerek hata türü dağılımının katkısını ölçmek, ardından Türkçe kök ve ek sınırlarında dilsel tanılarla model davranışını incelemektir. B ve C için aynı macro-F1 farkı hem kontrollü hem dış veride hesaplanır. Birindeki kazanım diğerinde varsayılmaz. İki veri kaynağı etiketleme süreci, konu ve seçim açısından da farklıdır. Farkın tamamını yazıma bağlayamayız. [Türkçe derlemler arası değerlendirme](https://link.springer.com/article/10.1007/s10579-025-09869-6) daha geniş genelleme iddiası için farklı alanların ayrıca sınanmasının önemini gösteriyor.

## 2A · Değerlendirme kararları

### Hangi sonuç hangi iddiayı destekler?

| Düzey | Örneklem ve ölçüm | Karar |
|---|---|---|
| Tek birincil hipotez | Yeni dış ana kümede 765 ham metin, sabit kaynak etiketleri, BERTurk C − B macro-F1 | İki yönlü grup değiş tokuş testi, α = 0,05. Pozitif ve anlamlı fark H1'i destekler. Negatif ve anlamlı fark bozulmaya işaret eder. |
| İkincil kontrollü soru | FSMTSAD testindeki 12 gürültü hücresinin eşit ağırlıklı macro-F1 ortalamasında B − A | Model içindeki karşılaştırmalar için Holm düzeltmeli p. Özgün macro-F1 ile birlikte raporlanır. |
| Aktarım ve düzeltme | Her modelde (C − B) ham − (C − B) önerilen düzeltme, eşleştirilmiş aralık | Destekleyici ölçüm. Önerilen düzeltmelerin hatasızlığı varsayılmaz. |
| İkincil deneyler | C − B, B − A, E − A, D − A, guard − D, G − guard | Her model ve her ana değerlendirme kümesi ayrı aile. SVM için beş, diğerlerinde altı karşılaştırma. |
| Keşifsel | Kök, ek, olumsuzluk, etiket uzlaşısı, nadir hatalar, token sayısı, dokuz sistem | Örnek ve grup sayısı, sınıf dağılımı, etki ve uygun belirsizlik aralığı. Yeni doğrulayıcı hipotez eklenmez. |

Birincil karşılaştırmanın ham p değeri önceliklidir. Aynı farkın ikincil ailedeki düzeltilmiş değeri de tabloda korunur. Model veya örneklem aileleri arasında ortak bir üstünlük iddiası kurulmaz. İki puan planlama için seçilen pratik etki büyüklüğüdür. Eşdeğerlik sınırı tanımlanmadı. Sıfırı kapsayan aralık eşdeğerlik kanıtı sağlamaz.

### Modeller ve eğitim kolları

- FSMTSAD grouped-v2 bölümünde 12.494 eğitim, 1.561 doğrulama ve 1.561 ayrılmış test metni var. Grup sayıları sırasıyla 7.204, 899 ve 899. Bölme tohumu 42, bozulma tohumu 1729. [Grup kuralları](../robustness/data.py) ve kimlik özetleri yerel manifestoda kayıtlı.
- BERTurk, Türkçe ELECTRA ve TurkishBERTweet için A/B/C/E × 42/43/44 ile 36 eğitim tamamlandı. Özgün doğrulama macro-F1'ına göre her koşunun en iyi epoch'u saklandı. Üç epoch, etkin batch 16, öğrenme oranı 0,00002, fp32. Sonuçlar üç tohumun ayrı puanları, aritmetik ortalaması ve örnek standart sapmasıyla verilir. [Birden çok eğitim koşusunun önemi](https://aclanthology.org/D17-1035/).
- A özgün eğitimdir. B, C ve E aynı satır ve aynı uygun karakterde bir değişiklik yapar. Seçilme olasılığı 0,5'tir. Uygun konum yoksa ya da herhangi bir kol korunan metinle çakışırsa üçü de özgün kalır. B'de dört tür eşit olasılıklıdır. C için ayrı geliştirme kaynağında gözlenen 291 ASCII, 37 silme, 19 ekleme ve 39 tekrar adayına tür başına bir eklenir. E'de ASCII ağırlığı sıfırlanır ve diğer ağırlıklar yeniden ölçeklenir. Bunlar taramanın yakaladığı örneklerden türetilmiştir.
- D, A'dan önce eğitim sözlüğüyle düzeltme yapar. guard tanınan girdi, tanınmayan hedef veya olası olumsuzluk gibi durumlarda öneriyi reddeder. G, guard sonrasında token sayısı azalırsa iki logit vektörünü birleştirir. Kazanç g > 0 için düzeltilmiş girdinin ağırlığı min(0,75, g/(1+g)), diğer durumda sıfırdır. [Uygulama](../scripts/score_transfer.py).
- Karakter SVM, A/B/C/E için özgün eğitimden oluşturulmuş 3–5 karakterlik TF-IDF özellikleri ve 24 tam veri adımıyla yeniden kurulur. D ve guard, A'yı paylaşır. G uygulanmaz. A'da tohum tekrarları deterministiktir.
- TurkishBERTweet Türkçeye uygun küçük harf dönüşümü ve 128 token, diğer iki encoder 256 token kullanır. Özel tokenlar dahildir. A/B/C/E ve ortak karşılaştırmada üç encoder'da da özgün ve 12 sürümü kesilmeyen metinlerde sonuç ayrıca hesaplanır. Ön eğitim kaynağını, tokenizer'ı ve uzunluk sınırını tek bir nedene indirgemiyoruz.

### Kontrollü hatalar ve ölçütler

1. [Bozulma yordamı](../robustness/noise.py) ASCII dönüşümü, harf silme, ekleme ve tekrarını uygun sözcüklerin %5, %10 ve %20'sine olasılıklı yuvarlamayla uygular. Bir metin değişmeden kalabilir. Ana hesap tüm satırları içerir. Değişen satırlar her hücrede ayrıca puanlanır. Değişmeyen sayı iki paydanın farkıdır.
2. Her hücrede üç sınıfın F1 ortalaması, sınıf F1'ları, doğruluk, tahmin değişim oranı ve özgün macro-F1 eksi koşul macro-F1 raporlanır. Tanımsız sınıf F1'ı ana hesapta sıfırdır. Önce hücre puanları, sonra 12 hücre ve tohum ortalamaları hesaplanır. Tekrarlanan varyantlar bağımsız örnek sayılmaz.
3. Eşleştirilmiş tanıda aynı karaktere dört farklı müdahale uygulanır. Beş sürümde birlikte doğruluk, herhangi bir tahmin değişimi ve özgün girdide doğruyken en az bir varyantta hata oranı ölçülür. D ve guard için tam sözcük geri kazanımı ve özgün cümleye müdahale ayrıca sayılır.
4. Biçimbilimde çözümlemelerin yüzey sınırları üzerinde uzlaştığı sözcüklerde bölge başına bir harf tekrarlanır. Kök ve ek aynı metinde karşılaştırılır. Olumsuzluk ekini içeren iki karşılaştırma yalnızca üç konumun da uygun olduğu satırları kullanır. Ortak grup bootstrap aralığı tahmin değişim oranı farkı için hesaplanır. Çözümleyicinin tanıması dilsel doğruluğun kesin kanıtı değildir. Token tanısında kesilmiş veya token dizisi değişmemiş girdiler ayrı tutulur.

### İstatistik ve belirsizlik

[Sınama yöntemi](../scripts/phase2_stats.py), [Dror ve arkadaşlarının](https://aclanthology.org/P18-1128/) vurguladığı eşleştirmeyi korur. Grup başına karışıklık matrisleri aynı tohum ve aynı metin sırasıyla kurulur. Yüzdelik %95 aralık için gruplar yerine koyarak 10.000 kez seçilir. Her çekilişte bütün metinler, varyantlar ve üç sabit eğitim tohumu birlikte taşınır. Her modelin macro-F1'ı yeniden hesaplanır. Aralık veri örneklemesine koşulludur. Yeniden eğitim belirsizliğini tümüyle içermez.

İki tarafın etiketleri grup düzeyinde 10.000 kez rastgele yer değiştirir. İki yönlü p = (1 + en az gözlenen kadar uç fark sayısı) / 10.001. Bootstrap ve değiş tokuş tohumları 20261222 ve 20261223'tür. Değiş tokuşun sıfır hipotezi altında iki yöntemin grup içindeki çıktılarının değiştirilebilir olduğu varsayılır. [Holm yöntemi](https://stat.ethz.ch/R-manual/R-devel/RHOME/library/stats/html/p.adjust.html) ikincil aileler içinde uygulanır. Aralıklar tek tek karşılaştırmalar içindir. CSV'lerde 0–1 ölçeği, metinde 100 ile çarpılmış puan farkları kullanılır.

### Dokuz sistemin ortak karşılaştırması

A kolundaki üç encoder ve SVM ile BİLGE, Llama, DeepSeek, GPT-OSS ve Jev aynı 300 kaynak ve 13 koşulda karşılaştırılır. Sınıf başına 100 farklı grup, grup başına bir kaynak seçilir. `shared-v2` ve bölüm adıyla sabitlenen sıra, bağlantı ve iletişim bilgisi süzgecinden geçen girdilere uygulanır. Seçim bütçe sınırlı bir tanı çalışmasıdır. Bu 300, TRSAv1 pilotundan ayrıdır. Nihai testte örnek kimlikleri henüz seçilmedi. Seçim algoritması sabitlendi.

[Çıkarım ayarları](../protocol/phase2_inference.json) tam istem, üç sınıf tanımı, adaptör, sürüm ve mevcut ağırlık özetlerini içerir. Yerel dört modelde Ollama 0.40.21, bağlam 1.024, sıcaklık sıfır ve tohum 42 kullanılır. Çıktı sınırı GPT-OSS'ta 768, diğerlerinde 128'dir. BİLGE metin tamamlama, DeepSeek boş düşünme öneki, GPT-OSS düşük düşünme ayarı kullanır. Jev aynı görev ve sınıf tanımlarıyla seçim arayüzünü kullanır. Sunucu ağırlığı bağımsız doğrulanamaz. İstemlerin biçimleri sağlayıcıya göre farklıdır.

- Aynı metin yalnızca bir kez sorgulanır ve karşılık gelen tüm hücrelere yansıtılır. Geçersiz etiket ayrı sayılır ve hatadır. Geçersiz yanıt için yeniden örnekleme yapılmaz. İletişim hatası eksik sonuçtur. Eksik tahminle tamamlanmış bir karşılaştırma üretilmez.
- Varsayılan komut başına 40 yeni girdi, yerel zaman aşımı 1.200 saniye. Geçici yerel HTTP hatalarında en çok üç deneme, Jev'de uygun 429/529 durumlarında en çok iki deneme vardır. SQLite devam kaydı model ve veri özetlerini kontrol eder.
- Jev için ayrıca açık gönderim izni, anonim erişim, ücretsiz yanıt ve sıfır ücret doğrulaması aranır. TRSAv1 yeni dış paneli bu akışa giremez. Erişim, izin veya sürüm engeli varsa sebebi kaydedilir. Tamamlanmış bir modeli performansa göre çıkarmaya izin verilmez.
- BERTurk A'ya karşı sekiz fark ortak gürültü ortalamasında tek keşifsel Holm ailesidir. Ulaşılamayan sistemlerin planlı karşılaştırmaları düzeltmede 1 ile sayılır. LLM'nin tek yanıtı sabit referans olarak eşleştirilir. Tohum veya örnek sayısı yapay olarak artırılmaz.

## 2B · Dış örneklem ve insan denetimi

### Mevcut etiketler nasıl kullanıldı?

[Eski iki kişilik denetimde](dis_denetim.md) 300 çift ve 600 sürüm için 1.200 karar var. Ham uyum %82, ağırlıksız Cohen κ = 0,711. Dört kararın aynı kesin etikette buluştuğu 234 çiftin 109'u olumsuz, 11'i nötr, 114'ü olumlu. 56 çiftte anlaşmazlık ve 10 çiftte belirsizlik var. Bu yorumların tamamı geliştirme sürecinde görüldü. 282 çiftte öneri yalnız Türkçe karakterleri geri getiriyor.

Aşağıdaki keşifsel hesap üç ayrı referansı ayırır. Birinci ve ikinci satır arasındaki fark örnek seçimini, ikinci ve üçüncü arasındaki fark etiket kaynağını yansıtır. Yeni örneklem bu değerlere göre optimize edilmedi.

| BERTurk C − B, ham girdi | n | Fark, puan | %95 aralık, puan |
|---|---:|---:|---:|
| Tüm pilot, kaynak etiketi | 300 | −0,37 | [−2,14, +1,34] |
| Uzlaşılan çiftler, kaynak etiketi | 234 | +0,11 | [−2,01, +2,21] |
| Aynı çiftler, iki insanın etiketi | 234 | −0,33 | [−1,94, +1,19] |

Bu hesap eski etiketlerin neden korunması gerektiğini gösteriyor. Nötr uzlaşı sayısı düşük olduğundan insan etiketli alt küme sınıf dengesine duyarlı. Eski kararlar tekrarlanmayacak. [Tüm kolların yerel tablosu](../results/phase2a/statistics/references.csv) ve [69 karşılaştırma](../results/phase2a/statistics/contrasts.csv) ayrı saklandı.

### Örneklem büyüklüğü

[Card ve arkadaşlarının güç tartışması](https://aclanthology.org/2020.emnlp-main.745/) doğrultusunda, birincil BERTurk C − B için eski 300 grubun eşleştirilmiş bootstrap standart hatası 0,008802 kullanıldı. Yaklaşık n = yukarı yuvarla(300 × v × [SE × (z₀․₉₇₅ + z_güç) / hedef fark]²). İki yönlü α = 0,05. Varyansın örnek sayısıyla ters orantılı olduğu varsayılıyor. v = 1,25 pilot belirsizliği için seçilmiş senaryo katsayısıdır. Veriden ölçülmüş bir kümeleme katsayısı olarak yorumlanmamalıdır.

| Hedef mutlak fark | %80 güç, v = 1,25 | %90 güç, v = 1,25 |
|---|---:|---:|
| 1 puan | 2.283 | 3.054 |
| 2 puan | 573 | **765** |
| 3 puan | 255 | 342 |

Sayılar üç eşit kotaya yuvarlandı. İki puan, yaklaşık bir puanlık küçük oynamalar için gereken 3.054 grubun mevcut dengeli havuzu aşması ve müdahalenin ek maliyeti dikkate alınarak planlama hedefi seçildi. Hesap 764 grubu işaret etti, üç sınıf için 765 seçildi. Beklenen gücü garanti etmez. Daha küçük gerçek etkiler kaçabilir. [Farklı varsayımlar](../results/phase2a/statistics/power.csv) her üç pilot referansı için saklandı.

### Kaynak taraması

[Dokuz yerel dosya](../results/phase2a/sources/inventory.csv) aynı aday kurallarıyla tarandı. Aile sayıları yakın tekrarları eleme sonrasını, tavan her sınıftan eşit seçilebilen en çok toplam sayıyı gösteriyor. Dosyalar arasında ortak metinler var. Kapasiteler toplanmaz.

| Dosya | Satır | Aile | Dengeli tavan | Karar |
|---|---:|---:|---:|---|
| TRSAv1_fixed | 133.614 | 2.730 | 1.959 | Kullanıldı. Son iletişim bilgisi filtresiyle 2.729 aile kaldı. |
| TRSAv1 | 133.617 | — | — | Düzeltilmiş dosyanın 120.854 farklı normalize metninin tümü ortak. Üç geçersiz satır var. |
| combined_sentiment | 6.001 | 0 | 0 | Önceden geliştirmede kullanıldı. |
| beyazperde_sentiment | 2.684 | 75 | 18 | Kota için yetersiz. |
| HUMIRSentimentDatasets | 64.999 | 2.657 | 0 | Nötr sınıf yok. |
| Turkish_twitter_combined | 1.161 | 33 | 0 | Nötr sınıf yok. |
| reviews_combined | 235.144 | 17.707 | 0 | Nötr sınıf yok. |
| tr_polarity_combined | 10.660 | 1.649 | 0 | Nötr sınıf yok. |
| combined_dataset | 489.644 | 21.064 | 63 | Uygun 21 nötr aile var. Kaynaklar örtüşüyor. |

[TRSAv1 yazarları](https://github.com/maydogan23/TRSAv1-Dataset) 150.000 örnekli özgün kaynağı açıklıyor ve duygu analizi kullanımı için [Aydoğan ve Kocaman'a atıf](https://doi.org/10.1177/01655515221074328) istiyor. Yerel türevin satır sayısı ve olası ön işlemesi farklı. [FSMTSAD deposu](https://github.com/kevserbusrayildirim/FSMTSAD) CC0-1.0 etiketi yanında akademik kullanım, atıf ve ticari kullanıma ilişkin açıklamalar içeriyor. Yerel türevlerdeki tüm yeniden dağıtım koşulları doğrulanmadı. Ham veri, yanıt formları, kimlikler ve model ağırlıkları yayımlanmadı. Aday metinlerde otomatik filtreler tam anonimlik sağlamaz.

### Seçim ve dışlama

1. [Kaynak taraması](../scripts/phase2_sources.py) 25–240 karakterlik üç sınıflı girdilerde sabit düzeltme listesini kullanır. Adres, kullanıcı adı, bağlantı ve uzun sayı örüntüleri elenir. TRSAv1_fixed içinde 3.199 eşleşme, çakışma ve etiket kontrollerinden sonra 2.876 farklı aday vardı.
2. Ham ve önerilen sürümler, bölünmemiş FSMTSAD kaynak metinleri, geliştirme kaynağı ve önceki çiftlerle karşılaştırılır. Karakter 3 ve 4 gramları için 0,50, sözcükler için 0,70 Jaccard eşiği kullanılır. Bağlı aile başına bir temsilci tutulur. Ayrılmış varyantlar, eğitim artırmaları ve doğrulama tanılarıyla normalize tam eşleşmeler de elenir. Kullanıcı kimliklerinin ayrıklığı kanıtlanamaz.
3. [Ana örneklem](../scripts/phase2_panel.py) kaynak sınıfı başına 255 yorumdan oluşur. Hata türüne kota uygulanmaz. 765 çiftin 722'sinde öneri yalnız Türkçe karakterleri geri getiriyor. Bu, sabit listenin yakaladığı sınıf dengeli bir örneklemdir. Genel yazım hatası yaygınlığı veya yeni bir alana aktarım olarak yorumlanamaz.
4. Ana kümeden basit rastgele 120 çift alınır. En kötü durumda oran tahmini için normal yaklaşımla yaklaşık ±9 puanlık %95 hata payı hedeflenir. Bu, ana macro-F1 için güç hesabından ayrıdır.
5. Ana kümenin dışında, önceden belirli hedef sözcüklerden tek düzenlemeyle çıkarılan 20 silme, 15 ekleme ve 20 tekrar adayı seçilir. Her tür için üst sınır 20'dir. Eklemede taramayı yalnız 15 aile geçti. Tanınan girdi, tanınmayan hedef ve olası olumsuzluk dönüşümleri elendi. İlk taslak bu riski taşıdığı için iptal edildi. Geçerli sürüm `phase2b_v2` ve `morph-v2` filtresidir.
6. İki kişi 120 + 55 çifti bağımsız değerlendirir. Önce ham ve önerilen sürümlerin duyguları iki ayrı oturumda tek tek etiketlenir. Kararlar kilitlenince üçüncü oturumda düzeltmenin uygunluğu ve anlamın korunması ayrı sorulur. Model tahminleri ve kaynak etiketleri gizlidir.
7. Uyum ve Cohen κ, belirsiz ayrı kategori olarak sayılarak duygu, uygunluk ve anlam için ana ve tanı grubunda ayrı raporlanır. Her iki kişinin iki sürümde aynı kesin duyguyu seçmesi ve dört kalite kararının da evet olması insan etiketli duyarlılık analizine giriş koşuludur. Uyuşmazlıklar zorla giderilmez. Seçilen aynı kimlikler kaynak ve insan etiketleriyle yeniden hesaplanır. Eksik sınıfta üç sınıflı alt küme macro-F1'ı boş bırakılır. Ana 765 yorumun kaynak etiketleri değişmez. 55 tanı adayı ana sayıya eklenmez.

## Doğrulama provası ve durma noktası

81 tahmin dosyasındaki 27 model ve yöntem birleşiminin özgün ve gürültülü macro-F1 değerleri önceki hesapla sayısal yuvarlama düzeyinde eşleşti. 1.561 özgün metnin 13'er sürümü üç encoder'ın da giriş sınırlarına sığdı. Ortak LLM örnekleme provası 300 ayrı doğrulama grubunda 3.900 satır ve 2.332 benzersiz metin üretti. Eski altı kaynaklı, 78 satırlık kayıt üzerinden dokuz sistemin birleştirilmesi ayrıca sınandı. Bu küçük prova sistem sıralaması için kullanılmaz.

Bu noktada yeni insan yanıtları, yeni LLM sorguları ve nihai test sonuçları yoktur. Herhangi bir teknik düzeltmede etkilenen dosyalar, sebep, sürüm ve önceki sonuçlara erişim kaydedilir. Sonuçlar görüldükten sonra değişen hipotezler keşifsel olarak işaretlenir. Aynı testin tekrar tekrar yöntem seçmek için kullanılmasına izin verilmez.
