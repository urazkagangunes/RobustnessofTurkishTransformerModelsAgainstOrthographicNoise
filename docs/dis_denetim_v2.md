# İkinci dış denetim · 23 Aralık 2026

İki kişi 175 yorum çiftini birbirinin yanıtlarını görmeden değerlendirdi. Araştırmacı bağımsız çalışıldığını teyit etti. Her form 350 tekil duygu kararı, 175 yazım uygunluğu ve 175 anlam koruma kararı içeriyor. İki kişinin toplam 1.400 kararı var. Kaynak etiketleriyle hesaplanan ana sonuç 765 yorumun tümüne dayanıyor. Bu denetim [protokolde](ikinci_asama.md) tanımlanan ikincil analizdir.

## Duygu kararları

| Ölçüm | Ana kümeden rastgele | Nadir hata grubu | Toplam |
|---|---:|---:|---:|
| Yorum çifti | 120 | 55 | 175 |
| Tek tek değerlendirilen sürüm | 240 | 110 | 350 |
| Aynı duygu kararı | 196 | 93 | 289 |
| Uyum | %81,67 | %84,55 | %82,57 |
| Ağırlıksız Cohen κ | 0,717 | 0,731 | 0,725 |
| İki kişinin iki sürümde aynı kesin etiketi verdiği çift | 93 | 44 | 137 |
| Belirsiz karar içeren çift | 7 | 2 | 9 |
| Kalan görüş ayrılıkları | 20 | 9 | 29 |
| İki kişinin duygu değişiminde uzlaştığı çift | 0 | 0 | 0 |
| Tüm kabul ölçütlerini geçen çift | **93** | **43** | **136** |

Uyum hesabında belirsiz dördüncü kategori olarak sayıldı. İki sürümün aynı yoruma ait olması nedeniyle 350 sürüm bağımsız 350 yorum olarak yorumlanmamalıdır. Nadir grup belirli hata türleri için özellikle seçildi. Toplam oranlar, bu iki grubun birlikte değerlendirilmesini betimler.

## Düzeltmenin uygunluğu ve anlam

Ana kümeden gelen 120 çiftte iki kişi iki soruya da her seferinde evet dedi. Her iki soru için ham uyum %100. Herkes aynı seçeneği verdiği için beklenen uyum da 1 ve κ tanımsız. Bu örneklem, olumsuz karar gerektiren durumlarda uyumu ölçmeye yetmiyor.

Nadir hata grubunda düzeltmenin uygunluğu için 53/55 (%96,36), anlam korunumu için 54/55 (%98,18) yanıt eşleşti. Her iki soruda da A bütün çiftlere evet dedi. B uygunlukta iki, anlamda bir hayır yanıtı verdi. Bir değerlendiricinin yanıtı sabit kaldığından gözlenen uyum beklenen uyuma eşit ve iki κ da sıfır. Duygusu korunduğu düşünülen 44 çiftin biri kalite koşulunu geçemedi.

## Referans etiketi değiştiğinde

Aynı 93 ana yorumun ham sürümlerinde 64 insan uzlaşısı kaynak etiketiyle eşleşti. Farklı olan 29 etiketin 24'ü, kaynakta nötr olup insanların olumlu veya olumsuz bulduğu yorumlara ait.

| Kaynak etiketi | İnsan olumsuz | İnsan nötr | İnsan olumlu | Toplam |
|---|---:|---:|---:|---:|
| Olumsuz | 32 | 2 | 3 | 37 |
| Nötr | 15 | 5 | 9 | 29 |
| Olumlu | 0 | 0 | 27 | 27 |
| Toplam | 47 | 7 | 39 | 93 |

Aşağıdaki macro-F1 değerleri 100 üzerinden üç sabit tohumun ortalamasıdır. Her hücre aynı 93 yorumu içerir. Aynı tahminlerin farklı etiketlerle puanlanması, etiket kaynağına duyarlılığı gösterir. Alt küme uzlaşma koşuluna bağlı olduğundan seçilim etkisi taşır.

| Model | A kaynak | A insan | B kaynak | B insan | C kaynak | C insan |
|---|---:|---:|---:|---:|---:|---:|
| BERTurk | 68,88 | 66,28 | 69,90 | 66,96 | 69,09 | 66,52 |
| ELECTRA | 69,37 | 69,89 | 68,48 | 69,44 | 69,54 | 69,79 |
| TurkishBERTweet | 71,08 | 65,93 | 70,32 | 63,65 | 69,28 | 59,14 |
| Karakter SVM | 62,45 | 55,83 | 61,32 | 55,45 | 61,43 | 54,42 |

BERTurk için C − B, aynı 93 yorumda kaynak etiketleriyle −0,81, insan etiketleriyle −0,44 puandır. Hesapta yuvarlanmamış değerler kullanıldı. Nötr sınıfında yedi insan etiketi kaldığı için tek bir karar bile bu sınıfın ölçümünü belirgin biçimde etkileyebilir. Ana karşılaştırmanın örneklemi veya etiketleri değiştirilmedi.

Kabul edilen 43 nadir çiftin 14'ü harf silme, 11'i ekleme ve 18'i tekrar adayıdır. İnsanlar 15 olumsuz ve 28 olumlu yorumda uzlaştı. Nötr sınıfı kalmadığından bu grup için üç sınıflı insan referanslı macro-F1 raporlanmadı. Doğruluk ve örnek sayıları [ayrıntılı tabloda](../results/phase3/evaluation/external/review.csv) bulunuyor.

## Kayıt bütünlüğü

İki JSON dosyasındaki form sürümü, değerlendirici anahtarı, kilit durumu, maddeler ve tamlık kontrol edildi. Teslim edilen B sayfasına tamamlanmış yanıt özeti eklenmişti. Gömülü soru paketi özgün paketle, duygu ve kalite kararları teslim edilen B JSON'uyla eşleşti. Asıl dosyalar yerinde korundu. Çalışma dizininde her iki boş form özgün koddan yeniden üretildi ve kayıtlı SHA-256 özetleriyle doğrulandı.

Bağımsızlık teyidi alınmadan önce kaynak etiketli sonuçlar ayrı kaydedildi. Teyit sonrasında aynı tahminlerden insan referanslı ek tablo üretildi. Kaynak etiketli dört tablonun dosya özetleri değişmedi. İkinci bir eşleştirme yöntemiyle 270 sonuç satırının tamamı karşılaştırıldı. [Denetim özeti](../outputs/dis-denetim-v2/double/summary.json) · [Doğrulama kaydı](../results/phase3/verified_review.json)
