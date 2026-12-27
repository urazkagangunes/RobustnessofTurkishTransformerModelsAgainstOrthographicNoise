# Yazım hataları karşısında karar ne kadar tutarlı?

[Deney tasarımı ve kaynaklar](yeni_denemeler.md) · FSMTSAD grouped-v2 doğrulaması ve dış pilot

81 tahmin dosyası denetlendi. Eğitim tohumları 42, 43, 44. Puanlar 0–100 ölçeğindedir. Hücrelerde tohum ortalaması ± örnek standart sapması gösterilir. Her tohum eşit ağırlıktadır. Standart sapma, eğitim tekrarları arasındaki değişimi ölçer. Nihai test puanlanmadı.

## Özgün eğitimle model karşılaştırması

A kolu ek yazım hatası olmadan eğitildi. İlk üç sütunda macro-F1 verilir. Her tohumda önce 12 gürültü koşulunun aritmetik ortalaması hesaplandı. Son iki sütun aynı konuma müdahale edilen alt kümedeki doğruluk oranlarıdır.

| Model | Özgün | 12 koşul | Dış pilot | Eşlenmiş özgün | Beşinde doğru |
|---|---:|---:|---:|---:|---:|
| BERTurk | 87,98 ± 0,23 | 87,35 ± 0,37 | 73,94 ± 1,03 | 88,28 ± 0,28 | 84,54 ± 0,36 |
| ELECTRA | 88,54 ± 0,38 | 88,00 ± 0,45 | 75,04 ± 0,12 | 89,01 ± 0,35 | 85,52 ± 0,89 |
| Karakter SVM | 81,54 ± 0,00 | 81,18 ± 0,00 | 63,73 ± 0,00 | 82,01 ± 0,00 | 79,82 ± 0,00 |
| TurkishBERTweet | 84,78 ± 0,19 | 83,87 ± 0,24 | 66,71 ± 1,86 | 85,11 ± 0,17 | 80,10 ± 0,49 |

Özgün doğrulama 1561 metin, dış pilot 300 yorum içerir. Karakter SVM’nin özgün eğitiminde tohum değişimi sonuçları değiştirmez. Ön eğitim verileri, küçük harf işlemi ve belirteçleyiciler birlikte değiştiği için puan farkları tek bir etkene bağlanamaz.

## Eğitim ve düzeltme stratejileri

A özgün eğitim, B rastgele hata, C derlemde gözlenen sıklıklara göre hata, E ise ASCII dönüşümü dışarıda bırakılan eğitimdir. D standart düzeltme, guard biçimbilimsel koruma, G ise korumalı düzeltme ile özgün kararın birleşimidir. Bu üç yöntem A ağırlıklarını kullanır. Kayıp, her tohumun özgün macro-F1 değerinden 12 koşul ortalamasının çıkarılmasıyla hesaplandı.

| Model ve kol | Özgün | 12 koşul | Kayıp (puan) | Dış ham | Dış düzeltilmiş |
|---|---:|---:|---:|---:|---:|
| BERTurk A | 87,98 ± 0,23 | 87,35 ± 0,37 | 0,62 ± 0,14 | 73,94 ± 1,03 | 73,42 ± 0,46 |
| BERTurk B | 88,57 ± 0,45 | 87,90 ± 0,55 | 0,67 ± 0,17 | 73,73 ± 1,42 | 72,16 ± 1,00 |
| BERTurk C | 88,11 ± 0,36 | 87,45 ± 0,22 | 0,66 ± 0,16 | 73,36 ± 0,97 | 71,80 ± 1,15 |
| BERTurk D | 88,06 ± 0,20 | 87,76 ± 0,13 | 0,30 ± 0,08 | 72,73 ± 0,85 | 73,09 ± 0,46 |
| BERTurk E | 88,60 ± 0,35 | 87,81 ± 0,17 | 0,79 ± 0,22 | 72,87 ± 2,01 | 71,94 ± 2,17 |
| BERTurk guard | 88,00 ± 0,23 | 87,62 ± 0,19 | 0,37 ± 0,05 | 72,59 ± 0,74 | 72,70 ± 0,20 |
| BERTurk G | 88,00 ± 0,23 | 87,60 ± 0,22 | 0,39 ± 0,04 | 73,09 ± 1,21 | 72,90 ± 0,26 |
| ELECTRA A | 88,54 ± 0,38 | 88,00 ± 0,45 | 0,54 ± 0,14 | 75,04 ± 0,12 | 74,42 ± 0,56 |
| ELECTRA B | 88,94 ± 0,30 | 88,12 ± 0,58 | 0,83 ± 0,28 | 75,31 ± 0,59 | 74,97 ± 0,53 |
| ELECTRA C | 88,64 ± 0,46 | 87,98 ± 0,49 | 0,66 ± 0,06 | 75,24 ± 0,47 | 75,70 ± 0,62 |
| ELECTRA D | 88,56 ± 0,43 | 88,33 ± 0,44 | 0,24 ± 0,01 | 74,93 ± 0,58 | 74,36 ± 0,24 |
| ELECTRA E | 88,63 ± 0,14 | 88,04 ± 0,15 | 0,60 ± 0,07 | 75,30 ± 0,74 | 75,65 ± 0,64 |
| ELECTRA guard | 88,50 ± 0,36 | 88,20 ± 0,36 | 0,30 ± 0,06 | 74,59 ± 0,14 | 74,00 ± 0,71 |
| ELECTRA G | 88,50 ± 0,36 | 88,21 ± 0,38 | 0,29 ± 0,04 | 75,11 ± 0,24 | 74,22 ± 0,18 |
| Karakter SVM A | 81,54 ± 0,00 | 81,18 ± 0,00 | 0,36 ± 0,00 | 63,73 ± 0,00 | 63,88 ± 0,00 |
| Karakter SVM B | 81,16 ± 0,07 | 80,93 ± 0,06 | 0,22 ± 0,04 | 62,83 ± 0,51 | 63,14 ± 0,32 |
| Karakter SVM C | 81,26 ± 0,13 | 80,99 ± 0,11 | 0,28 ± 0,08 | 62,26 ± 0,76 | 62,94 ± 0,39 |
| Karakter SVM D | 81,21 ± 0,00 | 81,32 ± 0,00 | -0,11 ± 0,00 | 64,76 ± 0,00 | 62,94 ± 0,00 |
| Karakter SVM E | 81,22 ± 0,04 | 81,01 ± 0,07 | 0,20 ± 0,04 | 63,27 ± 0,53 | 62,93 ± 0,21 |
| Karakter SVM guard | 81,47 ± 0,00 | 81,35 ± 0,00 | 0,12 ± 0,00 | 63,67 ± 0,00 | 62,19 ± 0,00 |
| TurkishBERTweet A | 84,78 ± 0,19 | 83,87 ± 0,24 | 0,91 ± 0,05 | 66,71 ± 1,86 | 66,84 ± 1,85 |
| TurkishBERTweet B | 84,72 ± 0,74 | 83,97 ± 0,51 | 0,75 ± 0,26 | 67,27 ± 2,45 | 66,19 ± 2,38 |
| TurkishBERTweet C | 85,15 ± 0,23 | 84,28 ± 0,15 | 0,87 ± 0,08 | 66,60 ± 1,00 | 66,30 ± 1,24 |
| TurkishBERTweet D | 84,72 ± 0,20 | 84,43 ± 0,19 | 0,29 ± 0,12 | 66,27 ± 1,63 | 66,06 ± 1,50 |
| TurkishBERTweet E | 84,92 ± 0,08 | 84,25 ± 0,27 | 0,67 ± 0,19 | 66,39 ± 1,38 | 66,05 ± 0,75 |
| TurkishBERTweet guard | 84,82 ± 0,22 | 84,43 ± 0,17 | 0,39 ± 0,08 | 65,77 ± 2,70 | 66,02 ± 1,84 |
| TurkishBERTweet G | 84,80 ± 0,15 | 84,39 ± 0,21 | 0,41 ± 0,10 | 66,53 ± 1,99 | 66,11 ± 1,73 |

### İki değerlendiricinin uzlaştığı dış yorumlar

A kolunun aynı 234 yoruma ait tahminleri iki farklı referansla puanlandı. Yalnız 11 yorumda nötr uzlaşısı olduğu için bu ikincil karşılaştırma sınıf dengesine duyarlıdır. [Denetim yöntemi](dis_denetim.md)

| Model | Ham / kaynak | Ham / uzlaşı | Düzeltilmiş / kaynak | Düzeltilmiş / uzlaşı |
|---|---:|---:|---:|---:|
| BERTurk | 74,70 ± 1,25 | 65,94 ± 0,06 | 74,22 ± 1,30 | 65,96 ± 0,20 |
| ELECTRA | 74,04 ± 0,06 | 67,61 ± 0,33 | 73,13 ± 0,88 | 66,96 ± 0,54 |
| Karakter SVM | 63,04 ± 0,00 | 59,73 ± 0,00 | 63,88 ± 0,00 | 59,94 ± 0,00 |
| TurkishBERTweet | 68,96 ± 1,59 | 62,06 ± 1,14 | 68,92 ± 1,65 | 61,52 ± 1,06 |

## Aynı konumda dört hata

1462 metin ve 830 grup kullanıldı. Beşinde doğru sütununa girebilmek için hem özgün metni hem dört bozulmuş sürümü doğru sınıflandırmak gerekir. En az bir değişim, modelin ilk kararı yanlış olsa da sayılır. Kayıp, başlangıçta doğru sınıflandırılanların içinde en az bir kez yanlışa dönenlerin oranıdır.

| Model ve kol | Özgün | Dört hata ort. | Beşinde doğru | En az bir değişim | Kayıp |
|---|---:|---:|---:|---:|---:|
| BERTurk A | 88,28 ± 0,28 | 87,65 ± 0,37 | 84,54 ± 0,36 | 6,66 ± 0,17 | 4,24 ± 0,20 |
| BERTurk B | 88,83 ± 0,45 | 88,21 ± 0,48 | 85,11 ± 0,59 | 6,75 ± 0,20 | 4,18 ± 0,20 |
| BERTurk C | 88,51 ± 0,31 | 87,62 ± 0,15 | 84,66 ± 0,21 | 6,61 ± 0,51 | 4,35 ± 0,30 |
| BERTurk D | 88,37 ± 0,25 | 88,21 ± 0,15 | 86,37 ± 0,14 | 3,69 ± 0,07 | 2,27 ± 0,38 |
| BERTurk E | 88,99 ± 0,34 | 88,09 ± 0,21 | 85,00 ± 0,28 | 6,73 ± 0,28 | 4,48 ± 0,07 |
| BERTurk guard | 88,30 ± 0,27 | 88,01 ± 0,30 | 85,93 ± 0,26 | 4,22 ± 0,17 | 2,69 ± 0,12 |
| BERTurk G | 88,30 ± 0,27 | 88,01 ± 0,38 | 85,57 ± 0,48 | 4,99 ± 0,25 | 3,10 ± 0,29 |
| ELECTRA A | 89,01 ± 0,35 | 88,03 ± 0,63 | 85,52 ± 0,89 | 5,93 ± 0,57 | 3,92 ± 0,62 |
| ELECTRA B | 89,49 ± 0,22 | 88,49 ± 0,38 | 85,98 ± 0,99 | 5,72 ± 1,16 | 3,92 ± 0,90 |
| ELECTRA C | 89,28 ± 0,39 | 88,26 ± 0,61 | 85,59 ± 0,87 | 5,88 ± 0,43 | 4,14 ± 0,55 |
| ELECTRA D | 89,03 ± 0,39 | 88,39 ± 0,49 | 86,98 ± 0,69 | 3,19 ± 0,40 | 2,31 ± 0,34 |
| ELECTRA E | 89,26 ± 0,12 | 88,57 ± 0,32 | 85,91 ± 0,12 | 5,77 ± 0,32 | 3,75 ± 0,00 |
| ELECTRA guard | 88,96 ± 0,32 | 88,17 ± 0,42 | 86,71 ± 0,67 | 3,42 ± 0,42 | 2,54 ± 0,44 |
| ELECTRA G | 88,96 ± 0,32 | 88,28 ± 0,48 | 86,55 ± 0,64 | 4,22 ± 0,21 | 2,72 ± 0,36 |
| Karakter SVM A | 82,01 ± 0,00 | 81,46 ± 0,00 | 79,82 ± 0,00 | 4,17 ± 0,00 | 2,67 ± 0,00 |
| Karakter SVM B | 81,65 ± 0,10 | 81,36 ± 0,10 | 79,71 ± 0,28 | 3,99 ± 0,38 | 2,37 ± 0,34 |
| Karakter SVM C | 81,74 ± 0,14 | 81,34 ± 0,08 | 79,69 ± 0,21 | 3,97 ± 0,54 | 2,51 ± 0,09 |
| Karakter SVM D | 81,67 ± 0,00 | 81,94 ± 0,00 | 81,05 ± 0,00 | 1,78 ± 0,00 | 0,75 ± 0,00 |
| Karakter SVM E | 81,69 ± 0,04 | 81,41 ± 0,11 | 79,66 ± 0,32 | 4,01 ± 0,42 | 2,48 ± 0,34 |
| Karakter SVM guard | 81,94 ± 0,00 | 81,98 ± 0,00 | 80,98 ± 0,00 | 2,12 ± 0,00 | 1,17 ± 0,00 |
| TurkishBERTweet A | 85,11 ± 0,17 | 84,69 ± 0,59 | 80,10 ± 0,49 | 9,60 ± 0,08 | 5,89 ± 0,49 |
| TurkishBERTweet B | 85,32 ± 0,75 | 84,80 ± 0,32 | 80,60 ± 0,26 | 8,78 ± 0,65 | 5,53 ± 0,66 |
| TurkishBERTweet C | 85,50 ± 0,38 | 84,83 ± 0,78 | 80,92 ± 0,25 | 8,46 ± 0,93 | 5,36 ± 0,48 |
| TurkishBERTweet D | 85,04 ± 0,22 | 85,07 ± 0,54 | 82,56 ± 0,54 | 5,31 ± 0,26 | 2,92 ± 0,55 |
| TurkishBERTweet E | 85,39 ± 0,10 | 84,83 ± 0,33 | 80,60 ± 0,94 | 8,80 ± 1,16 | 5,61 ± 1,01 |
| TurkishBERTweet guard | 85,16 ± 0,21 | 84,95 ± 0,58 | 82,19 ± 0,64 | 5,81 ± 0,36 | 3,48 ± 0,54 |
| TurkishBERTweet G | 85,13 ± 0,14 | 85,04 ± 0,67 | 81,46 ± 0,42 | 7,30 ± 0,10 | 4,31 ± 0,38 |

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
| turkishbertweet/B − turkishbertweet/A | 42 43 44 | +0,50 | -0,54 | +1,55 |
| turkishbertweet/C − turkishbertweet/B | 42 43 44 | +0,32 | -0,70 | +1,34 |
| turkishbertweet/D − turkishbertweet/A | 42 43 44 | +2,46 | +1,80 | +3,21 |
| turkishbertweet/G − turkishbertweet/A | 42 43 44 | +1,37 | +0,92 | +1,89 |
| turkishbertweet/guard − turkishbertweet/D | 42 43 44 | -0,36 | -0,65 | -0,12 |
| turkishbertweet/A − berturk/A | 42 43 44 | -4,45 | -6,38 | -2,47 |
| turkishbertweet/A − electra/A | 42 43 44 | -5,43 | -7,37 | -3,51 |
| turkishbertweet/B − berturk/B | 42 43 44 | -4,51 | -6,37 | -2,60 |
| turkishbertweet/B − electra/B | 42 43 44 | -5,38 | -7,15 | -3,61 |
| turkishbertweet/C − berturk/C | 42 43 44 | -3,74 | -5,40 | -2,04 |
| turkishbertweet/C − electra/C | 42 43 44 | -4,67 | -6,39 | -3,00 |
| turkishbertweet/D − berturk/D | 42 43 44 | -3,81 | -5,57 | -1,96 |
| turkishbertweet/D − electra/D | 42 43 44 | -4,42 | -6,14 | -2,70 |
| turkishbertweet/E − berturk/E | 42 43 44 | -4,40 | -6,30 | -2,54 |
| turkishbertweet/E − electra/E | 42 43 44 | -5,31 | -7,25 | -3,43 |
| turkishbertweet/guard − berturk/guard | 42 43 44 | -3,74 | -5,55 | -1,85 |
| turkishbertweet/guard − electra/guard | 42 43 44 | -4,51 | -6,27 | -2,75 |
| turkishbertweet/G − berturk/G | 42 43 44 | -4,10 | -5,96 | -2,19 |
| turkishbertweet/G − electra/G | 42 43 44 | -5,08 | -6,93 | -3,23 |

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
| Türkçe harf → ASCII · tanındı | 2,98 ± 1,03 (n=56) | 0,60 ± 1,03 (n=56) | 7,14 ± 1,79 (n=56) |
| Türkçe harf → ASCII · tanınmadı | 3,26 ± 0,04 (n=1359) | 2,62 ± 0,26 (n=1359) | 4,78 ± 0,07 (n=1359) |
| Silme · tanındı | 4,28 ± 1,91 (n=109) | 3,06 ± 0,53 (n=109) | 5,50 ± 3,18 (n=109) |
| Silme · tanınmadı | 3,62 ± 0,12 (n=1306) | 3,19 ± 0,45 (n=1306) | 5,28 ± 0,15 (n=1306) |
| Ekleme · tanındı | 2,22 ± 3,85 (n=15) | 4,44 ± 3,85 (n=15) | 0,00 ± 0,00 (n=15) |
| Ekleme · tanınmadı | 3,60 ± 0,18 (n=1400) | 4,24 ± 0,39 (n=1400) | 6,12 ± 0,43 (n=1400) |
| Tekrar · tanındı | 3,33 ± 5,77 (n=10) | 3,33 ± 5,77 (n=10) | 3,33 ± 5,77 (n=10) |
| Tekrar · tanınmadı | 3,58 ± 0,29 (n=1405) | 3,35 ± 0,47 (n=1405) | 5,46 ± 0,11 (n=1405) |

Hücrelerde A kolunun tahmin değiştirme yüzdesi ve her tohumda kullanılan metin sayısı yer alır. Küçük gruplarda birkaç örnek sonucu değiştirebilir.

## Parçalanma ile tahmin değişimi

Üç encoder’ın da hiçbir sürümü kesmediği ortak metin sayısı 1462. Parça sayısının değişimi tüm cümle üzerinden ölçüldü. Aynı girdi sütunu, metin değişse de modele birebir aynı girdi kimliklerini veren çiftlerin sayısıdır. Bu çiftler kalan üç sütuna alınmadı. Son üç sütunda A kolunun tahmin değiştirme yüzdesi ve tohum başına metin sayısı verilir.

| Model ve hata | Aynı girdi | Parça arttı | Sayı aynı | Parça azaldı |
|---|---:|---:|---:|---:|
| BERTurk · Türkçe harf → ASCII | 3 | 3,04 ± 0,10 (n=1206) | 3,84 ± 0,48 (n=243) | 13,33 ± 11,55 (n=10) |
| BERTurk · Silme | 3 | 3,28 ± 0,19 (n=1229) | 6,02 ± 1,23 (n=205) | 2,67 ± 2,31 (n=25) |
| BERTurk · Ekleme | 3 | 3,65 ± 0,22 (n=1433) | 2,67 ± 2,31 (n=25) | 0,00 ± 0,00 (n=1) |
| BERTurk · Tekrar | 3 | 3,60 ± 0,26 (n=1371) | 2,92 ± 1,44 (n=80) | 4,17 ± 7,22 (n=8) |
| ELECTRA · Türkçe harf → ASCII | 3 | 2,54 ± 0,13 (n=1206) | 2,74 ± 0,63 (n=243) | 6,67 ± 5,77 (n=10) |
| ELECTRA · Silme | 3 | 3,28 ± 0,41 (n=1229) | 3,09 ± 0,28 (n=205) | 5,33 ± 6,11 (n=25) |
| ELECTRA · Ekleme | 3 | 4,23 ± 0,40 (n=1433) | 5,33 ± 2,31 (n=25) | 0,00 ± 0,00 (n=1) |
| ELECTRA · Tekrar | 3 | 3,57 ± 0,44 (n=1371) | 2,08 ± 1,91 (n=80) | 4,17 ± 7,22 (n=8) |
| TurkishBERTweet · Türkçe harf → ASCII | 0 | 6,23 ± 0,14 (n=845) | 3,05 ± 0,19 (n=613) | 0,00 ± 0,00 (n=4) |
| TurkishBERTweet · Silme | 0 | 5,71 ± 0,21 (n=1185) | 3,70 ± 0,74 (n=270) | 0,00 ± 0,00 (n=7) |
| TurkishBERTweet · Ekleme | 0 | 6,16 ± 0,45 (n=1440) | 0,00 ± 0,00 (n=22) | – |
| TurkishBERTweet · Tekrar | 0 | 5,62 ± 0,18 (n=1377) | 3,66 ± 1,22 (n=82) | 0,00 ± 0,00 (n=3) |

Bunlar gözlemsel alt gruplardır. Sözcük sıklığı, konum ve hata türü de değişebileceğinden parçalanmanın nedensel etkisi olarak yorumlanamaz.

## TurkishBERTweet girdi denetimi

En uzun dizi kesilmeden önce ölçüldü. A kolunda eğitim metinleri tüm tohumlarda aynıdır. Diğer kollarda her tohum için üretilen girdiler ayrı incelendi.

| Eğitim kolu | Satır | En uzun dizi | Kesilen |
|---|---:|---:|---:|
| A | 12494 | 156 | 18 |
| B · 42 | 12494 | 156 | 18 |
| B · 43 | 12494 | 157 | 18 |
| B · 44 | 12494 | 156 | 19 |
| C · 42 | 12494 | 156 | 18 |
| C · 43 | 12494 | 156 | 18 |
| C · 44 | 12494 | 156 | 18 |
| E · 42 | 12494 | 156 | 18 |
| E · 43 | 12494 | 157 | 19 |
| E · 44 | 12494 | 156 | 19 |

Eşleşme, herhangi bir eğitim girdisiyle Türkçe küçük harf dönüşümü ve 128 token sınırından sonra aynı token dizisine sahip satır sayısıdır. Bu kontrol ön eğitim verileriyle örtüşmeyi dışlamaz.

| Küme | Satır | En uzun dizi | Kesilen | Eğitimle eşleşme |
|---|---:|---:|---:|---:|
| Özgün doğrulama | 1561 | 98 | 0 | 0 |
| Özgün dahil 13 koşul | 20293 | 102 | 0 | 0 |
| Dış pilot, ham | 300 | 52 | 0 | 0 |
| Dış pilot, düzeltilmiş | 300 | 52 | 0 | 0 |

## Tohumlara göre TurkishBERTweet sonuçları

İlk üç ölçüt macro-F1, son ölçüt eşleştirilmiş beş sürümde birlikte doğruluk yüzdesidir.

| Kol | Tohum | Özgün | 12 koşul | Dış ham | Beşinde doğru |
|---|---:|---:|---:|---:|---:|
| A | 42 | 84,58 | 83,60 | 64,57 | 79,55 |
| A | 43 | 84,81 | 83,92 | 67,63 | 80,51 |
| A | 44 | 84,95 | 84,08 | 67,94 | 80,23 |
| B | 42 | 84,07 | 83,61 | 66,32 | 80,30 |
| B | 43 | 84,56 | 83,74 | 70,05 | 80,71 |
| B | 44 | 85,52 | 84,55 | 65,42 | 80,78 |
| C | 42 | 84,89 | 84,11 | 65,86 | 80,98 |
| C | 43 | 85,28 | 84,37 | 66,20 | 81,12 |
| C | 44 | 85,29 | 84,37 | 67,73 | 80,64 |
| D | 42 | 84,58 | 84,22 | 64,68 | 81,94 |
| D | 43 | 84,62 | 84,47 | 66,19 | 82,76 |
| D | 44 | 84,95 | 84,59 | 67,94 | 82,97 |
| E | 42 | 84,83 | 83,95 | 66,70 | 79,89 |
| E | 43 | 84,99 | 84,47 | 67,59 | 81,67 |
| E | 44 | 84,93 | 84,34 | 64,88 | 80,23 |
| G | 42 | 84,64 | 84,25 | 64,25 | 80,98 |
| G | 43 | 84,81 | 84,30 | 67,40 | 81,67 |
| G | 44 | 84,95 | 84,64 | 67,94 | 81,74 |
| guard | 42 | 84,58 | 84,27 | 63,24 | 81,46 |
| guard | 43 | 84,88 | 84,42 | 65,46 | 82,49 |
| guard | 44 | 85,01 | 84,61 | 68,62 | 82,63 |
