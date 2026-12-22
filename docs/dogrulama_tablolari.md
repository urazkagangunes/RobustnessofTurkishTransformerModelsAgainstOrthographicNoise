# Yazım hataları karşısında karar ne kadar tutarlı?

[Deney tasarımı ve kaynaklar](yeni_denemeler.md) · FSMTSAD grouped-v2 doğrulaması ve dış pilot

Denetlenen 64 tahmin dosyasından hesaplandı. Bütün puanlar 0-100 ölçeğindedir. Nihai test puanı yoktur.

## Aynı tohumla model karşılaştırması

Her satırda ek gürültü uygulanmadan eğitilmiş model (A) ve tohum 42 kullanıldı. İlk üç puan macro-F1’dir. On iki koşulun her biri eşit ağırlıklıdır. Dış pilotta kaynak etiketleri korundu. Son iki sütun aynı konuma müdahale edilen alt kümedeki doğruluk oranlarıdır.

| Model | Özgün | 12 koşul | Dış pilot | Eşlenmiş özgün | Beşinde doğru |
|---|---:|---:|---:|---:|---:|
| BERTurk | 87,76 | 86,97 | 73,76 | 88,03 | 84,13 |
| ELECTRA | 88,38 | 87,68 | 75,09 | 88,92 | 85,23 |
| Karakter SVM | 81,54 | 81,18 | 63,73 | 82,01 | 79,82 |
| TurkishBERTweet | 84,58 | 83,60 | 64,57 | 84,95 | 79,55 |

Özgün doğrulama 1561 metin, dış pilot 300 yorum içerir. Tek tohumdan elde edilen farklar diğer başlangıçlarda değişebilir. Farklı ön eğitim derlemleri, küçük harf işlemi ve belirteçleyiciler birlikte değiştiği için tek bir etkeni ayıramıyoruz.

### İki değerlendiricinin uzlaştığı dış yorumlar

Her satırda aynı 234 yorum ve aynı tahminler iki farklı referansla puanlandı. Sadece 11 yorum nötr etiketinde kaldığı için bu alt küme sınıf dengesine duyarlıdır. Puanlar A kolu ve tohum 42 için macro-F1 değerleridir. [Denetim yöntemi](dis_denetim.md)

| Model | Ham / kaynak | Ham / uzlaşı | Düzeltilmiş / kaynak | Düzeltilmiş / uzlaşı |
|---|---:|---:|---:|---:|
| BERTurk | 75,28 | 65,99 | 75,68 | 66,11 |
| ELECTRA | 73,97 | 67,56 | 74,09 | 67,25 |
| Karakter SVM | 63,04 | 59,73 | 63,88 | 59,94 |
| TurkishBERTweet | 67,20 | 62,67 | 67,07 | 60,90 |

## Aynı konumda dört hata

1462 metin ve 830 grup kullanıldı. Beşinde doğru sütununa girebilmek için hem özgün metni hem dört bozulmuş sürümü doğru sınıflandırmak gerekir. En az bir değişim, modelin ilk kararı yanlış olsa da sayılır. Kayıp, başlangıçta doğru sınıflandırılanların içinde en az bir kez yanlışa dönenlerin oranıdır. Tohumlar eşit ağırlıklıdır.

| Model ve kol | Tohum | Özgün | Dört hata ort. | Beşinde doğru | En az bir değişim | Kayıp |
|---|---:|---:|---:|---:|---:|---:|
| BERTurk A | 42, 43, 44 | 88,28 | 87,65 | 84,54 | 6,66 | 4,24 |
| BERTurk D | 42, 43, 44 | 88,37 | 88,21 | 86,37 | 3,69 | 2,27 |
| BERTurk guard | 42, 43, 44 | 88,30 | 88,01 | 85,93 | 4,22 | 2,69 |
| BERTurk G | 42, 43, 44 | 88,30 | 88,01 | 85,57 | 4,99 | 3,10 |
| BERTurk B | 42, 43, 44 | 88,83 | 88,21 | 85,11 | 6,75 | 4,18 |
| BERTurk C | 42, 43, 44 | 88,51 | 87,62 | 84,66 | 6,61 | 4,35 |
| BERTurk E | 42, 43, 44 | 88,99 | 88,09 | 85,00 | 6,73 | 4,48 |
| ELECTRA A | 42, 43, 44 | 89,01 | 88,03 | 85,52 | 5,93 | 3,92 |
| ELECTRA D | 42, 43, 44 | 89,03 | 88,39 | 86,98 | 3,19 | 2,31 |
| ELECTRA guard | 42, 43, 44 | 88,96 | 88,17 | 86,71 | 3,42 | 2,54 |
| ELECTRA G | 42, 43, 44 | 88,96 | 88,28 | 86,55 | 4,22 | 2,72 |
| ELECTRA B | 42, 43, 44 | 89,49 | 88,49 | 85,98 | 5,72 | 3,92 |
| ELECTRA C | 42, 43, 44 | 89,28 | 88,26 | 85,59 | 5,88 | 4,14 |
| ELECTRA E | 42, 43, 44 | 89,26 | 88,57 | 85,91 | 5,77 | 3,75 |
| Karakter SVM A | 42, 43, 44 | 82,01 | 81,46 | 79,82 | 4,17 | 2,67 |
| Karakter SVM D | 42, 43, 44 | 81,67 | 81,94 | 81,05 | 1,78 | 0,75 |
| Karakter SVM guard | 42, 43, 44 | 81,94 | 81,98 | 80,98 | 2,12 | 1,17 |
| Karakter SVM B | 42, 43, 44 | 81,65 | 81,36 | 79,71 | 3,99 | 2,37 |
| Karakter SVM C | 42, 43, 44 | 81,74 | 81,34 | 79,69 | 3,97 | 2,51 |
| Karakter SVM E | 42, 43, 44 | 81,69 | 81,41 | 79,66 | 4,01 | 2,48 |
| TurkishBERTweet A | 42 | 84,95 | 84,01 | 79,55 | 9,64 | 6,36 |
| TurkishBERTweet D | 42 | 84,95 | 84,49 | 81,94 | 5,61 | 3,54 |
| TurkishBERTweet guard | 42 | 84,95 | 84,32 | 81,46 | 6,22 | 4,11 |
| TurkishBERTweet G | 42 | 85,02 | 84,30 | 80,98 | 7,39 | 4,75 |

### Beşinde doğru oranının eşleştirilmiş farkları

İlk model veya kolun oranından ikincinin oranı çıkarıldı. Ortak tohumlardaki farklar aynı metinde ortalandı. %95 aralıklar 10.000 grup bootstrap çekilişinden gelir. Aralıklar yalnızca örneklem belirsizliğini yansıtır. Çoklu karşılaştırma düzeltmesi yapılmadı.

| Karşılaştırma | Tohumlar | Fark (puan) | Alt | Üst |
|---|---:|---:|---:|---:|
| berturk/B − berturk/A | 42 43 44 | +0,57 | -0,14 | +1,36 |
| berturk/C − berturk/B | 42 43 44 | -0,46 | -1,13 | +0,21 |
| berturk/D − berturk/A | 42 43 44 | +1,82 | +1,17 | +2,56 |
| berturk/G − berturk/A | 42 43 44 | +1,03 | +0,54 | +1,60 |
| berturk/guard − berturk/D | 42 43 44 | -0,43 | -0,78 | -0,12 |
| electra/B − electra/A | 42 43 44 | +0,46 | -0,33 | +1,30 |
| electra/C − electra/B | 42 43 44 | -0,39 | -1,05 | +0,27 |
| electra/D − electra/A | 42 43 44 | +1,46 | +0,92 | +2,03 |
| electra/G − electra/A | 42 43 44 | +1,03 | +0,62 | +1,47 |
| electra/guard − electra/D | 42 43 44 | -0,27 | -0,56 | +0,00 |
| char-svm/B − char-svm/A | 42 43 44 | -0,11 | -0,52 | +0,27 |
| char-svm/C − char-svm/B | 42 43 44 | -0,02 | -0,23 | +0,21 |
| char-svm/D − char-svm/A | 42 43 44 | +1,23 | +0,55 | +2,00 |
| char-svm/guard − char-svm/D | 42 43 44 | -0,07 | -0,48 | +0,34 |
| turkishbertweet/D − turkishbertweet/A | 42 | +2,39 | +1,55 | +3,31 |
| turkishbertweet/G − turkishbertweet/A | 42 | +1,44 | +0,82 | +2,16 |
| turkishbertweet/guard − turkishbertweet/D | 42 | -0,48 | -0,91 | -0,13 |
| turkishbertweet/A − berturk/A | 42 | -4,58 | -6,99 | -2,17 |
| turkishbertweet/A − electra/A | 42 | -5,68 | -8,08 | -3,23 |
| turkishbertweet/D − berturk/D | 42 | -4,38 | -6,66 | -2,07 |
| turkishbertweet/D − electra/D | 42 | -4,51 | -6,70 | -2,29 |
| turkishbertweet/guard − berturk/guard | 42 | -4,17 | -6,53 | -1,81 |
| turkishbertweet/guard − electra/guard | 42 | -4,79 | -7,04 | -2,52 |
| turkishbertweet/G − berturk/G | 42 | -4,04 | -6,42 | -1,61 |
| turkishbertweet/G − electra/G | 42 | -5,27 | -7,59 | -2,91 |

## Düzeltici kaynak sözcüğü geri getirebiliyor mu?

Her hata türünde aynı sayıdaki hedef sözcük bozuldu. Doğru müdahalede sözcük birebir kaynak biçimine döner. Kesinlik yalnızca müdahaleler, geri kazanım ise tüm hedefler üzerinden hesaplanır. Son sütun tüm cümlenin kaynak metinle birebir örtüştüğü örneklerin sayısıdır.

| Kol ve hata | Müdahale | Doğru | Yanlış | Kesinlik | Geri kazanım | Tam cümle |
|---|---:|---:|---:|---:|---:|---:|
| D · Türkçe harf → ASCII | 684 | 682 | 2 | 99,71 | 46,65 | 644 |
| D · Silme | 717 | 669 | 48 | 93,31 | 45,76 | 632 |
| D · Ekleme | 851 | 848 | 3 | 99,65 | 58,00 | 799 |
| D · Tekrar | 854 | 854 | 0 | 100,00 | 58,41 | 805 |
| guard · Türkçe harf → ASCII | 556 | 554 | 2 | 99,64 | 37,89 | 547 |
| guard · Silme | 573 | 537 | 36 | 93,72 | 36,73 | 531 |
| guard · Ekleme | 714 | 712 | 2 | 99,72 | 48,70 | 703 |
| guard · Tekrar | 726 | 726 | 0 | 100,00 | 49,66 | 717 |

- **D** toplam 5848 hedefin 3053 tanesini geri getirdi (%52,21). 3106 müdahalenin 53 tanesi farklı bir sözcük üretti. Ek hata uygulanmamış 1462 metnin 93 tanesinde değişiklik yaptı.
- **guard** toplam 5848 hedefin 2529 tanesini geri getirdi (%43,25). 2569 müdahalenin 40 tanesi farklı bir sözcük üretti. Ek hata uygulanmamış 1462 metnin 18 tanesinde değişiklik yaptı.

Kaynakta da doğal yazım hataları bulunabilir. Özgün metne yapılan her müdahaleyi yanlış saymadık.

## Biçimbilim çözümleyicisinin tanıdığı biçimler

Çözümleyici 5389 farklı yazımın 1032 tanesini tanıdı. Aşağıdaki tabloda kaynak sözcüğü tanınmayan örnekler dışarıda tutuldu. Bir çözümleme bulunması, sözcüğün bağlamda doğru ya da duygu etiketinin korunmuş olduğunu kanıtlamaz.

| Hata ve yeni biçim | BERTurk | ELECTRA | TurkishBERTweet |
|---|---:|---:|---:|
| Türkçe harf → ASCII · tanındı | 2 / 56 | 1 / 56 | 3 / 56 |
| Türkçe harf → ASCII · tanınmadı | 45 / 1359 | 39 / 1359 | 66 / 1359 |
| Silme · tanındı | 3 / 109 | 4 / 109 | 4 / 109 |
| Silme · tanınmadı | 49 / 1306 | 46 / 1306 | 69 / 1306 |
| Ekleme · tanındı | 1 / 15 | 1 / 15 | 0 / 15 |
| Ekleme · tanınmadı | 48 / 1400 | 63 / 1400 | 92 / 1400 |
| Tekrar · tanındı | 1 / 10 | 1 / 10 | 0 / 10 |
| Tekrar · tanınmadı | 46 / 1405 | 54 / 1405 | 78 / 1405 |

Hücreler, tohum 42 ve A kolu için tahmini değişen metin sayısını ve paydayı gösterir. Küçük gruplarda birkaç örnek sonucu değiştirebilir.

## Parçalanma ile tahmin değişimi

Üç encoder’ın da hiçbir sürümü kesmediği ortak metin sayısı 1462. Parça sayısının değişimi tüm cümle üzerinden ölçüldü. Birinci sayı sütununda metin değişse de modele birebir aynı girdi kimliklerini veren çiftler sayıldı. Bu çiftler kalan üç sütuna alınmadı. Hücreler, A kolu ve tohum 42 için tahmini değişen metin sayısını ve paydayı gösterir.

| Model ve hata | Aynı girdi | Parça arttı | Sayı aynı | Parça azaldı |
|---|---:|---:|---:|---:|
| BERTurk · Türkçe harf → ASCII | 3 | 36 / 1206 | 10 / 243 | 2 / 10 |
| BERTurk · Silme | 3 | 43 / 1229 | 10 / 205 | 1 / 25 |
| BERTurk · Ekleme | 3 | 50 / 1433 | 1 / 25 | 0 / 1 |
| BERTurk · Tekrar | 3 | 46 / 1371 | 1 / 80 | 0 / 8 |
| ELECTRA · Türkçe harf → ASCII | 3 | 32 / 1206 | 8 / 243 | 1 / 10 |
| ELECTRA · Silme | 3 | 45 / 1229 | 6 / 205 | 1 / 25 |
| ELECTRA · Ekleme | 3 | 64 / 1433 | 1 / 25 | 0 / 1 |
| ELECTRA · Tekrar | 3 | 55 / 1371 | 2 / 80 | 1 / 8 |
| TurkishBERTweet · Türkçe harf → ASCII | 0 | 52 / 845 | 20 / 613 | 0 / 4 |
| TurkishBERTweet · Silme | 0 | 65 / 1185 | 10 / 270 | 0 / 7 |
| TurkishBERTweet · Ekleme | 0 | 95 / 1440 | 0 / 22 | – |
| TurkishBERTweet · Tekrar | 0 | 80 / 1377 | 2 / 82 | 0 / 3 |

Bunlar gözlemsel alt gruplardır. Sözcük sıklığı, konum ve hata türü de değişebileceğinden parçalanmanın nedensel etkisi olarak yorumlanamaz.

## TurkishBERTweet girdi denetimi

En uzun dizi kesilmeden önce, eşleşmeler ise küçük harf dönüşümü ve 128 token sınırından sonra ölçülür. Eşleşme, eğitimdeki bir girdiyle tamamen aynı olan token dizisini ifade eder. Kontrol aynı metnin farklı yazımlarını veya ön eğitimde görülmüş olmasını dışlamaz.

| Küme | Satır | En uzun dizi | Kesilen | Eğitimle eşleşme |
|---|---:|---:|---:|---:|
| Özgün eğitim | 12494 | 156 | 18 | – |
| Özgün doğrulama | 1561 | 98 | 0 | 0 |
| Özgün dahil 13 koşul | 20293 | 102 | 0 | 0 |
| Dış pilot, ham | 300 | 52 | 0 | 0 |
