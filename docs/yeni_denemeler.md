# Türkçe sosyal medya modeli ve dört ek doğrulama analizi

**22 Aralık 2026** · [Sayısal sonuçlar](dogrulama_tablolari.md) · [İlk altı deney](alti_deney.md) · [İnsan denetimi](dis_denetim.md)

Bir düzeltici kaç yazım hatasını geri alabiliyor ve onu kullanan duygu sınıflandırıcısı ne sıklıkta doğru kalıyor? Bunu incelemek için sözcük düzeltmeyi ayrı bir görev olarak ölçtük. Duygu sınıflandırması için aynı metnin beş sürümündeki kararları birlikte değerlendirdik. Ayrıca hangi biçimlerin Türkçe çözümleyici tarafından tanındığına ve alt sözcük sayısına baktık.

Bunlar ilk doğrulama sonuçlarını gördükten sonra seçilen keşifsel analizlerdir. İlk protokoldeki ana karşılaştırma değişmedi. Hiçbir sonuç nihai test başarısı olarak sunulmamalıdır.

## Yayınlardan alınan fikirler

| Çalışma | Yayındaki yaklaşım | Bu projedeki karar |
|---|---|---|
| [TurkishBERTweet, Najafi ve Varol, ESWA 2024](https://doi.org/10.1016/j.eswa.2024.124737) | Türkçe sosyal medya metinleriyle ön eğitim, duygu sınıflandırması ve nefret söylemi tespiti. [Yazarların makale kopyası](https://varollab.com/data/publications/files/2024-turkishbertweet.pdf) | Temel RoBERTa modelini üç duygu sınıfı için yeniden eğittik. Önceden duygu etiketleriyle eğitilmiş bir adaptör kullanılmadı. Nefret söylemi için ayrı etiketler ve bağımsız bir veri bölmesi gerekir. |
| [Misspellings in natural language processing, NLP 2026](https://doi.org/10.1017/nlp.2026.10020) | Doğal ve sentetik hatalar, sözcük parçalama ve farklı düzeltme yöntemlerine ilişkin bulguları derliyor. | Doğal ve sentetik sonuçlar ayrı. Bir harf değiştiğinde parça sayısı ve tahmin değişimi birlikte kaydediliyor. |
| [Aydın ve Güngör, NLE 2021](https://doi.org/10.1017/S1351324920000200) | Türkçede farklı sözcük biçimlerini ve biçimbilimsel analizi kullanıyor. Alan bağımlı ve alan bağımsız yöntemleri karşılaştırıyor. | Önceden hazırlanan kök, ek ve olumsuzluk analizine ek olarak hata sonrasında bir çözümleme kalıp kalmadığını inceliyoruz. |
| [An explainable machine learning model for sentiment analysis of online reviews, KBS 2024](https://doi.org/10.1016/j.knosys.2024.112348) | Çevrimiçi yorumların sınıflandırılmasını geometrik bir yöntemle açıklıyor. | Mevcut doğrusal karakter SVM karşılaştırmasını koruduk. Bizim tanı ölçülerimiz gözlenen girdi ve çıktı değişimlerini açıklar. Makalenin geometrik sınıflandırıcısını veya nedensel bir açıklama yöntemini uygulamadık. |
| [Güzel Turhan, PeerJ Computer Science 2025](https://doi.org/10.7717/peerj-cs.2889) | Türkçe yazım düzeltmeyi sözcük ve cümle düzeyinde değerlendiriyor. | Eklediğimiz tek hatanın geri alınmasını, yanlış müdahaleyi ve tüm cümlenin geri kazanılmasını ayrı ölçüyoruz. |
| [CheckList, ACL 2020](https://aclanthology.org/2020.acl-main.442/) ve [Robust Encodings, ACL 2020](https://aclanthology.org/2020.acl-main.245/) | Davranış testleri, değişmezlik ve bir örneğin izin verilen bozulmalar altında doğru kalması. | Özgün ve dört sabit müdahalede birlikte doğruluk ölçüyoruz. Bütün olası yazım hataları için matematiksel dayanıklılık garantisi vermiyoruz. |

## TurkishBERTweet'in deney koşulu

[Resmî ağırlıklar](https://huggingface.co/VRLLab/TurkishBERTweet/tree/b7a3f263649e6f7889d665555762a9aa827c860b) ve [yazar kodu](https://github.com/ViralLab/TurkishBERTweet) temel alındı. Model 100.000 parçalık bir sözlüğe sahip. Sürüm ve dosya özetleri yerel `source.json` içine yazılır. İndirme sırasında ağırlığın SHA-256 değeri hem yayıncının dosya bilgisiyle hem de kayıtlı model özetiyle karşılaştırılır. Kod yalnızca sabit sürümdeki model ve tokenizer dosyalarını alır.

- **Eğitim** 12.494 özgün FSMTSAD grouped-v2 satırı, üç epoch, FP32, mikro parti 4, dört adım gradyan birikimi ve 0,00002 öğrenme hızı. En iyi kayıt 1.561 özgün doğrulama metnindeki macro-F1 ile seçilir.
- **Girdi** Yazım müdahalesinden sonra Türkçeye uygun küçük harf dönüşümü uygulanır. Örneğin IĞDIR ve İZMİR, ığdır ve izmir olur. Aynı işlem eğitimde ve değerlendirmede kullanılır. Yazarların sosyal medya ön işlemi ayrıca kullanıcı, etiket, bağlantı ve emoji dönüşümleri içerir. Bu pilotta karşılaştırılan ham içeriği korumak için o işlemleri eklemedik. Bu seçim özgün yayının birebir tekrarı değildir.
- **Uzunluk** Model kartındaki 128 token sınırı kullanılır. BERTurk ve ELECTRA için sınır 256’dır. Ortak konum panelinde her metnin beş sürümünün de üç encoder’a kesilmeden sığdığı ayrıca doğrulandı. Bu kontrol bütün eğitim ve dış pilot metinlerine genellenemez.
- **Kapsam** İlk koşu özgün eğitim, tohum 42. Aynı ağırlıklarla A, D, guard ve G hesaplanır. Bunlar dört ayrı eğitim değildir. B, C, E ve diğer tohumlar için aynı kuyruk yeniden kullanılabilir. Ön eğitim veri kümelerinin kullanıcı metinleriyle olası örtüşmesi dışlanamaz.

## Ek deneylerin tanımları

**1. Sözcüğü geri getirme görevi.** Kaynak metindeki hedef sözcüğü, harf konumunu ve müdahaleyi bildiğimiz için yeni insan etiketi gerekmez. D eğitim sözlüğündeki sık ve tek adaylı komşuyu kullanır. guard, biçimbilim ve olumsuzluk riskleri için aynı adayı denetler. Her iki düzeltici için doğru düzeltme sayısını tüm hedeflere ve yalnızca değiştirilen hedeflere bölerek geri kazanım ve kesinlik hesaplanır. Tüm cümle için birebir eşitlik de ölçülür. Düzelticiye hedef konumu sınıflandırma sırasında verilmez. Hedef sözcük ölçümü, bağlamdan bağımsız iki düzelticinin çıktısını değerlendirir.

**2. Beş sürümde birlikte doğruluk.** 830 veri grubundaki 1.462 doğrulama metninin her birinde bir ortak konum seçildi. Aynı konumda Türkçe karakteri ASCII’ye dönüştürme, harf silme, farklı bir harf ekleme ve tekrar işlemleri yapıldı. Bir metnin puanı ancak kaynak ve dört varyantın tamamında doğruysa 1 olur. Başlangıçta hatalı bir model kararını hiç değiştirmese de bu ölçütte başarı kazanmaz. Hata başına ortalama doğruluk ve en az bir karar değişikliği oranı ayrıca verilir. Güven aralığı için metin grupları yerine koyarak 10.000 kez yeniden örneklenir. Her çekilişte karşılaştırılan modellerin aynı grupları ve ortak tohumları korunur.

**3. Çözümleme kalan hatalar.** Kaynak ve değişmiş sözcüklerin tümü yeniden çözümlenir. Düzelticinin aday listesini tam sözlük gibi kullanmak, öneri alamayan sözcükleri yanlışlıkla tanınmayan gruba atabilirdi. Çözümleyicinin tanıdığı 1.415 kaynak örnekte yeni yüzey biçimi için en az bir çözümleme bulunması ölçülür. Kalan 47 kaynak ayrı sayılır. Çözümleyicinin tanıması, yeni sözcüğün gerçek bağlamda doğru kullanıldığı anlamına gelmez. Özellikle bu gruptaki duygu değişimleri bağımsız bir anlam denetimi olmadan model hatası sayılmamalıdır.

**4. Alt sözcük parçalanması.** Her encoder’ın yerel tokenizer’ı kaynak cümleye ve her varyanta uygulanır. Kesilmemiş dizide parça sayısı artan, azalan ve sabit kalan çiftler ayrılır. Modele giren kimlikler tamamen aynı olan çiftler ayrıca sayılır. Aynı sayıda farklı parçaya bölünen metinler gözden kaçmaz. Bu karşılaştırma eğitim verisi, sözcük sıklığı ve hata türü gibi etkenleri sabitlemediği için gözlemseldir.

## İlk pilotun yorumu

Tohum 42 ile TurkishBERTweet’in özgün doğrulama macro-F1 puanları sırasıyla 83,71, 84,11 ve 84,58 oldu. Son epoch seçildi. Doğrulama kaybı 0,45’ten 0,98’e yükselirken macro-F1 iyileşti. Bu durum, tahmin güvenini ayrıca incelemeyi gerektirebilir. Modelin daha iyi kalibre olduğu sonucunu çıkaramayız.

TurkishBERTweet 12 bozulma koşulunda ortalama 83,60 ve ham dış yorumlarda 64,57 macro-F1 aldı. Bu tohumda BERTurk ve ELECTRA her iki ölçümde daha yüksekti. Örneğin Türkçe harf değişimi 1.462 metnin 845’inde TurkishBERTweet’in, 1.206’sında BERTurk’un parça sayısını artırdı. Daha az metinde parça sayısının artması tek başına daha yüksek duygu sınıflandırma puanına karşılık gelmedi. Sosyal medya ön eğitiminin etkisini tek başına ölçmek için mimari, büyük-küçük harf işlemi ve eğitim derlemi gibi etkenler ayrıca kontrol edilmelidir.

## BERTurk ve ELECTRA için üç tohumlu sonuç

BERTurk ve ELECTRA için A, D ve guard aynı ağırlıkları kullanır. D, beş sürümde birlikte doğruluğu A’ya göre sırasıyla 1,82 ve 1,46 puan artırdı. Özgün metne ek hata koymadan önce D 93, guard 18 cümleye müdahale etti. Koruma daha az değişiklik yaparken kaynak sözcüğü daha seyrek geri getirdi. Bu karşılaştırmada gerçek yorumlar üzerinde benzer bir yarar varsaymıyoruz. [Dış pilot ve insan etiketleri](dis_denetim.md) ayrı yorumlanmalıdır.

## Tekrar çalıştırma

PowerShell komutları proje kökünden çalışır. [Veri hazırlığı](alti_deney.md#yerel-çalıştırma) ve önceki iki encoder ile karakter SVM sonuçları mevcut olmalıdır. Aynı anda aynı klasöre iki eğitim başlatmayın.

```powershell
$Python = ".\.venv-research\Scripts\python.exe"
& $Python -m pip install -r requirements-transfer.txt
& $Python -X utf8 -m scripts.fetch_tweet
& $Python -X utf8 -u -m scripts.run_transfer --gpu 0 --encoders turkishbertweet --arms clean --seeds 42
& $Python -X utf8 -m scripts.audit_transfer --scores-only --complete --out results/tweet_v1 --models turkishbertweet --seeds 42 --arms A D guard G
& $Python -X utf8 -m scripts.validation_probes
& $Python -X utf8 -m scripts.score_probes --runs results/six_v1 results/tweet_v1
& $Python -X utf8 -m scripts.probe_report
& $Python -X utf8 -m unittest discover -s tests -q
```

İndirme için Windows'ta `TurkishBERTweet_Indir.cmd` de kullanılabilir. Eğitim kesilirse aynı komut son tamamlanan epoch’tan devam eder. Tüm kollar ve tohumlar için `--arms clean --seeds 42` kısmını kaldırın. Tam kuyrukta 12 eğitim ve 21 tahmin dosyası beklenir. Denetimde de `--seeds 42 --arms A D guard G` bölümünü kaldırın. Eğitim ve değerlendirme dosyaları `results/tweet_v1` altında tutulur. Eski `results/six_v1` değişmez.

Çözümleyici ayrı bir ortamda kuruluysa `scripts.validation_probes` komutuna `--morph-packages` ile ilgili site-packages klasörünün yolu verilebilir. Bu çalışmada NlpToolkit-MorphologicalAnalysis 1.0.52 kullanıldı. Kod yalnızca doğrulama metinleri ve eğitim sözlüğü ile işlem yapar. Yerel `results/validation_probes` dizini toplu CSV sonuçlarını ve kontroller için özellik dosyalarını içerir.

İki değerlendiricinin yerel dosyaları mevcutsa yayımlanan ek insan tablosu şu komutla üretilir. Kişi yanıtları ve tekil metinler Git’e dahil edilmez.

```powershell
& $Python -X utf8 -m scripts.probe_report --review outputs/dis-denetim-v1/double/decisions.jsonl
```

## Sonraki çalışma için adaylar

- **Klavyede komşu tuş ve bitişik harflerin yer değiştirmesi.** Eğitim sırasında bu iki işlem görülmedi. Konum ve hata sayısını eşitlemek, yeni hata türüne aktarımı ölçmeyi sağlar. Bu ek test henüz yapılmadı.
- **Düzeltme kararının insanca denetlenmesi.** Çözümleme kalan değişiklikleri ve özgün cümleye müdahaleleri ayrı, rastgele seçilmiş bir örneklemde incelemek gerekir. Mevcut görüş ayrılıklarını geriye dönük değiştirmiyoruz.
- **Görevler arası aktarım.** Nefret söylemi gibi yeni bir görev duygu analizinden farklı bir etiket sistemi gerektirir. Bu çalışma kapsamında görev olarak yalnızca kaynak yazımı geri kazanma eklendi. Yeni etiketli görevler için ayrıca veri lisansı, örtüşme ve etik değerlendirme gerekir.
