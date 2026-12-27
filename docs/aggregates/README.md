# Toplu sonuçlar

Bu dizinde 31 CSV dosyası var. Bir satır bir model, karşılaştırma veya alt örneklem için toplu istatistikleri verir. Bazı karşılaştırmalar, yeniden hesaplamayı kontrol etmek için iki farklı dosyada yer alır.

| Konum | İçerik |
|---|---|
| [phase5](phase5/) | 16 temel sonuç tablosu ve kaynak dosyalarıyla örneklem akışının sonradan denetlendiği [lineage.json](phase5/lineage.json) |
| [revision](revision/) | 15 ek sonuç tablosu ve [ekleme ile tekrar çakışması denetimi](revision/insertions.json) |
| [Protokol](../../protocol/phase2_v1.json) | Örnekleme, eğitim ve önceden belirlenen karşılaştırmalar |
| [Analiz kodu](../../phase5/) ve [ek analizler](../../revision/) | Gruplu yeniden örnekleme, karar geçişleri ve duyarlılık kontrolleri |

## Sayıları okuma

- Makro-F1, doğruluk, oran ve fark sütunları kesir cinsindendir. Puan veya yüzde için 100 ile çarpılır. p değerleri, kappa ve sayımlar aynı kalır. Boş alanlar hesaplanmayan değerlerdir.
- A özgün eğitimi, B eşit olasılıklı artırmayı, C dedektör sıklıklarıyla ağırlıklandırmayı, E ise Türkçe harfleri ASCII'ye dönüştürmeden yapılan ağırlıklandırmayı gösterir. D ve Guard, A modeline uygulanan iki girdi düzeltme yöntemidir.
- [Ana karşılaştırmalar](phase5/contrasts.csv) içindeki birincil test BERTurk, external, C−B satırıdır. Ham p değeri bu teste aittir. Aynı satırın düzeltilmiş değeri, ikincil karşılaştırmalar ailesi içindeki sonucudur. [Ek 16 karşılaştırma](revision/posthoc.csv) ayrı ve keşifseldir. Bu aile için p_holm sütunu kullanılır.
- [Sınıf sayıları korunan analiz](revision/stratified.csv), [değişen girdiler](revision/exposure.csv), [karar geçişleri](revision/decisions.csv) ve [beş yazımda ortak doğruluk](revision/joint_pairs.csv) farklı ölçümler sunar. Aralıklar eğitilmiş modeller sabit tutularak metin grupları üzerinden hesaplandı.
- [Değerlendirme akışı](revision/review_flow.csv) 120 rastgele ana çift ile 55 tanısal çifti ayrı tutar. Bunların 93 ve 43'ü katı uzlaşı koşullarını geçti. [Aynı yorumlarda karşılaştırmalar](revision/reviewed.csv) ile [değerlendirici bazında toplu duyarlılık sonuçları](revision/reader_sensitivity.csv) farklı seçim kuralları kullanır. Her iki örneklem de yazım taramasından geçtiği için doğal hata sıklığı bu verilerden tahmin edilemez.

## Yalnızca toplu verilerle tablo üretimi

Proje kökünde Python 3.12 ile aşağıdaki komut 10 sayısal tablo gövdesini geçici çıktı dizinine yazar. Bu işlem ağ, GPU veya ek Python paketi gerektirmez.

```sh
python -c "from pathlib import Path; from revision.tables import render; d=Path('docs/aggregates'); out=Path('tmp/public-tables'); out.mkdir(parents=True,exist_ok=True); render(d/'phase5',d/'revision',out)"
```

Bu komut kayıtlı tahminleri ve güven aralıklarını biçimlendirir. Yeniden örnekleme için gereken grup düzeyindeki sayımlar, tekil tahminler, ham metinler ve doldurulmuş formlar herkese açık dosyalara dahil edilmedi. İstatistiksel yöntem ve veri bağımlılıkları [hesaplama notlarında](../besinci_asama_kontrol.md) açıklanıyor.
