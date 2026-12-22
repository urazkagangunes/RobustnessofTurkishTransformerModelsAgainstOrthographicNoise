# Dış pilotta iki bağımsız değerlendiricinin sonuçları

**22 Aralık 2026** · [İki sayfalık PDF](../output/pdf/dis_denetim_sonuclari.pdf) · [Protokol ve yeniden hesaplama](alti_deney.md#yerel-çalıştırma)

İki kişi 600 metin sürümünün 492’sinde aynı kararı verdi. Görüş ayrılığının büyük kısmı bir yorumun nötr sayılıp sayılmayacağıyla ilgiliydi. Yazım düzeltmesine özgü bir model avantajı bu örneklemde gösterilemedi.

## Hangi kararlar karşılaştırıldı?

TRSAv1_fixed dış pilotunda kaynak etiketi başına 100 yorum var. Her yorumun ham hali ile otomatik düzeltme adayı değerlendirildi. 300 çiftin 282’sinde yalnızca Türkçe karakterler geri getirildi. İncelenen özellik baskın duyguydu. Bir duygunun iki sürümde de aynı algılanması yazım düzeltmesinin doğru olduğunu tek başına göstermez.

Yazar A formunu, ikinci bir kişi B formunu doldurdu. Yazarın beyanına göre ikinci kişi boş formla başladı ve A’nın yanıtlarını görmedi. Her form aynı çiftin iki sürümünü farklı oturumlara yerleştirdi. Metinler tek tek ve kişiye göre karıştırılmış sırayla gösterildi. Formlar kaynak etiketlerini, model kararlarını, sürümü ve eş metni göstermedi. Oturumlar arasındaki süre ölçülmedi. Etkileşimli formda baskın duygu yoksa nötr, karar vermek için bağlam yetmiyorsa belirsiz seçilmesi istendi.

İki formun kimlikleri, madde kümeleri ve yanıt değerleri kontrol edildi. Her dosya 600 geçerli karar içeriyordu. Bu çalışma FSMTSAD doğrulamasındaki 180 çiftlik tek kişilik denetimden ayrıdır. Hiçbir insan kararı eğitim etiketlerini değiştirmedi. Nihai FSMTSAD testi puanlanmadı.

## Sürüm düzeyinde uyum

Satırlar A’nın, sütunlar B’nin yanıtlarıdır. İki sürüm birlikte sayıldı.

| A / B | Olumsuz | Nötr | Olumlu | Belirsiz | Toplam |
|---|---:|---:|---:|---:|---:|
| Olumsuz | 229 | 2 | 0 | 0 | 231 |
| Nötr | 49 | 25 | 28 | 19 | 121 |
| Olumlu | 8 | 1 | 238 | 1 | 248 |
| Belirsiz | 0 | 0 | 0 | 0 | 0 |
| Toplam | 286 | 28 | 266 | 20 | 600 |

- Ham sürümlerde 243/300 (%81), otomatik düzeltilenlerde 249/300 (%83) karar aynıydı. Toplam uyum **%82**, %95 güven aralığı %78 ile %86 arasındaydı.
- Ağırlıksız **Cohen κ = 0,711** ve %95 güven aralığı [0,654, 0,768]. Belirsiz, uyum hesabında dördüncü kategori olarak kaldı. Güven aralıkları 300 yorumun 10.000 kez yerine koyarak yeniden örneklenmesiyle hesaplandı. İki sürüm ve iki kişinin kararları her çekilişte birlikte tutuldu.
- 108 farklı kararın 99’unda taraflardan biri nötr dedi. Karşıt kutupların seçildiği 8 sürüm vardı. Uyum tek başına bir kişinin doğruluğunu ölçmez.

## Yorum düzeyinde seçim

| Birbirini dışlayan koşullar, uygulama sırasında | Yorum | Pay |
|---|---:|---:|
| Dört karardan en az birinde belirsiz seçildi | 10 | %3,3 |
| Kalanlarda en az bir sürümde iki kişi farklı karar verdi | 56 | %18,7 |
| İki kişi her sürümde uzlaştı ve sürümler arasında etiket değişti | 0 | %0 |
| Dört kararda aynı kesin duygu seçildi | 234 | %78 |

A, 28 yorumda ham ve düzeltilmiş metne farklı etiket verdi. Bu 28 yorumun 27’sinde sürümlerden biri nötr etiketlendi. B, 290 çiftte aynı kesin etiketi, 10 çiftte iki kez belirsiz seçti. İki kişinin birlikte saptadığı etiket değişimi bulunmaması, 300 düzeltmenin tamamının duyguyu koruduğunu göstermez.

### Tam uzlaşı sağlanan 234 yorum

| Kaynak / iki kişinin ortak kararı | Olumsuz | Nötr | Olumlu | Toplam |
|---|---:|---:|---:|---:|
| Olumsuz | 79 | 1 | 4 | 84 |
| Nötr | 30 | 10 | 21 | 61 |
| Olumlu | 0 | 0 | 89 | 89 |
| Toplam | 109 | 11 | 114 | 234 |

178/234 (%76,1) ortak karar kaynak etiketiyle örtüştü. Buradaki 56 farklı etiket, iki kişinin anlaşamadığı ve alt kümenin dışında kalan 56 yorumdan ayrı bir gruptur. Kaynakta nötr olan 61 yorumun 51’ine iki kişi de olumlu veya olumsuz dedi. Kaynak etiketlerini hatalı kabul edip değiştirmedik.

## Aynı yorumlarda iki farklı referansla model puanları

21 Aralık’ta kaydedilen 60 tahmin dosyası, veri manifesti ve dosya özetleriyle karşılaştırıldı. Yorumlar, tahminler ve tohumlar aynı tutularak yalnızca referans etiketi değiştirildi. İlk üç sonuç sütunu macro-F1, son ikisi insan etiketlerine göre ham metinde doğruluk ve nötr sınıfı F1 değeridir. Tüm puanlar 0-100 ölçeğinde 42, 43 ve 44 tohumlarının ortalamasıdır. Buradaki harfler [deney kollarını](alti_deney.md#bir-bakışta-deneyler) gösterir.

| Model ve kol | Ham, kaynak | Ham, uzlaşı | Düzeltilmiş, uzlaşı | Doğruluk | Nötr F1 |
|---|---:|---:|---:|---:|---:|
| BERTurk A | 74,70 | 65,94 | 65,96 | 76,07 | 29,47 |
| BERTurk B | 74,94 | 63,91 | 64,64 | 73,50 | 26,99 |
| BERTurk C | 75,05 | 63,59 | 64,45 | 73,22 | 26,85 |
| BERTurk D | 73,56 | 65,03 | 66,31 | 74,79 | 27,97 |
| BERTurk E | 74,09 | 63,36 | 64,89 | 72,65 | 26,41 |
| BERTurk guard | 73,31 | 64,54 | 65,33 | 74,22 | 27,73 |
| BERTurk G | 74,10 | 65,18 | 65,77 | 75,07 | 28,58 |
| ELECTRA A | 74,04 | 67,61 | 66,96 | 78,92 | 30,16 |
| ELECTRA B | 73,93 | 70,19 | 69,86 | 81,77 | 34,00 |
| ELECTRA C | 74,32 | 67,29 | 68,09 | 78,63 | 29,60 |
| ELECTRA D | 74,06 | 67,22 | 67,18 | 78,06 | 29,61 |
| ELECTRA E | 74,21 | 67,06 | 67,86 | 77,78 | 30,04 |
| ELECTRA guard | 73,64 | 66,86 | 66,57 | 77,64 | 29,21 |
| ELECTRA G | 74,30 | 66,99 | 66,74 | 78,06 | 29,14 |
| Karakter SVM A | 63,04 | 59,73 | 59,94 | 67,95 | 27,85 |
| Karakter SVM B | 62,61 | 59,60 | 60,24 | 67,81 | 27,62 |
| Karakter SVM C | 62,32 | 58,81 | 59,72 | 66,81 | 26,94 |
| Karakter SVM D | 63,95 | 62,49 | 60,69 | 71,37 | 29,33 |
| Karakter SVM E | 62,55 | 59,82 | 60,16 | 68,09 | 27,97 |
| Karakter SVM guard | 63,12 | 61,76 | 59,95 | 70,51 | 28,95 |

### Sıklığa göre hata seçimi ek yarar sağladı mı?

B, dört hata türünü eşit olasılıkla seçer. C, ayrı bir derlemden tahmin edilen tür sıklıklarını kullanır. Her hücrede C eksi B macro-F1 farkı ve %95 güven aralığı puan cinsindendir. Son sütunda ham sürümdeki farktan düzeltilmiş sürümdeki fark çıkarılır. Pozitif değer C’nin düzeltme adayına göre daha az kaybettiğini gösterir.

| Model | 300 kaynak, ham | 234 kaynak, ham | 234 uzlaşı, ham | 234 uzlaşı, ham fark eksi düzeltilmiş fark |
|---|---:|---:|---:|---:|
| BERTurk | -0,37 [-2,14 ile +1,35] | +0,11 [-2,02 ile +2,19] | -0,33 [-1,93 ile +1,18] | -0,13 [-1,47 ile +1,22] |
| ELECTRA | -0,07 [-2,01 ile +1,83] | +0,39 [-2,01 ile +2,85] | -2,90 [-4,91 ile -0,99] | -1,12 [-2,54 ile +0,23] |
| Karakter SVM | -0,57 [-1,52 ile +0,33] | -0,29 [-1,18 ile +0,71] | -0,79 [-1,59 ile -0,13] | -0,27 [-1,55 ile +1,09] |

Öncelikli karşılaştırma, 300 ham yorumda kaynak etiketleriyle BERTurk C eksi B farkıdır. Bu sonuç C’nin ek yararını göstermedi. İnsan etiketleriyle ham ELECTRA ve karakter SVM puanlarında B önde. Ancak düzeltilmiş sürümlerdeki fark hesaba katıldığında üç modelin de aralığı sıfırı kapsıyor. Yöntemlerin eşdeğerliği gösterilmiş sayılmaz.

Uzlaşı koşulu hangi yorumların değerlendirildiğini ve duygu dağılımını etkiledi. 11 nötr yorumun macro-F1 üzerindeki toplam ağırlığı, 114 olumlu yorumunkiyle aynı. Sonuçlar bu nedenle tekil nötr kararlara duyarlı. 10.000 eşleştirilmiş grup bootstrap çekilişinde ortak tohumlar sabit tutuldu. Aralıklar değerlendiricilerin veya eğitim tohumlarının değişmesinden doğabilecek tüm belirsizliği içermez. Çoklu karşılaştırmalar için düzeltme yapılmadı.

## Kayıt ve sonraki adım

Yerel `outputs/dis-denetim-v1/double/` dizininde `agreement.json`, `review_profile.json` ve `decisions.jsonl` uyum ölçülerini ve çift kararlarını saklar. `consensus_scores.csv` ve `consensus_contrasts.csv` insan etiketli sonuçları, `matched_scores.csv` ve `matched_contrasts.csv` aynı yorumlardaki iki referansın sonuçlarını içerir. Makine tarafından okunan puanların ölçeği 0-1’dir. Metinler ve kişi bazındaki yanıtlar yerel kalır.

Bu denetim tamamlandı. Mevcut yanıtları uzlaştırma amacıyla değiştirmeye gerek yok. Yeni bir dış doğrulama yapılacaksa nötr ve belirsiz ayrımı ayrı bir alıştırma setinde örneklendirilmeli. Örnekleme ve anlaşmazlık kuralları yeni değerlendirmeden önce sabitlenmeli. Bu pilotta geliştirilen bir yöntemin doğrulayıcı ölçümü için yeni bir dış örneklem gerekir.
