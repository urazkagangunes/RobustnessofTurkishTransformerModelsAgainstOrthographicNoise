# FSMTSAD · Dokuz sistemin karşılaştırması

[Protokol ve çalıştırma](dorduncu_asama.md) · [Ana test](ucuncu_asama.md)

Her duygu sınıfından 100 kaynak, toplam 300 bağımsız grup. Her kaynağın özgün metni ve 12 yazım bozulması koşulu birlikte puanlandı. Basılı değerler yuvarlandı. Farklar yuvarlamadan önce hesaplandı.

## Özgün ve gürültülü girdiler

Macro-F1 0–100 ölçeğindedir. Gürültülü sütunu 12 koşulun eşit ağırlıklı ortalamasıdır. Kayıp, özgün puandan gürültülü puanın çıkarılmasıyla hesaplanır. Etiket değişimi, özgün tahmininden farklı bir tahmin alan koşul satırlarının yüzdesidir.

| Sistem | Tohum sayısı | Özgün | Gürültülü | Kayıp (puan) | Etiket değişimi (%) | Geçersiz satır |
|---|---:|---:|---:|---:|---:|---:|
| BERTurk | 3 | 91,99 | 91,24 | +0,76 | 2,93 | 0 |
| ELECTRA | 3 | 92,43 | 91,60 | +0,83 | 2,17 | 0 |
| TurkishBERTweet | 3 | 88,64 | 87,39 | +1,25 | 3,49 | 0 |
| Karakter SVM | 3 | 84,97 | 83,53 | +1,44 | 2,03 | 0 |
| Llama 3.1 8B | 1 | 85,39 | 82,87 | +2,52 | 5,44 | 0 |
| DeepSeek R1 8B | 1 | 85,06 | 81,58 | +3,48 | 5,72 | 0 |
| BİLGE 9B GGUF | 1 | 83,62 | 82,44 | +1,18 | 3,50 | 0 |
| GPT-OSS 20B | 1 | 79,76 | 80,23 | −0,47 | 5,50 | 0 |
| Jev 1.13 | 1 | 82,69 | 82,51 | +0,17 | 2,69 | 0 |

Her denetimli sistemin A kolunda 42, 43 ve 44 tohumlarının puanları ortalandı. Dil modelleri girdi başına bir kez puanlandı. Geçersiz yanıtlar hata sayıldı. Küçük bir kayıp, tek başına yüksek sınıflandırma başarısı göstermez.

## BERTurk A ile eşleştirilmiş gürültülü puan farkları

Fark, ilgili sistemin gürültülü puanından BERTurk A puanı çıkarılarak bulundu. Her tekrarda aynı kaynağın tüm koşulları ve tohumları birlikte tutuldu. 10.000 grup bootstrap örneği ve 10.000 grup içi sistem değişimi kullanıldı. Aralıklar tekildir. İki yönlü p değerlerine sekiz planlı karşılaştırma için Holm düzeltmesi uygulandı.

| Sistem | Fark (puan) | %95 güven aralığı | Ham p | Holm p |
|---|---:|---:|---:|---:|
| ELECTRA | +0,36 | −1,15 ile +1,93 | 0,6554 | 0,6554 |
| TurkishBERTweet | −3,85 | −6,82 ile −0,97 | 0,0095 | 0,0190 |
| Karakter SVM | −7,70 | −11,34 ile −4,31 | 0,0001 | 0,0008 |
| Llama 3.1 8B | −8,37 | −12,27 ile −4,63 | 0,0001 | 0,0008 |
| DeepSeek R1 8B | −9,65 | −13,49 ile −6,03 | 0,0001 | 0,0008 |
| BİLGE 9B GGUF | −8,80 | −12,98 ile −4,83 | 0,0001 | 0,0008 |
| GPT-OSS 20B | −11,00 | −15,46 ile −6,68 | 0,0001 | 0,0008 |
| Jev 1.13 | −8,72 | −12,88 ile −4,67 | 0,0002 | 0,0008 |

## Hata türü ve düzeyi

Her hücre 300 kaynak üzerinden macro-F1 verir. Değişen sütunu özgün metinden gerçekten farklılaşan girdi sayısıdır. Her koşulda kalan girdiler de puanlamaya dahildir.

| Koşul | Değişen | BERTurk | ELECTRA | TurkishBERTweet | Karakter SVM | Llama 3.1 8B | DeepSeek R1 8B | BİLGE 9B GGUF | GPT-OSS 20B | Jev 1.13 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ASCII %5 | 87 | 92,00 | 92,31 | 88,20 | 84,96 | 84,42 | 84,46 | 82,58 | 79,86 | 83,06 |
| ASCII %10 | 162 | 92,11 | 92,54 | 87,87 | 83,96 | 84,09 | 83,45 | 81,91 | 79,66 | 83,80 |
| ASCII %20 | 251 | 91,10 | 92,76 | 87,33 | 82,65 | 83,00 | 80,44 | 81,89 | 80,67 | 84,14 |
| Silme %5 | 151 | 91,22 | 91,41 | 87,65 | 83,94 | 84,05 | 83,13 | 82,30 | 80,52 | 82,41 |
| Silme %10 | 241 | 91,45 | 91,09 | 86,43 | 83,60 | 83,01 | 80,79 | 81,94 | 79,40 | 82,77 |
| Silme %20 | 288 | 90,67 | 90,99 | 85,31 | 82,23 | 81,58 | 77,11 | 82,29 | 79,42 | 83,06 |
| Ekleme %5 | 146 | 91,44 | 91,76 | 88,20 | 83,96 | 84,01 | 83,40 | 82,25 | 80,10 | 83,00 |
| Ekleme %10 | 238 | 91,10 | 91,19 | 87,09 | 83,63 | 81,93 | 81,39 | 82,20 | 81,12 | 81,44 |
| Ekleme %20 | 287 | 89,98 | 90,87 | 86,88 | 81,95 | 80,35 | 78,05 | 82,83 | 81,85 | 81,05 |
| Tekrar %5 | 165 | 91,55 | 92,09 | 88,09 | 83,94 | 83,71 | 83,47 | 82,93 | 79,80 | 81,51 |
| Tekrar %10 | 252 | 91,56 | 91,21 | 88,08 | 83,94 | 83,02 | 82,14 | 83,21 | 80,81 | 81,59 |
| Tekrar %20 | 295 | 90,65 | 90,97 | 87,53 | 83,62 | 81,26 | 81,14 | 82,89 | 79,60 | 82,35 |

## Yalnızca değişen metinler

3.600 gürültü koşulu satırının 2.563 tanesinde metin değişti. Her koşulda yalnızca değişen metinler seçildi ve aynı kaynakların özgün puanlarıyla eşleştirildi. Aşağıdaki sütunlar 12 koşula eşit ağırlık verir. Alt kümeler koşullara göre değiştiğinden bu tablo betimseldir.

| Sistem | Eşleşen özgün | Değişmiş | Kayıp (puan) | Etiket değişimi (%) |
|---|---:|---:|---:|---:|
| BERTurk | 92,29 | 91,32 | +0,97 | 3,91 |
| ELECTRA | 92,74 | 91,64 | +1,10 | 2,88 |
| TurkishBERTweet | 88,17 | 86,51 | +1,66 | 4,60 |
| Karakter SVM | 85,33 | 83,46 | +1,87 | 2,65 |
| Llama 3.1 8B | 86,06 | 82,56 | +3,49 | 7,14 |
| DeepSeek R1 8B | 84,12 | 79,65 | +4,47 | 7,47 |
| BİLGE 9B GGUF | 84,10 | 82,21 | +1,89 | 4,71 |
| GPT-OSS 20B | 79,96 | 80,60 | −0,64 | 7,68 |
| Jev 1.13 | 81,60 | 81,53 | +0,07 | 3,68 |

## Yanıt denetimi

3.900 koşul satırı 2.280 farklı metin içeriyor. Tekrarlanan metinler aynı yanıtı kullanıyor. Son sütun, yerel sunucunun uzunluk sınırı nedeniyle durduğunu bildirdiği yanıtları sayıyor.

| Dil modeli | Benzersiz yanıt | Geçersiz yanıt | En uzun girdi (token) | En uzun çıktı (token) | Sınırda duran |
|---|---:|---:|---:|---:|---:|
| BİLGE 9B GGUF | 2280 | 0 | 186 | 8 | 0 |
| Llama 3.1 8B | 2280 | 0 | 295 | 10 | 0 |
| DeepSeek R1 8B | 2280 | 0 | 315 | 10 | 0 |
| GPT-OSS 20B | 2280 | 0 | 359 | 183 | 0 |
| Jev 1.13 | 2280 | 0 | 641 | 39 | — |

Bulgular dengeli 300 grupluk alt örneklemle sınırlıdır. Ön eğitim, görev için ince ayar, ağırlık sıkıştırması ve çıktı arayüzleri sistemden sisteme değişir. Bu karşılaştırma, mimari ya da model boyutunun tek başına etkisini ölçmez.
