# Dördüncü aşama · Ortak FSMTSAD karşılaştırması

[Dokuz sistemin tabloları](dorduncu_asama_tum.md) · [Sabit protokol](ikinci_asama.md) · [Çıkarım ayarları](../protocol/phase2_inference.json) · [Ana test sonuçları](ucuncu_asama.md)

## 27 Aralık 2026 · Dokuz sistemin sonuçları

**Beş dil modelinin de gürültülü macro-F1 ortalaması, aynı 300 grupta BERTurk A'nın gerisinde kaldı.** Jev 82,51, BERTurk 91,24 aldı. Yuvarlamadan önce hesaplanan Jev − BERTurk farkı −8,72 puan (%95 güven aralığı −12,88 ile −4,67, Holm p = 0,0008). Dil modelleri içinde en yüksek gürültülü puan Llama'da 82,87 oldu. Protokolde dil modelleri arasında ikili üstünlük sınamaları planlanmadı.

Jev'in özgün puanı 82,69 ve ortalama kaybı 0,17 puandı. Model 3.600 gürültü satırının 97'sinde (%2,69) etiketini değiştirdi. 51 doğru tahmin bozulurken 46 yanlış tahmin düzeldi. Küçük ortalama kayıp, iki yöndeki değişimlerin birbirini kısmen dengelemesiyle birlikte görülüyor.

Beş dil modelinin her birinde 2.280 geçerli yanıt alındı. 17 tahmin dosyasındaki 66.300 satır ve sekiz eşleştirilmiş karşılaştırma doğrulandı. [Sekiz sistemli ara rapordaki](dorduncu_asama_yerel.md) puanlar, farklar, aralıklar ve ham p değerleri aynen korundu. Jev'in ölçülen p değeri düzeltmeye girince BERTurk'a karşı Holm p değerleri ELECTRA için 0,6554 ve TurkishBERTweet için 0,0190 oldu. 0,05 eşiğindeki kararlar değişmedi.

## 23 Aralık 2026 · Yerel bulgular

**Dört yerel dil modelinin tamamı, gürültülü puan ortalamasında BERTurk A'nın gerisinde kaldı.** Aynı 300 grupta BERTurk A 91,24 puan aldı. En yüksek yerel dil modeli puanı Llama 3.1 8B'de 82,87 oldu. Llama ile BERTurk arasındaki fark −8,37 puandı (%95 güven aralığı −12,27 ile −4,63). Dört dil modelinin de BERTurk'a karşı Holm düzeltmeli p değeri 0,0008 oldu. Dil modellerinin kendi aralarındaki sıralaması betimseldir.

ELECTRA'nın 91,60 puanlık ortalaması BERTurk'tan 0,36 puan yüksekti. Farkın %95 güven aralığı −1,15 ile +1,93 puan arasında (Holm p = 1,0000). Bu sonuç iki modelden birinin üstünlüğünü göstermiyor.

GPT-OSS'un gürültülü puanı özgün puanından 0,47 puan yüksekti. Model 3.600 koşul satırının 198'inde özgün tahminini değiştirdi. 99 yanlış tahmin doğruya, 84 doğru tahmin yanlışa, 15 yanlış tahmin başka bir yanlışa dönüştü. Dolayısıyla küçük ortalama artışın arkasında iki yönde de değişimler var. Bu sayılar tekrarlanan koşul satırlarını içerir ve bağımsız kaynak sayısı olarak kullanılamaz.

Yerel çalışmada 9.120 farklı model ve metin eşleşmesi için geçerli yanıt kaydedildi. Sunucu uzunluk nedeniyle kesilen yanıt bildirmedi. 16 tahmin dosyasındaki 62.400 satır doğrulandı. Yedi farkın güven aralıkları, standart hataları ve iki yönlü p değerleri ikinci bir hesapla yeniden üretildi. Jev ilk gün yanıt vermediği için bu ara raporda yer almadı.

## Kapsam

Deney, aynı Türkçe metinlerde ek gürültü uygulanmadan eğitilmiş dört sınıflandırıcı ile beş dil modelini karşılaştırır. Test bölümü açılmadan önce belirlenen seçim kuralı her duygu sınıfından 100 farklı grubu, her gruptan bir metni seçer. Bağlantı ve iletişim bilgisi içerebilecek örnekler elenir. Tahminler seçime girmez.

300 kaynak için özgün sürüm ve dört hata türünün %5, %10 ve %20 düzeyleri 3.900 koşul satırı oluşturur. 2.280 farklı metnin her biri dil modeli başına bir kez yanıtlanır. Aynı metnin tekrarı aynı yanıtı kullanır. 3.600 gürültü satırının 2.563'ünde karakter dizisi değişti. Özellikle düşük oranlarda değişmeden kalan metinler kaybı küçültebilir. Ek tabloda değişenler kendi özgün sürümleriyle eşleştirilir.

Bu keşifsel alt örneklem, 1.561 kaynaklı ana FSMTSAD testinden daha küçük ve sınıf dengelidir. Alt örneklemdeki puanlar ana test puanlarıyla doğrudan sıralanamaz. TRSAv1 dış paneli ve insan formları bu işleme girmez.

| Sistem | Değerlendirme biçimi |
|---|---|
| BERTurk, ELECTRA, TurkishBERTweet ve karakter SVM | Üçüncü aşamanın A kolundan 42, 43 ve 44 tohumları. Önce her çalışmanın puanı, sonra tohum ortalaması alınır. |
| Llama 3.1 8B | Yerel Ollama, Q4_K_M, sohbet arayüzü |
| DeepSeek R1 8B | Yerel Ollama, Q4_K_M, boş düşünme önekiyle metin tamamlama |
| BİLGE 9B Base | Yerel Ollama, Q4_K_M, `llama-bpe` uyumluluk dönüşümü ve kısıtlı metin tamamlama |
| GPT-OSS 20B | Yerel Ollama, MXFP4, düşük düşünme ayarı |
| Jev 1.13 | OpenCode üzerinden yalnızca anonim ve ücretsiz seçim arayüzü |

Yerel modellerde Ollama 0.40.21, 1.024 token bağlam, sıcaklık 0 ve tohum 42 sabittir. Çıktı üst sınırı GPT-OSS için 768, diğer üç model için 128 tokendir. Geçersiz çıktılar hata sayılır, yeniden örneklenmez. Modeller arası farklar ince ayar, nicemleme, belirteçleme ve çıktı biçiminden de etkilenebilir. BİLGE bulguları bu GGUF sürümüne özgüdür. Jev sunucu ağırlıklarının bütünlüğü yerel olarak doğrulanamaz.

## Deneyin işleyişi

Yerel kuyruk, ekran kartını sırayla kullanır. Jev ayrı bir işlem, kilit ve devam kaydı kullanır. Yanıtlar tek tek SQLite işlemine kaydedilir. İletişim hatası bir duygu tahmini sayılmaz. Bir model ancak 2.280 yanıt ve bunlardan üretilen 3.900 satır denetlendikten sonra tabloya girer.

Jev'e yalnızca görev, sınıf tanımları ve tek bir metin gönderildi. Doğru yanıtlar, satır ve grup kimlikleri gönderilmedi. Her başarılı yanıtta model adı, sıfır ücret ve ücretsiz kullanım bilgisi doğrulandı. 23 Aralık 2026'da ücretsiz hizmet HTTP 429 döndürdü. Bu kod tek başına kotanın ne zaman yenileneceğini bildirmiyor.

25 Aralık'ta ilk 224 yanıtın ardından HTTP 429 alındı. Aynı gün kullanıcı isteğiyle yeniden başlatılan çalışmalarda sırasıyla 999 ve 960 yanıt kaydedildi. Son bağlantı denemesinde yeni yanıt gelmedi. Her elle başlatma, ilgili 429 kaydının zaman damgasına bağlandı ve olay günlüğüne `manual_resume` olarak yazıldı. 27 Aralık'ta kalan 97 yanıt alındı ve günlük takip duraklatıldı. Kayıtlı yanıtlar yeniden sorgulanmadı.

Önceden belirlenen karşılaştırma, 12 koşuldaki ortalama macro-F1 farkını BERTurk A'ya göre ölçer. Bootstrap ve iki yönlü yer değiştirme sınaması 300 bağımsız grubu kullanır. Her grupta bütün sürümler ve tohumlar birlikte kalır. Ara raporda Jev için sekizli Holm düzeltmesinde 1 ile yer tutuldu. Nihai tabloda sekiz karşılaştırmanın tamamı gözlenen sonuçlarla hesaplandı.

## Yeniden denetim

Aşağıdaki PowerShell komutları proje kökünden çalışır. İlk iki komut yalnızca yerel kayıtları ve çevrimdışı sınamaları kullanır.

```powershell
.\.venv-research\Scripts\python.exe -B -X utf8 -u -m phase4.status
.\.venv-research\Scripts\python.exe -B -X utf8 -m unittest phase3.test_audit phase4.test_phase4
```

Kayıtlı tablolar ve tahminler üzerinden ara rapordaki yedi karşılaştırmayı ve nihai rapordaki sekiz karşılaştırmayı yeniden denetlemek için `.\.venv-research\Scripts\python.exe -B -X utf8 -m phase4.verify_inference` komutu kullanılabilir.

Yerel kuyruk kesilirse aynı çalışma dizininde `& .\phase4\run_local.ps1` kayıtlı yanıtlardan sürdürür. Jev değerlendirmesi yalnızca izin verilen örneklemde şu komutla yürütüldü.

```powershell
.\.venv-research\Scripts\python.exe -B -X utf8 -u -m phase4.jev --authorized-free-only
```

Tamamlanan sistemler için aşağıdaki komut, sabit üçüncü aşama çalışma kopyasından karşılaştırmayı çalıştırır. Eksik yerel tahminleri reddeder. Her satırı kimlikle eşleştirir. Macro-F1, doğruluk, kayıp, etiket değişimi, geçersiz sayıları ve Holm düzeltmesini ayrıca kontrol eder. Doğrulanan tablolardan Türkçe raporu üretir.

```powershell
.\.venv-research\Scripts\python.exe -B -X utf8 -u -m phase4.compare
```

- `results/phase4/local` sekiz sistemli, `results/phase4/full` dokuz sistemli çalışma içindir. Her dizinde `verified.json` ile kaynak ve rapor dosyalarının SHA-256 özetleri saklanır.
- İlgili dizinin `test/shared` altındaki `comparison.csv`, `conditions.csv`, `shared_tests.csv` ve `seed_diagnostics.csv` sırasıyla genel puanları, koşulları, eşleştirilmiş sınamaları ve tohum bazlı ölçümleri içerir.
- `results/phase4/jev_status.json` son durumu, `jev_events.jsonl` erişim geçmişini tutar. Ham metinler ve yanıt günlükleri yerel kalır.
