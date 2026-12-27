# Toplu sonuçlar

Bu dizinde 35 CSV dosyası var. Bir satır bir model, karşılaştırma veya alt örneklem için toplu istatistikleri verir. Bazı karşılaştırmalar, yeniden hesaplamayı kontrol etmek için iki farklı dosyada yer alır.

| Konum | İçerik |
|---|---|
| [phase5](phase5/) | 16 temel sonuç tablosu ve kaynak dosyalarıyla örneklem akışının sonradan denetlendiği [lineage.json](phase5/lineage.json) |
| [revision](revision/) | 19 ek sonuç tablosu ve [ekleme ile tekrar çakışması denetimi](revision/insertions.json) |
| [Protokol](../../protocol/phase2_v1.json) | Örnekleme, eğitim ve önceden belirlenen karşılaştırmalar |
| [Analiz kodu](../../phase5/) ve [ek analizler](../../revision/) | Gruplu yeniden örnekleme, karar geçişleri ve duyarlılık kontrolleri |

## Sayıları okuma

- Makro-F1, doğruluk, oran ve fark sütunları kesir cinsindendir. Puan veya yüzde için 100 ile çarpılır. p değerleri, kappa ve sayımlar aynı kalır. Boş alanlar hesaplanmayan değerlerdir.
- A özgün eğitimi, B eşit olasılıklı artırmayı, C dedektör sıklıklarıyla ağırlıklandırmayı, E ise Türkçe harfleri ASCII'ye dönüştürmeden yapılan ağırlıklandırmayı gösterir. D ve Guard, A modeline uygulanan iki girdi düzeltme yöntemidir.
- [Ana karşılaştırmalar](phase5/contrasts.csv) içindeki birincil test BERTurk, external, C−B satırıdır. Ham p değeri bu teste aittir. Aynı satırın düzeltilmiş değeri, ikincil karşılaştırmalar ailesi içindeki sonucudur. [Ek 16 karşılaştırma](revision/posthoc.csv) ayrı ve keşifseldir. Bu aile için p_holm sütunu kullanılır.
- [Sınıf sayıları korunan analiz](revision/stratified.csv), [değişen girdiler](revision/exposure.csv), [karar geçişleri](revision/decisions.csv) ve [beş yazımda ortak doğruluk](revision/joint_pairs.csv) farklı ölçümler sunar. Aralıklar eğitilmiş modeller sabit tutularak metin grupları üzerinden hesaplandı.
- [Değerlendirme akışı](revision/review_flow.csv) 120 rastgele ana çift ile 55 tanısal çifti ayrı tutar. Bunların 93 ve 43'ü katı uzlaşı koşullarını geçti. [Aynı yorumlarda karşılaştırmalar](revision/reviewed.csv) ile [değerlendirici bazında toplu duyarlılık sonuçları](revision/reader_sensitivity.csv) farklı seçim kuralları kullanır. Her iki örneklem de yazım taramasından geçtiği için doğal hata sıklığı bu verilerden tahmin edilemez.

## Ek kontrol

[Ortak doğruluk karşılaştırmalarında](revision/joint_pairs.csv) C−B satırları, aynı 1.447 metnin beş yazımının tümünde doğru sınıflandırılmasını ölçer. BERTurk için üç koşuda toplam 94 metin ve tohum eşleşmesinde başarı kazanıldı, 99'unda kaybedildi. Fark −0,12 yüzde puanı, 818 grup üzerinden 10.000 eşleştirilmiş bootstrap tekrarıyla hesaplanan %95 aralık [−0,84, +0,58]. Üç tohumdaki aynı metinler birlikte örneklendi. Bu keşifsel karşılaştırma 16 ek testin düzeltme ailesini değiştirmez.

## Kamu sürümü ve sabit modeller

[Örneklem planı](revision/public_plan.json) ve [seçim kaydı](revision/public_selection.json) keşifsel takip deneyine aittir. Bunlar önceden tanımlanan 765 yorumluk H1 testini değiştirmez. 2.400 yorum yazım eşleşmesi koşulu aranmadan, her kaynak sınıfında 400 virgüllü ve 400 virgülsüz yorum olacak şekilde seçildi. Ayrı 720 yorumluk örneklemde yazım eşleşmesi de dengelendi. TRSAv1 kaynak etiketleri kullanıldı. Bu iki örneklem için yeni insan etiketi bulunmuyor.

- [BERTurk skorları](revision/public_scores.csv) ve [eşleştirilmiş farklar](revision/public_contrasts.csv) ham yorumlara aittir. Ana örneklemde C−B farkı −0,09 makro-F1 puanı, %95 aralık [−0,64, +0,47]. Virgül alt grupları gözlemseldir. Aralıklar çoklu karşılaştırma düzeltmesi içermez.
- [Eşleşen karakterlerde işlem analizi](revision/matched_operations.csv) özgün 1.447 metindeki kontrollü dört bozulmayı ayrı ayrı verir. İkinci hesapta, çözümleyicinin tanıdığı değişmiş sözcükler dışarıda bırakılır. Bu kontrol anlamın korunduğunu kanıtlamaz.
- [Önceki insan denetiminde sınıf sonuçları](revision/reader_classes.csv) eski 93 ve 113 yorumluk kümelere aittir. [Doğrulama sayımları](revision/evidence.json) ayrıca 180 çiftlik tek okuyuculu denetimi, karakter sayılarını, eğitim tohumu duyarlılığını ve tokenizer karşılaştırmasını içerir.

### Hesaplama sırası

Yerel veri, dondurulmuş kontrol noktaları, önceki tahminler ve morfoloji ortamı bulunan özgün proje düzeninde önce aşağıdaki modüller çalıştırılır. Kamu dosyasının adı tmp/TRSAv1-public.csv olmalı. MORPH_PACKAGES kullanılıyorsa çözümleyicinin kurulu olduğu site-packages dizinini göstermeli. public_panel seçimi boş bir çıktı dizininde kaydeder. Bu adımlar ağ bağlantısı veya ek eğitim gerektirmez.

~~~sh
python -m revision.reduce
python results/revision/counts/replay.py
python -m revision.public_panel "<yerel korpus dizini>"
python -m revision.public_score
python -m revision.evidence
python -m revision.extra_replay
python -m revision.verify_public "<yerel korpus dizini>"
~~~

Grup sayımları sağlandığında replay.py, [ortak başarı tablosundaki](revision/joint_pairs.csv) BERTurk C−B satırını yeniden üretir. Kaynak dosyalar olmadan da aşağıdaki komutla özet tablolar biçimlendirilebilir.

## Yalnızca toplu verilerle tablo üretimi

Proje kökünde Python 3.12 ile aşağıdaki komut 17 sayısal tablo gövdesini geçici çıktı dizinine yazar. Bu işlem ağ, GPU veya ek Python paketi gerektirmez.

```sh
python -c "from pathlib import Path; from revision.tables import render; d=Path('docs/aggregates'); out=Path('tmp/public-tables'); out.mkdir(parents=True,exist_ok=True); render(d/'phase5',d/'revision',out)"
```

Bu komut kayıtlı tahminleri ve güven aralıklarını biçimlendirir. Yeniden örnekleme için gereken grup düzeyindeki sayımlar, tekil tahminler, ham metinler ve doldurulmuş formlar herkese açık dosyalara dahil edilmedi. İstatistiksel yöntem ve veri bağımlılıkları [hesaplama notlarında](../besinci_asama_kontrol.md) açıklanıyor.
