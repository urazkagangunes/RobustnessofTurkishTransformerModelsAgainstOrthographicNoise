# Türkçe duygu analizinde yazım hataları · Nihai yerel test

**23 Aralık 2026** · [Tüm sonuçlar](ucuncu_asama_tablolari.md) · [İnsan denetimi](dis_denetim_v2.md) · [Kontrol adımları](ucuncu_asama_kontrol.md) · [Sabit protokol](ikinci_asama.md)

## Ana bulgu

**Gözlenen yazım hatası sıklıklarını eğitimde kullanmak, yeni kullanıcı yorumlarında rastgele artırmaya göre ek yarar göstermedi.** Önceden seçilen BERTurk karşılaştırmasında ham dış macro-F1, gözlenen dağılımla eğitimde 71,58 ve rastgele artırmada 71,93 oldu. Eşleştirilmiş fark −0,35 puan (%95 güven aralığı −1,41 ile +0,70, iki yönlü p = 0,510). H1 desteklenmedi. Aralığın üst sınırı planlamada seçilen +2 puanın altında kalıyor. Yöntemlerin eşdeğerliği ayrıca sınanmadı.

Bu sonuç, eğitim ve geliştirme materyaliyle örtüşme taramasından geçen, her sınıftan 255 olmak üzere 765 yeni TRSAv1 yorumunun **kaynak etiketleri** için geçerlidir. Düzeltme önerilerinin 722'si yalnız Türkçe harfleri geri getiriyor. Bu kapsam, yazım hatası dağılımı farklı kullanıcı gruplarına veya yeni alanlara aktarımı sınırlıyor. Eski 300 yorumluk pilot ve yeni 55 nadir hata adayı birincil hesaba girmedi.

| Dış örneklem | B · Rastgele | C · Gözlenen | C − B, puan | Tekil %95 aralık |
|---|---:|---:|---:|---:|
| **BERTurk · Birincil** | 71,93 | 71,58 | −0,35 | −1,41 ile +0,70 |
| ELECTRA | 73,07 | 72,60 | −0,46 | −1,35 ile +0,42 |
| TurkishBERTweet | 66,16 | 67,28 | +1,12 | −0,37 ile +2,61 |
| Karakter SVM | 60,40 | 60,44 | +0,04 | −0,76 ile +0,82 |

Farklar yuvarlanmamış değerlerden hesaplandı. Önerilen düzeltmelerle elde edilen C − B farkını ham farktan çıkarınca BERTurk'ta −0,27 puan kaldı (%95 aralık −1,13 ile +0,59). Bu ek hesap, yazıma özgü avantaj iddiasını da desteklemiyor. TurkishBERTweet'in pozitif dış farkı daha belirsiz. Düzeltilmiş girdilerdeki fark hesaba katıldığında −0,09 puana iniyor.

## FSMTSAD · Kontrollü hatalar

Testte 899 gruptan 1.561 özgün kaynak vardı. Eğitim ve doğrulamayla ortak grup bulunmadı. Özgün metin ile dört hata türünün %5, %10 ve %20 düzeyleri toplam 20.293 girdi oluşturdu. Bütün sürümler üç encoder'ın da uzunluk sınırlarına sığdı. Tablodaki özgün ve gürültülü sütunlar, ek gürültü uygulanmadan eğitilen A koluna aittir.

| Model | Özgün macro-F1 | 12 koşul ortalaması | Kayıp, puan | Rastgele artırma B − A | Standart düzeltme D − A |
|---|---:|---:|---:|---:|---:|
| BERTurk | 90,00 | 89,48 | 0,52 | −0,03 | +0,23 |
| ELECTRA | 90,33 | 89,56 | 0,77 | −0,01 | +0,33 |
| TurkishBERTweet | 86,57 | 85,77 | 0,80 | +0,05 | +0,46 |
| Karakter SVM | 81,07 | 80,63 | 0,44 | −0,15 | +0,41 |

Rastgele artırmanın gürültülü ortalamaya katkısı BERTurk'ta −0,035 puan (%95 aralık −0,45 ile +0,38, Holm p = 1,000). H2 desteklenmedi. Standart düzeltme dört modelde de daha yüksek bir gürültülü ortalama verdi. Aynı müdahale özgün girdilerde BERTurk'ta 90,00'dan 89,68'e, ELECTRA'da 90,33'ten 90,08'e ve TurkishBERTweet'te 86,57'den 86,42'ye düşüşle birlikte görüldü. Bunlar betimsel karşılaştırmalardır.

Önceden belirlenen her model ve panel ailesinde Holm düzeltmesinden sonra 0,05 eşiğinin altında kalan ikincil karşılaştırma yoktu. En düşük düzeltilmiş p, TurkishBERTweet'in kontrollü gürültüdeki D − A farkı için 0,0582 oldu (ham p = 0,0097). Tekil bootstrap aralıkları aile düzeyinde düzeltilmedi. Yalnız ham p veya tek bir aralık üzerinden genel üstünlük sonucuna varılamaz.

## Düzeltme nerede işe yarıyor?

Ortak konumda dört müdahale yapılabilen **1.447 metin ve 818 grup** için beş sürümün hepsinde doğru kalma ölçüldü. Bu ölçüt, bir yorumun özgün biçiminde ve dört müdahalenin tamamında doğru tahmini gerektiriyor.

| Model | A (%) | D (%) | guard (%) | D − A, yüzde puan | %95 aralık |
|---|---:|---:|---:|---:|---:|
| BERTurk | 87,74 | 89,13 | 89,29 | +1,38 | +0,69 ile +2,13 |
| ELECTRA | 87,91 | 89,22 | 88,94 | +1,31 | +0,63 ile +2,09 |
| TurkishBERTweet | 82,03 | 84,31 | 83,90 | +2,28 | +1,63 ile +2,97 |
| Karakter SVM | 80,23 | 81,06 | 80,86 | +0,83 | +0,21 ile +1,49 |

**Korumalı düzeltici daha az özgün cümleye dokundu.** Standart düzeltici 1.447 özgün cümlenin 110'unu (%7,60), korumalı düzeltici 21'ini (%1,45) değiştirdi. Bu gözlem H3'ün beklenen yönüyle uyumlu. 5.788 yapay hatada özgün sözcüğü geri getirme sayısı ise 2.897'den (%50,05) 2.463'e (%42,55) indi. Bir özgün cümleye müdahale edilmesi hatalı bir karar verildiğini tek başına göstermez.

Bu beş sürümlü analiz keşifseldir. Birlikte doğruluk artışı, farklı bir ölçüt olan dış macro-F1 artışını veya olası tüm yazım biçimlerine dayanıklılığı garanti etmez.

## Kök, ek ve olumsuzluk

A kolunda aynı sözcüğün kökünde ve ekinde tek harf tekrarının tahmini değiştirme oranı 1.376 yorumda (780 grup) karşılaştırıldı.

| Model | Kökte değişim (%) | Ekte değişim (%) | Kök − ek, yüzde puan | %95 aralık |
|---|---:|---:|---:|---:|
| BERTurk | 3,37 | 2,37 | +0,99 | +0,33 ile +1,67 |
| ELECTRA | 2,86 | 1,65 | +1,21 | +0,65 ile +1,80 |
| TurkishBERTweet | 4,85 | 4,58 | +0,27 | −0,51 ile +1,06 |
| Karakter SVM | 2,04 | 1,96 | +0,07 | −0,72 ile +0,86 |

BERTurk ve ELECTRA'da kökteki müdahaleler tahmini daha sık değiştirdi. Tahmin değişikliği bazen önceki bir hatayı düzeltebilir. Bu tablo doğrudan duygu sınıflandırma kaybını ölçmüyor. Olumsuzluk ekini aynı sözcükte hem kökle hem diğer eklerle karşılaştırmaya uygun 101 yorum (66 grup) vardı. A kolunda her iki karşılaştırmanın aralıkları da dört modelde sıfırı içerdi. Bu küçük alt grupta olumsuzluğa özgü yönlü bir örüntü gösterilemedi.

## İnsan etiketleri ve belirsizlik

Bağımsız iki değerlendirici 350 sürümün 289'unda aynı duyguyu seçti (%82,57, Cohen κ = 0,725). Duygu ve düzeltme ölçütlerini geçen 93 ana ve 43 tanı çifti ayrı analiz edildi. Ana alt kümede yalnız yedi nötr insan etiketi kaldı. Aynı 93 ham girdide BERTurk C − B farkı insan referansıyla −0,44 puandı. [Etiket geçişleri ve tüm kabul koşulları](dis_denetim_v2.md).

Her iki panelde 27 model ve yöntem birleşimi, tohum başına ayrı puanlarla değerlendirildi. Aralıklar 42, 43 ve 44 numaralı sabit eğitim koşularına koşulludur. %95 aralıklar için 10.000 eşleştirilmiş grup bootstrap çekilişi, iki yönlü p için 10.000 grup değiş tokuşu kullanıldı. Eğitim tohumları bağımsız metin sayısına eklenmedi. Kayıt yerel olarak test öncesinde sabitlendi.

## Üçüncü aşamanın sınırı

İki panelde toplam 162 tahmin dosyası denetlendi. Sonraki karşılaştırma için her sınıftan 100 ayrı grup ve bunların 13 sürümü seçildi. Ortak 3.900 satırda 2.280 benzersiz metin bulunuyor. A kolundaki yerel tahminler aynı satırlara eşleştirildi. Bu aşamada yeni LLM sorgusu yapılmadı. Dış yorumlar gönderilmedi. Dokuz sistemin canlı karşılaştırması, tüm sistemleri birleştiren son analiz ve makale sonraki aşamalarda.

[Toplu CSV](../results/phase3/overview.csv) · [Dış farklar](../results/phase3/evaluation/external/tests.csv) · [Koşul farkları](../results/phase3/evaluation/test/tests.csv) · [Biçimbilim](../results/phase3/evaluation/test/regions.csv) · [Sözcük geri kazanımı](../results/phase3/evaluation/test/restoration.csv)
