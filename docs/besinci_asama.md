# Türkçe duygu analizinde yazım hatalarına dayanıklılık

**5. aşama · Nihai istatistiksel analiz · 27 Aralık 2026**

[Sonuç tabloları](besinci_asama_tablolari.md) · [Hesaplama ve veri sözlüğü](besinci_asama_kontrol.md) · [Test öncesi plan](ikinci_asama.md)

## Ana sonuç

**BERTurk eğitiminde hata türlerini gözlenen sıklıklarına göre seçmenin, eşit olasılıkla seçmeye kıyasla dış yorumlarda ek yararı gösterilemedi.** TRSAv1'den seçilen 765 ham yorumda gözlenen dağılımla eğitim 71,58, eşit olasılıklı eğitim 71,93 macro-F1 verdi. Fark −0,35 puan (%95 güven aralığı −1,41 ile +0,70, iki yönlü p = 0,5095). Birincil hipotez H1 desteklenmedi.

Aralığın üst sınırı, örneklem planlamasında hedeflenen +2 puanın altında kalıyor. Bu aralık daha küçük kazanımlarla ve kayıplarla uyumlu. Eşdeğerlik sınırı tanımlanmadığı için iki yöntemin eşdeğer olduğu sonucuna varılamaz.

| Soru | Karşılaştırma ve birim | Sonuç |
|---|---|---|
| Gözlenen dağılım dış yorumlarda avantaj sağlıyor mu? | H1 · BERTurk, C − B, 765 bağımsız grup | Desteklenmedi. Birincil karar ham p değerine dayanıyor. |
| Eşit olasılıklı artırma kontrollü bozulmalarda yararlı mı? | H2 · B − A, 1.561 metin, 899 grup, 12 koşul | Dört sistemin hiçbirinde aile içi Holm düzeltmesinden sonra kazanım gösterilemedi. |
| Düzeltme aynı metnin farklı yazımlarında tutarlı başarı sağlıyor mu? | Keşifsel · Özgün ve dört eşleştirilmiş sürüm, 818 grup | Standart düzeltmeyle beş sürümde birlikte doğruluk dört modelde de yükseldi. |
| Dil modelleri aynı girdilerde ne kadar başarılı? | Keşifsel · 300 ayrı grup, dokuz sistem | Beş dil modelinin gürültülü ortalaması BERTurk'tan 8,37–11,00 puan düşüktü. |

A kolunda eğitim metinleri özgün bırakıldı. B'de hata türleri eşit olasılıkla, C'de ise taramada gözlenen sıklıklara göre seçildi. İki kol aynı eğitim satırlarını ve aynı uygun karakter konumlarını kullandı. E kolunda ASCII dönüşümü dışarıda bırakıldı. D standart düzeltmeyi, guard korumalı düzeltmeyi, G ise token sayısına bağlı birleştirmeyi A modeliyle kullandı.

![TRSAv1 ve FSMTSAD için eşleştirilmiş macro-F1 farkları ve %95 aralıkları](phase5/etkiler.svg)

## 1. Dış yorumlarda sonucun kararlılığı

Her duygu sınıfından 255 yorumun **kaynak etiketi** kullanıldı. 765 yorumun tümü birincil hesaba girdi. Her yorumun düzeltilmiş sürümüyle yapılan ek inceleme, eğitim farkının yazıma ne ölçüde özgü olabileceğini sorguluyor.

| BERTurk · C − B | Fark (puan) | %95 aralık |
|---|---:|---:|
| Ham yorumlar | −0,35 | −1,41 ile +0,70 |
| Aynı yorumların önerilen düzeltmeleri | −0,09 | −1,08 ile +0,92 |
| Ham fark eksi düzeltilmiş fark | −0,27 | −1,13 ile +0,59 |

Eğitim tohumu 42, 43 ve 44 için ham farklar sırasıyla −1,24, +0,07 ve +0,11 puandı. Tek tek eğitim koşularında yön değişebiliyor. Üç tohumun ortalamasını alıp her seferinde bir kaynak grubunu dışarıda bıraktığımız 765 hesapta fark −0,45 ile −0,22 puan arasında kaldı. Bu ikinci aralık, tek bir yorumun ortalamayı ne kadar etkileyebildiğini gösterir. Güven aralığı olarak kullanılmaz.

Sınıf düzeyinde fark olumsuzda −0,86, nötrde −0,60, olumluda +0,40 puandı. Üç tekil güven aralığı da sıfırı içerdi. Diğer modeller arasında TurkishBERTweet için ham fark +1,12 puandı (%95 aralık −0,37 ile +2,61). Önerilen düzeltmelerdeki fark çıkarılınca geriye −0,09 puan kaldı. Ham puandaki artışı tek başına yazım hatalarına dayanıklılığa bağlamak güç.

## 2. Kontrollü yazım hataları

Aşağıda her kaynak özgün biçimiyle ve 12 bozulma koşulunda puanlandı. Kayıp, özgün puan eksi koşul ortalamasıdır. Son iki sütun H2'yi sınar. Birim macro-F1 puanıdır.

| Sistem | A özgün | A gürültülü | Kayıp ve %95 aralık | B − A | Holm p |
|---|---:|---:|---:|---:|---:|
| BERTurk | 90,00 | 89,48 | 0,52 (0,19 ile 0,86) | −0,035 | 1,0000 |
| ELECTRA | 90,33 | 89,56 | 0,77 (0,49 ile 1,08) | −0,005 | 1,0000 |
| TurkishBERTweet | 86,57 | 85,77 | 0,80 (0,43 ile 1,19) | +0,052 | 1,0000 |
| Karakter SVM | 81,07 | 80,63 | 0,44 (0,02 ile 0,86) | −0,152 | 0,4170 |

BERTurk'ta B − A için %95 aralık −0,452 ile +0,382 puan. Yöntemler arasındaki farklar küçük olsa da temel modellerin yazım bozulmasıyla puan kaybetmesi ayrı bir bulgudur.

### Hangi hatalar daha zor?

Toplam 18.732 gürültü satırının 12.996'sında karakter dizisi değişti. Örneğin %5 ASCII koşulunda yalnızca 455 metin değişti. %20 harf tekrarında bu sayı 1.521'e ulaştı. Oran, uygun sözcüklere uygulanan hedef olasılığı belirtir. Metinlerin aynı oranının mutlaka değiştiğini göstermez.

![Dört hata türü ve üç düzeyde aynı kaynaklara göre macro-F1 kaybı](phase5/gurultu.svg)

BERTurk'ta en büyük kayıp %20 harf eklemede görüldü. Tüm kaynaklarda 1,48 puan (%95 aralık 0,66 ile 2,31), değişen 1.485 metinle sınırlı hesapta 1,56 puandı (0,70 ile 2,43). TurkishBERTweet'te en büyük kayıp %20 harf tekrarında 2,02 puandı. %20 düzeyinde üç dil kodlayıcısının tamamında ASCII dönüşümünün ortalama kaybı diğer üç hata türündekinden küçüktü. Hücre sıralamaları betimseldir. Değişen alt kümelerin içeriği farklılaşır.

### Düzeltmenin getirisi ve maliyeti

Standart düzeltme BERTurk'ta özgün puanı 0,32 puan düşürürken gürültülü ortalamayı 0,23 puan yükseltti. Bu iki etkinin farkı +0,55 puandı (%95 aralık +0,27 ile +0,82). Bu keşifsel hesap, yanlış yazılmış girdilere özgü göreli değişimi gösterir. Gürültülü puan üzerindeki D − A etkisinin kendi aralığı −0,13 ile +0,57 puandı.

Aynı karaktere dört farklı müdahalenin mümkün olduğu 1.447 metinde, bir metnin **beş sürümünün hepsini doğru** sınıflandırma oranı BERTurk için %87,74'ten %89,13'e çıktı. Eşleştirilmiş fark +1,38 yüzde puan (%95 aralık +0,69 ile +2,13). Başlangıçta doğru olan örneklerde en az bir hata yapma oranı %3,37'den %1,38'e indi. Korumalı düzeltme özgün cümleye müdahale sayısını 110'dan 21'e indirirken silinmiş harf içeren hedef sözcüğü tam geri kazanma sayısı da 632'den 495'e düştü.

İki ana panelin 46 karşılaştırmasında beş ham p değeri 0,05'in altında kaldı. Aile içi Holm düzeltmesinden sonra hiçbiri bu eşiğin altında kalmadı. Örneğin TurkishBERTweet'in kontrollü testteki D − A farkı +0,46 puandı (ham p = 0,0097, Holm p = 0,0582). Tekil aralıklar aile düzeyinde düzeltilmedi. Aynı konumdaki müdahalelerle ölçülen birlikte doğruluk ve ana testteki macro-F1 farklı soruları yanıtlar.

## 3. Türkçeye özgü keşifsel inceleme

A kolunda aynı sözcüğün kök ve ek bölgeleri karşılaştırıldı. 1.376 kaynak ve 780 grupta, özgün tahminin değişmesiyle doğru tahminin yanlışa dönmesi ayrı ayrı sayıldı. İkinci oranda da payda tüm uygun kaynaklardır.

| Sistem | Kök − ek, etiket değişimi | %95 aralık | Kök − ek, doğrudan yanlışa geçiş | %95 aralık |
|---|---:|---:|---:|---:|
| BERTurk | +0,99 | +0,33 ile +1,67 | +0,70 | +0,20 ile +1,22 |
| ELECTRA | +1,21 | +0,65 ile +1,80 | +1,02 | +0,55 ile +1,53 |
| TurkishBERTweet | +0,27 | −0,51 ile +1,06 | +0,15 | −0,46 ile +0,74 |
| Karakter SVM | +0,07 | −0,72 ile +0,86 | +0,07 | −0,50 ile +0,67 |

BERTurk ve ELECTRA'da kökteki müdahaleler hem daha sık etiket değişimine hem de daha fazla doğru tahmin kaybına eşlik etti. Olumsuzluk ekini kökle ve diğer eklerle aynı sözcükte karşılaştırabildiğimiz yalnızca 101 metin, 66 grup vardı. Dört modelde de iki etiket değişimi farkının aralıkları sıfırı içerdi. Çözümleyiciye ve uygun sözcüklere bağlı bu sonuçlar tüm Türkçe sözcüklere genellenemez.

**Token sayısı.** Aynı konumda ASCII dönüşümü yapılan TurkishBERTweet örneklerinde token sayısı artan 861 metnin %5,69'unda, sayı aynı kalan 581 metnin %2,07'sinde tahmin değişti. BERTurk'ta harf silmede aynı oranlar %3,03 ve %3,90 oldu. Token sayısı ile tahmin değişimi arasındaki ilişkide tek bir yön görülmedi. Girdilerin uzunluğu ve sözcük özellikleri de farklılaşabilir. Üç kodlayıcıda 1.561 test ailesinin tamamı özgün biçim ve 12 koşulda uzunluk sınırına sığdı.

## 4. İnsan etiketleriyle duyarlılık

İki kişi birbirinin yanıtlarını görmeden 175 yorumun iki sürümünü değerlendirdi. 350 duygu kararının 289'unda aynı yanıtı verdiler. Uyum %82,57 (%95 aralık %77,43 ile %87,71), Cohen κ 0,725 (0,651 ile 0,798). Belirsiz yanıt dördüncü kategori olarak sayıldı. Her yorumun iki sürümü birlikte örneklendi. Ana ve nadir grupların sayıları sabit tutuldu.

Ana örneklemden rastgele seçilen 120 çiftin 93'ü tüm kabul koşullarını geçti. Aynı 93 ham girdide BERTurk C − B farkı kaynak etiketleriyle −0,81, insan uzlaşısıyla −0,44 puan oldu. Etiket değişiminin fark üzerindeki etkisi +0,37 puandı (%95 aralık −1,92 ile +2,80). Kaynakla uyuşmayan 29 uzlaşı etiketinin 24'ü kaynaktaki nötr yorumlara aitti. İnsan uzlaşısında yalnızca yedi nötr örnek kaldı.

TurkishBERTweet'in C − B farkı 765 yorumda +1,12, seçilen 93 yorumda kaynak etiketleriyle −1,04, aynı 93 yorumda insan etiketleriyle −4,52 puandı. Bu örnekte örneklem seçimi tek başına yönü değiştirdi. Aynı girdilerde referans değişiminin etkisi −3,48 puandı (%95 aralık −8,00 ile +0,60). Bu nedenle yön değişimini yalnızca etiket kaynağıyla açıklayamıyoruz.

Nadir hata grubunda 55 çiftin 43'ü kabul edildi. İnsan etiketlerinde nötr sınıf bulunmadığı için bu grupta insan referanslı sonuçlar doğrulukla verildi. Bu 43 çift birincil sonuca eklenmedi.

## 5. Dokuz sistemin ortak karşılaştırması

Her sınıftan 100 bağımsız grup seçildi. 3.900 koşul satırı 2.280 farklı metin içerdi. Beş dil modelinin 11.400 yanıtı da geçerliydi. Aynı metnin tekrarı aynı yanıtı kullandı. Ortak alt örneklem FSMTSAD testinin bir parçasıdır. Ana test ile bağımsız bir tekrar olarak sayılamaz.

![Dokuz sistemde gürültülü macro-F1 düzeyi ve model içi kayıp aralıkları](phase5/ortak.svg)

**Puan düzeyi ve puan kaybı farklı ölçülerdir.** Jev'in gürültülü macro-F1'ı 82,51, BERTurk'un 91,24 oldu. Jev − BERTurk farkı −8,72 puandı (%95 aralık −12,88 ile −4,67, Holm p = 0,0008). Jev'in kendi özgün puanına göre kaybı +0,17 puan (%95 aralık −1,13 ile +1,43). Bu ikinci aralık küçük bir iyileşmeyle de kayıpla da uyumlu. Jev 51 doğru tahmini bozdu ve 46 yanlış tahmini düzeltti. Küçük ortalama kayıptan tek başına üstün dayanıklılık çıkarılamaz.

ELECTRA'nın BERTurk'a göre +0,36 puanlık farkı belirsizdi (%95 aralık −1,15 ile +1,93, Holm p = 0,6554). Kalan yedi sistemin ortalamaları BERTurk'un altında kaldı ve farklar sekizli düzeltme sonrasında 0,05 eşiğini geçti. Dil modelleri arasında doğrudan ikili üstünlük sınanmadı. İnce ayar, ön eğitim, nicemleme, istem biçimi ve çıktı arayüzü birlikte değiştiği için farkları yalnızca mimariye bağlayamayız.

## 6. Kanıtın sınırları

- **Kapsam.** 765 yorumun 722'sinde önerilen düzeltme yalnızca Türkçe harfleri geri getiriyordu. Tek dış kaynak, filtreler ve sınıf dengelemesi gerçek kullanımda karşılaşılan tüm hataların sıklığını temsil etmiyor. Birincil soru salt bozulma kaybını ölçmüyor.
- **Belirsizlik.** Her tahmin için 10.000 grup bootstrap çekilişi kullanıldı. Planlı farklar için ayrıca 10.000 iki yönlü grup değiş tokuşu yapıldı. Koşullar aynı grupta birlikte tutuldu. Aralıklar üç sabit eğitim tohumuna koşullu. Yeniden eğitim değişkenliğinin tamamını kapsamıyor.
- **İddia düzeyi.** Başarı farkları ve hipotezler test öncesi yerel plana dayanıyor. Kamuya açık bir önkayıt yapılmadı. Sınıf ve tek grup duyarlılığı, düzeltmenin göreli etkisi, insan uyumu aralıkları, alt gruplar ve model içi kayıp aralıkları keşifsel bulgulardır. Bu sonuçlarla yeni bir yöntem seçilmedi.

[Tüm tablolar ve tohumlar](besinci_asama_tablolari.md) · [Yeniden üretim ve denetim](besinci_asama_kontrol.md) · [İnsan denetimi](dis_denetim_v2.md) · [Ortak örneklem](dorduncu_asama_tum.md)
