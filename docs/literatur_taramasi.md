# Türkçe duygu analizinde yazım gürültüsüne dayanıklılık

**Araştırma notu · 21 Aralık 2026 · FSMTSAD grouped-v2**

> Araştırmacılar Türkçe duygu analizinde yazım hatası ekleyerek eğitim verisini artırdı. Başka dillerde hata türünün ve şiddetinin etkisini de ölçtüler. Açık görünen soru, eğitimdeki yapay hataların gerçek Türkçe kullanıcı yazımına ne ölçüde aktarıldığı. [1](https://doi.org/10.1109/ACCESS.2024.3349971) [6](https://doi.org/10.1016/j.compind.2024.104211) [7](https://doi.org/10.1109/ACCESS.2024.3390048) [22](https://aclanthology.org/2021.wnut-1.38/)

> **Önerilen ana soru**
>
> Gerçek kullanıcı hatalarının dağılımını taklit ederek eğitilen bir model, aynı sayıda rastgele hatayla eğitilen modele göre doğal yazım hatalarında daha yüksek macro-F1 elde ediyor mu? Özgün metinlerdeki olası kayıp ne kadar?

### Hangi iddia ne kadar güçlü?

| İddia | Önceki kanıt | Proje kararı |
| --- | --- | --- |
| Türkçede yazım hatası ekleyerek duygu modeli eğitmek yeni. | TRSAv1 üzerinde bu yöntem tek başına da denenmiş. [1](https://doi.org/10.1109/ACCESS.2024.3349971) | Bu öncelik iddiasını çıkar. |
| Hata türü ve düzeyiyle dayanıklılık ölçmek yeni. | Üç sınıflı duygu analizinde 12 tür ve değişen düzeyler incelenmiş. [6](https://doi.org/10.1016/j.compind.2024.104211) | Yöntemi karşılaştırma zemini olarak kullan. |
| Bir Türkçe modeli LLM ile karşılaştırmak yeni. | Sosyal medya ve e-ticarette benzer karşılaştırmalar var. [2](https://doi.org/10.1016/j.eswa.2024.124737) [16](https://arxiv.org/abs/2606.29614) | Aynı metindeki hata geçişlerini ölç. |
| Doğal yazıma aktarımı, eşit düzenleme sayısı ve Türkçe ek yapısıyla birlikte sınamak değerli. | Bu koşulların tümünü Türkçe üç sınıflı duygu analizinde birleştiren çalışma bu taramada bulunamadı. | Öncelikli araştırma boşluğu. Kanıt düzeyi orta. |

### Yayın açısından karar

Mevcut dört sistem ve 12 koşul, dönem projesi için sağlam bir başlangıç. Dergi makalesini güçlendirecek iki yatırım, bağımsız bir doğal yazım testi ve aynı harf konumunda eşleştirilmiş bir deney. Yalnızca model sayısını artırmanın bilimsel getirisi daha düşük.

_Kapsamlı fakat seçici tarama  •  21 Aralık 2026  •  26 çalışma  •  10 çalışma yayın yılında SJR Q1. Bu sayı farklı görevleri ve alanları içerir. Dergi çeyreği, tekil makalenin kalitesi veya kabul ihtimali için ölçü değildir._

## Q1 hangi ölçüte göre?

Türkçe ve İngilizce anahtar kelimelerle yayınevi sayfaları, ACL Anthology, DergiPark, üniversite arşivleri ve arXiv tarandı. Yazım gürültüsü derlemesi [26](https://doi.org/10.1017/nlp.2026.10020) ve Türkçe duygu analizi taraması [3](https://doi.org/10.1007/s10579-025-09869-6) üzerinden yakın yöntemler de izlendi. Aynı yayının farklı kopyaları tek kayıt sayıldı.

### Yayın yılındaki dergi çeyreği

| Dergi / makale | Yıl | SJR’de Q1 olan kategori | JCR-JIF |
| --- | --- | --- | --- |
| [Expert Systems with Applications](https://www.scimagojr.com/journalsearch.php?q=24201&tip=sid) [9](https://doi.org/10.1016/j.eswa.2018.06.022) [2](https://doi.org/10.1016/j.eswa.2024.124737) | 2018, 2024 | Artificial Intelligence | [Q1 / Q1](https://www.iit.comillas.edu/publicacion/info_revista/es/60/expert-systems-with-applications) |
| [Computers in Industry](https://www.scimagojr.com/journalsearch.php?q=19080&tip=sid) [6](https://doi.org/10.1016/j.compind.2024.104211) | 2025 | Computer Science (miscellaneous) | [Q1](https://www.iit.comillas.edu/publicacion/info_revista/en/100/computers-in-industry) |
| [TACL](https://www.scimagojr.com/journalsearch.php?clean=0&q=21101049047&tip=sid) [8](https://doi.org/10.1162/tacl_a_00461) | 2022 | Artificial Intelligence, Linguistics and Language | [Q1](https://vrip.ucm.cl/wp-content/uploads/2023/07/Guia_de_publicacion_WoS_2022_para_invesigadoras_e_investigadores_UCM.pdf#page=342) |
| [IEEE Access](https://www.scimagojr.com/journalsearch.php?clean=0&q=21100374601&tip=sid) [10](https://doi.org/10.1109/ACCESS.2021.3058278) [1](https://doi.org/10.1109/ACCESS.2024.3349971) [7](https://doi.org/10.1109/ACCESS.2024.3390048) | 2021, 2024 | Computer Science (miscellaneous) | [Q2 / Q2](https://www.iit.comillas.edu/publicacion/info_revista/en/457/IEEE_Access) |
| [Language Resources and Evaluation](https://www.scimagojr.com/journalsearch.php?q=145663&tip=sid) [3](https://doi.org/10.1007/s10579-025-09869-6) | 2025 | Linguistics and Language | Teyitsiz |
| [Information Processing & Management](https://www.scimagojr.com/journalsearch.php?clean=0&q=12689&tip=sid) [4](https://doi.org/10.1016/j.ipm.2015.08.004) | 2016 | Library and Information Sciences | Teyitsiz |
| [Engineering Science and Technology, an International Journal](https://www.scimagojr.com/journalsearch.php?q=21100806003&tip=sid) [5](https://doi.org/10.1016/j.jestch.2022.101192) | 2022 | Civil and Structural Engineering | Teyitsiz |

_Dergi adları SCImago’nun Scopus tabanlı yıllık SJR tablolarını açar. Son sütun, Comillas IIT ve TACL için UCM’nin yayımladığı tarihsel JIF kayıtlarına bağlanır. Bunlar ikincil kontrollerdir. Clarivate aboneliği üzerinden tüm kategoriler doğrulanmadı. Yayın yılı derginin cilt yılıdır. TACL, Transactions of the Association for Computational Linguistics kısaltmasıdır._

On çalışmanın yedisi bilgisayar bilimi veya yapay zekâ kategorisinde, biri dilbilimde, ikisi komşu alanlarda SJR Q1. [3](https://doi.org/10.1007/s10579-025-09869-6) ve [4](https://doi.org/10.1016/j.ipm.2015.08.004) için Computer Science Applications aynı yıl Q2. JCR kontrolü bulunan dört çalışma [2](https://doi.org/10.1016/j.eswa.2024.124737) [6](https://doi.org/10.1016/j.compind.2024.104211) [8](https://doi.org/10.1162/tacl_a_00461) [9](https://doi.org/10.1016/j.eswa.2018.06.022) Q1 görünüyor. IEEE Access yayınlarını JCR Q1 saymak hatalı olur.

### Seçim ve sınırlar

Türkçede duygu, yazım düzeltme ve biçimbilim çalışmalarını, diğer dillerde karşılaştırılabilir bozulma ve eğitim deneylerini seçtim. Yalnız etiket hatasını inceleyen çalışmaları dışarıda bıraktım. Bazı kayıtlar özet veya yayınevi önizlemesiyle sınırlı. 26, raporda kullanılan çalışma sayısıdır. Tam Web of Science ve Scopus kayıtları taranmadığından yokluk ya da dünya çapında öncelik kanıtlanamaz.

## Türkiye’de hangi sorular yanıtlandı?

### Hata ekleyerek eğitim

Onan ve Balbal (2024), TRSAv1 üzerinde Türkçeye ve göreve özgü dönüşümlerle genel artırma yöntemlerini karşılaştırdı. Yazım hatası üretiminde silme, ekleme, değiştirme ve harflerin yerini değiştirmeyi tanımladılar. [Tablo 3’ün açıklamasında](https://www.academia.edu/123741399/Improving_Turkish_Text_Sentiment_Classification_through_Task_Specific_and_Universal_Transformations_An_Ensemble_Data_Augmentation_Approach) hata eklemenin sınıflandırma doğruluğuna katkısını bildiriyorlar. Nihai altı dönüşümlük bileşim bu işlemi içermiyor. Toplam kazancı tek başına yazım hatasına bağlamak doğru olmaz. [1](https://doi.org/10.1109/ACCESS.2024.3349971)

Bu sonuç, belirli bir hata türüyle eğitimden sonra daha önce görülmemiş gerçek hatalarda ne kadar başarı korunduğunu göstermiyor. Aynı örnekte değişen performans ile genel veri artırma kazancını ayrı ölçmek gerekiyor.

### Normalizasyon ve Türkçeye özgü belirsizlik

Yıldırım ve arkadaşları (2014) sosyal medya duygu analizinde ortalama F ölçüsünü 73,38’den 78,05’e çıkardı. Normalizasyona kök bulma ve olumsuzluk işlemi eklenince değer 78,83 oldu. Bu [deneydeki 4,67 puanlık artış](https://web.itu.edu.tr/~gulsenc/papers/turklang_final_manuscript.pdf) bugünkü Transformer’lar için beklenen etki büyüklüğü sayılamaz. Normalizasyonu ayrı bir karşılaştırma kolu yapmak için güçlü bir gerekçe sunar. [11](https://dergipark.org.tr/tr/pub/tbbmd/article/238817)

Arslan (2016), Türkçe bilgi erişiminde kayıp harfleri geri yüklemenin tüm harfleri sadeleştirmeye göre daha dayanıklı sonuç verdiğini gösterdi. “Öldü” sözcüğünün “oldu”ya dönüşmesi gibi geçerli başka bir sözcük oluşabilir. Demir ve Topçu (2022) ise Türkçe tweet normalizasyonunu sözcük türü etiketleme ve bağımlılık çözümlemede sınadı. İki makale de farklı görevlerdeki mekanizmayı aydınlatıyor. [4](https://doi.org/10.1016/j.ipm.2015.08.004) [5](https://doi.org/10.1016/j.jestch.2022.101192)

### FSMTSAD ile fark

Zümberoğlu ve arkadaşları (2025), bölüm 4.1.1 ve Şekil 6’da ELECTRA’nın olumlu, olumsuz ve nötr üç gürültülü örneğini gösteriyor. Eksik harfler ve uzatmalar birlikte görülebiliyor. Bu gösterimden hata türü başına bir performans düşüşü veya güven aralığı hesaplanamaz. [12](https://doi.org/10.3390/app15042062)

Bir ayrıntı sonuçların tekrarlanabilirliğini etkiliyor. Makalede 7.000 örneklik çekirdek, geri çeviri ve eş anlamlı sözcüklerle 15.853 satıra çıkarılmış. Tablo 3 ve yerel dosya sayımı 5.284 olumlu, 5.206 nötr ve 5.363 olumsuz örnekte uyuşuyor. Metindeki bir paragrafta nötr için 5.284 yazıyor. Bu sayı toplamla tutarsız. Tablo 3 esas alınmalı. [12](https://doi.org/10.3390/app15042062)

> **Uygulama kararı**
>
> FSMTSAD’da tam eşleştirilmiş eğriler hâlâ yararlı. Makalenin yeni iddiasını, bu eğrilerin bağımsız kullanıcı metinlerindeki kaybı ne kadar iyi öngördüğü üzerine kur.

_[12](https://doi.org/10.3390/app15042062) için [Applied Sciences](https://www.scimagojr.com/journalsearch.php?q=21100829268&tip=sid) 2025 SJR Computer Science Applications Q2. [11](https://dergipark.org.tr/tr/pub/tbbmd/article/238817) tarihsel Türkçe öncül olarak kullanıldı._

## Hangi sonuçlar Türkçeye taşınabilir?

### Üç sınıfta değişen gürültü düzeyleri

Barbosa ve arkadaşları (2025), olumlu, olumsuz ve nötr cümlelere 12 tür sözdizimsel ve anlamsal gürültüyü farklı seviyelerde uygulayarak üç bulut hizmetini karşılaştırdı. Kendi koşullarında Google sözdizimsel, Microsoft anlamsal bozulmalara daha dayanıklıydı. Bu, hata türü değişince sıralamanın da değişebildiğini gösteriyor. Çalışma, denetimli Türkçe ince ayarın hangi eğitim karışımından fayda göreceğini belirlemiyor. [6](https://doi.org/10.1016/j.compind.2024.104211)

### Arapçada sözcük parçaları ve karakterler

Alomari ve Ahmad (2024) beş veri kümesinde tweet ve yorum duygusu ile haber sınıflandırmayı ele aldı. Hatasız metinde AraBERT öne çıktı. Yazım hatalarıyla raporlanan düşüş aralıkları WordPiece için %2-14, sözcük tabanlı yaklaşım için %5-19 ve karakter üçlüleri için %0-8 oldu. Bunlar görevler arası raporlanan oranlar. Macro-F1 puanı olarak yorumlanamaz. BiGRU ve AraBERT mimarileri de değiştiği için farkın ne kadarını parçalama yönteminin açıkladığı bilinmiyor. [7](https://doi.org/10.1109/ACCESS.2024.3390048)

### Eğitimde görülmeyen gürültü

Xue ve arkadaşları (2022) mT5 ve bayt tabanlı ByT5’i karşılaştırdı. [Tablo 6](https://aclanthology.org/2022.tacl-1.17.pdf#page=8) eğitimde gürültü görülen ve yalnız değerlendirmede eklenen koşulları ayırıyor. Alttaki sayılar XNLI doğruluğudur. Türkçe duygu analizi tahmini değildir. [8](https://doi.org/10.1162/tacl_a_00461)

| Model | Özgün | Silmede kayıp | Tekrarda kayıp |
| --- | --- | --- | --- |
| mT5 | 81,1 | 18,3 puan | 12,3 puan |
| ByT5 | 79,7 | 11,4 puan | 5,9 puan |

Tablodaki iki gürültü türü de yalnızca değerlendirme aşamasında eklendi. Bu örnekte özgün puanla dayanıklılık farklı sıralamalar veriyor. Aynı modele ait özgün ve bozuk puanları kayıpla birlikte göster. Üç ila beş harflik dizilere dayalı TF-IDF ve doğrusal SVM, farklı bir temsili düşük maliyetle sınar.

### Ayrı tutulması gereken iki deney

Symeonidis ve arkadaşları iki Twitter kümesinde 16 ön işlemi tek tek ve birlikte sınadı. Her işlemin etkisi aynı yönde değildi. [9](https://doi.org/10.1016/j.eswa.2018.06.022) Wang ve arkadaşlarının IMDb ve Yelp’te %90,7 ve %96,9 olarak verdiği doğruluk ise saldırı tespitine ait. Hedefli saldırı başarısını sıradan yazım hatalarındaki duygu doğruluğuyla aynı tabloda sıralama. [10](https://doi.org/10.1109/ACCESS.2021.3058278)

## Araştırma boşluğunun sınırları

### Model karşılaştırması ne kadar yeni?

Najafi ve Varol (2024), TurkishBERTweet’i sosyal medya için önceden eğitti. Üç sınıflı duygu analizi, farklı veri kümelerine aktarım, standart ince ayar, LoRA ve ticari dil modelleriyle karşılaştırmalar sundu. [2](https://doi.org/10.1016/j.eswa.2024.124737) Çakıcı ve arkadaşları 78 yayından 80’i aşkın veri kümesi derledi. Dört model ve dört kümede başarı sıralamasının alan ve etiket dağılımına bağlı olduğunu gösterdi. [3](https://doi.org/10.1007/s10579-025-09869-6)

Karakaş ve Şimşek’in 2026 ön baskısında Türkçe e-ticaret yorumlarında ince ayarlı BERTurk, üç sınıflı görevde istemle çalışan LLM’leri geçti. Nötr metinler önemli bir hata kaynağıydı. Bu bulgu FSMTSAD’a doğrudan aktarılamaz. [16](https://arxiv.org/abs/2606.29614) Özcan ve arkadaşları ise sabit lojistik regresyonla beş temsili, biçimbilimsel karmaşıklık dilimlerinde karşılaştırdı. [Bildiri özetine](https://avesis.yyu.edu.tr/yayin/6ecbfaeb-476a-44f1-8b36-3ff30362e9c9/turkce-duygu-analizinde-metin-temsil-yontemlerinin-basarim-ve-morfolojik-dayaniklilik-acisindan-karsilastirilmasi) göre görev ikili. Aynı sözcüğün kök ve ekine tek harflik müdahale farklı bir soru. [15](https://doi.org/10.1109/IDAP71869.2026.11727926)

### Diller arası bulgular

| Çalışma | Sınanan durum | Bizim için sınır |
| --- | --- | --- |
| Kumar ve ark. [17](https://aclanthology.org/2020.wnut-1.3/) | %5 klavye komşusu değişiminde IMDb F1 0,93’ten 0,79’a, SST-2 0,89’dan 0,80’e indi. [Tablo 1](https://aclanthology.org/2020.wnut-1.3.pdf#page=4) | Oran karakter bazlı. Eğitim ve test ayrımından önce gürültü eklenmiş. |
| Moradi ve Samwald [18](https://aclanthology.org/2021.emnlp-main.117/) | BERT, XLNet, RoBERTa ve ELMo küçük karakter ve sözcük müdahalelerine duyarlı. | Tek bir bozulma ailesi tüm davranışı temsil etmiyor. |
| Ouyang ve ark. [19](https://doi.org/10.3390/electronics13245043) | BERT, RoBERTa ve ChatGPT bir sözcükte dört yazım müdahalesiyle sınandı. SST’de risk Amazon’a göre yüksekti. | Metin uzunluğuna göre ayır. Veri kümelerinin farkını yalnızca uzunluğa bağlama. |
| Malykh ve ark. [20](https://aclanthology.org/W18-6108/) | RoVe deneylerinde Türkçe de var. Türkçe görevi iki cümlenin aynı anlamı taşıyıp taşımadığını belirleme. Duygu deneyleri İngilizce ve Rusça. | “Türkçe hiç incelenmedi” denemez. |
| Aliakbarzadeh ve ark. [21](https://arxiv.org/abs/2501.08322) | Türkçe dahil altı dilde Wikipedia düzenlemelerinden hata sözlüğü ve dokuz model. Görevler çıkarım, varlık ve niyet. | Gerçek hatalardan örnekleme ile doğal duygu çiftlerini ayır. |

### Hangi çalışmalar aynı soruyu yanıtlamıyor?

Bir saldırganın en zararlı değişikliği aradığı koşul [25](https://aclanthology.org/P19-1561/), kullanıcının yanlışlıkla tuşa bastığı koşuldan farklıdır. Benzer biçimde yazım düzelticisinde yüksek sözcük doğruluğu, duygu modelinde iyileşme garantisi vermez. Bu yüzden düzelticinin çıktısını asıl duygu görevi üzerinden değerlendirmek gerekir. [14](https://doi.org/10.7717/peerj-cs.2889) [26](https://doi.org/10.1017/nlp.2026.10020)

_[19](https://doi.org/10.3390/electronics13245043) için [Electronics](https://www.scimagojr.com/journalsearch.php?q=21100829272&tip=sid) 2024 SJR Q2. Bildiri ve ön baskılar fikir önceliğini incelemek için dahil edildi. Dergi Q1 sayısına eklenmedi._

## Aynı yüzde, farklı sayıda değişiklik

FSMTSAD grouped-v2 doğrulama bölümünde 899 gruptan 1.561 kaynak metin ve bunlara ait 18.732 koşul satırı incelendi. Gürültü üreteci hedef yüzdeyi uygun sözcükler üzerinden tutturuyor. Kısa metinlerde olasılıklı yuvarlama sıfır düzenleme de verebiliyor.

| İşlem | Hedef | Sözcük % | Metin n | Metin % | Harf / m. | Ek token / m. |
| --- | --- | --- | --- | --- | --- | --- |
| ASCII | %5 | 4,99 | 481 | 30,8 | 1,68 | +0,94 |
| ASCII | %10 | 9,98 | 871 | 55,8 | 1,80 | +1,01 |
| ASCII | %20 | 20,04 | 1.267 | 81,2 | 2,46 | +1,38 |
| Silme | %5 | 5,04 | 764 | 48,9 | 1,05 | +1,15 |
| Silme | %10 | 10,07 | 1.222 | 78,3 | 1,31 | +1,43 |
| Silme | %20 | 20,01 | 1.484 | 95,1 | 2,15 | +2,33 |
| Ekleme | %5 | 5,05 | 769 | 49,3 | 1,04 | +2,11 |
| Ekleme | %10 | 10,00 | 1.216 | 77,9 | 1,31 | +2,61 |
| Ekleme | %20 | 20,03 | 1.486 | 95,2 | 2,15 | +4,31 |
| Tekrar | %5 | 5,11 | 879 | 56,3 | 1,07 | +1,68 |
| Tekrar | %10 | 9,99 | 1.291 | 82,7 | 1,42 | +2,23 |
| Tekrar | %20 | 20,01 | 1.510 | 96,7 | 2,44 | +3,83 |

_Her satırın paydası 1.561 metin. Sözcük oranı, düzenlenen sözcük toplamının uygun sözcük toplamına bölümüdür. Son iki sütun yalnızca değişen metin başına karakter işlemi ve ortalama net token artışıdır. Tüm sözcüğü ASCII’ye çevirmek birden fazla harfe dokunabilir._

### Bu fark sonuçları nasıl etkiler?

%5 ASCII’de 1.080 metin, %5 tekrarda 682 metin aynı kaldı. Sadece tüm örneklerdeki macro-F1 farkına bakmak, hatayla karşılaşma sıklığı ile hata başına kırılganlığı karıştırır. Yalnızca değişenleri karşılaştırmak da farklı sözcük ve metinleri seçebilir.

> **Eşleştirilmiş deney yapılabilir**
>
> 1.462 metinde (%93,7) ve 830 grupta dört işleme de uygun bir iç harf var. Mevcut çok harfli ASCII koşulunu koru. Yeni deneyde aynı sözcükteki aynı Türkçe harfi tek seferde dönüştür, sil, tekrarla veya hemen önüne farklı bir harf ekle. Hangi konumun seçileceğini önceden sabitle.

_Kaynak  •  scripts/validation_noise_audit.py  •  Gürültü tohumu 1729  •  Doğrulama dosyasının SHA-256 başlangıcı d485c8a27cc0. Eşleştirilebilirlik sayımı, model sonucu veya anlamın korunduğu yönünde bir karar içermez._

## Etiket, parçalama ve tahmin hatası

### İki modelde aynı token dizileri

Yerel BERTurk ve Türkçe ELECTRA için sözlük ve tokenizer ayar dosyalarının SHA-256 özetleri eşleşti. Transformers 4.57.1 ile 20.293 satırdan elde edilen 11.867 farklı metnin hepsinde, özel işaretler dahil, kesme öncesi token kimlikleri iki modelde aynıydı. 256 token sınırını aşan girdi yoktu. Bu bulgu bu kontrol noktaları ve doğrulama girdileriyle sınırlı.

İki modelin öğrenilmiş ağırlıkları ve bağlamsal temsilleri farklı olabilir. Bir duygu farkını sözlük farkına bağlayamayız. Eklemede %20 düzeyi değişen metin başına 4,31 ek token üretirken silmede 2,33 üretti. Bu ilişkiyi tahmin kaybıyla ayrıca ölçmek gerekir. Nedensellik çıkarmak için bu sayılar yetersiz.

### İnsan denetiminde iki farklı ölçü

| Ölçüt | Sonuç | Yorum |
| --- | --- | --- |
| Aynı kişinin iki sürüme aynı duygu vermesi | 180 / 180 | Bu örneklemde üç sınıf düzeyinde duygu korundu. |
| Özgün metinde kişi ile FSMTSAD uyumu | 152 / 180 | %84,4 uyum. 28 fark, 28 kesin veri hatası anlamına gelmez. |
| Referans sınıfı nötr olanlarda uyum | 44 / 60 | 16 uyuşmazlık nötr kaynaklı. Sekizi olumlu, sekizi olumsuz etiketlendi. |

Her hücrede 15 çift var. İki sürümün ayrı satırlarda sorulması, bozulmanın etiketi koruyup korumadığını ölçüyor. 360 karar tek kişiden geldi. Önceki yapay zekâ incelemesi ikinci bağımsız insan olarak raporlanamaz. Ana referansları koru, uzlaşı etiketleriyle duyarlılık analizini ayrıca sun.

FSMTSAD’ın kaynak makalesi, etiket anlaşmazlıklarında büyük dil modellerine de başvurulduğunu belirtiyor. [12](https://doi.org/10.3390/app15042062) Bunun belirli bir modeli kayırdığı sonucuna varılamaz. Yine de dış test etiketlerini yalnızca insan değerlendirmesiyle oluşturmak, model karşılaştırmasını yorumlamayı kolaylaştırır.

### LLM pilotu hangi davranışı gösterdi?

Altı seçilmiş kısa kaynaktan 40 farklı girdi üretildi. 34 farklı değişmiş girdide BİLGE ile Jev 23’er doğruya ulaştı. Tahminleri sırasıyla 2 ve 4 kez değişti. GPT-OSS’un dokuz değişiminin dördü düzeltme, biri doğru cevabı bozma, dördü bir yanlıştan diğerine geçişti. Yalnız değişim sayısı yanıltabilir.

_Yerel dayanaklar  •  Doğrulama ölçümü, results/audit_v2_human/README.md ve protocol/llm_pilot_v2.json ile belgelenen pilot. 34 varyant altı kaynakta kümelendiği için sonuçlar model sıralaması üretmez._

## Yapay hatadan gerçek yazıma aktarım

> Birinci hedef, daha gerçekçi hata üretiminin aynı bütçeli rastgele artırmaya göre doğal yazımda ek yarar sağlayıp sağlamadığını ölçmek.

### Neden iki eğitim karışımı gerekiyor?

Náplava ve arkadaşları düzeltme derlemlerinden hata dağılımı çıkardı. Gürültüyle eğitimin ve önce düzeltmenin yararı göreve ve veri ölçeğine göre değişti. [22](https://aclanthology.org/2021.wnut-1.38/) Karpukhin ve arkadaşları çeviride basit rastgele hataların da doğal hatalara aktarılabildiğini gösterdi. [23](https://aclanthology.org/D19-5506/) Türkçe duygu analizinde daha karmaşık üreticinin üstünlüğü bu yüzden açık bir hipotez.

| Koşul | Eğitim ve çıkarım | Yalıtılan etki |
| --- | --- | --- |
| A / Özgün | Kaynak eğitim metni. Ek düzeltme uygulanmaz. | Temel performans |
| B / Rastgele | Önceden seçilmiş satırlara uygun rastgele işlemler. Satır sayısı sabit. | Genel artırma kazancı |
| C / Gözlenen dağılım | Aynı satır ve karakter bütçesi. Tür, konum ve harf olasılıkları ayrı geliştirme verisinden gelir. | Gerçek hata dağılımının ek katkısı |
| D / Düzeltme | A’nın ağırlıkları korunur. Çıkarımdan önce sabit bir düzeltici uygulanır. | Yeniden eğitim gerektirmeyen seçenek |

İki encoder için A, B ve C kollarını üç eğitim tohumu ile çalıştırmak 18 ince ayar gerektirir. D ek eğitim gerektirmez. Önce BERTurk ile yapılan dokuz koşu ana hipotezi sınayabilir. ELECTRA ikinci modelde tekrardır. Güncelleme sayısı, veri bölümü, arama bütçesi ve model seçme kriteri sabitlenmeli.

### Doğal çiftleri nasıl kurmalı?

Hata sıklıklarını çıkarmak için #Turki$hTweets gerçek yanlış ve doğru sözcük etiketleri sunuyor. NoisyWikiTr ise komşu tuş ve sık hata gibi kurallar için örnek sağlar. İkisi de hazır üç sınıflı doğal duygu testi olarak kullanılamaz. [13](https://aclanthology.org/2020.findings-emnlp.374/) [14](https://doi.org/10.7717/peerj-cs.2889)

Erişim ve kullanım koşulları uygun, bağımsız bir kaynaktan yazımı doğal olarak bozuk Türkçe yorumlar seç. Ham sürümü sakla. Ayrı bir editör yalnızca açık yazım hatalarını düzeltsin. Kullanıcı, metin ailesi ve benzer içerik çakışmalarını ayıkla. Test çiftlerinden hata olasılığı öğrenme. B ile C’de ortak işlem kümesini kullan. Olasılığı düşük bir hata için aynı sayıda uygun konum yoksa her iki kolda da ortak alt kümeyi seç.

_[14](https://doi.org/10.7717/peerj-cs.2889) için [PeerJ Computer Science](https://www.scimagojr.com/journalsearch.php?q=21100830173&tip=sid) 2025 SJR Computer Science (miscellaneous) Q2. Önerilen yeni kollar henüz çalıştırılmadı._

## Başarı ölçütünü testten önce belirle

### Birincil karşılaştırma

Birincil model BERTurk olsun. Doğal yazım testinin insan tarafından duygu eşdeğerliği doğrulanmış ham sürümlerinde C ile B arasındaki macro-F1 farkını ölç. Her eğitim tohumu için skoru ayrı hesaplayıp eşleştirilmiş farkların ortalamasını al. Ham ve en az müdahaleyle düzeltilmiş sürümleri aynı örnekler üzerinde karşılaştır.

> **Örnek karar kuralı**
>
> Doğal ham girdide C eksi B farkının %95 güven aralığı sıfırın üzerinde kalırsa C lehine kanıt vardır. Ayrıca özgün FSMTSAD’da C eksi A farkının tek yönlü %95 alt sınırı önceden gerekçelendirilen kayıp eşiğini aşmalı. Örnek sınır -0,01 macro-F1. Eşik kabul edilmeden önce uygulama için anlamı belirlenmeli.

Doğal veride iki kolun düzeltilmiş sürümden ham sürüme kaybını da karşılaştır. Ham başarı artışı genel bir iyileşmeden gelebilir. Bozulmaya özgü dayanıklılık iddiası için C’nin kaybının B’ye göre azalıp azalmadığını ayrıca göster. Sıfırı içeren aralık eşdeğerlik kanıtı sayılmaz.

### Belirsizlik, tekrarlar ve raporlama

01  Aynı kaynak ailesine ait tüm sürümleri birlikte tutarak grupları yerine koymalı yeniden örnekle. Her çekilişte tüm sistemlere aynı grupları uygula ve macro-F1’ı baştan hesapla. Örneğin 10.000 çekilişle yüzdelik aralıkları ver. Üç eğitim tohumunun tekil sonuçlarını da göster. Grup aralığı eğitim oynaklığını bütünüyle kapsamaz.

02  Ana sentetik test için mevcut 1729 tohumunu koru. İki ek üretim tohumu ile kararlılığı ölç. Aynı kaynaktan gelen metinleri ve tohumları bağımsız gözlem gibi sayma. Önceden seçilmiş ikincil karşılaştırma ailesinde Holm düzeltmesi kullan. Keşifsel dilimlerde örnek sayısını belirt.

03  Her koşulda özgün ve bozuk macro-F1, sınıf F1, doğruluk ve puan kaybı ver. Tüm metin, gerçekten değişen metin ve tek düzenlemeli ortak alt küme için ayrı hesapla. Her dilimde özgün karşılaştırma aynı kaynaklardan oluşmalı.

04  Zarar oranını özgünde doğru olanların bozukta yanlışlaşan payı, düzelmeyi özgünde yanlış olanların doğruya dönen payı olarak tanımla. Yanlıştan farklı yanlışa geçiş ve geçersiz yanıtı ayrıca göster. Sırf daha az tahmin değiştirdiği için bir modeli dayanıklı ilan etme.

05  Ek bir aktarım deneyinde ASCII dönüşümünü eğitim artırmasından tamamen çıkar. Sabit toplam işlem sayısını diğer türlere dağıt. ASCII testinde kalan kazancı ölç. Bu karşılaştırma belirli bir hata kuralını öğrenme ile başka hatalara genellemeyi ayırmaya yardım eder. [8](https://doi.org/10.1162/tacl_a_00461)

## Dönem projesinden makaleye

### 1   Önce mevcut deneyin geçerliliği

FSMTSAD’daki 15.853 satırdan 237 tam tekrar çıkarılmış. v2’de 15.616 metin ve 9.002 grup var. Eğitim, doğrulama ve test boyutları sırasıyla 12.494, 1.561 ve 1.561. Özgün metinde zaten yazım hatası olabileceği için “temiz” ifadesini “ek bozulma uygulanmadı” diye tanımla.

Önceki pilot eğitiminde v2 testinin 1.416 metni kullanılmış. v2’yi temel ağırlıklardan yeniden eğit. Eski sonuçları v2 sonuçlarına katma. Kaynak ve aile üstverileri eksik olduğu için benzerlik kontrolleri her türetilmiş örneği bulamayabilir. Bağımsız doğal testi yeni bir doğrulama fırsatı olarak tasarla.

### 2   Doğal örnekleri ve etiketleri güvenceye al

Geliştirmede 60-100 farklı gruptan bir pilotla anlaşmazlığı ve sistemler arası uyuşmazlığı ölç. Ayrı test için örnek sayısını, anlamlı en küçük etkiyi yakalama olasılığını grup düzeyinde simüle ederek seç. Birkaç yüz çift başlangıç maliyet tahminidir. Önceden yeterlilik garantisi vermez.

Ana dili Türkçe olan iki değerlendirici, eşleri ayrı oturumlarda ve karışık sırada, referanslardan ve model çıktılarından habersiz etiketlesin. Belirsiz seçeneği, ham uyum, Cohen kappa ve uyuşmazlık çözümünü kaydet. Vurgu uzatması duygu sinyali olabilir. [24](https://aclanthology.org/D11-1052/) Anlamı veya yoğunluğu değişen çiftleri ayrıca raporla. Sessizce silme.

### 3   Türkçeye özgü mekanizmayı araştır

Şimdiki silme, ekleme ve tekrar işlemleri ilk harfle son iki harfi koruyor. Bu kural kısa son eklerin daha az sınanmasına yol açabilir. Ayrı bir alt deneyde çözümleyici ve elle denetimle kök ve ek konumlarını belirle. Aynı sözcükte eşit tek düzenleme uygula. Olumsuzluk anlamını değiştiren örnekleri anlam koruma testinden ayır. [4](https://doi.org/10.1016/j.ipm.2015.08.004) [15](https://doi.org/10.1109/IDAP71869.2026.11727926)

### 4   LLM karşılaştırmasını ikincil tut

BİLGE, Jev, Llama, DeepSeek ve GPT-OSS için aynı kaynakları kullan. İstem, örnek sayısı, model sürümü, tarih ve kod çözme ayarlarını dondur. Temel modelin tamamlama biçimini belirt. Etiketli eğitim gören encoder ile istemle çalışan LLM arasında gözlenen fark, dil uzmanlığının tek başına etkisini ölçmez. [2](https://doi.org/10.1016/j.eswa.2024.124737) [16](https://arxiv.org/abs/2606.29614)

Gerçek kullanıcı metinleri dış hizmetlere gönderilemiyorsa karşılaştırmayı bütün sistemlerin kullanabildiği ortak izinli alt kümede yap. LLM’ler için özgün metinde zaten yanlış sınıflandırılanları dışlayarak bir başarı sıralaması oluşturma.

_Yerel dayanaklar  •  v2 manifesti, proje README’sindeki pilot örtüşme kaydı, robustness/noise.py ve insan denetim raporu. Bu inceleme sırasında test metinleri açılmadı ve yeni model eğitilmedi._

## Danışmana sunulabilecek çerçeve

> **Önerilen makale başlığı**
>
> Türkçe duygu analizinde yapay yazım hatalarından doğal kullanıcı metinlerine aktarım

### Literatürden türeyen gerekçe

Türkçe duygu analizinde yazım hatası ekleme ve metin normalizasyonunun sınıflandırmaya katkısı araştırılmıştır. [1](https://doi.org/10.1109/ACCESS.2024.3349971) [11](https://dergipark.org.tr/tr/pub/tbbmd/article/238817) Gürültü düzeyinin etkisi farklı duygu hizmetlerinde, eğitimde görülmeyen gürültünün etkisi ise çok dilli dil anlama modellerinde gösterilmiştir. [6](https://doi.org/10.1016/j.compind.2024.104211) [8](https://doi.org/10.1162/tacl_a_00461) Türkçede açık kalan nokta, gözlenen kullanıcı hatalarından türetilen bir eğitim dağılımının, aynı sayıda rastgele değişikliğe kıyasla bağımsız ve doğal olarak hatalı yorumlarda sağladığı ek yarardır.

Çalışma bu soruyu üç sınıflı duygu analizinde, grup bazında ayrılmış bir değerlendirme ve asgari düzeyde düzeltilmiş kullanıcı metni çiftleriyle inceleyecektir. Aynı konumda yapılan tek harflik değişiklikler, farklı hata türlerine maruz kalma sıklığının etkisini azaltacaktır. Özgün metin başarısı ve nötr sınıftaki hatalar ayrı raporlanacaktır.

### Hangi sonuç iddiayı değiştirir?

| Gözlem | Yorum |
| --- | --- |
| C yalnız yapay testte üstün. | Doğal yazıma aktarım gösterilemedi. Üreticinin teste benzemesi olası açıklama. |
| C ham ve düzeltilmiş metinde benzer ölçüde üstün. | Genel performans kazanımı var. Gürültüye özel kazanç için kayıp farkına bakılmalı. |
| B ve C farkının aralığı geniş. | Örneklem ayırmaya yetmemiş olabilir. Basit artırmanın eşdeğer olduğu söylenemez. |
| Harf tekrarı doğal metinde yararlı, yapay testte zararlı. | Vurgu ve rastgele tekrar ayrı incelenmeli. [24](https://aclanthology.org/D11-1052/) |

### Taramayı güncellemek için

Arama kümeleri “Turkish sentiment analysis” + “spelling errors / augmentation / BERTurk”, “Türkçe duygu analizi” + “yazım hataları / morfolojik dayanıklılık”, “sentiment classification” + “typos / misspellings / noise tolerance” ve “synthetic noise” + “natural noise / robustness” terimlerini içerdi. Hedefli saldırılar [25](https://aclanthology.org/P19-1561/) ve genel yazım çalışmaları [26](https://doi.org/10.1017/nlp.2026.10020) yalnız yöntem bağlamında kullanıldı.

_Gönderimden önce aynı sorguları Scopus ve Web of Science’ta başlık, özet ve anahtar kelimelerde tekrarla. [1](https://doi.org/10.1109/ACCESS.2024.3349971) [3](https://doi.org/10.1007/s10579-025-09869-6) [6](https://doi.org/10.1016/j.compind.2024.104211) [7](https://doi.org/10.1109/ACCESS.2024.3390048) [22](https://aclanthology.org/2021.wnut-1.38/) için ileri atıfları tara. Eşleşme çıkarsa katkıyı birebir farklarla sınırla._

## Dergiler ve Türkçe veri kaynakları

_Yayın başlıkları DOI, yayınevi veya arşiv kaydını açar. [1](https://doi.org/10.1109/ACCESS.2024.3349971) ile [10](https://doi.org/10.1109/ACCESS.2021.3058278) arasındaki kayıtların yıl ve kategori doğrulaması sayfa 2’dedir. Diğer kayıtlar, konuya yakınlıkları nedeniyle eklendi._

1. Onan, A. ve Balbal, K. F. (2024). [Improving Turkish Text Sentiment Classification Through Task-Specific and Universal Transformations: An Ensemble Data Augmentation Approach](https://doi.org/10.1109/ACCESS.2024.3349971). IEEE Access 12, 4413-4458.

2. Najafi, A. ve Varol, O. (2024). [TurkishBERTweet: Fast and reliable large language model for social media analysis](https://doi.org/10.1016/j.eswa.2024.124737). Expert Systems with Applications 255, 124737.

3. Çakıcı, Ş. ve ark. (2025). [A cross-validation study of Turkish sentiment analysis datasets and tools](https://doi.org/10.1007/s10579-025-09869-6). Language Resources and Evaluation 59, 4003-4041.

4. Arslan, A. (2016). [DeASCIIfication approach to handle diacritics in Turkish information retrieval](https://doi.org/10.1016/j.ipm.2015.08.004). Information Processing & Management 52(2), 326-339.

5. Demir, Ş. ve Topçu, B. (2022). [Graph-based Turkish text normalization and its impact on noisy text processing](https://doi.org/10.1016/j.jestch.2022.101192). Engineering Science and Technology, an International Journal 35, 101192.

6. Barbosa, J. ve ark. (2025). [Evaluating the noise tolerance of Cloud NLP services across Amazon, Microsoft, and Google](https://doi.org/10.1016/j.compind.2024.104211). Computers in Industry 164, 104211.

7. Alomari, D. ve Ahmad, I. (2024). [Exploring Character Trigrams for Robust Arabic Text Classification: A Comparative Analysis in the Face of Vocabulary Expansion and Misspelled Words](https://doi.org/10.1109/ACCESS.2024.3390048). IEEE Access 12, 57103-57116.

8. Xue, L. ve ark. (2022). [ByT5: Towards a Token-Free Future with Pre-trained Byte-to-Byte Models](https://doi.org/10.1162/tacl_a_00461). Transactions of the Association for Computational Linguistics 10, 291-306.

9. Symeonidis, S., Effrosynidis, D. ve Arampatzis, A. (2018). [A comparative evaluation of pre-processing techniques and their interactions for twitter sentiment analysis](https://doi.org/10.1016/j.eswa.2018.06.022). Expert Systems with Applications 110, 298-310.

10. Wang, W. ve ark. (2021). [TextFirewall: Omni-Defending Against Adversarial Texts in Sentiment Classification](https://doi.org/10.1109/ACCESS.2021.3058278). IEEE Access 9.

11. Yıldırım, E., Çetin, F. S., Eryiğit, G. ve Temel, T. (2014). [The Impact of NLP on Turkish Sentiment Analysis](https://dergipark.org.tr/tr/pub/tbbmd/article/238817). TBV Bilgisayar Bilimleri ve Mühendisliği Dergisi 7(1).

12. Zümberoğlu, K. B. ve ark. (2025). [Towards Better Sentiment Analysis in the Turkish Language: Dataset Improvements and Model Innovations](https://doi.org/10.3390/app15042062). Applied Sciences 15(4), 2062.

13. Koksal, A. T. ve ark. (2020). [#Turki$hTweets: A Benchmark Dataset for Turkish Text Correction](https://aclanthology.org/2020.findings-emnlp.374/). Findings of EMNLP.

## Yöntemler ve yakın çalışmalar

_Bildiriler, ön baskılar ve görevleri farklı yayınlar yenilik sınırını belirler. Bu sayfadaki yayınlara Q1 üyeliği atfedilmedi. Yazım düzeltme, duygu sınıflandırma ve çeviri puanları doğrudan karşılaştırılamaz._

14. Güzel Turhan, C. (2025). [Leveraging large language models for spelling correction in Turkish](https://doi.org/10.7717/peerj-cs.2889). PeerJ Computer Science 11, e2889.

15. Özcan, B., Akagündüz, E. ve Hark, C. (2026). [Türkçe Duygu Analizinde Metin Temsil Yöntemlerinin Başarım ve Morfolojik Dayanıklılık Açısından Karşılaştırılması](https://doi.org/10.1109/IDAP71869.2026.11727926). IDAP, bildiri.

16. Karakaş, S. ve Şimşek, Y. (2026). [Do We Still Need Fine Tuning? Turkish Sentiment Analysis in the Era of Large Language Model](https://arxiv.org/abs/2606.29614). arXiv 2606.29614, ön baskı.

17. Kumar, A., Makhija, P. ve Gupta, A. (2020). [Noisy Text Data: Achilles’ Heel of BERT](https://aclanthology.org/2020.wnut-1.3/). W-NUT, 16-21.

18. Moradi, M. ve Samwald, M. (2021). [Evaluating the Robustness of Neural Language Models to Input Perturbations](https://aclanthology.org/2021.emnlp-main.117/). EMNLP.

19. Ouyang, T. ve ark. (2024). [Stability Analysis of ChatGPT-Based Sentiment Analysis in AI Quality Assurance](https://doi.org/10.3390/electronics13245043). Electronics 13(24), 5043.

20. Malykh, V., Logacheva, V. ve Khakhulin, T. (2018). [Robust Word Vectors: Context-Informed Embeddings for Noisy Texts](https://aclanthology.org/W18-6108/). W-NUT, 54-63.

21. Aliakbarzadeh, A., Flek, L. ve Karimi, A. (2025). [Exploring Robustness of Multilingual LLMs on Real-World Noisy Data](https://arxiv.org/abs/2501.08322). arXiv 2501.08322, ön baskı sürümü.

22. Náplava, J. ve ark. (2021). [Understanding Model Robustness to User-generated Noisy Texts](https://aclanthology.org/2021.wnut-1.38/). W-NUT.

23. Karpukhin, V. ve ark. (2019). [Training on Synthetic Noise Improves Robustness to Natural Noise in Machine Translation](https://aclanthology.org/D19-5506/). W-NUT, 42-47.

24. Brody, S. ve Diakopoulos, N. (2011). [Cooooooooooooooollllllllllllll!!!!!!!!!!!!!! Using Word Lengthening to Detect Sentiment in Microblogs](https://aclanthology.org/D11-1052/). EMNLP.

25. Pruthi, D., Dhingra, B. ve Lipton, Z. C. (2019). [Combating Adversarial Misspellings with Robust Word Recognition](https://aclanthology.org/P19-1561/). ACL.

26. Sperduti, G. ve Moreo, A. (2026). [Misspellings in natural language processing: A survey of recent literature](https://doi.org/10.1017/nlp.2026.10020). Natural Language Processing 32, 113-159.

### Ölçümü tekrarlama

Proje kökünden, bağımlılıkların kurulu olduğu Python ortamında `python -m scripts.validation_noise_audit` komutunu çalıştır. [Betik](../scripts/validation_noise_audit.py) yerel v2 doğrulama dosyasını ve iki modelin yerel tokenizer dosyalarını gerektirir. Sonuçları `results/validation_noise_audit/summary.json` dosyasına yazar. Test bölümünü veya model ağırlıklarını yüklemez.
