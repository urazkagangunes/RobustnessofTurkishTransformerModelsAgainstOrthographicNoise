# İkinci aşama için uygulama kılavuzu

**Durma noktası** · [Bilimsel protokol](ikinci_asama.md) ve iki bağımsız form hazır. Sırada iki değerlendiricinin kendi kararlarını vermesi var. Bu kılavuzdaki işlemler nihai testte tahmin üretmez ve metinleri bir servise göndermez.

## Formları dolduracak iki kişi için

| Kişi | Bilgisayarda açılacak dosya | Tamamlanınca indirilecek dosya |
|---|---|---|
| İlk değerlendirici | [denetim_A.html](../outputs/dis-denetim-v2/denetim_A.html) | `denetim_v2_A_525.json` |
| İkinci değerlendirici | [denetim_B.html](../outputs/dis-denetim-v2/denetim_B.html) | `denetim_v2_B_525.json` |

Her kişi yalnızca kendi HTML dosyasını tarayıcıda açar. İki form aynı 175 çifti farklı sıralarda gösterir. Önceki 300 çift bu çalışmaya dahil edilmedi. HTML dosyaları gerçek kullanıcı yorumları içerir. Bunları herkese açık bağlantılara, çevrimiçi çeviri araçlarına veya sohbet botlarına yüklemeyin. İkinci form kimseye otomatik olarak iletilmedi.

1. **Birinci oturumda** 175 yorumu tek tek değerlendir. Duyguyu yazım kalitesinden bağımsız seç. Klavyedeki 1–4 tuşları da kullanılabilir. İlk oturum bitince yedek indir ve ara ver.
2. **İkinci oturumda** 175 yorumu daha değerlendir. Diğer kişinin seçimlerini öğrenmeden çalış. Metinler tek başına değerlendirilir. Duygu kararlarını üçüncü oturuma geçmeden önce kontrol et. Geçişi onaylayınca bu 350 karar kilitlenir.
3. **Üçüncü oturumda** 175 çifti karşılaştır. Öneri bağlamda yazım açısından uygun mu? Yazarın anlamı ve tutumu korunmuş mu? Her soruda ayrı ayrı evet, hayır veya emin değilim seç.
4. **525 / 525** göründüğünde “Tamamlanmış yanıtları indir” düğmesini kullan. Form başına 350 duygu ve 350 kalite kararı bulunur. JSON dosyası yorum metinlerini içermez. A ve B dosyalarını birleştirme adımına kadar ayrı tut.

### Karar örnekleri

Aşağıdaki örnekler yönerge için yazıldı. Etiketlenecek yorumlardan alıntı yapılmadı.

| Örnek | Karar ve gerekçe |
|---|---|
| “Ürünü iki gündür kullanıyorum.” | Nötr. Metin kullanım süresini bildirmektedir. |
| “Neyse, sen zaten anladın.” | Belirsiz. Tutumu çözmek için gereken bağlam eksik. |
| “Hızlı geldi ama çalışmıyor, iade edeceğim.” | Olumsuz. Son değerlendirmede memnuniyetsizlik baskın. |
| “Geç geldi ama kalitesine bayıldım.” | Olumlu. Memnuniyet baskın. |

İki tutum açıkça dengeliyse nötr seç. Bağlam, ironi veya anlaşılmayan ifadeler karar vermeyi engelliyorsa belirsiz seç. Öneri yalnızca anlatımı güzelleştiriyorsa gerçekten bir yazım hatası düzeltip düzeltmediğini ayrıca düşün. Bir olumsuzluk ekinin kaybı anlamı tersine çevirebilir. Bir sorudaki kararı diğerine otomatik taşıma.

### Ara verme ve devam

Tarayıcı ilerlemeyi yerel olarak kaydetmeye çalışır. Dosya taşındığında veya gizli pencerede yerel kayıt kaybolabilir. Her molada “Yedek indir” ile ara kayıt al. Aynı formda “Yedek yükle” ile devam et. Formlar sürüm ve değerlendirici kimliğini denetler. Yanlış kişiye ait yedek kullanılamaz. Kaynak etiketlerini, model tahminlerini veya diğer kişinin yanıtlarını değerlendirme sırasında açma.

## Araştırmacı için

Komutlar proje kökünde PowerShell içindir. Deney ortamı Python 3.12.14 kullanıyor. Ana ortam `.venv-research`. NlpToolkit bileşenleri bu makinedeki diğer projenin çevrimdışı kurulumundan okunur. Bu dizin yalnızca biçimbilim çözümlemesinde arama yoluna eklenir. [Sürümler](../protocol/phase2_lock.json) ve [kurulum bağımlılıkları](../requirements-transfer.txt) kayıtlıdır.

~~~powershell
$python = ".\.venv-research\Scripts\python.exe"
$morph = "$HOME\PycharmProjects\TurkishSentimentComparison\.venv\Lib\site-packages"
$source = "$HOME\PycharmProjects\TurkishSentimentComparison\datasets\Modified\sentence_sentiment"
$env:OPENBLAS_NUM_THREADS = "1"
$env:MKL_NUM_THREADS = "1"
& $python -B -X utf8 -u -m scripts.phase2_lock --morph-packages $morph
& $python -B -X utf8 -m unittest discover -s tests
node.exe tests/check_review_form.cjs
~~~

Kilit, veri manifestolarını, analiz kodunu, insan formlarını ve 36 ağırlığı doğrular. FSMTSAD test özeti önceki manifestodan alınır. Kilit oluşturma sırasında test girdileri yüklenmez. Ana dosyalardaki içerik değişikliği, satır sonları dahil, SHA-256 denetimini etkiler. Mevcut kilit otomatik olarak yenilenmez. Dosyalar GitHub'a gönderilmedi. Çalışmayı taşırken yerel veri, ağırlıklar ve kaydedilmiş doğrulama çıktıları gerekir.

### İki gerçek yanıt hazır olduğunda

Aşağıdaki komut yalnızca doldurulmuş iki formun kararlarını birleştirir. Dosyaların indirilenler dizininde özgün adlarıyla durduğu varsayılır.

~~~powershell
& $python -B -X utf8 -m scripts.phase2_review --returns "$HOME\Downloads\denetim_v2_A_525.json" "$HOME\Downloads\denetim_v2_B_525.json"
~~~

`outputs/dis-denetim-v2/double/summary.json` iki değerlendiricinin uyumunu, Cohen κ değerlerini, durum sayılarını, uygun çiftleri ve girdi özetlerini içerir. `decisions.jsonl` satır bazındaki kararları içerir. Eksik veya aynı değerlendiriciye ait iki yanıt reddedilir. Var olan sonuç klasörüne yazılmaz. Tek kişinin yanıtından ikili uyum üretilmez. Bu işlem model çalıştırmaz.

### Yalnızca doğrulama provası

~~~powershell
& $python -B -X utf8 -u -m scripts.phase2_benchmark prepare
& $python -B -X utf8 -u -m scripts.phase2_benchmark replay
& $python -B -X utf8 -u -m scripts.phase2_benchmark analyze --morph-packages $morph
~~~

`prepare` 300 doğrulama grubunu seçer ve mevcut A tahminlerini eşleştirir. `replay` küçük pilotun saklanmış yanıtlarıyla dokuz sistemin birleştirilmesini sınar. `analyze` 81 mevcut doğrulama tahmin dosyasını denetler. Bu üç komut yeni LLM çağrısı yapmaz.

| Yerel çıktı | İçerik |
|---|---|
| [grid.csv](../results/phase2a/evaluation/validation/grid.csv) | 27 model ve yöntem birleşimi için özgün, gürültülü ve ortak uzunluk değerleri |
| [conditions.csv](../results/phase2a/evaluation/validation/conditions.csv) ve [seeds.csv](../results/phase2a/evaluation/validation/seeds.csv) | Hücreler, değişen metinler, paydalar, sınıf puanları ve tohum sonuçları |
| [tests.csv](../results/phase2a/evaluation/validation/tests.csv) | 23 eşleştirilmiş karşılaştırma, %95 aralık ve Holm düzeltmesi |
| [joint.csv](../results/phase2a/evaluation/validation/joint.csv) ve [regions.csv](../results/phase2a/evaluation/validation/regions.csv) | Beş sürümde ortak doğruluk, kök ve ek farkları |
| [restoration.csv](../results/phase2a/evaluation/validation/restoration.csv) ve [subgroups.csv](../results/phase2a/evaluation/validation/subgroups.csv) | Sözcük geri kazanımı ve tanısal alt gruplar |
| [Ortak örneklem](../results/phase2a/evaluation/validation/shared/manifest.json) ve [küçük pilot provası](../results/phase2a/evaluation/validation/pilot_replay/comparison.csv) | 3.900 satırlık hazırlık ile ayrı 78 satırlık kayıt kontrolü |
| [Eski pilot](../results/phase2a/statistics/contrasts.csv) ve [güç senaryoları](../results/phase2a/statistics/power.csv) | Ana örneklem kararında kullanılan veriler |
| [Kaynak taraması](../results/phase2a/sources/capacity.csv) ve [örtüşmeler](../results/phase2a/sources/overlap.csv) | Dosya bazında kapasite ve ortak anahtar sayıları |
| [Yeni örneklem manifestosu](../results/phase2b_v2/manifest.json) | Kotalar, tanı dağılımı ve özetler. Tahmin içermez. |

### Örneklem oluşturmayı ayrı dizinde tekrarlama

Mevcut formlar doğrudan kullanılabilir. Aşağıdaki adımlar yalnızca yerel tekrar üretim denetimi içindir. Yeni bir hedef dizin seçilir. Aynı girdilerle elde edilen `main.jsonl`, `diagnostic.jsonl` ve `audit.jsonl` özetleri geçerli manifestoyla aynı olmalıdır. İlk taslak `results/phase2b` kullanımdan kaldırıldı.

~~~powershell
$copy = "results/phase2_replication"
& $python -B -X utf8 -u -m scripts.phase2_stats --out "$copy/statistics"
& $python -B -X utf8 -u -m scripts.phase2_sources --folder $source --out "$copy/sources"
& $python -B -X utf8 -u -m scripts.phase2_panel --folder $source --morph-packages $morph --planning "$copy/statistics/power.csv" --out "$copy/panel"
& $python -B -X utf8 -m scripts.phase2_review --panel "$copy/panel" --out "$copy/forms"
~~~

## Sonraki aşamanın sınırı

Bu aşamada nihai değerlendirme veya canlı LLM sorgusu yürütülmez. Yeni çalıştırıcı `validation` ile başlar. `test` ve `external` için ayrıca açma seçeneği ve geçerli protokol özeti gerekir. Eski bağımsız araçlarda aynı koruma yoktur. Çevrimiçi hizmete aktarım ayrıca izin gerektirir. Kurala uymayan bir sağlayıcı, nedenini kaydederek ortak tablonun dışında kalır.

Daha sonra nihai değerlendirme yetkilendirildiğinde, insan denetim sonuçları ve dosya özetleri önce kontrol edilir. Ana dış sonuç, önerilen düzeltmeyle farkın farkı, denetlenen alt küme ve kontrollü test ayrı raporlanır. Teknik kesintilerde aynı ayarlarla eksik kayıtlar tamamlanır. Değiştirilen bir yöntem yeni sürümle kayıt altına alınır.
