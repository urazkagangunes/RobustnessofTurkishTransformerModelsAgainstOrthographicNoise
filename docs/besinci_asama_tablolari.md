# İstatistik ekleri · Yazım bozulmaları ve duygu analizi

[Ana rapor](besinci_asama.md) · [Protokol](ikinci_asama.md) · [Değişkenler ve yeniden üretim](besinci_asama_kontrol.md)

Macro-F1 ve oranlar 0–100 ölçeğinde, farklar puan cinsindedir. ± işareti üç sabit eğitim tohumunun örnek standart sapmasını gösterir. Aralıklar, 10.000 grup bootstrap çekilişinin %2,5 ve %97,5 yüzdelikleridir. Her aralık tek bir tahmine aittir. Farklar yuvarlanmamış değerlerden hesaplandı.

## 1. Denetimli modellerin bütün eğitim ve düzeltme kolları

A özgün eğitim, B eşit olasılıklı artırma, C gözlenen dağılımla artırma, E ise ASCII dönüşümü dışarıda bırakılarak yapılan artırmadır. D standart düzeltmeyi, guard korumalı düzeltmeyi, G ise token sayısına bağlı birleştirmeyi gösterir. D, guard ve G, A'nın modelini kullanır. SVM'de G yoktur.

| Model ve kol | Özgün | 12 koşul | Kayıp | Dış ham | Dış düzeltilmiş |
|---|---:|---:|---:|---:|---:|
| BERTurk · A | 90,00 ± 0,43 | 89,48 ± 0,49 | +0,52 | 73,08 ± 0,37 | 73,72 ± 0,45 |
| BERTurk · B | 90,09 ± 0,33 | 89,44 ± 0,23 | +0,65 | 71,93 ± 1,79 | 72,64 ± 1,40 |
| BERTurk · C | 89,90 ± 0,10 | 89,41 ± 0,17 | +0,49 | 71,58 ± 1,52 | 72,56 ± 1,39 |
| BERTurk · D | 89,68 ± 0,39 | 89,70 ± 0,38 | −0,03 | 73,05 ± 0,76 | 73,42 ± 0,63 |
| BERTurk · E | 90,17 ± 0,71 | 89,73 ± 0,45 | +0,43 | 71,79 ± 0,80 | 72,30 ± 0,71 |
| BERTurk · guard | 90,04 ± 0,42 | 89,96 ± 0,39 | +0,07 | 73,18 ± 0,65 | 73,65 ± 0,44 |
| BERTurk · G | 90,06 ± 0,39 | 89,90 ± 0,38 | +0,16 | 72,86 ± 0,66 | 73,54 ± 0,09 |
| ELECTRA · A | 90,33 ± 0,43 | 89,56 ± 0,38 | +0,77 | 73,33 ± 0,17 | 72,94 ± 0,14 |
| ELECTRA · B | 90,22 ± 0,50 | 89,55 ± 0,44 | +0,67 | 73,07 ± 0,42 | 73,02 ± 0,36 |
| ELECTRA · C | 90,19 ± 0,38 | 89,44 ± 0,32 | +0,76 | 72,60 ± 1,16 | 72,98 ± 1,45 |
| ELECTRA · D | 90,08 ± 0,57 | 89,88 ± 0,45 | +0,19 | 73,22 ± 0,13 | 73,26 ± 0,33 |
| ELECTRA · E | 89,95 ± 0,23 | 89,28 ± 0,12 | +0,67 | 72,74 ± 0,89 | 72,90 ± 0,39 |
| ELECTRA · guard | 90,33 ± 0,47 | 90,02 ± 0,43 | +0,31 | 73,08 ± 0,30 | 73,17 ± 0,13 |
| ELECTRA · G | 90,37 ± 0,40 | 89,97 ± 0,42 | +0,40 | 73,08 ± 0,17 | 73,17 ± 0,37 |
| TurkishBERTweet · A | 86,57 ± 0,71 | 85,77 ± 0,38 | +0,80 | 67,08 ± 0,98 | 66,93 ± 0,33 |
| TurkishBERTweet · B | 86,90 ± 0,44 | 85,82 ± 0,17 | +1,08 | 66,16 ± 2,31 | 66,61 ± 1,42 |
| TurkishBERTweet · C | 86,71 ± 0,84 | 85,66 ± 0,76 | +1,05 | 67,28 ± 1,02 | 67,82 ± 0,68 |
| TurkishBERTweet · D | 86,42 ± 0,71 | 86,23 ± 0,54 | +0,19 | 67,80 ± 0,77 | 67,51 ± 0,63 |
| TurkishBERTweet · E | 86,37 ± 0,73 | 85,73 ± 0,59 | +0,64 | 67,32 ± 2,35 | 68,19 ± 2,10 |
| TurkishBERTweet · guard | 86,57 ± 0,68 | 86,33 ± 0,45 | +0,24 | 67,38 ± 0,82 | 67,22 ± 0,64 |
| TurkishBERTweet · G | 86,59 ± 0,68 | 86,29 ± 0,39 | +0,31 | 67,03 ± 1,26 | 66,99 ± 0,81 |
| Karakter SVM · A | 81,07 ± 0,00 | 80,63 ± 0,00 | +0,44 | 60,48 ± 0,00 | 60,91 ± 0,00 |
| Karakter SVM · B | 81,04 ± 0,09 | 80,48 ± 0,04 | +0,56 | 60,40 ± 0,27 | 60,85 ± 0,40 |
| Karakter SVM · C | 81,08 ± 0,04 | 80,54 ± 0,03 | +0,54 | 60,44 ± 0,25 | 60,65 ± 0,03 |
| Karakter SVM · D | 81,07 ± 0,00 | 81,04 ± 0,00 | +0,03 | 61,55 ± 0,00 | 61,83 ± 0,00 |
| Karakter SVM · E | 81,02 ± 0,10 | 80,46 ± 0,09 | +0,56 | 60,30 ± 0,24 | 61,01 ± 0,13 |
| Karakter SVM · guard | 80,94 ± 0,00 | 80,83 ± 0,00 | +0,11 | 62,08 ± 0,00 | 61,93 ± 0,00 |

## 2. Önceden belirlenen 46 karşılaştırma

Farkın yönü başlıktaki ilk kol eksi ikinci koldur. 42, 43 ve 44 sütunları eşleşen tohum farklarını gösterir. Tek birincil sınama dış BERTurk C − B için ham p'dir. Diğer kararlarda ilgili model ve panel ailesinin Holm p değeri kullanılır. Birincil satırın ikincil aile düzeltmesi de gösterildi. Her modelde altı, karakter SVM'de beş karşılaştırma vardır.

### TRSAv1 · 765 ham yorum

| Karşılaştırma | 42 | 43 | 44 | Fark | %95 aralık | p | Holm p |
|---|---:|---:|---:|---:|---:|---:|---:|
| **BERTurk · C − B** | −1,24 | +0,07 | +0,11 | −0,354 | −1,408 ile +0,704 | 0,5095 | 1,0000 |
| BERTurk · B − A | −0,15 | −2,80 | −0,51 | −1,153 | −2,275 ile −0,019 | 0,0450 | 0,2250 |
| BERTurk · E − A | −1,96 | −1,28 | −0,63 | −1,291 | −2,418 ile −0,181 | 0,0239 | 0,1434 |
| BERTurk · D − A | +0,66 | −0,20 | −0,56 | −0,031 | −0,979 ile +0,966 | 0,9511 | 1,0000 |
| BERTurk · guard − D | +0,01 | +0,24 | +0,14 | +0,131 | −0,319 ile +0,566 | 0,5884 | 1,0000 |
| BERTurk · G − guard | −0,80 | −0,60 | +0,41 | −0,328 | −0,839 ile +0,164 | 0,2030 | 0,8119 |
| ELECTRA · C − B | −0,32 | +0,35 | −1,42 | −0,465 | −1,352 ile +0,421 | 0,2985 | 1,0000 |
| ELECTRA · B − A | −0,44 | +0,11 | −0,45 | −0,259 | −1,241 ile +0,712 | 0,6107 | 1,0000 |
| ELECTRA · E − A | +0,44 | −1,61 | −0,59 | −0,588 | −1,544 ile +0,368 | 0,2289 | 1,0000 |
| ELECTRA · D − A | +0,16 | −0,10 | −0,38 | −0,111 | −1,055 ile +0,831 | 0,8128 | 1,0000 |
| ELECTRA · guard − D | −0,27 | +0,11 | −0,24 | −0,132 | −0,534 ile +0,269 | 0,5465 | 1,0000 |
| ELECTRA · G − guard | +0,14 | −0,53 | +0,37 | −0,007 | −0,432 ile +0,399 | 0,9631 | 1,0000 |
| TurkishBERTweet · C − B | +2,90 | −1,12 | +1,58 | +1,116 | −0,372 ile +2,613 | 0,1475 | 0,7374 |
| TurkishBERTweet · B − A | −1,34 | +2,26 | −3,67 | −0,916 | −2,363 ile +0,491 | 0,2083 | 0,7847 |
| TurkishBERTweet · E − A | +3,33 | +0,44 | −3,05 | +0,240 | −1,181 ile +1,649 | 0,7532 | 0,7847 |
| TurkishBERTweet · D − A | +0,49 | +1,40 | +0,28 | +0,725 | −0,305 ile +1,783 | 0,1962 | 0,7847 |
| TurkishBERTweet · guard − D | −0,43 | −0,53 | −0,31 | −0,424 | −0,970 ile +0,068 | 0,1061 | 0,6365 |
| TurkishBERTweet · G − guard | −0,72 | −0,46 | +0,15 | −0,343 | −1,040 ile +0,332 | 0,3411 | 0,7847 |
| Karakter SVM · C − B | −0,48 | +0,57 | +0,03 | +0,037 | −0,759 ile +0,823 | 0,9268 | 1,0000 |
| Karakter SVM · B − A | +0,18 | −0,37 | −0,05 | −0,080 | −0,855 ile +0,650 | 0,8432 | 1,0000 |
| Karakter SVM · E − A | −0,04 | −0,46 | −0,05 | −0,180 | −0,777 ile +0,357 | 0,5522 | 1,0000 |
| Karakter SVM · D − A | +1,06 | +1,06 | +1,06 | +1,062 | −0,359 ile +2,492 | 0,1457 | 0,5827 |
| Karakter SVM · guard − D | +0,54 | +0,54 | +0,54 | +0,538 | −0,043 ile +1,221 | 0,1035 | 0,5174 |

### FSMTSAD · 12 gürültü koşulunun ortalaması

| Karşılaştırma | 42 | 43 | 44 | Fark | %95 aralık | p | Holm p |
|---|---:|---:|---:|---:|---:|---:|---:|
| BERTurk · C − B | +0,10 | +0,26 | −0,45 | −0,031 | −0,482 ile +0,427 | 0,8922 | 1,0000 |
| BERTurk · B − A | −0,29 | −0,57 | +0,75 | −0,035 | −0,452 ile +0,382 | 0,8677 | 1,0000 |
| BERTurk · E − A | +0,02 | +0,33 | +0,42 | +0,257 | −0,180 ile +0,691 | 0,2474 | 1,0000 |
| BERTurk · D − A | +0,35 | +0,02 | +0,31 | +0,227 | −0,133 ile +0,573 | 0,2129 | 1,0000 |
| BERTurk · guard − D | +0,05 | +0,43 | +0,30 | +0,262 | +0,014 ile +0,557 | 0,0614 | 0,3684 |
| BERTurk · G − guard | −0,06 | −0,08 | −0,05 | −0,063 | −0,167 ile +0,037 | 0,2228 | 1,0000 |
| ELECTRA · C − B | −0,60 | +0,24 | +0,02 | −0,113 | −0,527 ile +0,300 | 0,5947 | 1,0000 |
| ELECTRA · B − A | +0,40 | −0,94 | +0,53 | −0,005 | −0,409 ile +0,394 | 0,9777 | 1,0000 |
| ELECTRA · E − A | −0,05 | −0,67 | −0,12 | −0,278 | −0,773 ile +0,204 | 0,2626 | 1,0000 |
| ELECTRA · D − A | +0,55 | +0,30 | +0,13 | +0,327 | −0,005 ile +0,640 | 0,0434 | 0,2604 |
| ELECTRA · guard − D | −0,03 | +0,20 | +0,24 | +0,135 | −0,079 ile +0,403 | 0,2841 | 1,0000 |
| ELECTRA · G − guard | −0,08 | −0,05 | −0,01 | −0,049 | −0,137 ile +0,042 | 0,2812 | 1,0000 |
| TurkishBERTweet · C − B | −0,74 | +0,60 | −0,35 | −0,162 | −0,916 ile +0,563 | 0,6771 | 1,0000 |
| TurkishBERTweet · B − A | +0,30 | −0,22 | +0,07 | +0,052 | −0,649 ile +0,781 | 0,8874 | 1,0000 |
| TurkishBERTweet · E − A | +0,03 | −0,64 | +0,50 | −0,039 | −0,840 ile +0,796 | 0,9261 | 1,0000 |
| TurkishBERTweet · D − A | +0,27 | +0,56 | +0,56 | +0,461 | +0,104 ile +0,812 | 0,0097 | 0,0582 |
| TurkishBERTweet · guard − D | +0,25 | +0,13 | −0,07 | +0,103 | −0,083 ile +0,323 | 0,3254 | 1,0000 |
| TurkishBERTweet · G − guard | −0,01 | −0,17 | +0,04 | −0,048 | −0,198 ile +0,098 | 0,5351 | 1,0000 |
| Karakter SVM · C − B | +0,08 | +0,09 | +0,03 | +0,066 | −0,055 ile +0,208 | 0,3363 | 0,4170 |
| Karakter SVM · B − A | −0,13 | −0,19 | −0,13 | −0,152 | −0,394 ile +0,067 | 0,2085 | 0,4170 |
| Karakter SVM · E − A | −0,17 | −0,27 | −0,09 | −0,174 | −0,401 ile +0,028 | 0,1129 | 0,3387 |
| Karakter SVM · D − A | +0,41 | +0,41 | +0,41 | +0,408 | +0,038 ile +0,781 | 0,0343 | 0,1715 |
| Karakter SVM · guard − D | −0,21 | −0,21 | −0,21 | −0,208 | −0,453 ile +0,006 | 0,0715 | 0,2860 |

## 3. Dış panelde önerilen düzeltme hesaba katıldığında

Net fark, ham C − B farkından aynı 765 yorumun düzeltilmiş sürümündeki C − B farkı çıkarılarak hesaplandı. Ham p değerleri bu ek karşılaştırmayı betimler. Sınıf sonuçları ve tek grup çıkarma incelemesi keşifseldir.

| Model | Ham | Düzeltilmiş | Net fark | %95 aralık | Ham p |
|---|---:|---:|---:|---:|---:|
| BERTurk | −0,35 | −0,09 | −0,27 | −1,13 ile +0,59 | 0,5427 |
| ELECTRA | −0,46 | −0,03 | −0,43 | −1,34 ile +0,48 | 0,3557 |
| TurkishBERTweet | +1,12 | +1,21 | −0,09 | −0,91 ile +0,71 | 0,8312 |
| Karakter SVM | +0,04 | −0,20 | +0,24 | −0,67 ile +1,11 | 0,6051 |

| Model ve sınıf | n | B F1 | C F1 | C − B | %95 aralık |
|---|---:|---:|---:|---:|---:|
| BERTurk · Olumsuz | 255 | 69,82 | 68,96 | −0,86 | −2,51 ile +0,73 |
| BERTurk · Nötr | 255 | 65,24 | 64,64 | −0,60 | −1,98 ile +0,77 |
| BERTurk · Olumlu | 255 | 80,73 | 81,13 | +0,40 | −0,76 ile +1,61 |
| ELECTRA · Olumsuz | 255 | 72,09 | 71,65 | −0,44 | −1,60 ile +0,68 |
| ELECTRA · Nötr | 255 | 64,17 | 64,00 | −0,17 | −1,51 ile +1,17 |
| ELECTRA · Olumlu | 255 | 82,94 | 82,15 | −0,79 | −1,88 ile +0,27 |
| TurkishBERTweet · Olumsuz | 255 | 61,13 | 60,94 | −0,20 | −2,42 ile +2,09 |
| TurkishBERTweet · Nötr | 255 | 58,78 | 62,75 | +3,96 | +1,93 ile +6,05 |
| TurkishBERTweet · Olumlu | 255 | 78,57 | 78,15 | −0,42 | −2,05 ile +1,15 |
| Karakter SVM · Olumsuz | 255 | 58,65 | 57,92 | −0,73 | −2,04 ile +0,46 |
| Karakter SVM · Nötr | 255 | 54,38 | 54,88 | +0,50 | −0,55 ile +1,63 |
| Karakter SVM · Olumlu | 255 | 68,19 | 68,53 | +0,34 | −0,39 ile +1,12 |

| Model | C − B | Bir grup dışarıda, en düşük | En yüksek | Yön değişimi sayısı |
|---|---:|---:|---:|---:|
| BERTurk | −0,35 | −0,45 | −0,22 | 0 |
| ELECTRA | −0,46 | −0,56 | −0,37 | 0 |
| TurkishBERTweet | +1,12 | +0,97 | +1,23 | 0 |
| Karakter SVM | +0,04 | −0,06 | +0,13 | 15 |

## 4. Tam testte bozulma ve düzeltme

Kayıp = özgün macro-F1 − gürültülü macro-F1. D − A sütunları standart düzeltmenin etkisini verir. Net sütunu bu etkinin gürültülü ve özgün girdiler arasındaki farkıdır. Yeni net aralıklar keşifseldir.

| Model | A kaybı | %95 aralık | Özgün D − A | Gürültülü D − A | Net | Net %95 aralık |
|---|---:|---:|---:|---:|---:|---:|
| BERTurk | +0,52 | +0,19 ile +0,86 | −0,32 | +0,23 | +0,55 | +0,27 ile +0,82 |
| ELECTRA | +0,77 | +0,49 ile +1,08 | −0,25 | +0,33 | +0,58 | +0,36 ile +0,84 |
| TurkishBERTweet | +0,80 | +0,43 ile +1,19 | −0,15 | +0,46 | +0,61 | +0,31 ile +0,92 |
| Karakter SVM | +0,44 | +0,02 ile +0,86 | +0,00 | +0,41 | +0,41 | +0,12 ile +0,71 |

### Müdahale türleri ve düzeyleri

Tüm sütunu 1.561 kaynağı, değişen sütunu o koşulda metni gerçekten değişen kaynakları kapsar. Her iki kayıp da kendi özgün referansına göre hesaplandı. Tabloda A kolu kullanıldı.

#### BERTurk

| Koşul | Değişen n | Grup | Tümünde kayıp | %95 aralık | Değişende kayıp | %95 aralık |
|---|---:|---:|---:|---:|---:|---:|
| ASCII %5 | 455 | 335 | −0,17 | −0,40 ile +0,04 | −0,60 | −1,41 ile +0,17 |
| ASCII %10 | 809 | 542 | −0,15 | −0,57 ile +0,25 | −0,30 | −1,10 ile +0,49 |
| ASCII %20 | 1230 | 729 | +0,26 | −0,23 ile +0,76 | +0,32 | −0,31 ile +0,96 |
| Harf silme %5 | 737 | 489 | +0,30 | −0,10 ile +0,73 | +0,65 | −0,21 ile +1,57 |
| Harf silme %10 | 1185 | 703 | +0,36 | −0,23 ile +0,99 | +0,48 | −0,31 ile +1,31 |
| Harf silme %20 | 1488 | 845 | +0,98 | +0,21 ile +1,78 | +1,02 | +0,22 ile +1,87 |
| Harf ekleme %5 | 761 | 512 | +0,45 | +0,01 ile +0,90 | +0,95 | +0,02 ile +1,90 |
| Harf ekleme %10 | 1190 | 709 | +0,82 | +0,20 ile +1,46 | +1,08 | +0,26 ile +1,93 |
| Harf ekleme %20 | 1485 | 848 | +1,48 | +0,66 ile +2,31 | +1,56 | +0,70 ile +2,43 |
| Harf tekrarı %5 | 861 | 562 | +0,32 | −0,17 ile +0,81 | +0,59 | −0,30 ile +1,49 |
| Harf tekrarı %10 | 1274 | 758 | +0,32 | −0,30 ile +0,93 | +0,40 | −0,35 ile +1,15 |
| Harf tekrarı %20 | 1521 | 872 | +1,28 | +0,48 ile +2,12 | +1,32 | +0,50 ile +2,18 |

#### ELECTRA

| Koşul | Değişen n | Grup | Tümünde kayıp | %95 aralık | Değişende kayıp | %95 aralık |
|---|---:|---:|---:|---:|---:|---:|
| ASCII %5 | 455 | 335 | +0,11 | −0,07 ile +0,31 | +0,37 | −0,25 ile +1,06 |
| ASCII %10 | 809 | 542 | +0,30 | −0,01 ile +0,62 | +0,58 | −0,03 ile +1,20 |
| ASCII %20 | 1230 | 729 | +0,43 | −0,05 ile +0,93 | +0,55 | −0,07 ile +1,18 |
| Harf silme %5 | 737 | 489 | +0,45 | +0,05 ile +0,88 | +0,97 | +0,11 ile +1,87 |
| Harf silme %10 | 1185 | 703 | +0,39 | −0,22 ile +0,99 | +0,51 | −0,29 ile +1,31 |
| Harf silme %20 | 1488 | 845 | +1,28 | +0,48 ile +2,11 | +1,34 | +0,51 ile +2,22 |
| Harf ekleme %5 | 761 | 512 | +0,56 | +0,13 ile +1,03 | +1,17 | +0,29 ile +2,17 |
| Harf ekleme %10 | 1190 | 709 | +1,01 | +0,40 ile +1,67 | +1,33 | +0,53 ile +2,20 |
| Harf ekleme %20 | 1485 | 848 | +1,69 | +0,96 ile +2,48 | +1,77 | +1,00 ile +2,60 |
| Harf tekrarı %5 | 861 | 562 | +0,53 | +0,18 ile +0,94 | +0,97 | +0,32 ile +1,70 |
| Harf tekrarı %10 | 1274 | 758 | +0,79 | +0,30 ile +1,31 | +0,97 | +0,37 ile +1,60 |
| Harf tekrarı %20 | 1521 | 872 | +1,73 | +0,98 ile +2,55 | +1,78 | +1,00 ile +2,61 |

#### TurkishBERTweet

| Koşul | Değişen n | Grup | Tümünde kayıp | %95 aralık | Değişende kayıp | %95 aralık |
|---|---:|---:|---:|---:|---:|---:|
| ASCII %5 | 455 | 335 | +0,26 | +0,04 ile +0,51 | +0,93 | +0,15 ile +1,78 |
| ASCII %10 | 809 | 542 | +0,39 | +0,05 ile +0,75 | +0,76 | +0,09 ile +1,45 |
| ASCII %20 | 1230 | 729 | +0,54 | +0,02 ile +1,05 | +0,68 | +0,02 ile +1,34 |
| Harf silme %5 | 737 | 489 | +0,56 | +0,00 ile +1,14 | +1,18 | +0,00 ile +2,41 |
| Harf silme %10 | 1185 | 703 | +0,45 | −0,21 ile +1,16 | +0,59 | −0,29 ile +1,53 |
| Harf silme %20 | 1488 | 845 | +1,73 | +0,71 ile +2,80 | +1,81 | +0,74 ile +2,95 |
| Harf ekleme %5 | 761 | 512 | +0,12 | −0,34 ile +0,60 | +0,24 | −0,71 ile +1,23 |
| Harf ekleme %10 | 1190 | 709 | +0,69 | +0,04 ile +1,37 | +0,90 | +0,04 ile +1,80 |
| Harf ekleme %20 | 1485 | 848 | +1,30 | +0,39 ile +2,26 | +1,37 | +0,41 ile +2,37 |
| Harf tekrarı %5 | 861 | 562 | +0,73 | +0,21 ile +1,30 | +1,32 | +0,38 ile +2,34 |
| Harf tekrarı %10 | 1274 | 758 | +0,82 | +0,11 ile +1,56 | +1,01 | +0,14 ile +1,93 |
| Harf tekrarı %20 | 1521 | 872 | +2,02 | +1,04 ile +3,03 | +2,08 | +1,08 ile +3,12 |

#### Karakter SVM

| Koşul | Değişen n | Grup | Tümünde kayıp | %95 aralık | Değişende kayıp | %95 aralık |
|---|---:|---:|---:|---:|---:|---:|
| ASCII %5 | 455 | 335 | +0,12 | −0,22 ile +0,49 | +0,38 | −0,84 ile +1,66 |
| ASCII %10 | 809 | 542 | +0,38 | −0,26 ile +1,03 | +0,71 | −0,52 ile +1,98 |
| ASCII %20 | 1230 | 729 | +0,56 | −0,29 ile +1,41 | +0,68 | −0,41 ile +1,77 |
| Harf silme %5 | 737 | 489 | +0,47 | −0,18 ile +1,14 | +1,01 | −0,38 ile +2,45 |
| Harf silme %10 | 1185 | 703 | +0,36 | −0,41 ile +1,15 | +0,49 | −0,55 ile +1,54 |
| Harf silme %20 | 1488 | 845 | +0,86 | −0,23 ile +2,01 | +0,91 | −0,24 ile +2,12 |
| Harf ekleme %5 | 761 | 512 | +0,01 | −0,49 ile +0,52 | +0,00 | −1,03 ile +1,05 |
| Harf ekleme %10 | 1190 | 709 | +0,26 | −0,47 ile +0,98 | +0,34 | −0,63 ile +1,29 |
| Harf ekleme %20 | 1485 | 848 | +1,42 | +0,46 ile +2,39 | +1,50 | +0,49 ile +2,52 |
| Harf tekrarı %5 | 861 | 562 | +0,20 | −0,25 ile +0,66 | +0,36 | −0,44 ile +1,19 |
| Harf tekrarı %10 | 1274 | 758 | +0,32 | −0,32 ile +0,96 | +0,39 | −0,39 ile +1,17 |
| Harf tekrarı %20 | 1521 | 872 | +0,33 | −0,55 ile +1,22 | +0,34 | −0,56 ile +1,25 |

## 5. Aynı konuma dört müdahale ve biçimbilim

1.447 kaynak ve 818 grupta özgün metin ile dört sürümün tamamını doğru sınıflandırma yüzdesi verildi. Son iki sütun kolun A'ya göre farkı ve tekil aralığıdır. Koşullu hata, özgün doğruyken en az bir sürümde yanılma oranıdır.

| Model ve kol | Beşinde doğru | En az bir değişim | Koşullu hata | Fark | %95 aralık |
|---|---:|---:|---:|---:|---:|
| BERTurk · A | 87,74 | 5,46 | 3,37 | — | — |
| BERTurk · B | 87,88 | 5,21 | 3,29 | +0,14 | −0,60 ile +0,87 |
| BERTurk · C | 87,77 | 5,21 | 3,10 | +0,02 | −0,61 ile +0,65 |
| BERTurk · D | 89,13 | 3,06 | 1,38 | +1,38 | +0,69 ile +2,13 |
| BERTurk · E | 88,02 | 5,32 | 3,14 | +0,28 | −0,38 ile +0,94 |
| BERTurk · guard | 89,29 | 3,57 | 1,62 | +1,54 | +0,96 ile +2,23 |
| BERTurk · G | 88,80 | 4,26 | 2,18 | +1,06 | +0,58 ile +1,65 |
| ELECTRA · A | 87,91 | 5,60 | 3,59 | — | — |
| ELECTRA · B | 88,16 | 5,18 | 3,14 | +0,25 | −0,37 ile +0,87 |
| ELECTRA · C | 88,30 | 5,39 | 3,08 | +0,39 | −0,32 ile +1,10 |
| ELECTRA · D | 89,22 | 3,34 | 1,82 | +1,31 | +0,63 ile +2,09 |
| ELECTRA · E | 88,02 | 5,41 | 3,09 | +0,12 | −0,53 ile +0,77 |
| ELECTRA · guard | 88,94 | 3,92 | 2,40 | +1,04 | +0,54 ile +1,66 |
| ELECTRA · G | 88,87 | 4,33 | 2,55 | +0,97 | +0,49 ile +1,57 |
| TurkishBERTweet · A | 82,03 | 8,62 | 5,97 | — | — |
| TurkishBERTweet · B | 82,40 | 8,34 | 5,97 | +0,37 | −0,68 ile +1,42 |
| TurkishBERTweet · C | 82,08 | 8,64 | 6,04 | +0,05 | −1,18 ile +1,27 |
| TurkishBERTweet · D | 84,31 | 4,63 | 3,15 | +2,28 | +1,63 ile +2,97 |
| TurkishBERTweet · E | 82,63 | 8,22 | 5,17 | +0,60 | −0,51 ile +1,70 |
| TurkishBERTweet · guard | 83,90 | 5,83 | 3,78 | +1,87 | +1,31 ile +2,46 |
| TurkishBERTweet · G | 83,41 | 6,73 | 4,33 | +1,38 | +0,92 ile +1,89 |
| Karakter SVM · A | 80,23 | 4,84 | 2,76 | — | — |
| Karakter SVM · B | 80,26 | 4,63 | 2,65 | +0,02 | −0,39 ile +0,44 |
| Karakter SVM · C | 80,23 | 4,58 | 2,74 | +0,00 | −0,42 ile +0,43 |
| Karakter SVM · D | 81,06 | 3,11 | 1,84 | +0,83 | +0,21 ile +1,49 |
| Karakter SVM · E | 80,19 | 4,61 | 2,77 | −0,05 | −0,47 ile +0,37 |
| Karakter SVM · guard | 80,86 | 3,59 | 1,93 | +0,62 | +0,14 ile +1,14 |

### Müdahale konumlarının farkı

A kolunda ilk konum eksi ikinci konum. Değişim, özgün tahminin değişme oranıdır. Bozulma, doğru tahminin yanlışa dönme oranıdır. Her ikisinde payda alt kümedeki tüm kaynaklardır.

| Model ve konum | n | Grup | Değişim | %95 aralık | Bozulma | %95 aralık |
|---|---:|---:|---:|---:|---:|---:|
| BERTurk · Kök − ek | 1376 | 780 | +0,99 | +0,33 ile +1,67 | +0,70 | +0,20 ile +1,22 |
| BERTurk · Olumsuzluk − kök | 101 | 66 | −0,33 | −3,96 ile +3,17 | −0,99 | −3,66 ile +1,42 |
| BERTurk · Olumsuzluk − ek | 101 | 66 | +0,66 | −3,12 ile +4,03 | +0,00 | −3,49 ile +2,90 |
| ELECTRA · Kök − ek | 1376 | 780 | +1,21 | +0,65 ile +1,80 | +1,02 | +0,55 ile +1,53 |
| ELECTRA · Olumsuzluk − kök | 101 | 66 | −1,32 | −3,88 ile +0,99 | −1,32 | −3,51 ile +0,63 |
| ELECTRA · Olumsuzluk − ek | 101 | 66 | +0,33 | −1,06 ile +1,81 | +0,66 | −0,61 ile +2,04 |
| TurkishBERTweet · Kök − ek | 1376 | 780 | +0,27 | −0,51 ile +1,06 | +0,15 | −0,46 ile +0,75 |
| TurkishBERTweet · Olumsuzluk − kök | 101 | 66 | +0,00 | −3,14 ile +3,13 | +0,33 | −2,36 ile +3,14 |
| TurkishBERTweet · Olumsuzluk − ek | 101 | 66 | −2,31 | −7,67 ile +2,11 | −0,33 | −3,92 ile +3,03 |
| Karakter SVM · Kök − ek | 1376 | 780 | +0,07 | −0,72 ile +0,86 | +0,07 | −0,50 ile +0,67 |
| Karakter SVM · Olumsuzluk − kök | 101 | 66 | +0,00 | −4,08 ile +4,12 | +0,00 | −2,91 ile +2,97 |
| Karakter SVM · Olumsuzluk − ek | 101 | 66 | +0,99 | −3,37 ile +5,45 | −0,99 | −4,67 ile +2,11 |

### Sözcüğü geri kazanma

Her satır 1.447 kaynak içerir. Geri kazanım, deneme yapılan tüm hedefler arasındaki isabet oranından farklıdır. Geri kazanımın paydası 1.447, isabetin paydası ise düzeltme girişimi sayısıdır.

| Yöntem ve hata | Girişim | Geri kazanılan | Yanlış değişim | Geri kazanım (%) | İsabet (%) |
|---|---:|---:|---:|---:|---:|
| D · ASCII | 633 | 632 | 1 | 43,68 | 99,84 |
| D · Harf silme | 677 | 632 | 45 | 43,68 | 93,35 |
| D · Harf ekleme | 818 | 818 | 0 | 56,53 | 100,00 |
| D · Harf tekrarı | 816 | 815 | 1 | 56,32 | 99,88 |
| guard · ASCII | 546 | 546 | 0 | 37,73 | 100,00 |
| guard · Harf silme | 533 | 495 | 38 | 34,21 | 92,87 |
| guard · Harf ekleme | 710 | 710 | 0 | 49,07 | 100,00 |
| guard · Harf tekrarı | 713 | 712 | 1 | 49,21 | 99,86 |

## 6. İnsan referansına duyarlılık

Aynı 93 ana yorumda insan ve kaynak etiketleriyle ölçülen ham C − B farkları. Son iki sütunda insan eksi kaynak farkı ve eşleştirilmiş aralığı yer alır.

| Model | Kaynak | %95 aralık | İnsan | %95 aralık | Fark | %95 aralık |
|---|---:|---:|---:|---:|---:|---:|
| BERTurk | −0,81 | −3,20 ile +1,52 | −0,44 | −2,61 ile +1,69 | +0,37 | −1,92 ile +2,80 |
| ELECTRA | +1,06 | −0,53 ile +2,88 | +0,35 | −0,90 ile +1,64 | −0,71 | −3,27 ile +1,63 |
| TurkishBERTweet | −1,04 | −4,63 ile +2,52 | −4,52 | −7,61 ile −1,72 | −3,48 | −8,00 ile +0,60 |
| Karakter SVM | +0,12 | −2,68 ile +3,04 | −1,02 | −3,33 ile +1,20 | −1,14 | −4,43 ile +1,46 |

43 nadir hata çiftinde insan uzlaşısında nötr sınıf yoktu. Bu çiftler için insan etiketlerine göre doğruluk verildi.

| Model | B (%) | C (%) | Fark (yüzde puan) | %95 aralık |
|---|---:|---:|---:|---:|
| BERTurk | 79,07 | 79,84 | +0,78 | −1,55 ile +3,10 |
| ELECTRA | 87,60 | 86,05 | −1,55 | −4,65 ile +1,55 |
| TurkishBERTweet | 74,42 | 69,77 | −4,65 | −10,08 ile +0,00 |
| Karakter SVM | 68,99 | 68,22 | −0,78 | −2,33 ile +0,00 |

## 7. Dokuz sistemin ortak alt örneklemi

300 grup için model içi kayıp aralığı ile BERTurk A'ya göre gürültülü puan farkının aralığı ayrı hesaplandı. Sekiz karşılaştırmanın Holm ailesi, iki ana örneklemdeki ailelerden ayrıdır.

| Sistem | Gürültülü | Kayıp | %95 aralık | BERTurk'a fark | %95 aralık | p | Holm p |
|---|---:|---:|---:|---:|---:|---:|---:|
| ELECTRA | 91,60 | +0,83 | +0,18 ile +1,52 | +0,36 | −1,15 ile +1,93 | 0,6554 | 0,6554 |
| BERTurk | 91,24 | +0,76 | −0,03 ile +1,65 | — | — | — | — |
| TurkishBERTweet | 87,39 | +1,25 | +0,48 ile +2,05 | −3,85 | −6,82 ile −0,97 | 0,0095 | 0,0190 |
| Karakter SVM | 83,53 | +1,44 | +0,69 ile +2,26 | −7,70 | −11,34 ile −4,31 | 0,0001 | 0,0008 |
| Llama 3.1 8B | 82,87 | +2,52 | +0,95 ile +4,07 | −8,37 | −12,27 ile −4,63 | 0,0001 | 0,0008 |
| Jev 1.13 | 82,51 | +0,17 | −1,13 ile +1,43 | −8,72 | −12,88 ile −4,67 | 0,0002 | 0,0008 |
| BİLGE 9B GGUF | 82,44 | +1,18 | −0,02 ile +2,48 | −8,80 | −12,98 ile −4,83 | 0,0001 | 0,0008 |
| DeepSeek R1 8B | 81,58 | +3,48 | +2,05 ile +4,97 | −9,65 | −13,49 ile −6,03 | 0,0001 | 0,0008 |
| GPT-OSS 20B | 80,23 | −0,47 | −2,26 ile +1,28 | −11,00 | −15,46 ile −6,68 | 0,0001 | 0,0008 |

[Koşullara göre dokuz sistem](dorduncu_asama_tum.md) · [İki değerlendiricinin kararları](dis_denetim_v2.md) · [Veri sözlüğü](besinci_asama_kontrol.md)
