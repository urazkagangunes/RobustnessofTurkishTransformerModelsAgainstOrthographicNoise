# Üçüncü aşamayı doğrulama

**23 Aralık 2026** · [Protokol](ikinci_asama.md) · [Sonuçlar](ucuncu_asama.md) · [İnsan denetimi](dis_denetim_v2.md)

Bu kılavuz mevcut tahminleri kontrol etmek içindir. Aşağıdaki komutlar modeli yeniden çalıştırmaz ve metin göndermez. Proje kökünde PowerShell kullanılır. Ham metinler, dönüşler, model dosyaları ve satır bazındaki sonuçlar yerel çalışma alanında kalır.

## Dosyalar

| Konum | Amaç |
|---|---|
| [Sabit kayıt](../protocol/phase2_lock.json) | 22 Aralık tarihli 302 dosya ve 36 ağırlığın SHA-256 özetleri |
| [Teslim kaydı](../results/phase3/intake.json) | Form özetleri ve teslim edilen B sayfası ile boş B sayfası arasındaki ayrım |
| [Örneklem denetimi](../results/phase3/coverage.json) | Bölüm büyüklüğü, etiket sayıları, grup ayrıklığı, ortak örneklem özeti |
| [Test denetimi](../results/phase3/verified_test.json) | FSMTSAD tahmin ve toplu çıktı özetleri |
| [Dış denetim](../results/phase3/verified_external.json) | TRSAv1 tahmin ve toplu çıktı özetleri |
| [İnsan denetimi](../results/phase3/verified_review.json) | İki bağımsız yanıt, çift eşleştirme kontrolü ve ana sonuç karşılaştırması |
| [Toplu CSV](../results/phase3/overview.csv) | 27 model ve yöntem birleşimi için 0–1 ölçeğinde sonuçlar |

## Özgün girdilerin korunması

Teslim edilen B sayfası yanıtlar ve gösterim kodu içeriyordu. Orijinal klasöre yazılmadan, [hazırlık betiği](../phase3/prepare.py) ile `results/phase3/run` altında ayrı bir çalışma dizini kuruldu. İki boş form dondurulan koddan yeniden üretildi. Yeniden üretilen iki dosyanın da özetleri önceden kaydedilmiş özetlerle eşleşti. Çalışma dizinindeki kod, temel girdiler ve tahmin ortamı orijinal kilide karşı doğrulandı. Kök dizindeki dolu B sayfası nedeniyle kilit denetimi çalışma kopyasında yapılır.

Çalışma dizinindeki büyük ağırlık dosyaları aynı diskteki özgün dosyalara sabit bağlantılardır. Bu dosyaları yalnızca okumak için kullanın. Buraya eğitim çıktısı yazmak özgün ağırlıkları etkileyebilir. Test sırasında mevcut 36 encoder ağırlığı kullanıldı. Karakter SVM eğitim bölümünden sabit kuralla kuruldu. Denetim kaydının SHA-256 özeti aşağıdadır.

~~~text
4e49c711741a9715e3c52039fdebfecf65a94c25ecc2a3f3ebffe9b0c7618c20
~~~

## Sonuçları yeniden kontrol etme

~~~powershell
$python = (Resolve-Path ".\.venv-research\Scripts\python.exe").Path
$morph = "$HOME\PycharmProjects\TurkishSentimentComparison\.venv\Lib\site-packages"
$env:OPENBLAS_NUM_THREADS = "1"
$env:MKL_NUM_THREADS = "1"
$env:HF_HUB_OFFLINE = "1"
& $python -B -X utf8 -m phase3.coverage
& $python -B -X utf8 -m phase3.verify external
& $python -B -X utf8 -m phase3.verify test
& $python -B -X utf8 -m phase3.tables
& $python -B -X utf8 -m unittest phase3.test_audit
& $python -B -X utf8 -m unittest discover -s tests
Push-Location -LiteralPath "results/phase3/run"
try {
    & $python -B -X utf8 -u -m scripts.phase2_lock --morph-packages $morph
    node.exe tests/check_review_form.cjs
} finally {
    Pop-Location
}
~~~

[Bağımsız hesap](../phase3/verify.py) her dosyada kimlik, grup, etiket, ağırlık özeti ve tahmin özetini kontrol eder. Üç sınıfın karışıklık sayımlarından macro-F1 ve doğruluğu tekrar çıkarır. Özgün tahminlerin varyantlara doğru taşındığını, tohum ortalamalarını, örnek standart sapmalarını ve ikili farkları doğrular. Betik yeniden örnekleme dağılımını ikinci kez hesaplamaz. Aralıklar ve p değerleri dondurulan analiz kodundan gelir.

## Çalıştırma sırası ve kapsam

1. `phase3.prepare` teslimleri kontrol etti. Dondurulmuş `scripts.phase2_benchmark` komutu her değerlendirme öncesi protokolü doğruladı. Sadece yerel süreçte GPU 0 seçildi. Ortamın kalıcı ayarları değiştirilmedi.
2. `score` işlemi dış veri için dört modeli, FSMTSAD için ayrı CPU ve GPU süreçlerinde karakter SVM ile üç encoder'ı çalıştırdı. Aynı model, tohum ve bölüm için tamamlanan tahminler yeniden üretilmedi. Her iki panelde 81 dosya var.
3. Bağımsızlık teyidinden önceki dış kaynak tabloları `results/phase3/forms/preconfirmation` altında korundu. Teyit sonrası `scripts.phase2_review` ile iki gerçek JSON birleştirildi. `analyze` kayıtlı tahminlere ikinci referansı ekledi. Dört eski tablonun dosya özetleri aynı kaldı. `phase3.form_sensitivity independent` ile ayrı yapılan eşleştirme de aynı 270 satırı verdi. Ön teyit klasörleri tarihsel kayıt içindir.
4. Testte `prepare` işlemi dondurulan örnekleme kuralıyla 300 grubun 3.900 sürümünü seçti. Dört modelin A kolundaki 12 tahmin dosyası aynı örneklemle eşleştirildi. [Ortak örneklem özeti](../results/phase3/evaluation/test/shared/manifest.json) 2.280 farklı metin içeriyor. Canlı LLM sorgusu yoktur.
5. `analyze` testte 12 hücrenin ortalamasını, eşleşmiş davranış ve biçimbilim ölçümlerini, 23 protokol karşılaştırmasını ve belirsizlik aralıklarını hesapladı. Sonraki aşamalarda bu test sonuçlarına bakılarak değiştirilen yöntemler keşifsel olarak ayrılmalıdır.
