# Türkçe yazım hatalarına dayanıklılık için değerlendirme önerileri

**22 Aralık 2026 · İlk öneriler.** 2A ve 2B hazırlıkları onaylandı. Uygulanan kararlar ve yeni örneklem [ikinci aşama protokolünde](ikinci_asama.md) kayıtlıdır. Aşağıdaki sayılar [üç tohumlu doğrulama ve dış pilot](dogrulama_tablolari.md) sonuçlarından gelir.

## 1. Hangi iddiayı sınayalım?

En güçlü araştırma sorusu, **kontrollü hatalarda ölçülen dayanıklılığın doğal yazım hatalarına ne kadar aktarıldığı**. TurkishBERTweet’te standart düzeltme aynı konumdaki dört müdahalenin tamamında ve özgün metinde doğru kalma oranını 2,46 puan artırdı. Dış pilotta ham macro-F1 farkı −0,44 puandı ve güven aralığı sıfırı içeriyordu. Ölçütler farklı olduğu için bu iki değeri birbirinden çıkarmamalıyız. Yeni bir aktarım karşılaştırmasında iki alanda da aynı ölçütü kullanmayı öneriyorum.

| Soru | Önerilen karşılaştırma | Hangi sonuç destekler? |
|---|---|---|
| Gözlenen hata sıklıklarını kullanmak gerçek yorumlarda yararlı mı? | [İlk protokoldeki](alti_deney.md) BERTurk C − B farkını korumak. Bağımsız ham yorumlarda macro-F1 ölçmek. | Yeni örneklemde fark ve belirsizlik aralığı. Aynı yorumların düzeltilmiş sürümlerindeki farkı ayrıca göstermek. |
| Rastgele artırma kontrollü hatalarda fayda sağlıyor mu? | FSMTSAD testinde B − A. 12 koşulun eşit ağırlıklı macro-F1 ortalamasını ve özgün metindeki farkı birlikte ölçmek. | Daha yüksek gürültülü performansın, özgün girdilerdeki performansla birlikte değerlendirilmesi. |
| Düzeltme kararları ne kadar güvenilir? | D − A, guard − D ve G − guard. Her birinde diğer bileşenler sabit. | Beş sürümde birlikte doğruluk, başlangıçta doğruyken yanlışa dönme ve özgün metne müdahale oranları. |
| Türkçeye özgü hangi örneklerde karar değişiyor? | Aynı yorumda kök ve ek. Olumsuzluk için yalnızca üç konumun da mümkün olduğu yorumlar. | Her alt kümenin paydası, tahmin değişim oranı ve belirsizliği. Çözümleyicinin tanıması ve token sayısı gözlemsel değişkenler. |

İlk soruyu ana dış karşılaştırma olarak korumayı, ikinciyi kontrollü test sorusu olarak ayrıca belirtmeyi öneriyorum. Son iki soru doğrulama sonuçları görüldükten sonra genişletildi. Bu zamanlamayı makalede açıklayalım. [CheckList](https://aclanthology.org/2020.acl-main.442/) belirli davranışları sınama konusunda, [Sperduti ve Moreo’nun derlemesi](https://www.cambridge.org/core/journals/natural-language-processing/article/misspellings-in-natural-language-processing-a-survey-of-recent-literature/54D610B7FE645EA44E1E5D2D3FDC9535) ise yazım hatalarının değerlendirilmesinde yararlı kaynaklar.

## 2. Hangi modeller aynı tabloda yer almalı?

- BERTurk ilk protokoldeki ana model olarak kalsın. ELECTRA ve TurkishBERTweet’te aynı karşılaştırmaları tekrarlayalım. Karakter SVM’yi kontrol modeli olarak kullanalım. SVM’de G uygulanmıyor.
- A, B, C ve E için mevcut 36 ağırlığı koruyalım. D, guard ve G ilgili A ağırlığını paylaşsın. Üç tohumun her birini raporlayalım. En iyi tohumu seçmeyelim. [Reimers ve Gurevych](https://aclanthology.org/D17-1035/) tek koşu ile dağılım raporlamanın farkını inceliyor.
- BİLGE, Llama, DeepSeek, GPT-OSS ve Jev için aynı önceden seçilmiş metinleri ve varyantları kullanalım. Aynı alt kümede encoder ve SVM sonuçlarını da hesaplayalım. Üç sınıflı istem, model sürümü, bağlam sınırı, çözümleme ayarları, yeniden deneme ve geçersiz yanıt kuralları baştan kaydedilsin. Geçersiz yanıtlara ayrı bir sütun verelim ve ana puanlamada bunları hata sayalım. Model veya metin erişimi izin vermiyorsa ilgili koşulu açıkça kapsam dışında tutalım.
- TurkishBERTweet’in küçük harf dönüşümü ve 128 token sınırı ile diğer encoder’ların 256 token sınırını açıklayalım. Tüm modellerde kesilmeden kalan ortak örneklerde ikinci bir sonuç verelim. Model farkını tek başına sosyal medya ön eğitimine bağlamayalım.

## 3. Dış geçerliliği nasıl güçlendirelim?

**Tercihim yeni ve bağımsız bir dış örneklem.** Mevcut 300 yorum geliştirme sırasında incelendi. Bunların 282’sinde yalnızca Türkçe harfler geri getirildi. İki kişinin uzlaştığı 234 yorumda ise 11 nötr örnek var. Bu iki grup pilot ve duyarlılık analizi olarak ayrı kalmalı.

Yeni örneklem için özgün kaynak ve grup çakışmalarını dışlayalım. Doğal hata türlerinin dağılımını koruyan ana örneklemle, nadir hataları özellikle seçen tanı kümesini ayrı raporlayalım. İki değerlendirici model tahminlerini görmeden duygu etiketini, düzeltmenin geçerliliğini ve anlamın korunmasını inceleyebilir. Görüş ayrılıkları için önceden bir karar süreci belirleyelim. Örneklem büyüklüğünü beklenen fark, grup yapısı ve hedeflenen belirsizliğe göre belirleyelim. [Card ve arkadaşları](https://aclanthology.org/2020.emnlp-main.745/) NLP deneylerinde yetersiz istatistiksel gücü inceliyor.

**Mevcut verilerle sınırlı seçenek.** Ek veri toplanamayacaksa ana iddiayı FSMTSAD’de kontrollü yazım hatalarına dayanıklılıkla sınırlayalım. Eski dış pilotu tamamlayıcı bulgu olarak sunalım. Bu seçenekte doğal hatalara genellemenin doğrulandığını söylemeyelim.

## 4. Hangi ölçütler ve istatistiksel kurallar?

- Özgün macro-F1, 12 koşul ortalaması ve aralarındaki puan kaybı birlikte verilsin. Bozulma uygulanamayan satırların sayısını açıklayalım. Gerçekten değişen örneklerde ayrı bir duyarlılık analizi öneriyorum.
- Her metnin özgün sürümü ve varyantları aynı grupta kalsın. Model çiftlerinde ve tohumlarda aynı grupları yeniden örnekleyerek 10.000 çekilişli eşleştirilmiş grup bootstrap ile %95 aralık hesaplayalım. Her çekilişte macro-F1’ı yeniden hesaplayalım. Tohum standart sapması ayrıca verilsin. Bu aralık, sabit eğitim koşularında veri örneklemesinden gelen belirsizliği gösterir.
- Doğrulayıcı karşılaştırma ailelerini ve anlamlı kabul edilecek en küçük pratik etkiyi test öncesinde gerekçelendirelim. Birden fazla doğrulayıcı hipotez varsa uygun eşleştirilmiş testlerde Holm düzeltmesi kullanalım. Güven aralığının sıfırı içermesi eşdeğerlik kanıtı sağlamaz. Yöntem seçimi için [Dror ve arkadaşları](https://aclanthology.org/P18-1128/) ile [Holm düzeltmesinin açıklaması](https://stat.ethz.ch/R-manual/R-devel/RHOME/library/stats/html/p.adjust.html) incelenebilir.

## 5. Test öncesinde hangi kararları kayda alalım?

Onaydan sonra oluşturulabilecek sürümlü protokolde veri bölümü ve grup kimlikleri, ağırlık özetleri, tohumlar, hata üretim kuralları, LLM alt kümesi ve istemleri, ölçütler, dışlama kuralları, hipotezler ve analiz kodu birlikte kaydedilsin. Doğrulamada gözlenen etkiler ile ileriye dönük kararların tarihlerini ayrı tutalım.

Önce aynı değerlendirme akışını yalnızca doğrulama girdileriyle sınayalım. Nihai testte her koşul için tek bir değerlendirme planlayalım. Teknik bir sorun olursa hatayı, etkilenen koşulları ve düzeltmeyi kaydedelim. Sonuçları gördükten sonra değişen yöntemler için yeni ve bağımsız değerlendirme gerekir.
