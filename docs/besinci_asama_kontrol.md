# 5. aşama · Hesaplama ve denetim

[Ana rapor](besinci_asama.md) · [İstatistik ekleri](besinci_asama_tablolari.md) · [Ayrıntılı deney planı](ikinci_asama.md)

## Kapsam ve kaynaklar

Bu işlem eğitim, yeni tahmin, dış hizmet çağrısı veya test üzerinde yöntem seçimi yapmaz. 22 Aralık 2026 tarihli yerel planı, iki bağımsız formu ve arşivlenmiş çıktıları kullanır. Ham yorumlar ve tahmin satırları dağıtım paketine girmez. Aşağıdaki dosya adları proje köküne göredir.

| Kaynak | Denetim |
|---|---|
| `protocol/phase2_v1.json` ve `protocol/phase2_lock.json` | Plan, model kolları, tohumlar, örnekleme ve kod özetleri |
| `results/phase3/coverage.json` | Eğitim, doğrulama ve test arasında grup ve satır ayrıklığı, dış örneklem ve ortak seçim |
| `results/phase3/verified_test.json` ve `verified_external.json` | İki panelde 81'er tahmin dosyasının içerik özetleri, 27 model ve kol birleşimi, üç eşleşmiş tohum |
| `results/phase3/verified_review.json` | İki bağımsız formun ve uzlaşı kararlarının özetleri, 270 satırlık duyarlılık hesabı |
| `results/phase4/full/verified.json` | Dokuz sistemin ortak girdileri, 17 dosyadaki 66.300 tahmin ve sekiz eşleştirilmiş sınama |
| `results/phase5/verified.json` | Kullanılan giriş, hesap kodu ve 16 toplu tablonun SHA-256 özetleri ile satır sayıları |

Ortak örneklemde denetimli modellerin 12 tahmin dosyası, testin A kolundan seçilmiş satırların izdüşümüdür. 66.300 satır, 66.300 bağımsız gözlem sayılmaz. Beş dil modelinin her biri için metin başına tek çıktı kullanılır.

## İstatistiksel kararlar

1. Her koşul ve eğitim tohumu için üç sınıfın ayrı F1 değerleri hesaplanır. Bir sınıfın F1 değeri, doğru pozitif sayısının iki katının gerçek ve tahmin edilen sınıf sayılarının toplamına bölünmesidir. Payda sıfırsa ana hesapta sınıf puanı sıfır alınır. Sınıf ortalaması macro-F1'dır. Koşullar ve ardından tohumlar eşit ağırlık alır. Farklar yuvarlamadan önce hesaplanır.
2. Karşılaştırılan iki kolun aynı metinleri, sürümleri ve tohumları birlikte taşınır. Yerine koyarak 10.000 grup örneklemesiyle tekil %95 yüzdelik aralıkları hesaplanır. Grup büyüklükleri korunur. Bootstrap tohumu 20261222'dir. Standart sapma sütunları eğitim tohumları arasındaki örnek standart sapmasıdır. Bootstrap standart hatası ayrı tutulur.
3. Sıfır hipotezi altında grup içindeki sistem çıktılarının yer değiştirebilirliği varsayılır. Her grup için tek bir seçim bütün koşul ve tohumlarda iki kolun çıktılarını birlikte değiştirir. İki yönlü p, gözlenen mutlak fark kadar veya daha uç sonuç sayısına bir eklenerek 10.001'e bölünür. 10.000 değiş tokuş için tohum 20261223'tür.
4. Dış BERTurk C − B tek birincil sınamadır. Karar iki yönlü ham p ve farkın işaretiyle alınır. İkincil raporda aynı satır kendi ailesinde de tutulur. Test ve dış veri için model başına birer Holm ailesi vardır. Her panelde üç kodlayıcıda altışar, SVM'de beş olmak üzere 23 fark bulunur. Ortak dokuz sistem için BERTurk'a karşı sekiz fark ayrı bir keşifsel ailedir.
5. Ek dört dış karşılaştırmada düzeltilmiş sürümlerdeki C − B farkı ham sürümlerden çıkarılır. Bunların ham p değerleri ayrı sunulur. 46 + 4 + 8 eşleştirilmiş sınamanın nokta tahminleri, aralıkları, standart hataları ve ham p değerleri özgün hesapla mutlak 10⁻¹¹ toleransında karşılaştırılır. Uygulanan Holm düzeltmeleri ayrıca kontrol edilir.
6. İki sürüm ve tüm değerlendirici kararları aynı yorumla birlikte örneklenir. Birleşik uyumda 120 ana ve 55 tanı çifti ayrı örneklenerek bu sayılar korunur. Belirsiz yanıt Cohen κ hesabında dördüncü kategoridir. Duygu ve kalite ölçütlerini birlikte geçen çiftler duyarlılık hesabına girer. Aynı çekilişte kaynak ve insan referansı kullanılır. İnsan etiketlerinde bir sınıf tamamen yoksa o kümede insan referanslı üç sınıflı macro-F1 yayımlanmaz.
7. Farklı koşullarda değişen metinler için ana 899 grup çekilişi korunur. Her çekilişin puanı yalnızca ilgili koşulda gerçekten değişen satırlardan hesaplanır. İki tarafın alt kümesi aynıdır. Tahminin değişip değişmemesi seçim ölçütü değildir. Alt grup oranlarında her çekilişte pay ve payda yeniden hesaplanır. En az bir çekilişte alt grup boş kaldığında aralık hücreleri boş bırakılır.

**Yorum sınırı.** H1 ve H2 ile model içi karşılaştırma aileleri yerel test öncesi planda tanımlandı. İnsan referansı, ortak sistemler, aynı konuma müdahale, biçimbilim ve düzeltme incelemeleri keşifseldir. Tek grup çıkarma, sınıf farklarının aralıkları, doğru ve yanlış geçişler, model içi kayıp aralıkları ve gürültülü farktan özgün farkın çıkarılması bu aşamada eklenen betimsel incelemelerdir. Ek aralıklar çoklu sınamada yeni karar üretmez. Doğrulayıcı eşdeğerlik testi veya testten sonra güç testi yapılmadı.

## Veri sözlüğü

CSV dosyaları UTF-8 kodlu ve virgülle ayrılmıştır. Oran ve F1 değerleri 0–1 ölçeğindedir. Puan farkı için 100 ile çarpılır. `p`, `p_holm` ve `kappa` dönüştürülmez. `low` ve `high` aynı ön eki taşıyan tahminin aralık uçlarıdır. Boş alanlar uygulanamayan ölçümlerdir.

| Dosya | Satır | İçerik |
|---|---:|---|
| `contrasts.csv` | 46 | İki panel, dört model, kol farkları. Sol eksi sağ, üç ayrı tohum, standart hata, ham ve Holm p, karar |
| `adjusted.csv` | 4 | Dış panelde ham C − B eksi düzeltilmiş C − B |
| `paired_baseline.csv` | 46 | `base_delta` özgün veya düzeltilmiş sürümdeki kol farkı, `net_delta` hedef fark eksi bu referans farkı |
| `performance.csv` | 63 | İki panelde 27'şer birleşim ve dokuz ortak sistem. `base` özgün veya önerilen düzeltme, `score` gürültülü ortalama veya dış ham puan. `loss_delta` referans eksi hedef |
| `class_effects.csv` | 12 | 765 dış yorumda C − B, her duygu sınıfı için F1 farkı |
| `influence.csv` | 4 | Dış örneklemde birer grup çıkarıldığında farkın alt ve üst uçları ile işaret değişimleri |
| `noise.csv` | 96 | A kolu, dört sistem, 12 koşul, tüm ve yalnız değişen metinler. Sınıf sayıları ve F1, doğruluk, etiket değişimi, kayıp aralığı |
| `joint.csv` | 27 | Beş sürümün tamamında doğru kalma, en az bir değişim ve koşullu hata |
| `regions.csv` | 81 | Kök, ek ve olumsuzluk konumlarında ilk eksi ikinci konum, yüzde puana çevrilebilir değişim ve bozulma farkı |
| `subgroups.csv` | 92 | A kolunda çözümleyicinin tanıması, token sayısı değişimi ve görünmeyen müdahaleler. İki sınıflandırma birbiriyle örtüşür |
| `restoration.csv` | 8 | D ve guard için hedef sözcük ve tüm cümle geri kazanımı, özgün cümleye müdahale |
| `agreement.csv` | 3 | İki grubun ayrı ve birlikte uyumu, Cohen κ, kabul oranları |
| `label_transitions.csv` | 18 | Kabul edilen çiftlerde kaynak etiketinden insan uzlaşısına geçişler |
| `review.csv` | 64 | Aynı yorumlarda B ve C'nin kaynak ve insan referanslı doğruluk veya macro-F1 farkları |
| `reference_difference.csv` | 24 | İnsan referansındaki C − B eksi aynı girdilerin kaynak referansındaki C − B farkı |
| `shared_tests.csv` | 8 | Ortak örneklemde sistem eksi BERTurk A, gürültülü macro-F1 ve sekizli Holm ailesi |

`flip` özgün tahminden farklı çıktı oranıdır. `harmed` doğru yanıttan yanlışa, `helped` yanlıştan doğruya, `wrong_to_wrong` bir yanlış sınıftan başka bir yanlış sınıfa geçiştir. Bu üç oran aynı paydayı kullanır ve toplamları `flip` değeridir. Dış veride başlangıç önerilen düzeltme, hedef ham girdidir. `subgroups.csv` içindeki `harm_given_correct` yalnızca başlangıçta doğru tahminler arasındaki oranı verir. `correct_sources_seed_total` kaynak ve tohum eşleşmelerini sayar. Bu sayı bağımsız grup sayısından farklıdır.

`recognized` ve `unrecognized`, çözümleyicinin başlangıçta tanıdığı sözcüğün değişmiş biçimini tanıyıp tanımadığını gösterir. `unknown_original` ilk sözcüğün tanınmadığı durumdur. `longer`, `same` ve `shorter` token sayısına göredir. `invisible` aynı token dizisini, `clipped` kesilen girdileri belirtir. Boş alt gruplar için satır oluşturulmaz.

## Yerel çalışmayı yeniden üretme

Arşivdeki sonuçlar tek başına okunabilir. Yeniden hesaplama için bu projenin yerel 3. ve 4. aşama dosyaları, dondurulmuş belirteçleyiciler, bağımsız değerlendirme dosyaları ve kayıtlı Türkçe çözümleme ortamı gerekir. Proje kökünden PowerShell ile çalıştırılır.

```powershell
.\.venv-research\Scripts\python.exe -B -X utf8 -u -m phase5.run
.\.venv-research\Scripts\python.exe -B -X utf8 -m phase5.report
.\.venv-research\Scripts\python.exe -B -X utf8 -m unittest phase3.test_audit phase4.test_phase4 phase5.test_analysis
.\.venv-research\Scripts\python.exe -B -X utf8 -m phase5.package
```

İlk komut çalışma dizinindeki `results/phase5` altında hesapları yeniden üretir. İkincisi özetleri doğrular, üç şekli ve tablo ekini yeniler. Üçüncüsü çevrimdışı testleri çalıştırır. Son komut raporu ve toplu verileri paketler. Anlatı bu deneyin sonuçlarına özgüdür. İleride veri veya protokol değişirse bulguların metni yeniden incelenmelidir.
