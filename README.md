# Robustness of Turkish Transformer Models Against Orthographic Noise

**Uraz Kağan Güneş · Deep Learning · Güz 2026**

Bu çalışma, Türkçe metinlerdeki yazım bozulmalarının üç sınıflı duygu analizine etkisini ölçer. Türkçe encoder’ların, genel amaçlı dil modellerinin ve TypeSafe Jev karar modelinin aynı özgün metinlere ve aynı bozulmuş varyantlara verdiği tahminler karşılaştırılır.

## Araştırma soruları

1. Türkçe karakterleri ASCII’ye dönüştürme, harf silme, harf ekleme ve harf tekrarından hangisi hangi dozda en fazla macro-F1 kaybına yol açıyor?
2. Eğitimde yazım gürültüsü uygulamak, bozulmuş girdilerdeki performansı ne kadar toparlıyor? Özgün girdilerdeki accuracy ve macro-F1 nasıl değişiyor?
3. Göreve ince ayar yapılmış Türkçe encoder’ların başarısı aynı örneklerde Llama, DeepSeek, OpenAI GPT, TÜBİTAK BİLGEM’in Bilge modeli ve TypeSafe Jev’e göre nasıl değişiyor?

## Çalışmanın durumu

| İş | Durum |
| --- | --- |
| FSMTSAD v2 | 15.616 metin, 9.002 grup. Üç bölüm çifti, üretilen varyantlar ve 42/43/44 eğitim artırımları [kontrolden geçti](results/label_audit_revised/denetim.md). |
| BERTurk ve Turkish ELECTRA ağırlıkları ve tokenizer dosyaları | `data/checkpoints/` altında hazır |
| Encoder eğitim altyapısı | Yerel PyTorch ve Transformers kurulu. BERTurk temiz ve ELECTRA artırımlı işlev denemeleri tamamlandı. |
| Encoder eğitimi | İlk bölmede tohum 42 ile dört pilot koşu tamamlandı. Yeni bölmenin eğitimi bekliyor. |
| Encoder doğrulaması | Aşağıdaki sonuçlar yalnızca ilk bölmeye ait. |
| Bilge-9B-base entegrasyonu | Transformers 5 ve yerel Ollama GGUF yolları eklendi. |
| Jev 1.13 Free | OpenCode üzerinden yalnızca `jev-1.13-free` kullanılır. Canlı denemede OpenCode anahtarsız isteğe HTTP 403 döndürdü. Console anahtarıyla erişim henüz doğrulanmadı. |
| Bilge-9B-base canlı pilotu | Ollama 0.40.21’de 13 benzersiz girdi işlendi ve 39 koşul satırı için geçerli etiket alındı. |
| Düzeltilmiş insan denetimi | Pilottaki 180 çiftte 161 aynı kesin duygu, 19 belirsiz çift ve 0 eksik karar var. [Düzeltmeler ve sızıntı raporu](results/label_audit_revised/denetim.md) |
| İnsan denetimi | [Yazarın doldurduğu formda](outputs/kor-denetim-v2/duygu_denetimi.xlsx) 360 karar tamamlandı. [Denetim sonuçları](results/audit_v2_human/README.md) 180 çiftte aynı etiket, 0 değişim ve 0 belirsiz çift gösterdi. |
| Yapay zekâ ile ek denetim | [Ayrı değerlendirmede](results/audit_v2_ai/README.md) 165 çiftte aynı kesin karar, 15 çiftte belirsizlik ve 0 farklı kesin karar kaydedildi. Bu tur insan denetimi sayılmadı. |
| Nihai test ve makale tablosu | Test tahmini henüz yapılmadı. Model ve denetim kararları doğrulamada sabitlenecek. |

Yerel Llama ve DeepSeek çağrılarında geçerli etiketler alındı. Bu küçük teknik denemeler deney sonucu olarak raporlanmaz. Eğitim, tahmin ve rapor dosyalarının konumları aşağıda verilmiştir.

### İlk bölmedeki pilot encoder eğitimi ve doğrulama

**Makale koşuları için `data/fsmtsad_v2` ve `results/encoders_v2` kullanılacak.** v2 testindeki 1.561 metnin 1.416’sı pilot eğitiminde yer aldı. Eski checkpoint’lerle v2 puanı hesaplanamaz. Aşağıdaki sonuçlar tarihsel karşılaştırma için saklandı. Yeni koşular orijinal temel ağırlıklardan başlayacak.

Tohum 42 ile her koşu 12.494 eğitim metni, üç epoch ve 2.343 optimizasyon adımı kullandı. Artırımlı koşullarda 5.891 metne yazım gürültüsü uygulandı. En iyi checkpoint dört koşuda da üçüncü epoch’tan geldi.

| Encoder | Eğitim | Temiz macro-F1 | Temiz accuracy | Gürültülü macro-F1 ortalaması | Kayıt |
| --- | --- | ---: | ---: | ---: | --- |
| BERTurk | Temiz | %90,14 | %90,13 | %89,70 | [Checkpoint bilgisi](results/encoders/berturk-clean-42/metadata.json) |
| BERTurk | Gürültü artırımlı | %89,75 | %89,75 | %89,62 | [Checkpoint bilgisi](results/encoders/berturk-augmented-42/metadata.json) |
| ELECTRA | Temiz | %90,38 | %90,39 | %89,85 | [Checkpoint bilgisi](results/encoders/electra-clean-42/metadata.json) |
| ELECTRA | Gürültü artırımlı | %90,51 | %90,52 | %89,81 | [Checkpoint bilgisi](results/encoders/electra-augmented-42/metadata.json) |

Dört checkpoint, 1.561 doğrulama metninden üretilen 20.293 eşleştirilmiş girdide FP32 ile puanlandı. Her model 11.624 benzersiz metin işledi. Gürültülü ortalamada on iki işlem ve doz koşuluna eşit ağırlık verildi.

- BERTurk için gürültü artırımı temiz macro-F1’ı −0,39 yüzde puan, gürültülü koşulların ortalamasını −0,07 yüzde puan değiştirdi.
- ELECTRA için gürültü artırımı temiz macro-F1’ı +0,13 yüzde puan, gürültülü koşulların ortalamasını −0,04 yüzde puan değiştirdi.

Her iki encoder için, temiz ve artırımlı eğitim arasındaki koşul bazlı macro-F1 farklarının %95 güven aralıkları sıfırı içeriyor. Bulgular tek eğitim tohumu ve ilk doğrulama kümesi için geçerlidir. Nihai test v2 eğitimi ve ayarların sabitlenmesini bekliyor.

[Eğitim günlüğü](results/encoders/logs/seed42-20261211-211750.out.log) · [Koşul metrikleri](results/encoder_validation/report_cuda/metrics.csv) · [Eşleştirilmiş karşılaştırmalar](results/encoder_validation/report_cuda/comparisons.csv) · [Tahmin değişimleri](results/encoder_validation/report_cuda/prediction_flips.csv) · [Dayanıklılık grafiği](results/encoder_validation/report_cuda/robustness_curves.svg)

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

[İlk taramada](results/label_audit_20261220/similarity_summary.json) bölümler arasında 0,50 ve üzerinde 1.719 karakter 4-gram eşleşmesi vardı. Yeni kurallarla bu çiftlerin tamamı kendi gruplarında tutuldu. [Pilotta incelenmiş kaynakların kimlikleri](protocol/pilot_ids.json) üzerinden, insanın gördüğü 172 metnin grupları yalnızca eğitime ayrıldı. Pilot doğrulama grupları da test dışında tutuldu. Sınıf oranları gözetilerek 7.204 grup eğitime, 899 grup doğrulamaya ve 899 grup teste atandı. [v2 manifestosu](data/fsmtsad_v2/manifest.json) sayımları, eşikleri, tohumları ve SHA-256 değerlerini saklar. [Resmî arşiv sürümü](https://github.com/kevserbusrazumberoglu/FSMTSAD/tree/1279faaf05fb288734f0f666bce42a48f92c2932) sabittir.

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
| OpenAI | `gpt-6-luna` | Responses API, zero-shot, reasoning effort `none` |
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

## Kör insan denetimi

Denetim tamamlandı. 180 çiftin tamamında aynı duygu seçildi. Özgün metinlerde 152/180 karar (%84,4) veri etiketiyle örtüştü. Bunlar iki ayrı ölçümdür. [Ayrıntılı sonuçlar](results/audit_v2_human/README.md) tek değerlendiricinin kararlarını, koşul sayılarını ve karşılaştırmanın sınırlılıklarını içerir. Yapay zekâ sonuçları insan kararlarına eklenmedi.

### Etiketleme yönergesi

[Excel dosyasını aç](outputs/kor-denetim-v2/duygu_denetimi.xlsx). A sütunundaki tek metni oku ve B sütunundaki sarı hücreden baskın duyguyu seç. C sütunu isteğe bağlı notlar için. Metin ve kimlik sütunlarını değiştirme. Bir metnin diğer sürümünü aramadan, yalnızca ekrandaki ifadeye göre karar ver. Yazım hatasının kendisi olumsuz duygu sayılmaz.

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

Kaiwen v0.2.0 Q4_K_M dönüşümünün 5,53 GB’lık dosyası `data/bilge/` altında. Boyutu ve SHA-256 özeti [model kaydında](data/bilge/provenance.json) yer alıyor. `orthography-bilge-9b:q4_k_m` etiketi, SHA-256 ile doğrulanan dosyadan Ollama Create API ile oluşturuldu. [GGUF kaynağı](https://huggingface.co/kaiwen-technologies/Kaiwen-Bilge-9B-base-GGUF) · [Ollama içe aktarma](https://docs.ollama.com/import)

~~~powershell
ollama create orthography-bilge-9b:q4_k_m -f data/bilge/Modelfile
& $Python -m robustness llm --data data/fsmtsad_smoke --system bilge --bilge-ollama --ollama-context 1024 --split validation --output results/pilot/bilge-gguf.jsonl
~~~

Bu GGUF, `bilge` ön belirteçleyicisini tanıyan bir çalıştırıcı gerektiriyor. Kurulu Ollama 0.40.21 kayıt işlemini tamamladı, üretim çağrısı zaman aşımına uğradı. Ayrıca Ollama 0.40.18 ile gelen ayrı llama.cpp çalıştırıcısı, `bilge` ön belirteçleyicisini tanımadığını bildirdi. [Bilge ön belirteçleyici desteği](https://github.com/ggml-org/llama.cpp/pull/34408)

Ayrı CPU pilotunda aynı Kaiwen dosyası `llama-bpe` ön belirteçleyici seçeneğiyle açıldı. Bu iki ayırma kuralının farklı davrandığı kesme işaretli örüntüler, kontrol edilen 13 benzersiz pilot isteminde yoktu. Dört örnekte ortak Türkçe görev istemi, JSON şeması, 1.024 token bağlam ve sıcaklık 0 kullanıldı. Üç temiz örneğin tahmini sırasıyla `positive`, `negative`, `neutral` oldu. %20 ASCII koşulundaki nötr örnek de `neutral` döndü. Dört yanıt veri seti etiketiyle eşleşti. Bu küçük örneklem çalıştırma kontrolü içindir. [Ham yanıtlar](results/bilge_smoke/standalone_examples.jsonl) · [Pilot ayarları](results/bilge_smoke/standalone_examples.meta.json)

Ollama pilotu için `llama-bpe` kullanan AKYWorks Q4_K_M dönüşümü `orthography-bilge-9b-compat:q4_k_m` etiketiyle kaydedildi. Kaynak, GGUF SHA-256 ve Ollama manifest özeti [uyumluluk kaydında](data/bilge/provenance_compat.json) yer alıyor. [AKYWorks dönüşümü ve belirteçleme farkı](https://huggingface.co/AKYWorks/AKYWorks-Bilge-9B-Base-GGUF)

Ollama 0.40.21, `data/fsmtsad_smoke` doğrulama pilotunda üç kaynak metnin temiz ve 12 bozulma koşulunu işledi. 39 koşul satırı 13 benzersiz girdi içeriyordu. Tüm JSON etiketleri geçerliydi ve veri setindeki etiketlerle eşleşti. Metnin gerçekten düzenlendiği 15 koşul satırında temiz girdiye göre tahmin değişmedi. Üç kaynak metinlik bu çalışma, yerel model yükleme ve değerlendirme zincirini doğrulayan bir işlev testidir. [Pilot özeti](results/bilge_smoke/ollama_compat_status.json) · [Tüm tahminler](results/bilge_smoke/ollama_compat_validation.jsonl) · [Ayarlar](results/bilge_smoke/ollama_compat_validation.meta.json) · [Örnek ham yanıtlar](results/bilge_smoke/ollama_compat_examples.jsonl)

~~~powershell
# Model etiketi henüz kayıtlı değilse
ollama pull hf.co/AKYWorks/AKYWorks-Bilge-9B-Base-GGUF:Q4_K_M
ollama create orthography-bilge-9b-compat:q4_k_m -f data/bilge/Modelfile.compat

& $Python -m robustness llm --data data/fsmtsad_smoke --system bilge --bilge-ollama --model orthography-bilge-9b-compat:q4_k_m --ollama-context 1024 --split validation --output results/pilot/bilge-compat.jsonl
~~~

### OpenCode üzerinden ücretsiz Jev 1.13

Jev, aynı `llm` komutu üzerinden çalışır. Makalede ayrı bir karar modeli olarak raporlanır. İstemci yalnızca `jev-1.13-free` modelini ister. OpenCode modeli sınırlı süre için ücretsiz listeliyor ve System One uç noktası için Console anahtarı belgeliyor. `OPENCODE_API_KEY` mevcutsa istemci yalnızca OpenCode isteğine ekler. Anahtarsız istek HTTP 401 veya 403 döndürürse Console anahtarıyla erişimi sınayın. [OpenCode belgeleri](https://opencode.ai/docs/console/models/#jev) · [Örnek uygulama](https://github.com/urazkagangunes/TurkishSentimentComparison/blob/main/src/llm/jev_zero_shot_classifier.py)

Her istekte tek bir metin `state` alanında dış servise iletilir. [Choice sorusu](https://docs.typesafe.ai/primitives/choice) diğer sistemlerle aynı Türkçe görev tanımını ve üç sınıfı kullanır. Referans ve denetim etiketleri, eş metin, gürültü türü, oran ve satır kimliği gönderilmez. Her yanıtta model kimliği, `usage.cost == 0` ve `usage.opencode.billing_source == "free"` doğrulanır. Doğrulama yapılamazsa yanıt kaydedilmeden koşu durur. Ücretli bir modele geçiş yoktur.

Bağlantıyı veri setini açmadan tek bir yapay örnekle kontrol etmek için aşağıdaki komutu proje kökünde çalıştırın. Başarılı çağrı model kimliğini, tahmini, maliyeti ve faturalandırma kaynağını gösterir. Bu kontrol araştırma sonuçlarına yazılmaz.

~~~powershell
& .\.venv-research\Scripts\python.exe -X utf8 -m scripts.check_jev
~~~

En fazla üç yeni doğrulama metniyle pilot çalıştırmak için şu komutu kullanın.

~~~powershell
& $Python -m robustness llm --data data/fsmtsad_v2 --system jev --split validation --limit 3 --output results/pilot_v2/jev-free.jsonl
~~~

İlk çalışmada sonuçlar `results/pilot_v2/jev-free.sqlite3` içine yazılır. Aynı komutu `--limit 3` olmadan çalıştırmak kalan doğrulama girdilerini tamamlar. Tüm benzersiz metinler işlendiğinde eşleşen 20.293 koşul satırı için JSONL ve model bilgilerini taşıyan `.meta.json` üretilir.

Birincil tahmin API’nin seçtiği etikettir. Olasılıklar, güven değeri ve token kullanımı SQLite kaydında saklanır. Güven puanı düşük diye örnek çıkarılmaz. Seçenekler dışındaki yanıt `invalid` sayılır. Beklenen yanıt yapısı eksikse veya model sürümü değişirse çalışma durur. `--seed` koşu kimliğinde kullanılır ve TypeSafe’e gönderilmez. Aynı isteğin farklı tohumlarla tekrarı bağımsız eğitim koşusu sayılmaz.

### Nihai tahminler ve rapor

Varsayılan bölüm `validation`. Nihai testi yalnızca ayarları sabitledikten sonra açıkça `--split test` ile çalıştırın. Aşağıdaki BERTurk örneğini her encoder ve tohum için tekrarlayın. LLM’lerde aynı çıktı yoluyla ikinci kez çalıştırmak kaydedilmiş girdilerden devam eder. `--limit` yalnızca yeni çağrıları sınırlar. GPT-6 Luna çağrısında `OPENAI_API_KEY` ortam değişkeni kullanılır.

~~~powershell
& $Python -m robustness predict --data data/fsmtsad_v2 --split test --model-dir results/encoders_v2/berturk-clean-42 --output results/predictions_v2/berturk-clean-42.jsonl
ollama pull llama3.1:8b
ollama pull deepseek-r1:8b-0528-qwen3-q4_K_M
& $Python -m robustness llm --data data/fsmtsad_v2 --split test --system llama --output results/predictions_v2/llama.jsonl
& $Python -m robustness llm --data data/fsmtsad_v2 --split test --system deepseek --output results/predictions_v2/deepseek.jsonl
& $Python -m robustness llm --data data/fsmtsad_v2 --split test --system openai --output results/predictions_v2/openai.jsonl
& $Python -m robustness llm --data data/fsmtsad_v2 --split test --system jev --output results/predictions_v2/jev-free.jsonl
& $BilgePython -m robustness llm --data data/fsmtsad_v2 --split test --system bilge --output results/predictions_v2/bilge.jsonl
& $Python -m robustness report --data data/fsmtsad_v2 --split test --predictions "results/predictions_v2/*.jsonl" --output results/report_v2
& $Python -m unittest discover -s tests -v
~~~

Rapor `metrics.csv`, `comparisons.csv`, `prediction_flips.csv`, `robustness_curves.svg` ve run bilgilerini içeren `report.json` dosyalarını yazar. Doğrulama sırasında `--split validation` ve testten ayrı tahmin dizinleri kullanın. Bir test alt örneklemi kullanılacaksa onu `prepare --test-per-class N` ile bir kez oluşturun ve bütün modelleri o aynı manifestoyla çalıştırın.

## Sıradaki işler

1. İnsan denetiminde veri etiketiyle ayrışan 28 örneği hata analizinde incelemek. Ana değerlendirmede yayımlanmış etiketleri sabit tutmak.
2. v2 bölmesiyle dört encoder koşulunu temel ağırlıklardan 42 tohumuyla yeniden eğitmek. Hesaplama elverdiğinde aynı deneyleri 43 ve 44 ile tekrarlamak.
3. Bilge için nihai karşılaştırmada kullanılacak ağırlıkları, ön belirteçleyiciyi ve kod çözme yöntemini doğrulama kümesinde sabitlemek.
4. Jev entegrasyonunu canlı doğrulamada kontrol etmek. Ayarlar sabitlenince ortak test kümesinde dört encoder koşulunu, dört dil modelini ve Jev karar modelini değerlendirmek.
5. Model ve doz bazında performans farklarını, güven aralıklarını ve tahmini değiştiren örnekleri analiz etmek. Bulguları ders raporu, sunum ve olası bir makale için hazırlamak.

