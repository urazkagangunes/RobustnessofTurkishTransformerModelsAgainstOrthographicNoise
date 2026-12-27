# Robustness of Turkish Transformer Models Against Orthographic Noise

**Uraz Kağan Güneş · Deep Learning · Güz 2026**

Bu çalışma, Türkçe metinlerdeki yazım bozulmalarının üç sınıflı duygu analizine etkisini ölçer. BERTurk, Turkish ELECTRA, TurkishBERTweet ve karakter SVM için ana testin yanı sıra dil modelleriyle ortak bir alt örneklem karşılaştırması yürütülür.

## Güncel durum · 27 Aralık 2026

[Toplu sonuçlar ve tablo üretimi](docs/aggregates/README.md) · [Deney protokolü](protocol/phase2_v1.json) · [Ek analiz kodu](revision/)

35 CSV dosyası, ana karşılaştırmaları ve ek duyarlılık analizlerini içeriyor. Birincil testte 765 taranmış yorumun kaynak etiketleri korundu. 175 yorum çiftine ait insan değerlendirmeleri, ana örneklemden rastgele seçilen 120 çift ve ayrıca seçilen 55 tanısal çift için ayrı incelendi. Ham yorumlar, doldurulmuş formlar ve tekil tahminler paylaşılmıyor.

**TRSAv1 kamu sürümünde ek deney.** Önceki gruplar hariç tutularak 2.400 yeni yorumda üç eğitim tohumuna ait dondurulmuş BERTurk modelleri değerlendirildi. Yazım taraması koşulu olmadan C−B farkı −0,09 makro-F1 puanı (%95 aralık −0,64 ile +0,47). Ayrı 720 yorumda kaynak etiketi, virgül durumu ve yazım eşleşmesi dengelendi. Her iki karşılaştırma keşifseldir ve yıldız puanlarından türetilen kaynak etiketlerini kullanır. [Örneklem ve sonuçlar](docs/aggregates/README.md)

[5. aşama · Nihai istatistiksel analiz](docs/besinci_asama.md) · [Tüm karşılaştırmalar](docs/besinci_asama_tablolari.md) · [Hesaplama ve denetim](docs/besinci_asama_kontrol.md)

**H1 ve H2 desteklenmedi.** Dış yorumlarda dedektörün bulduğu adayların sıklığına göre ağırlıklandırma, eşit olasılıklı artırmaya göre belirgin bir kazanç sağlamadı. Kontrollü 12 koşulun ortalamasında eşit olasılıklı artırmanın özgün eğitime üstünlüğü gösterilemedi. 46 model içi karşılaştırma, 4 düzeltilmiş fark ve 8 ortak örneklem karşılaştırması yeniden hesaplandı. Aynı karaktere yapılan müdahalelerde standart düzeltme, beş sürümün hepsinde doğru sınıflandırılan metinlerin oranını artırdı. Bu bulgu keşifseldir.

[4. aşama · Ortak dil modeli karşılaştırması](docs/dorduncu_asama.md) · [Dokuz sistemin sonuç tabloları](docs/dorduncu_asama_tum.md)

FSMTSAD testinden seçilen 300 bağımsız grupta dokuz sistemin karşılaştırması tamamlandı. Beş dil modelinden toplam 11.400 geçerli yanıt alındı. Gürültülü macro-F1 ortalaması ELECTRA'da 91,60, BERTurk'ta 91,24 ve dil modelleri arasında en yüksek puanı alan Llama'da 82,87 oldu. ELECTRA ile BERTurk arasındaki fark istatistiksel olarak anlamlı bulunmadı. Jev'in puanı özgün metinlerde 82,69, gürültülü koşullarda 82,51 oldu.

[3. aşama sonuçları](docs/ucuncu_asama.md) · [Tam test tabloları](docs/ucuncu_asama_tablolari.md) · [İki kişilik denetim](docs/dis_denetim_v2.md) · [Yeniden kontrol](docs/ucuncu_asama_kontrol.md)

FSMTSAD nihai testinde 1.561 kaynak metin ve yeni dış örneklemde 765 ana yorum ile 55 ayrı tanı adayı puanlandı. Birincil karşılaştırmada BERTurk, gözlenen hata sıklıklarıyla artırmada 71,58 ve rastgele artırmada 71,93 macro-F1 aldı. Fark −0,35 puan (%95 aralık −1,41 ile +0,70). Bu sonuç gözlenen dağılımın üstünlüğünü göstermiyor.

İki kişi 175 çifti bağımsız değerlendirdi. 350 duygu kararının 289'unda uyuştular (κ = 0,725). Hem duygu hem de düzeltme koşullarını 136 çift geçti.

## İkinci aşama · 22 Aralık 2026

[2A deney protokolü ve 2B örneklem planı](docs/ikinci_asama.md) · [İki kişilik form yönergesi ve doğrulama komutları](docs/ikinci_asama_calistirma.md) · [Protokol v1](protocol/phase2_v1.json)

Mevcut 300 çift ve 234 uzlaşılı yorum tekrar analiz edildi. Aynı dış kaynaktan 765 yeni ana yorum ile 55 ayrı tanı adayı seçildi. İki insanın bağımsız incelemesi ana örneklemden 120 çift ve tanı grubunun tamamını kapsıyor.

Aşağıdaki eski çalışma notları ve pilot sonuçları tarihsel bağlam içindir. İkinci aşamada geçerli seçimler ve çalıştırma sırası yukarıdaki bağlantılarda yer alıyor.

## TurkishBERTweet ve yeni doğrulama ölçümleri

**22 Aralık 2026** · [Yayınlardan deney tasarımına](docs/yeni_denemeler.md) · [Model karşılaştırması ve tüm tablolar](docs/dogrulama_tablolari.md) · [Önceki literatür taraması](docs/literatur_taramasi.md)

Üç encoder için dört eğitim kolu ve üç tohumla (42, 43, 44) **36 ince ayar tamamlandı**. TurkishBERTweet’in 12 eğitiminden 21 tahmin dosyası üretildi. Diğer iki encoder ve karakter SVM ile birlikte 81 tahmin dosyası doğrulandı.

Aşağıdaki tabloda ek hata uygulanmadan eğitilen modellerin macro-F1 ortalaması ± örnek standart sapması yer alıyor. Her tohum için 12 gürültü koşulu eşit ağırlıkla ortalandı. Dış pilot 300 ham yorumu ve kaynak etiketlerini kullanıyor.

| Model | Özgün doğrulama | 12 gürültü koşulu | Dış pilot |
|---|---:|---:|---:|
| BERTurk | 87,98 ± 0,23 | 87,35 ± 0,37 | 73,94 ± 1,03 |
| ELECTRA | 88,54 ± 0,38 | 88,00 ± 0,45 | 75,04 ± 0,12 |
| TurkishBERTweet | 84,78 ± 0,19 | 83,87 ± 0,24 | 66,71 ± 1,86 |
| Karakter SVM | 81,54 ± 0,00 | 81,18 ± 0,00 | 63,73 ± 0,00 |

- **Aynı konumda dört hata.** Standart düzeltme, özgün metin ve dört bozuk sürümde birlikte doğru tahmin oranını BERTurk’ta 1,82, ELECTRA’da 1,46 ve TurkishBERTweet’te 2,46 puan artırdı. Bu ölçüm 1.462 doğrulama metnine aittir. TurkishBERTweet’in dış pilotunda aynı düzeltmenin macro-F1 farkı −0,44 puan oldu. %95 grup bootstrap aralığı −2,38 ile +1,44 puan arasındaydı.
- **Sözcük düzeltme.** Standart düzeltici 5.848 kontrollü hatanın %52,21’ini, biçimbilimsel korumalı düzeltici %43,25’ini geri aldı. Ek hata uygulanmamış 1.462 cümlede müdahale sayıları sırasıyla 93 ve 18 oldu.
- **Biçimbilim ve alt sözcükler.** Çözümleyicinin tanıdığı biçimler ve token sayısındaki değişim ayrı incelendi. Üç encoder için de eşleştirilmiş 7.310 girdide uzunluk nedeniyle kesilme görülmedi.

Windows’ta [modeli indir](TurkishBERTweet_Indir.cmd). Yeniden üretme adımları ve değerlendirme sınırları [deney notlarında](docs/yeni_denemeler.md#tekrar-çalıştırma) yer alıyor. Bu tablolar doğrulamaya aittir.

## Araştırma soruları

1. Türkçe karakterleri ASCII’ye dönüştürme, harf silme, harf ekleme ve harf tekrarından hangisi hangi dozda en fazla macro-F1 kaybına yol açıyor?
2. Eğitimde yazım gürültüsü uygulamak, bozulmuş girdilerdeki performansı ne kadar toparlıyor? Özgün girdilerdeki accuracy ve macro-F1 nasıl değişiyor?
3. Göreve ince ayar yapılmış Türkçe encoder’ların başarısı aynı örneklerde Llama, DeepSeek, OpenAI GPT-OSS, TÜBİTAK BİLGEM’in Bilge modeli ve TypeSafe Jev’e göre nasıl değişiyor?
4. Ayrı bir derlemden tahmin edilen yazım hatası sıklıkları, aynı konumlara eşit sayıda rastgele hata eklemeye göre dış kullanıcı yorumlarında ek yarar sağlıyor mu?
5. Tek harf tekrarı kökte, olumsuzluk ekinde ve kalan eklerde tahmini nasıl etkiliyor? Morfolojik geçerlilik ve token sayısına göre düzeltme seçmek güvenilirliği artırıyor mu?

## Altı deney ve biçimbilim

[Deney protokolü ve çalıştırma adımları](docs/alti_deney.md) ile [literatür taraması](docs/literatur_taramasi.md) proje klasöründe. Büyük model dosyaları, ham metinler, insan denetim formları ve yerel skorlar Git kapsamı dışında tutuluyor.

Yeni çalışma FSMTSAD grouped-v2 kullanıyor. Dört eğitim kolu özgün metin, rastgele hata, gözlenen sıklıklara göre hata ve ASCII dönüşümü dışarıda bırakılan artırma. Standart düzeltme ve korumalı yöntem aynı özgün modelle sınanıyor. Dış pilot ve FSMTSAD doğrulaması ön sonuç niteliğinde.

**22 Aralık 2026** · [İki kişilik dış denetim raporu](output/pdf/dis_denetim_sonuclari.pdf) ve [ayrıntılı tablolar](docs/dis_denetim.md) hazır. TRSAv1_fixed dış pilotunda iki kişi 300 yorumun ham ve düzeltilmiş sürümlerini bağımsız değerlendirdi. 600 sürümün 492’sinde aynı kararı verdiler (%82, Cohen κ = 0,711). 108 farklı kararın 99’unda bir kişi nötr seçti.

Her iki sürümde de tam uzlaşı sağlanan 234 yorumda yalnızca 11 nötr etiket var. Aynı 234 yorumun ham metinlerinde insan etiketleriyle ELECTRA B, C’den 2,90 macro-F1 puanı yüksek çıktı. Düzeltilmiş sürümdeki fark da hesaba katılınca güven aralığı sıfırı içerdi. Bu analiz ikincildir. Aşağıdaki ana dış pilot tablosu 300 kaynak etiketini korur.

**21 Aralık 2026** · 24 eğitim ve değerlendirme tamamlandı. 60 tahmin dosyasının kimlik ve bütünlük denetimi ile 41 otomatik test geçti. [İnsan denetiminden önceki dört sayfalık rapor](output/pdf/alti_deney_sonuclari.pdf) · [Ayrıntılı literatür taraması (PDF)](output/pdf/turkce_yazim_gurultusu_literatur_taramasi.pdf)

| Eğitim veya çıkarım | BERTurk doğrulama | BERTurk dış pilot | ELECTRA doğrulama | ELECTRA dış pilot |
|---|---:|---:|---:|---:|
| A · Özgün | 87,98 | 73,94 | 88,54 | 75,04 |
| B · Rastgele hata | 88,57 | 73,73 | 88,94 | 75,31 |
| C · Tahmini hata sıklıkları | 88,11 | 73,36 | 88,64 | 75,24 |
| D · Standart düzeltme | 88,06 | 72,73 | 88,56 | 74,93 |
| E · Artırmada ASCII hariç | 88,60 | 72,87 | 88,63 | 75,30 |
| G · Korumalı skor birleşimi | 88,00 | 73,09 | 88,50 | 75,11 |

Puanlar üç tohumun ortalama macro-F1 değerleridir (0-100). F dış değerlendirme panelidir. C eksi B farkının dış pilotta %95 grup bootstrap aralığı BERTurk için [-2,14 ile 1,35], ELECTRA için [-2,01 ile 1,83] puan. Bu örneklemde daha karmaşık artırmanın üstünlüğü gösterilemedi. 300 çiftin 282'sinde yalnızca Türkçe harfler geri getiriliyor. Dış sonuçlar diğer hata türlerine doğrudan genellenmemeli.

Windows’ta [Deney_Durumu.cmd](Deney_Durumu.cmd) tamamlanan eğitim ve değerlendirme sayısını, son günlük kaydını ve yaklaşık bitişi gösterir. Yeni eğitim başlatmaz.

## Çalışmanın durumu

| İş | Durum |
| --- | --- |
| FSMTSAD v2 | 15.616 metin, 9.002 grup. Üç bölüm çifti, üretilen varyantlar ve 42/43/44 eğitim artırımları kontrolden geçti (`results/label_audit_revised/denetim.md`). |
| BERTurk ve Turkish ELECTRA ağırlıkları ve tokenizer dosyaları | `data/checkpoints/` altında hazır |
| TurkishBERTweet | Dört eğitim kolu ve üç tohumla 12 ince ayar, 21 tahmin dosyası. [Çalıştırma adımları](docs/yeni_denemeler.md#tekrar-çalıştırma) |
| Encoder eğitimi | Gruplu v2 bölmesinde 36 eğitim tamamlandı. İlk bölmedeki dört eski pilot koşu bu sayıya dahil edilmedi. |
| Encoder doğrulaması | [Üç tohumlu sonuçlar](docs/dogrulama_tablolari.md) doğrulama ve dış pilota aittir. Tohumlara göre sonuçlar ve özetler yerelde `results/validation_probes/model_by_seed.csv` ve `model_summary.csv` içinde tutulur. |
| Bilge-9B-base entegrasyonu | Transformers 5 ve yerel Ollama GGUF yolları eklendi. |
| [FSMTSAD v2 doğrulama pilotu](protocol/llm_pilot_v2.json) | BİLGE, Jev, Llama, DeepSeek ve GPT-OSS tamamlandı. 200 model yanıtı ve 390 koşul satırı doğrulandı. |
| Jev 1.13 Free | FSMTSAD v2 pilotundaki 40 benzersiz isteğin tamamı OpenCode üzerinden anahtarsız tamamlandı. Her yanıtta `billing_source=free` ve `cost=0` doğrulandı. |
| OpenAI GPT-6 Luna | API erişimi tanımlanmadığı için beklemede. Pilot tablosunda puanı yok. |
| Bilge-9B-base ilk bağlantı denemesi | İlk küçük örneklemde 13 benzersiz girdi ve 39 koşul satırı işlendi. Aşağıdaki v2 pilotu ayrı bir çalışmadır. |
| Düzeltilmiş insan denetimi | Pilottaki 180 çiftte 161 aynı kesin duygu, 19 belirsiz çift ve 0 eksik karar var. Düzeltmeler ve sızıntı raporu (`results/label_audit_revised/denetim.md`) |
| İnsan denetimi | Yazarın doldurduğu formda (`outputs/kor-denetim-v2/duygu_denetimi.xlsx`) 360 karar tamamlandı. Denetim sonuçları (`results/audit_v2_human/README.md`) 180 çiftte aynı etiket, 0 değişim ve 0 belirsiz çift gösterdi. |
| Yapay zekâ ile ek denetim | Ayrı değerlendirmede (`results/audit_v2_ai/README.md`) 165 çiftte aynı kesin karar, 15 çiftte belirsizlik ve 0 farklı kesin karar kaydedildi. Bu tur insan denetimi sayılmadı. |
| Nihai test ve makale tablosu | Deneyler ve bütünleşik istatistiksel analiz tamamlandı. Makale yazımı sonraki aşamada. |

### FSMTSAD v2 doğrulama pilotu · 20–21 Aralık 2026

Pilotun amacı modellerin aynı örnekleri işleyebildiğini ve yazım değişikliklerinin tahminlere nasıl yansıdığını kontrol etmektir. Altı bağımsız gruptan ikişer olumsuz, nötr ve olumlu metin seçildi. Her metin için özgün girdi ve dört bozulma türünün %5, %10 ve %20 düzeyleri kullanıldı. Test kümesi açılmadı.

**78 koşul satırı 40 benzersiz metne karşılık geliyor.** 72 gürültü satırının 22’sinde yuvarlama nedeniyle yazım değişmedi. Değişen 50 satırda aynı metnin farklı düzeylerde tekrarlanması sonucu 34 benzersiz varyant kaldı. Her model her benzersiz metni bir kez işledi. Aynı girdinin tahmini ilgili koşullarda tekrar kullanıldı.

| Sistem | Özgün doğru / 6 | Değişen benzersiz doğru / 34 | Tahmin değişimi / 34 | Özgün macro-F1 | 12 koşulun ortalama macro-F1’ı |
| --- | ---: | ---: | ---: | ---: | ---: |
| BİLGE 9B Base (GGUF) | 4/6 | 23/34 | 2/34 | %66,67 | %62,04 |
| Jev 1.13 Free | 4/6 | 23/34 | 4/34 | %53,33 | %59,35 |
| Llama 3.1 8B | 4/6 | 22/34 | 6/34 | %66,67 | %58,89 |
| DeepSeek R1 8B | 4/6 | 21/34 | 5/34 | %66,67 | %55,19 |
| GPT-OSS 20B | 3/6 | 21/34 | 9/34 | %41,27 | %49,47 |

Tahmin değişimi, varyanta verilen etiketin aynı metnin özgün tahmininden farklı olmasıdır. Değişim bir hatayı düzeltebilir veya yeni bir hata üretebilir. Macro-F1 her koşulda altı metnin tamamı üzerinden hesaplandı. Son sütun 12 koşulun eşit ağırlıklı ortalamasıdır ve yazımı değişmeyen satırları da içerir. Altı kaynak metinle model sıralaması veya genellenebilir bir dayanıklılık sonucu çıkarılamaz.

**Tahmini değişen örnekler**

- BİLGE ve Llama, altı özgün metnin tamamına aynı tahminleri verdi. BİLGE’de harf tekrarı iki doğru yanıtı bozdu. Llama’da harf tekrarı üç, ASCII dönüşümü bir doğru yanıtı bozdu. Harf ekleme bir hatayı düzeltti, harf silme ise bir yanlış etiketi başka bir yanlış etikete çevirdi.
- Jev’de harf ekleme iki yanlışı düzeltti ve bir doğruyu bozdu. Harf silme bir yanlış etiketi başka bir yanlış etikete çevirdi. Jev özgün metinlerde BİLGE ve Llama gibi dört doğruya ulaştı. Hiçbir özgün girdiye `positive` vermediği için bu sınıfta F1 sıfır oldu. Bu durum aynı doğrulukta farklı macro-F1 değerlerini açıklıyor.
- DeepSeek’te harf tekrarı iki, ASCII dönüşümü ve harf silme birer doğru yanıtı bozdu. Diğer harf silme örneğinde model yanlış bir etiketten başka bir yanlış etikete geçti.
- GPT-OSS, altı özgün metnin beşine `neutral`, birine `negative` dedi. 34 benzersiz varyantın dokuzunda tahmin değişti. Harf ekleme üç, harf silme bir hatayı düzeltti. Harf tekrarı bir doğru yanıtı bozdu. Diğer dört değişimde her iki tahmin de yanlıştı. Bu örneklemde gürültü koşullarındaki ortalama macro-F1 artışı, yazım hatalarının genel olarak yararlı olduğunu göstermez.

[Toplu ölçümler ve model sürümleri](protocol/llm_pilot_v2.json) · [Örnek seçim ve raporlama kodu](scripts/llm_pilot.py)

**Tekrar çalıştırma** için önce aşağıdaki kurulum bölümünden FSMTSAD v2’yi hazırlayın. Kod yalnızca `validation.jsonl` dosyasını okur. Kaynak kimliğine göre sırayla, her sınıftan uygun ilk iki farklı grubu alır. Metinler 40–110 karakter uzunluğundadır. Rakam, kullanıcı etiketi, hashtag, eğik çizgi ve belirli bağlantı kalıpları elenir. Dört bozulma türü de %20 düzeyinde özgün metni değiştirmiş olmalıdır. Bu seçim kısa ve bozulmaya elverişli metinlere ağırlık verir.

~~~powershell
$Python = ".\.venv-research\Scripts\python.exe"
# İlk kurulumda Ollama çalışır durumda olmalıdır.
ollama pull llama3.1:8b
ollama pull deepseek-r1:8b-0528-qwen3-q4_K_M
ollama pull gpt-oss:20b
ollama pull hf.co/AKYWorks/AKYWorks-Bilge-9B-Base-GGUF:Q4_K_M
ollama create orthography-bilge-9b-compat:q4_k_m -f protocol/Modelfile.bilge-compat
& $Python -X utf8 -m scripts.llm_pilot
& $Python -X utf8 -m scripts.llm_pilot --check
foreach ($system in @("bilge", "llama", "deepseek")) {
    & $Python -X utf8 -m scripts.llm_pilot --local $system --workers 40
}
& $Python -X utf8 -m scripts.llm_pilot --local gpt-oss
# Yalnızca çevrimiçi pilot isteniyorsa seçilmiş metinler OpenCode'a gönderilir.
& .\scripts\online_pilot.cmd
& $Python -X utf8 -m scripts.llm_pilot --summarize
~~~

Yerel koşular Ollama’da 1.024 token bağlam, sıcaklık 0 ve tohum 42 kullanır. BİLGE için AKYWorks Q4_K_M uyumluluk sürümü seçilir. `--workers` yerel sunucuya aynı anda iletilebilen istek sayısıdır. Varsayılan 1’dir. Sunucu kendi kapasitesine göre istekleri sıraya alır. Sonuçlar SQLite’a kaydedilir ve aynı komut eksik girdilerden devam eder.

`online_pilot.cmd` sabit pilotun dosya özetini doğrular, Jev’e etiketleri ve kimlikleri göndermeden anahtarsız istek yapar. GPT için `OPENAI_API_KEY` varsa ayrıca onay sorar. `--summarize` yalnızca tamamlanmış koşuları bir araya getirir. Yerel özet `results/llm_pilot_v2/summary.json`, koşul ölçümleri `results/llm_pilot_v2/report/metrics.csv` ve tahmini değişen örnekler `results/llm_pilot_v2/report/prediction_flips.csv` dosyalarındadır. GitHub’da yalnızca toplu özet paylaşılır.

### İlk bölmedeki pilot encoder eğitimi ve doğrulama

**Altı deney için `data/fsmtsad_v2`, `data/transfer_v2` ve `results/six_v1` kullanılıyor.** v2 testindeki 1.561 metnin 1.416’sı pilot eğitiminde yer aldı. Eski checkpoint’lerle v2 puanı hesaplanamaz. Aşağıdaki sonuçlar tarihsel karşılaştırma için saklandı. Yeni koşular özgün temel ağırlıklardan başlıyor. Aşağıdaki eski iki rejimli eğitim komutları ayrı bir deney olarak korunuyor.

Tohum 42 ile her koşu 12.494 eğitim metni, üç epoch ve 2.343 optimizasyon adımı kullandı. Artırımlı koşullarda 5.891 metne yazım gürültüsü uygulandı. En iyi checkpoint dört koşuda da üçüncü epoch’tan geldi.

| Encoder | Eğitim | Temiz macro-F1 | Temiz accuracy | Gürültülü macro-F1 ortalaması | Kayıt |
| --- | --- | ---: | ---: | ---: | --- |
| BERTurk | Temiz | %90,14 | %90,13 | %89,70 | Checkpoint bilgisi (`results/encoders/berturk-clean-42/metadata.json`) |
| BERTurk | Gürültü artırımlı | %89,75 | %89,75 | %89,62 | Checkpoint bilgisi (`results/encoders/berturk-augmented-42/metadata.json`) |
| ELECTRA | Temiz | %90,38 | %90,39 | %89,85 | Checkpoint bilgisi (`results/encoders/electra-clean-42/metadata.json`) |
| ELECTRA | Gürültü artırımlı | %90,51 | %90,52 | %89,81 | Checkpoint bilgisi (`results/encoders/electra-augmented-42/metadata.json`) |

Dört checkpoint, 1.561 doğrulama metninden üretilen 20.293 eşleştirilmiş girdide FP32 ile puanlandı. Her model 11.624 benzersiz metin işledi. Gürültülü ortalamada on iki işlem ve doz koşuluna eşit ağırlık verildi.

- BERTurk için gürültü artırımı temiz macro-F1’ı −0,39 yüzde puan, gürültülü koşulların ortalamasını −0,07 yüzde puan değiştirdi.
- ELECTRA için gürültü artırımı temiz macro-F1’ı +0,13 yüzde puan, gürültülü koşulların ortalamasını −0,04 yüzde puan değiştirdi.

Her iki encoder için, temiz ve artırımlı eğitim arasındaki koşul bazlı macro-F1 farklarının %95 güven aralıkları sıfırı içeriyor. Bulgular tek eğitim tohumu ve ilk doğrulama kümesi için geçerlidir.

Eğitim günlüğü (`results/encoders/logs/seed42-20261211-211750.out.log`) · Koşul metrikleri (`results/encoder_validation/report_cuda/metrics.csv`) · Eşleştirilmiş karşılaştırmalar (`results/encoder_validation/report_cuda/comparisons.csv`) · Tahmin değişimleri (`results/encoder_validation/report_cuda/prediction_flips.csv`) · Dayanıklılık grafiği (`results/encoder_validation/report_cuda/robustness_curves.svg`)

## Veri seti

**FSMTSAD** (Fatih Sultan Mehmet Turkish Sentiment Analysis Dataset), Türkçe sosyal medya metinleri ve otel, restoran, film ve e-ticaret değerlendirmeleri içerir. Yazarlar ayrıca LLM üretimi metinler, geri çeviri ve eş anlamlı sözcük değişimiyle türetilen örnekler eklemiştir. Resmî arşivdeki `fsmtsa.csv` dosyasının sütunları `Sentence` ve `Label`. Makale ve veri kartı işaretli bir kodlama açıklarken dosya `0 = negative`, `1 = neutral` ve `2 = positive` kullanır. Dosyadaki sayılar yayımlanan sınıf dağılımıyla eşleşir. [FSMTSAD veri deposu](https://github.com/kevserbusrazumberoglu/FSMTSAD) · [Veri makalesi](https://doi.org/10.3390/app15042062)

| Bölüm | Negatif | Nötr | Pozitif | Toplam |
| --- | ---: | ---: | ---: | ---: |
| Ham veri | 5.363 | 5.206 | 5.284 | 15.853 |
| Eğitim | 4.231 | 4.115 | 4.148 | 12.494 |
| Doğrulama | 529 | 514 | 518 | 1.561 |
| Test | 529 | 514 | 518 | 1.561 |
| Tam kopyalar çıkarıldıktan sonra | 5.289 | 5.143 | 5.184 | 15.616 |

237 tam kopya çıkarıldı. Karşılaştırma için Türkçe harfler ASCII’ye çevrildi ve noktalama, boşluk ile büyük-küçük harf farklılıkları standartlaştırıldı. Bu işlemler model girdisini değiştirmez. Normalize metni veya varsa türetim ailesi aynı olan kayıtlar birleştirildi. Aşağıdaki benzerlik kurallarından herhangi birini sağlayan metinler de aynı bağlantılı gruba alındı.

- Karakter 3-gram veya 4-gram kümelerinin Jaccard benzerliği en az 0,50.
- Her iki metinde en az üç farklı sözcük varken sözcük kümelerinin Jaccard benzerliği en az 0,70. Böylece sözcüklerin yer değiştirmesi de kapsanır.

İlk taramada (`results/label_audit_20261220/similarity_summary.json`) bölümler arasında 0,50 ve üzerinde 1.719 karakter 4-gram eşleşmesi vardı. Yeni kurallarla bu çiftlerin tamamı kendi gruplarında tutuldu. [Pilotta incelenmiş kaynakların kimlikleri](protocol/pilot_ids.json) üzerinden, insanın gördüğü 172 metnin grupları yalnızca eğitime ayrıldı. Pilot doğrulama grupları da test dışında tutuldu. Sınıf oranları gözetilerek 7.204 grup eğitime, 899 grup doğrulamaya ve 899 grup teste atandı. v2 manifestosu (`data/fsmtsad_v2/manifest.json`) sayımları, eşikleri, tohumları ve SHA-256 değerlerini saklar. [Resmî arşiv sürümü](https://github.com/kevserbusrazumberoglu/FSMTSAD/tree/1279faaf05fb288734f0f666bce42a48f92c2932) sabittir.

`verify` her bölüm çiftini yeniden tarar. Ham metinlerde grup, aile, normalize tam metin ve eşik üstü benzerlik kontrolleri vardır. Oluşturulan varyantlar dahil bütün değerlendirme girdilerinde ve eğitim artırımlarında normalize tam eşleşme de denetlenir. Bir çakışma varsa hazırlık durur. Kod, eğitimde gerçek girdileri doğrulama ve testin normalize metin özetlerine karşı tekrar denetler. Tahminde checkpoint’in eğitim ve doğrulama özetlerini kontrol eder. Rapor, farklı bir değerlendirme dosyasının tahminlerini reddeder.

Yayımlanan CSV’de satır bazında kaynak ve türetim kimliği bulunmadığından doğal ve sentetik örneklerin ayrı sonuçları çıkarılamıyor. Metin benzerliği, uzun yeniden ifadelerin bir kısmını kaçırabilir. LLM’lerin ön eğitim verilerinde FSMTSAD veya türevlerinin bulunup bulunmadığı bilinmiyor. Deneyde “temiz” olarak adlandırılan referans, veri dosyasındaki özgün metindir ve mevcut yazım sorunlarını içerebilir.

## Modeller ve deney koşulları

| Sistem | Model | Değerlendirme biçimi |
| --- | --- | --- |
| BERTurk temiz | `dbmdz/bert-base-turkish-cased` | Göreve ince ayar |
| BERTurk artırımlı | `dbmdz/bert-base-turkish-cased` | Yazım gürültüsüyle göreve ince ayar |
| ELECTRA temiz | `dbmdz/electra-base-turkish-cased-discriminator` | Göreve ince ayar |
| ELECTRA artırımlı | `dbmdz/electra-base-turkish-cased-discriminator` | Yazım gürültüsüyle göreve ince ayar |
| Llama | `llama3.1:8b` | Ollama, 8B Instruct, Q4_K_M, zero-shot |
| DeepSeek | `deepseek-r1:8b-0528-qwen3-q4_K_M` | Ollama, 8B distilasyon, Q4_K_M, zero-shot |
| OpenAI GPT-OSS | `gpt-oss:20b` | Yerel Ollama, JSON şeması, `think=low`, zero-shot |
| OpenAI GPT-6 Luna (isteğe bağlı) | `gpt-6-luna` | Responses API, zero-shot, reasoning effort `none` |
| TypeSafe Jev 1.13 Free | `jev-1.13-free` | OpenCode, System One Choice, üç seçenekli karar, zero-shot |
| Bilge | `BILGEM-AI/Bilge-9B-base` | Zero-shot metin tamamlama ile etiket puanlama |

BERTurk ve ELECTRA aynı eğitim ve doğrulama örneklerini kullanır. Encoder girdileri en fazla 256 token, öğrenme oranı 2e-5, ağırlık azalması 0,01 ve ısınma oranı %10’dur. Koşuların varsayılanı üç epoch ve etkin batch boyutu 16’dır. Temiz ve artırımlı koşullarda örnek ve güncelleme sayısı eşleşir. Artırımlı eğitimde örneklerin yaklaşık yarısı gürültü için aday seçilir. Bir bozulma uygulanabilirse bozulmuş metin özgün metnin yerini alır. Gerçek sayı `augmented_rows` olarak kaydedilir. Checkpoint seçimi temiz doğrulama kümesindeki macro-F1’a dayanır. Tohum 42 ilk tam karşılaştırmayı, 43 ve 44 hesaplama elverdiğinde tekrarları oluşturur. [Türkçe encoder checkpoint’leri](https://github.com/dbmdz/berts)

LLM’ler aynı Türkçe duygu tanımını ve üç etiketi kullanır. Model kimliği, prompt ve varsa snapshot veya Ollama manifest digest’i kaydedilir. Llama, DeepSeek ve OpenAI için JSON şemasına uyan etiketler kullanılır. DeepSeek kendi şablonunda boş düşünme bloğuyla başlatılır. BİLGE bir temel tamamlama modeli olduğu için Transformers yolunda sohbet şablonu kullanılmaz. Ortak metin ön ekinden sonra `negative`, `neutral` ve `positive` adaylarının token başına ortalama koşullu log-olasılıkları hesaplanır. En yüksek puanlı etiket seçilir. Yerel GGUF yolu, aynı görev tanımıyla JSON şemasına bağlı greedy tamamlama üretir. Bu iki Bilge koşulu farklı kod çözme kuralları ve hassasiyetler içerdiğinden ayrı run dosyalarında tutulur. [Llama](https://ollama.com/library/llama3.1:8b) · [DeepSeek](https://ollama.com/library/deepseek-r1:8b-0528-qwen3-q4_K_M) · [GPT-6 Luna](https://developers.openai.com/api/docs/models/gpt-6-luna) · [Bilge-9B-base](https://huggingface.co/BILGEM-AI/Bilge-9B-base)

## Bozulma ve test yöntemleri

| İşlem | Örnek |
| --- | --- |
| Türkçe karakterleri ASCII’ye dönüştürme | `güzel → guzel` |
| Bir iç harfi silme | `mükemmel → mükemel` |
| İç konuma harf ekleme | `kaliteli → kalirteli` |
| Bir iç harfi tekrarlama | `harika → harrika` |

Her işlem uygun sözcüklerin hedef olarak %5, %10 ve %20’sine uygulanır. Uygunluk işlem türüne bağlıdır. URL, kullanıcı adı, hashtag ve belirli olumsuzluk sözcükleri korunur. Ekleme, silme ve tekrar işlemleri sözcüğün ilk harfini ve son iki harfini korur. Aynı metin ve hata türü için yüksek doz düşük dozdaki düzenlemeleri içerir. Stokastik yuvarlama, kısa metinlerde her dozda mutlaka bir sözcüğün bozulmasını engeller. Bozulma tohumu 1729’dur. Rapor hedefin yanında gerçekleşen oranı, düzenlenmiş metin sayısını ve düzenlenen sözcük sayısını verir.

Her test metninin bir temiz ve on iki bozulmuş girdisi vardır. Bu veri setinde model başına 20.293 etiket tahmini üretilir. Bazı koşullar aynı metni ürettiğinden LLM önbelleği aynı girdiyi bir kez işler ve 11.600 benzersiz metin kalır. Eğitim yalnızca eğitim bölümünü görür. Prompt, model ve eğitim parametreleri doğrulamada belirlenir. Nihai test, kararlar sabitlendikten sonra değerlendirilir.

- **Macro-F1** birincil performans ölçüsüdür. Accuracy ve üç ayrı sınıf F1’ı eşlik eder. Biçim dışı veya etiketsiz bir LLM yanıtı yanlış tahmin olarak sayılır ve geçerlilik oranı ayrıca görünür.
- **Temiz girdiye göre düşüş**, temiz macro-F1 eksi ilgili bozulma koşulunun macro-F1’ıdır. Sistemler arasında macro-F1 ve accuracy farkları da hesaplanır.
- **Eşleştirilmiş bootstrap**, 2.000 yeniden örneklemede kaynak metin gruplarını seçer. Her tekrarda bütün sistemler ve dozlar aynı örneklemde ölçülür. Yüzdelik %95 aralıkları, eldeki eğitim koşularına koşulludur.
- **Hata incelemesi**, gerçekten düzenlenen metinlerde tahmin değişimlerini, özgün ve bozulmuş metni, referans etiketi ve iki tahmini içerir. Doz başına gerçekleşen kapsama ayrıca raporlanır.
- **Etiket denetimi** doğrulamadaki metinlerin duygu korumasını ölçer. İlk yan yana denetim ve yeni kör denetim ayrı tutulur. İnsan kararları, model eğitiminde kullanılan veri etiketlerini değiştirmez.
- **Yazılım testleri**, etiket eşlemesini, gruplu bölmeyi, bozulma üretiminin tekrar edilebilirliğini ve LLM önbelleğinin kesintiden devamını sınar. Bilge giriş noktası ve GGUF istek biçimi taklit servisle sınanır. Küçük encoder eğitimleri gerçek ağırlıklarla checkpoint yazma yolunu doğrular.

## FSMTSAD doğrulamasında tek kişilik kör denetim

Denetim tamamlandı. 180 çiftin tamamında aynı duygu seçildi. Özgün metinlerde 152/180 karar (%84,4) veri etiketiyle örtüştü. Bunlar iki ayrı ölçümdür. Ayrıntılı sonuçlar (`results/audit_v2_human/README.md`) tek değerlendiricinin kararlarını, koşul sayılarını ve karşılaştırmanın sınırlılıklarını içerir. Yapay zekâ sonuçları insan kararlarına eklenmedi.

### Etiketleme yönergesi

Excel dosyasını aç (`outputs/kor-denetim-v2/duygu_denetimi.xlsx`). A sütunundaki tek metni oku ve B sütunundaki sarı hücreden baskın duyguyu seç. C sütunu isteğe bağlı notlar için. Metin ve kimlik sütunlarını değiştirme. Bir metnin diğer sürümünü aramadan, yalnızca ekrandaki ifadeye göre karar ver. Yazım hatasının kendisi olumsuz duygu sayılmaz.

| Seçim | Karar |
| --- | --- |
| `negative` | Baskın duygu şikâyet, eleştiri veya hayal kırıklığı. |
| `neutral` | Anlaşılır bir aktarımda belirgin olumlu veya olumsuz tutum yok. |
| `positive` | Baskın duygu övgü, memnuniyet veya sevinç. |
| `uncertain` | Metin yeterince anlaşılmıyor ya da baskın duyguya güvenle karar verilemiyor. |

Dört hata türü × üç doz × üç veri sınıfı için hücre başına gerçekten değişmiş beş örnek seçildi. Her kaynak grubundan en fazla bir çift var. 180 çift 360 farklı satıra karışık yerleştirildi. Eşleşen iki satırın sıra numaraları arasında en az 30 fark var. Anahtar ayrı saklanıyor. Formda referans sınıfı, özgün veya bozulmuş sürüm bilgisi, hata türü ve doz gösterilmiyor. Önceki Excel’deki eşli gösterimin etkisini azaltmak için yeni metinler seçildi. Tek değerlendiriciyle alınan bu ölçüm değerlendiriciler arası uyum olarak sunulamaz.

Dosya tamamlandığında aşağıdaki komut tekil kimliklerden çiftleri geri kurar. Eksik, yinelenmiş veya yabancı kimlikleri, metin değişikliklerini ve geçersiz etiketleri reddeder. Bir tarafta bile `uncertain` varsa o çifti ayrı sayar. Koruma oranının paydası iki kararı da kesin olan çiftlerdir. `audit.json`, `paired_labels.csv` ve koşul bazında `label_audit_summary.csv` oluşturulur. Bu denetim için model tahminine gerek yoktur.

~~~powershell
$Python = ".\.venv-research\Scripts\python.exe"
& $Python -m robustness audit --data data/fsmtsad_v2 --input outputs/kor-denetim-v2/duygu_denetimi.xlsx --output results/audit_v2_human_recheck
~~~

`prepare` boş şablonu `review_blind.csv` olarak üretir. İstenirse `@oai/artifact-tool` kurulu bir Node ortamında `node scripts/build_review.mjs` ile Excel yeniden hazırlanabilir. Betik var olan Excel’i korur. Değerlendiriciye yalnızca Excel verilir. Eşleştirme anahtarı, etiketler, eğitim ve test dosyaları paylaşılmaz.

## Çalıştırma

`data/`, `results/` ve `outputs/` yerel çalışma dizinleridir. README'deki bu dizinlere giden bağlantılar, ilgili deney adımları çalıştırılmış yerel kopyalarda açılır.

Python 3.11 veya 3.12 kullanın. Bu çalışma alanında encoder ortamı `.venv-research` altında ve veri hazırlığı tamamlanmış durumda. Yeni ortam için aşağıdaki kurulum komutları kullanılabilir. CUDA sürümünü, NVIDIA sürücüsüne uygun resmî PyTorch paketinden seçin. [PyTorch kurulumu](https://pytorch.org/get-started/locally/)

~~~powershell
py -3.12 -m venv .venv-research
$Python = ".\.venv-research\Scripts\python.exe"
& $Python -m pip install -r requirements.txt

# Yalnızca veri henüz hazırlanmadıysa
& $Python -m robustness fetch --output data/upstream
& $Python -m robustness prepare --input data/upstream/fsmtsa.csv --pilot-ids protocol/pilot_ids.json --near-threshold 0.50 --output data/fsmtsad_v2

# Hazır veriyi kontrol etmek için
& $Python -m robustness verify --data data/fsmtsad_v2

# Yalnızca encoder ağırlıkları henüz indirilmediyse
hf download dbmdz/bert-base-turkish-cased config.json model.safetensors tokenizer_config.json vocab.txt --local-dir data/checkpoints/berturk
hf download dbmdz/electra-base-turkish-cased-discriminator config.json model.safetensors tokenizer_config.json vocab.txt --local-dir data/checkpoints/electra
~~~

### Encoder eğitimi

~~~powershell
& .\scripts\train_encoders.ps1 -Seeds 42 -Cpu
# CUDA kullanılabildiğinde, ayrı bir çıktı dizininde üç tohumlu koşu
& .\scripts\train_encoders.ps1 -Seeds 42,43,44 -Fp16 -Output results/encoders_v2_cuda
~~~

Betik tamamlanmış checkpoint’leri atlar ve aynı ayarlarla yarım kalmış koşuları kayıtlı checkpoint’ten sürdürür. Her koşunun `training.json` dosyasında ayarlar, `metadata.json` dosyasında en iyi doğrulama skoru ve `best/` altında model ile tokenizer bulunur. Tam eğitim süresi donanıma göre değişir.

### BİLGE entegrasyonu

#### Resmî ağırlıklarla değerlendirme

Resmî ağırlıkları indirmek için Hugging Face hesabıyla giriş yapıp yayımlayıcının lisans koşullarını onaylayın. Yayımlayıcı Transformers 5 gerektirdiği için encoder ortamı ayrı tutulur. [Bilge model kartı](https://huggingface.co/BILGEM-AI/Bilge-9B-base) · [Bilge Community License](https://bilge.gov.tr/license)

~~~powershell
py -3.12 -m venv .venv-bilge
$BilgePython = ".\.venv-bilge\Scripts\python.exe"
& $BilgePython -m pip install -r requirements-bilge.txt
& $BilgePython -m robustness llm --data data/fsmtsad_v2 --system bilge --split validation --limit 10 --output results/pilot_v2/bilge-hf.jsonl
~~~

Resmî dosyalar önceden indirildiyse `--model data/checkpoints/bilge-9b` seçeneği kullanılabilir. Tam hassasiyet için yeterli bellek gerekir.

#### GGUF ve yerel pilot

Kaiwen v0.2.0 Q4_K_M dönüşümünün 5,53 GB’lık dosyası `data/bilge/` altında. Boyutu ve SHA-256 özeti model kaydında (`data/bilge/provenance.json`) yer alıyor. `orthography-bilge-9b:q4_k_m` etiketi, SHA-256 ile doğrulanan dosyadan Ollama Create API ile oluşturuldu. [GGUF kaynağı](https://huggingface.co/kaiwen-technologies/Kaiwen-Bilge-9B-base-GGUF) · [Ollama içe aktarma](https://docs.ollama.com/import)

~~~powershell
ollama create orthography-bilge-9b:q4_k_m -f data/bilge/Modelfile
& $Python -m robustness llm --data data/fsmtsad_smoke --system bilge --bilge-ollama --ollama-context 1024 --split validation --output results/pilot/bilge-gguf.jsonl
~~~

Bu GGUF, `bilge` ön belirteçleyicisini tanıyan bir çalıştırıcı gerektiriyor. Kurulu Ollama 0.40.21 kayıt işlemini tamamladı, üretim çağrısı zaman aşımına uğradı. Ayrıca Ollama 0.40.18 ile gelen ayrı llama.cpp çalıştırıcısı, `bilge` ön belirteçleyicisini tanımadığını bildirdi. [Bilge ön belirteçleyici desteği](https://github.com/ggml-org/llama.cpp/pull/34408)

Ayrı CPU pilotunda aynı Kaiwen dosyası `llama-bpe` ön belirteçleyici seçeneğiyle açıldı. Bu iki ayırma kuralının farklı davrandığı kesme işaretli örüntüler, kontrol edilen 13 benzersiz pilot isteminde yoktu. Dört örnekte ortak Türkçe görev istemi, JSON şeması, 1.024 token bağlam ve sıcaklık 0 kullanıldı. Üç temiz örneğin tahmini sırasıyla `positive`, `negative`, `neutral` oldu. %20 ASCII koşulundaki nötr örnek de `neutral` döndü. Dört yanıt veri seti etiketiyle eşleşti. Bu küçük örneklem çalıştırma kontrolü içindir. Ham yanıtlar (`results/bilge_smoke/standalone_examples.jsonl`) · Pilot ayarları (`results/bilge_smoke/standalone_examples.meta.json`)

Ollama pilotu için `llama-bpe` kullanan AKYWorks Q4_K_M dönüşümü `orthography-bilge-9b-compat:q4_k_m` etiketiyle kaydedildi. Kaynak, GGUF SHA-256 ve Ollama manifest özeti uyumluluk kaydında (`data/bilge/provenance_compat.json`) yer alıyor. [AKYWorks dönüşümü ve belirteçleme farkı](https://huggingface.co/AKYWorks/AKYWorks-Bilge-9B-Base-GGUF)

Ollama 0.40.21, `data/fsmtsad_smoke` doğrulama pilotunda üç kaynak metnin temiz ve 12 bozulma koşulunu işledi. 39 koşul satırı 13 benzersiz girdi içeriyordu. Tüm JSON etiketleri geçerliydi ve veri setindeki etiketlerle eşleşti. Metnin gerçekten düzenlendiği 15 koşul satırında temiz girdiye göre tahmin değişmedi. Üç kaynak metinlik bu çalışma, yerel model yükleme ve değerlendirme zincirini doğrulayan bir işlev testidir. Pilot özeti (`results/bilge_smoke/ollama_compat_status.json`) · Tüm tahminler (`results/bilge_smoke/ollama_compat_validation.jsonl`) · Ayarlar (`results/bilge_smoke/ollama_compat_validation.meta.json`) · Örnek ham yanıtlar (`results/bilge_smoke/ollama_compat_examples.jsonl`)

~~~powershell
# Model etiketi henüz kayıtlı değilse
ollama pull hf.co/AKYWorks/AKYWorks-Bilge-9B-Base-GGUF:Q4_K_M
ollama create orthography-bilge-9b-compat:q4_k_m -f protocol/Modelfile.bilge-compat

& $Python -m robustness llm --data data/fsmtsad_smoke --system bilge --bilge-ollama --model orthography-bilge-9b-compat:q4_k_m --ollama-context 1024 --split validation --output results/pilot/bilge-compat.jsonl
~~~

### Yerel GPT-OSS 20B

[`gpt-oss:20b`](https://ollama.com/library/gpt-oss:20b) ağırlıkları Ollama ile indirilir. İndirmeden sonra sınıflandırma `127.0.0.1:11434/api/chat` üzerinden bilgisayarda yapılır. Bu yol OpenAI API anahtarı kullanmaz. `--system gpt-oss` yerel modele, `--system openai` ayrı bir ücretli GPT-6 Luna deneyine aittir.

Pilot ortak Türkçe görev tanımını, üç sınıfı ve JSON şemasını kullanır. GPT-OSS için [düşünme düzeyi](https://docs.ollama.com/capabilities/thinking) `low`, toplam üretim sınırı 768 token olarak ayarlanır. Yalnızca son yanıttaki `label` değerlendirilir. Modelin ara muhakemesi kaydedilmez. Model özeti, Ollama sürümü ve deney ayarları `gpt-oss.meta.json` içinde bulunur.

21 Aralık 2026’daki yerel denemede Ollama 0.40.21 ile MXFP4 sürümü kullanıldı. İlk yükleme ve yapay örnek kontrolü 69,2 saniye sürdü. Ardından 40 benzersiz doğrulama metni tek işçiyle 176,9 saniyede işlendi. Girdi başına ortalama süre 4,42 saniyeydi. Tüm istekler normal biçimde sonlandı ve 78 koşul satırının tamamına geçerli bir etiket atandı. Yapay örnek puanlara dahil edilmedi.

Önceki pilot klasörü hazırsa yalnızca GPT-OSS’u eklemek için proje kökünde şu komutları çalıştırın. Diğer modellerin kaydedilmiş tahminleri yeniden kullanılır.

~~~powershell
$Python = ".\.venv-research\Scripts\python.exe"
ollama pull gpt-oss:20b
& $Python -X utf8 -m scripts.llm_pilot --local gpt-oss
& $Python -X utf8 -m scripts.llm_pilot --summarize
~~~

### OpenCode üzerinden ücretsiz Jev 1.13

Jev, aynı `llm` komutu üzerinden çalışır. Makalede ayrı bir karar modeli olarak raporlanır. İstemci yalnızca OpenCode üzerinden `jev-1.13-free` modelini ister. [TurkishSentimentComparison istemcisiyle](https://github.com/urazkagangunes/TurkishSentimentComparison/blob/main/src/llm/jev_zero_shot_classifier.py) aynı `httpx==0.28.1` sürümünü, System One adresini ve 30 saniyelik zaman aşımını kullanır. `OPENCODE_API_KEY` tanımlıysa OpenCode isteğinde kullanılır, yoksa istek anahtarsız gönderilir. `TYPESAFE_API_KEY` kullanılmaz. [OpenCode belgeleri](https://opencode.ai/docs/console/models/#jev)

Her istekte tek bir metin `state` alanında dış servise iletilir. [Choice sorusu](https://docs.typesafe.ai/primitives/choice) diğer sistemlerle aynı Türkçe görev tanımını ve üç sınıfı kullanır. Referans ve denetim etiketleri, eş metin, gürültü türü, oran ve satır kimliği gönderilmez. Her yanıtta model kimliği, `usage.cost == 0` ve `usage.opencode.billing_source == "free"` doğrulanır. Doğrulama yapılamazsa yanıt kaydedilmeden koşu durur. Ücretli bir modele geçiş yoktur.

**Bağlantı kontrolü** için Windows’ta proje kökündeki `Jev_Kontrol.cmd` dosyasını açın. Bu kontrol, diğer projenin 26 Kasım 2026 tarihli TRSAv1 pilotundaki soruyu ve seçenek sırasını kullanır. O pilotta 30 istek anahtarsız ve sıfır maliyetle tamamlanmıştı. Bu geçmiş sonuç güncel erişimi garanti etmez. Kontrol yalnızca bir yapay cümle gönderir ve tanıyı `results/jev_connection.json` dosyasına yazar. Veri setini açmaz. Makale deneylerinde ortak görev tanımı korunur.

~~~powershell
# Jev_Kontrol.cmd ile aynı kontrol
& .\.venv-research\Scripts\python.exe -X utf8 -m scripts.check_jev --reference --output results/jev_connection.json

# Projenin ortak sorusuyla tek yapay örnek
& .\.venv-research\Scripts\python.exe -X utf8 -m scripts.check_jev
~~~

Başarılı kontrolde model, tahmin, `cost=0` ve `billing_source=free` görünür. `anonymous` ve `opencode_key` kullanılan bağlantı biçimini gösterir. Anahtar değeri rapora yazılmaz. `WinError 10013` bağlantının yerelde engellendiğini gösterir. HTTP 403 ise isteğin reddedildiğini gösterir, tek başına ret nedenini belirlemez. Kontrol çıktıları makale sonuçlarına eklenmez.

20 Aralık 2026’da Windows’ta `Jev_Kontrol.cmd` ile “Deneme ürünü beklentilerimi karşıladı, çok memnunum.” cümlesi gönderildi. `httpx/0.28.1` ve `trsav1_pilot` sorusuyla `jev-1.13-free` anahtarsız olarak `positive` yanıtını verdi. OpenCode bu istek için `billing_source=free` ve `cost=0` bildirdi. İlk `urllib` denemesinde görülen HTTP 403 bu istekte tekrarlanmadı. İstemci ve soru birlikte değiştiği için önceki reddin kesin nedeni bilinmiyor.

En fazla üç yeni doğrulama metniyle pilot çalıştırmak için şu komutu kullanın.

~~~powershell
& $Python -m robustness llm --data data/fsmtsad_v2 --system jev --split validation --limit 3 --output results/pilot_v2/jev-free.jsonl
~~~

İlk çalışmada sonuçlar `results/pilot_v2/jev-free.sqlite3` içine yazılır. Aynı komutu `--limit 3` olmadan çalıştırmak kalan doğrulama girdilerini tamamlar. Tüm benzersiz metinler işlendiğinde eşleşen 20.293 koşul satırı için JSONL ve model bilgilerini taşıyan `.meta.json` üretilir.

Birincil tahmin API’nin seçtiği etikettir. Olasılıklar, güven değeri ve token kullanımı SQLite kaydında saklanır. Güven puanı düşük diye örnek çıkarılmaz. Seçenekler dışındaki yanıt `invalid` sayılır. Beklenen yanıt yapısı eksikse veya model sürümü değişirse çalışma durur. `--seed` koşu kimliğinde kullanılır ve TypeSafe’e gönderilmez. Aynı isteğin farklı tohumlarla tekrarı bağımsız eğitim koşusu sayılmaz.

### Önceki komut satırı örnekleri

Bu bölüm eski tekil araçları belgeler. Aşağıdaki test ve çevrimiçi komutlar ikinci aşama çalıştırma sırasının dışındadır. [Güncel çalıştırma yönergesi](docs/ikinci_asama_calistirma.md) yalnızca doğrulama ve etiketleme adımlarını içerir.

Varsayılan bölüm `validation`. Nihai testi yalnızca ayarları sabitledikten sonra açıkça `--split test` ile çalıştırın. Aşağıdaki BERTurk örneğini her encoder ve tohum için tekrarlayın. LLM’lerde aynı çıktı yoluyla ikinci kez çalıştırmak kaydedilmiş girdilerden devam eder. `--limit` yalnızca yeni çağrıları sınırlar. GPT-6 Luna çağrısında `OPENAI_API_KEY` ortam değişkeni kullanılır.

~~~powershell
& $Python -m robustness predict --data data/fsmtsad_v2 --split test --model-dir results/six_v1/berturk-clean-42 --output results/predictions_v2/berturk-clean-42.jsonl
ollama pull llama3.1:8b
ollama pull deepseek-r1:8b-0528-qwen3-q4_K_M
& $Python -m robustness llm --data data/fsmtsad_v2 --split test --system llama --output results/predictions_v2/llama.jsonl
& $Python -m robustness llm --data data/fsmtsad_v2 --split test --system deepseek --output results/predictions_v2/deepseek.jsonl
& $Python -m robustness llm --data data/fsmtsad_v2 --split test --system gpt-oss --output results/predictions_v2/gpt-oss.jsonl
# İsteğe bağlı ücretli GPT-6 Luna deneyi
# & $Python -m robustness llm --data data/fsmtsad_v2 --split test --system openai --output results/predictions_v2/openai.jsonl
& $Python -m robustness llm --data data/fsmtsad_v2 --split test --system jev --output results/predictions_v2/jev-free.jsonl
& $BilgePython -m robustness llm --data data/fsmtsad_v2 --split test --system bilge --output results/predictions_v2/bilge.jsonl
& $Python -m robustness report --data data/fsmtsad_v2 --split test --predictions "results/predictions_v2/*.jsonl" --output results/report_v2
& $Python -m unittest discover -s tests -v
~~~

Rapor `metrics.csv`, `comparisons.csv`, `prediction_flips.csv`, `robustness_curves.svg` ve run bilgilerini içeren `report.json` dosyalarını yazar. Doğrulama sırasında `--split validation` ve testten ayrı tahmin dizinleri kullanın. Bir test alt örneklemi kullanılacaksa onu `prepare --test-per-class N` ile bir kez oluşturun ve bütün modelleri o aynı manifestoyla çalıştırın.

## İlk pilot sonrasında oluşturulan iş listesi

Güncel durma noktası [üçüncü aşama sonuçlarında](docs/ucuncu_asama.md) yer alıyor.

1. İnsan denetiminde veri etiketiyle ayrışan 28 örneği hata analizinde incelemek. Ana değerlendirmede yayımlanmış etiketleri sabit tutmak.
2. Dış pilotu genişletirken nötr ve belirsiz kararlarını ayıran örnekleri yönergeye eklemek. Yeni örneklemi ve karar kurallarını yeni model sonuçlarına bakmadan sabitlemek. Mevcut iki formu ve 300 kaynak etiketini korumak.
3. Bilge için nihai karşılaştırmada kullanılacak ağırlıkları, ön belirteçleyiciyi ve kod çözme yöntemini doğrulama kümesinde sabitlemek.
4. Pilotun ardından doğrulama kapsamını büyütmek. GPT-6 Luna erişimi sağlanırsa aynı doğrulama örnekleriyle ayrı bir deney yapmak. Ayarlar sabitlenince ortak test kümesinde dört encoder koşulunu, erişilebilen dil modellerini ve Jev karar modelini değerlendirmek.
5. Model ve doz bazında performans farklarını, güven aralıklarını ve tahmini değiştiren örnekleri analiz etmek. Bulguları ders raporu, sunum ve olası bir makale için hazırlamak.

