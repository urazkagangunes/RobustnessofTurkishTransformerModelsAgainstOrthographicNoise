# 3. aşama · Tam test tabloları

Tüm macro-F1 ve doğruluk değerleri 100 üzerinden verildi. ± üç eğitim tohumunun örnek standart sapmasını gösterir. Özgün ve gürültülü sütunları FSMTSAD testine aittir. Dış ham ve dış düzenlenmiş sütunları 765 TRSAv1 yorumunun aynı kaynak etiketleriyle hesaplandı.

[Ana sonuçlar](ucuncu_asama.md) · [Deney protokolü](ikinci_asama.md)

## Model ve yöntemler

A özgün eğitim, B rastgele artırma, C gözlenen hata dağılımı, D standart düzeltme, guard korumalı düzeltme, G korumalı logit birleşimi, E ASCII dönüşümü olmadan artırma. G, SVM'ye uygulanmaz.

| Model | Kol | Özgün | Gürültülü | Dış ham | Dış düzenlenmiş | Beşinde doğru (%) |
|---|---|---:|---:|---:|---:|---:|
| BERTurk | A | 90,00 ± 0,43 | 89,48 ± 0,49 | 73,08 ± 0,37 | 73,72 | 87,74 |
| BERTurk | B | 90,09 ± 0,33 | 89,44 ± 0,23 | 71,93 ± 1,79 | 72,64 | 87,88 |
| BERTurk | C | 89,90 ± 0,10 | 89,41 ± 0,17 | 71,58 ± 1,52 | 72,56 | 87,77 |
| BERTurk | D | 89,68 ± 0,39 | 89,70 ± 0,38 | 73,05 ± 0,76 | 73,42 | 89,13 |
| BERTurk | guard | 90,04 ± 0,42 | 89,96 ± 0,39 | 73,18 ± 0,65 | 73,65 | 89,29 |
| BERTurk | G | 90,06 ± 0,39 | 89,90 ± 0,38 | 72,86 ± 0,66 | 73,54 | 88,80 |
| BERTurk | E | 90,17 ± 0,71 | 89,73 ± 0,45 | 71,79 ± 0,80 | 72,30 | 88,02 |
| ELECTRA | A | 90,33 ± 0,43 | 89,56 ± 0,38 | 73,33 ± 0,17 | 72,94 | 87,91 |
| ELECTRA | B | 90,22 ± 0,50 | 89,55 ± 0,44 | 73,07 ± 0,42 | 73,02 | 88,16 |
| ELECTRA | C | 90,19 ± 0,38 | 89,44 ± 0,32 | 72,60 ± 1,16 | 72,98 | 88,30 |
| ELECTRA | D | 90,08 ± 0,57 | 89,88 ± 0,45 | 73,22 ± 0,13 | 73,26 | 89,22 |
| ELECTRA | guard | 90,33 ± 0,47 | 90,02 ± 0,43 | 73,08 ± 0,30 | 73,17 | 88,94 |
| ELECTRA | G | 90,37 ± 0,40 | 89,97 ± 0,42 | 73,08 ± 0,17 | 73,17 | 88,87 |
| ELECTRA | E | 89,95 ± 0,23 | 89,28 ± 0,12 | 72,74 ± 0,89 | 72,90 | 88,02 |
| TurkishBERTweet | A | 86,57 ± 0,71 | 85,77 ± 0,38 | 67,08 ± 0,98 | 66,93 | 82,03 |
| TurkishBERTweet | B | 86,90 ± 0,44 | 85,82 ± 0,17 | 66,16 ± 2,31 | 66,61 | 82,40 |
| TurkishBERTweet | C | 86,71 ± 0,84 | 85,66 ± 0,76 | 67,28 ± 1,02 | 67,82 | 82,08 |
| TurkishBERTweet | D | 86,42 ± 0,71 | 86,23 ± 0,54 | 67,80 ± 0,77 | 67,51 | 84,31 |
| TurkishBERTweet | guard | 86,57 ± 0,68 | 86,33 ± 0,45 | 67,38 ± 0,82 | 67,22 | 83,90 |
| TurkishBERTweet | G | 86,59 ± 0,68 | 86,29 ± 0,39 | 67,03 ± 1,26 | 66,99 | 83,41 |
| TurkishBERTweet | E | 86,37 ± 0,73 | 85,73 ± 0,59 | 67,32 ± 2,35 | 68,19 | 82,63 |
| Karakter SVM | A | 81,07 ± 0,00 | 80,63 ± 0,00 | 60,48 ± 0,00 | 60,91 | 80,23 |
| Karakter SVM | B | 81,04 ± 0,09 | 80,48 ± 0,04 | 60,40 ± 0,27 | 60,85 | 80,26 |
| Karakter SVM | C | 81,08 ± 0,04 | 80,54 ± 0,03 | 60,44 ± 0,25 | 60,65 | 80,23 |
| Karakter SVM | D | 81,07 ± 0,00 | 81,04 ± 0,00 | 61,55 ± 0,00 | 61,83 | 81,06 |
| Karakter SVM | guard | 80,94 ± 0,00 | 80,83 ± 0,00 | 62,08 ± 0,00 | 61,93 | 80,86 |
| Karakter SVM | E | 81,02 ± 0,10 | 80,46 ± 0,09 | 60,30 ± 0,24 | 61,01 | 80,19 |

Gürültülü sütunu 12 koşulun eşit ağırlıklı ortalamasıdır. Beşinde doğru, aynı konumdaki dört bozulma ve özgün metinde birlikte doğruluk oranıdır. Yalnızca eşleştirilebilen kaynakları içerir.

## Hata türü ve hedef doz

A kolu için her hücre tüm test metinlerini kapsar. Değişen sayısı gerçekten en az bir değişiklik uygulanan metinleri gösterir. Hedef doz uygun sözcükler üzerinden tanımlanır.

| Hata | Doz | Değişen / toplam | BERTurk | ELECTRA | TurkishBERTweet | Karakter SVM |
|---|---:|---:|---:|---:|---:|---:|
| ASCII | %5 | 455 / 1561 | 90,17 | 90,22 | 86,31 | 80,95 |
| ASCII | %10 | 809 / 1561 | 90,15 | 90,03 | 86,18 | 80,69 |
| ASCII | %20 | 1230 / 1561 | 89,74 | 89,90 | 86,03 | 80,52 |
| Harf silme | %5 | 737 / 1561 | 89,69 | 89,88 | 86,01 | 80,60 |
| Harf silme | %10 | 1185 / 1561 | 89,63 | 89,94 | 86,12 | 80,71 |
| Harf silme | %20 | 1488 / 1561 | 89,02 | 89,05 | 84,84 | 80,21 |
| Harf ekleme | %5 | 761 / 1561 | 89,54 | 89,77 | 86,45 | 81,06 |
| Harf ekleme | %10 | 1190 / 1561 | 89,18 | 89,32 | 85,89 | 80,81 |
| Harf ekleme | %20 | 1485 / 1561 | 88,52 | 88,64 | 85,27 | 79,65 |
| Harf tekrarı | %5 | 861 / 1561 | 89,68 | 89,80 | 85,84 | 80,87 |
| Harf tekrarı | %10 | 1274 / 1561 | 89,68 | 89,54 | 85,75 | 80,75 |
| Harf tekrarı | %20 | 1521 / 1561 | 88,71 | 88,60 | 84,55 | 80,74 |

## Eşleştirilmiş farklar

Etki ilk yöntem eksi ikinci yöntemdir. Güven aralıkları 10.000 eşleştirilmiş grup bootstrap çekilişinden hesaplanan tekil %95 aralıklardır. İki yönlü p değerleri 10.000 grup değiş tokuşuna dayanır. Holm düzeltmesi her model ve panel içinde ayrı uygulanır. Tek birincil sınama, dış veride BERTurk C − B için ham p değerini kullanır.

### TRSAv1 · Ham macro-F1

| Model | Fark | Puan | %95 aralık | p | Holm p |
|---|---|---:|---:|---:|---:|
| BERTurk | C − B | −0,35 | −1,41 ile +0,70 | 0,5095 | 1,0000 |
| BERTurk | B − A | −1,15 | −2,27 ile −0,02 | 0,0450 | 0,2250 |
| BERTurk | E − A | −1,29 | −2,42 ile −0,18 | 0,0239 | 0,1434 |
| BERTurk | D − A | −0,03 | −0,98 ile +0,97 | 0,9511 | 1,0000 |
| BERTurk | guard − D | +0,13 | −0,32 ile +0,57 | 0,5884 | 1,0000 |
| BERTurk | G − guard | −0,33 | −0,84 ile +0,16 | 0,2030 | 0,8119 |
| ELECTRA | C − B | −0,46 | −1,35 ile +0,42 | 0,2985 | 1,0000 |
| ELECTRA | B − A | −0,26 | −1,24 ile +0,71 | 0,6107 | 1,0000 |
| ELECTRA | E − A | −0,59 | −1,54 ile +0,37 | 0,2289 | 1,0000 |
| ELECTRA | D − A | −0,11 | −1,05 ile +0,83 | 0,8128 | 1,0000 |
| ELECTRA | guard − D | −0,13 | −0,53 ile +0,27 | 0,5465 | 1,0000 |
| ELECTRA | G − guard | −0,01 | −0,43 ile +0,40 | 0,9631 | 1,0000 |
| TurkishBERTweet | C − B | +1,12 | −0,37 ile +2,61 | 0,1475 | 0,7374 |
| TurkishBERTweet | B − A | −0,92 | −2,36 ile +0,49 | 0,2083 | 0,7847 |
| TurkishBERTweet | E − A | +0,24 | −1,18 ile +1,65 | 0,7532 | 0,7847 |
| TurkishBERTweet | D − A | +0,73 | −0,30 ile +1,78 | 0,1962 | 0,7847 |
| TurkishBERTweet | guard − D | −0,42 | −0,97 ile +0,07 | 0,1061 | 0,6365 |
| TurkishBERTweet | G − guard | −0,34 | −1,04 ile +0,33 | 0,3411 | 0,7847 |
| Karakter SVM | C − B | +0,04 | −0,76 ile +0,82 | 0,9268 | 1,0000 |
| Karakter SVM | B − A | −0,08 | −0,86 ile +0,65 | 0,8432 | 1,0000 |
| Karakter SVM | E − A | −0,18 | −0,78 ile +0,36 | 0,5522 | 1,0000 |
| Karakter SVM | D − A | +1,06 | −0,36 ile +2,49 | 0,1457 | 0,5827 |
| Karakter SVM | guard − D | +0,54 | −0,04 ile +1,22 | 0,1035 | 0,5174 |

### FSMTSAD · Gürültülü macro-F1 ortalaması

| Model | Fark | Puan | %95 aralık | p | Holm p |
|---|---|---:|---:|---:|---:|
| BERTurk | C − B | −0,03 | −0,48 ile +0,43 | 0,8922 | 1,0000 |
| BERTurk | B − A | −0,03 | −0,45 ile +0,38 | 0,8677 | 1,0000 |
| BERTurk | E − A | +0,26 | −0,18 ile +0,69 | 0,2474 | 1,0000 |
| BERTurk | D − A | +0,23 | −0,13 ile +0,57 | 0,2129 | 1,0000 |
| BERTurk | guard − D | +0,26 | +0,01 ile +0,56 | 0,0614 | 0,3684 |
| BERTurk | G − guard | −0,06 | −0,17 ile +0,04 | 0,2228 | 1,0000 |
| ELECTRA | C − B | −0,11 | −0,53 ile +0,30 | 0,5947 | 1,0000 |
| ELECTRA | B − A | −0,01 | −0,41 ile +0,39 | 0,9777 | 1,0000 |
| ELECTRA | E − A | −0,28 | −0,77 ile +0,20 | 0,2626 | 1,0000 |
| ELECTRA | D − A | +0,33 | +0,00 ile +0,64 | 0,0434 | 0,2604 |
| ELECTRA | guard − D | +0,13 | −0,08 ile +0,40 | 0,2841 | 1,0000 |
| ELECTRA | G − guard | −0,05 | −0,14 ile +0,04 | 0,2812 | 1,0000 |
| TurkishBERTweet | C − B | −0,16 | −0,92 ile +0,56 | 0,6771 | 1,0000 |
| TurkishBERTweet | B − A | +0,05 | −0,65 ile +0,78 | 0,8874 | 1,0000 |
| TurkishBERTweet | E − A | −0,04 | −0,84 ile +0,80 | 0,9261 | 1,0000 |
| TurkishBERTweet | D − A | +0,46 | +0,10 ile +0,81 | 0,0097 | 0,0582 |
| TurkishBERTweet | guard − D | +0,10 | −0,08 ile +0,32 | 0,3254 | 1,0000 |
| TurkishBERTweet | G − guard | −0,05 | −0,20 ile +0,10 | 0,5351 | 1,0000 |
| Karakter SVM | C − B | +0,07 | −0,06 ile +0,21 | 0,3363 | 0,4170 |
| Karakter SVM | B − A | −0,15 | −0,39 ile +0,07 | 0,2085 | 0,4170 |
| Karakter SVM | E − A | −0,17 | −0,40 ile +0,03 | 0,1129 | 0,3387 |
| Karakter SVM | D − A | +0,41 | +0,04 ile +0,78 | 0,0343 | 0,1715 |
| Karakter SVM | guard − D | −0,21 | −0,45 ile +0,01 | 0,0715 | 0,2860 |
